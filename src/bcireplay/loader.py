"""Reader for MATLAB v7.3 run files in the layout of the Wang et al. (2026) release.

Each file holds a struct ``runData`` with per-trial arrays (``trialTargetClass``,
``trialFeedbackLabel``, ``trialMoveRight``, ``trialSignal``), a ``meta`` struct and a
MATLAB ``table`` called ``trialInfo``. MATLAB stores tables as opaque MCOS objects;
this module recovers a table's columns from the ``#subsystem#/MCOS`` pool by finding
a cell array of variable names and a cell array of column data of the same length.
That decoding is a documented heuristic, not a MATLAB API: it raises rather than
guesses when the layout is ambiguous.

MATLAB ``string`` values (for example ``meta.selected_channels`` or the ``outcome``
column) are MCOS objects too. Their text sits in the pool as uint64 arrays laid out
as [1, ndims, dims..., lengths..., UTF-16 code units]. The n-th string object id (in
ascending order) is matched to the n-th such array in pool order. This rule
reproduced the *layout* (field names, channel names) of one released file; recorded
values were not analysed. If the counts differ, strings
are left undecoded and listed in ``RunData.undecoded``.

A ``trialInfo`` saved as a plain struct of columns (for example after MATLAB
``table2struct(T, 'ToScalar', true)``) is also accepted.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import h5py
import numpy as np

ARRAY_FIELDS = ("trialTargetClass", "trialFeedbackLabel", "trialMoveRight")


@dataclass
class RunData:
    path: str
    meta: dict
    trial_info: dict                      # column name -> 1-D array (n_trials,)
    arrays: dict = field(default_factory=dict)   # field -> (n_trials, n_samples)
    undecoded: list = field(default_factory=list)

    @property
    def n_trials(self) -> int:
        for v in self.trial_info.values():
            return len(v)
        return next(iter(self.arrays.values())).shape[0]

    def column(self, name: str) -> np.ndarray:
        if name not in self.trial_info:
            raise KeyError(f"trialInfo has no column {name!r}; have {sorted(self.trial_info)}")
        return self.trial_info[name]


def _cls(obj) -> str:
    v = obj.attrs.get("MATLAB_class", b"")
    return v.decode() if isinstance(v, bytes) else str(v)


def _char(ds) -> str:
    return "".join(map(chr, np.asarray(ds[()]).flatten()))


class _Str:
    def __init__(self, oid):
        self.oid = oid


def _decode_strings(a):
    a = np.asarray(a).flatten().astype(np.uint64)
    if a.size < 3 or a[0] != 1:
        return None
    nd = int(a[1])
    if nd < 1 or nd > 8 or a.size < 2 + nd:
        return None
    n = int(np.prod(a[2:2 + nd]))
    if a.size < 2 + nd + n:
        return None
    lens = a[2 + nd:2 + nd + n].astype(int); chars = a[2 + nd + n:].view(np.uint16)
    if lens.sum() > chars.size:
        return None
    out, q = [], 0
    for L in lens:
        out.append("".join(map(chr, chars[q:q + L]))); q += L
    return out


def _string_pool(f):
    if "#subsystem#" not in f or "MCOS" not in f["#subsystem#"]:
        return []
    pool = []
    for ref in np.asarray(f["#subsystem#/MCOS"][()]).flatten():
        o = f[ref]
        if isinstance(o, h5py.Dataset) and o.dtype == np.uint64 and o.ndim == 2:
            d = _decode_strings(o[()])
            if d is not None:
                pool.append(d)
    return pool


MCOS_MAGIC = 0xDD000000   # first word of an MCOS object reference


def _value(ds):
    if not isinstance(ds, h5py.Dataset):
        return None
    c = _cls(ds)
    if ds.dtype == np.uint32 and ds.size == 6:
        h = np.asarray(ds[()]).flatten()
        if h[0] == MCOS_MAGIC and c != "table":
            return _Str(int(h[4]))      # string object (tables are handled separately)
    if "MATLAB_empty" in ds.attrs and ds.attrs["MATLAB_empty"]:
        return None
    if c == "char":
        return _char(ds)
    if c in ("string", "table") or "MATLAB_object_decode" in ds.attrs:
        return None                      # MCOS object: not decoded here
    a = np.asarray(ds[()])
    return a.item() if a.size == 1 else a


def _orient(a: np.ndarray, n: int | None) -> np.ndarray:
    a = np.asarray(a, dtype=float)
    if n is not None and a.shape[0] != n and a.shape[-1] == n:
        a = np.moveaxis(a, -1, 0)
    return a


def _decode_table(f: h5py.File, n_rows: int | None) -> tuple[dict, list]:
    if "#subsystem#" not in f or "MCOS" not in f["#subsystem#"]:
        raise ValueError("file has a MATLAB table but no #subsystem#/MCOS pool")
    cells = []
    for ref in np.asarray(f["#subsystem#/MCOS"][()]).flatten():
        o = f[ref]
        if isinstance(o, h5py.Dataset) and o.dtype == object and _cls(o) == "cell":
            cells.append([f[r] for r in np.asarray(o[()]).flatten()])
    name_cells = [c for c in cells if c and all(isinstance(x, h5py.Dataset) and _cls(x) == "char" for x in c)]
    candidates = []
    for names in name_cells:
        for data in cells:
            if data is names or len(data) != len(names):
                continue
            if all(_cls(x) == "char" for x in data) or not all(isinstance(x, h5py.Dataset) for x in data):
                continue
            lens = {np.asarray(x[()]).size for x in data
                    if _value(x) is not None and not isinstance(_value(x), _Str)}
            if len(lens) == 1 and (n_rows is None or lens == {n_rows}):
                candidates.append((names, data))
    if len(candidates) != 1:
        raise ValueError(f"cannot identify trialInfo unambiguously ({len(candidates)} candidates)")
    names, data = candidates[0]
    cols, undecoded = {}, []
    for nm, d in zip(names, data):
        v = _value(d)
        if v is None:
            undecoded.append(_char(nm))
        elif isinstance(v, _Str):
            cols[_char(nm)] = v
        else:
            cols[_char(nm)] = np.atleast_1d(np.asarray(v, dtype=float)).flatten()
    return cols, undecoded


def load_run(path, load_signal: bool = False) -> RunData:
    """Load one run file. EEG (``trialSignal``) is read only if ``load_signal``."""
    path = Path(path)
    with h5py.File(path, "r") as f:
        if "runData" not in f:
            raise ValueError(f"{path.name}: no 'runData' struct")
        rd = f["runData"]
        meta = {}
        if "meta" in rd:
            meta = {k: _value(rd["meta"][k]) for k in rd["meta"]}
        n = meta.get("n_trials")
        n = int(n) if isinstance(n, (int, float)) else None
        arrays = {k: _orient(rd[k][()], n) for k in ARRAY_FIELDS if k in rd}
        if load_signal and "trialSignal" in rd:
            arrays["trialSignal"] = _orient(rd["trialSignal"][()], n)
        if n is None and arrays:
            n = next(iter(arrays.values())).shape[0]
        info, undecoded = {}, []
        if "trialInfo" in rd:
            ti = rd["trialInfo"]
            if isinstance(ti, h5py.Group):
                for k in ti:
                    v = _value(ti[k])
                    if v is None:
                        undecoded.append(k)
                    else:
                        info[k] = np.atleast_1d(np.asarray(v, dtype=float)).flatten()
            else:
                info, undecoded = _decode_table(f, n)
        pool = _string_pool(f)
        pending = [(d, k) for d in (meta, info) for k, v in d.items() if isinstance(v, _Str)]
        ids = sorted({d[k].oid for d, k in pending})
        mapping = dict(zip(ids, pool)) if len(ids) == len(pool) else {}
        for d, k in pending:
            v = mapping.get(d[k].oid)
            if v is None:
                undecoded.append(k); del d[k]
            elif d is meta:
                d[k] = v[0] if len(v) == 1 else v
            else:
                d[k] = np.array(v, dtype=object)
    run = RunData(str(path), meta, info, arrays, undecoded)
    for k, a in arrays.items():
        if n is not None and a.shape[0] != n:
            raise ValueError(f"{k} has {a.shape[0]} trials; expected {n}")
    return run

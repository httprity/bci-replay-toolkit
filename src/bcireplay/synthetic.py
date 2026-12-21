"""Write SYNTHETIC run files in the release's MATLAB v7.3 layout (for tests and demos).

The files mimic the structure only: a ``runData`` struct, a ``meta`` struct with
MATLAB string fields, and a ``trialInfo`` MATLAB table, both stored through a
``#subsystem#/MCOS`` pool in the same encoding the loader reads. All values are
simulated.
"""
from __future__ import annotations

import h5py
import numpy as np

COLUMNS = ("subject_id", "session_index", "run_index", "trial_index", "trial_start_sample",
           "trial_start_time_sec", "target_label", "online_acc", "hit", "miss", "abort",
           "forcehit", "forcemiss", "outcome", "force_label")
STRING_COLUMNS = ("subject_id", "outcome", "force_label")
MAGIC = 0xDD000000


def _char(text, group, name):
    d = group.create_dataset(name, data=np.array([[ord(c)] for c in text], dtype=np.uint16))
    d.attrs["MATLAB_class"] = np.bytes_(b"char")
    return d


def _double(group, name, a):
    d = group.create_dataset(name, data=np.asarray(a, float))
    d.attrs["MATLAB_class"] = np.bytes_(b"double")
    return d


def _string_payload(strings):
    n = len(strings)
    units = np.array([ord(c) for s in strings for c in s], dtype=np.uint16)
    if units.size % 4:
        units = np.concatenate([units, np.zeros(4 - units.size % 4, np.uint16)])
    return np.concatenate([np.array([1, 2, 1, n], np.uint64),
                           np.array([len(s) for s in strings], np.uint64),
                           units.view(np.uint64)]).reshape(-1, 1)


def write_run_file(path, arrays: dict, columns: dict | None, meta_str: dict, meta_num: dict,
                   as_table: bool = True, transpose: bool = False):
    """Low-level writer. ``columns`` values are numeric arrays or lists of str."""
    strings = []                                     # (object id, list of str)
    def string_ref(group, name, values, cls_attr):
        oid = len(strings) + 2                       # id 1 is the table
        strings.append(values)
        d = group.create_dataset(name, data=np.array([[MAGIC, 2, 1, 1, oid, 1]], np.uint32))
        if cls_attr:
            d.attrs["MATLAB_class"] = np.bytes_(b"string"); d.attrs["MATLAB_object_decode"] = np.int32(3)
        else:
            d.attrs["MATLAB_class"] = np.bytes_(b"uint32")
        return d
    with h5py.File(path, "w") as f:
        refs = f.create_group("#refs#")
        rd = f.create_group("runData"); rd.attrs["MATLAB_class"] = np.bytes_(b"struct")
        meta = rd.create_group("meta"); meta.attrs["MATLAB_class"] = np.bytes_(b"struct")
        for k, v in meta_num.items():
            _double(meta, k, [[float(v)]])
        mcos_refs = []
        name_refs, data_refs = [], []
        if columns is not None and as_table:
            for j, (c, v) in enumerate(columns.items()):
                name_refs.append(_char(c, refs, f"n{j}").ref)
                if isinstance(v, (list, tuple)):
                    data_refs.append(string_ref(refs, f"d{j}", list(v), False).ref)
                else:
                    data_refs.append(_double(refs, f"d{j}", np.reshape(v, (1, -1))).ref)
        for k, v in meta_str.items():
            string_ref(meta, k, [v] if isinstance(v, str) else list(v), True)
        for name, a in arrays.items():
            a = np.asarray(a, float)
            _double(rd, name, np.moveaxis(a, 0, -1) if transpose else a)
        if columns is not None and not as_table:
            ti = rd.create_group("trialInfo"); ti.attrs["MATLAB_class"] = np.bytes_(b"struct")
            for c, v in columns.items():
                if not isinstance(v, (list, tuple)):
                    _double(ti, c, np.reshape(v, (1, -1)))
        if columns is not None and as_table:
            for nm, rr in (("names", name_refs), ("data", data_refs)):
                d = refs.create_dataset(nm, data=np.array(rr, dtype=h5py.ref_dtype).reshape(-1, 1))
                d.attrs["MATLAB_class"] = np.bytes_(b"cell")
                mcos_refs.append(d.ref)
            t = rd.create_dataset("trialInfo", data=np.array([[MAGIC, 2, 1, 1, 1, 2]], np.uint32))
            t.attrs["MATLAB_class"] = np.bytes_(b"table"); t.attrs["MATLAB_object_decode"] = np.int32(3)
        for i, sv in enumerate(strings):
            mcos_refs.append(refs.create_dataset(f"s{i}", data=_string_payload(sv)).ref)
        if mcos_refs:
            sub = f.create_group("#subsystem#")
            mc = sub.create_dataset("MCOS", data=np.array([mcos_refs], dtype=h5py.ref_dtype))
            mc.attrs["MATLAB_class"] = np.bytes_(b"FileWrapper__")


def make_run_arrays(seed=0, n_trials=30, n_samples=5000, step=40, lead_windows=25, p_correct=None, targets=None, n_targets=2):
    """Simulated targets, decisions and direction flags. Returns (target, feedback, move, acc).

    ``n_targets=4`` adds up (2) and down (3); a wrong decision is then any other target."""
    rng = np.random.default_rng(seed)
    nwin = n_samples // step
    p = rng.uniform(0.3, 0.95, n_trials) if p_correct is None else np.asarray(p_correct, float)
    tgt = rng.integers(0, n_targets, n_trials) if targets is None else np.asarray(targets, int)
    target = np.repeat(tgt[:, None], n_samples, axis=1).astype(float)
    feedback = np.zeros((n_trials, n_samples)); move = np.zeros((n_trials, n_samples))
    acc = np.zeros(n_trials)
    for i in range(n_trials):
        correct = rng.random(nwin - lead_windows) < p[i]
        wrong = 1 - tgt[i] if n_targets == 2 else (tgt[i] + rng.integers(1, n_targets, correct.size)) % n_targets
        cls = np.where(correct, tgt[i], wrong)
        feedback[i] = np.repeat(np.concatenate([np.zeros(lead_windows), cls + 1]), step)[:n_samples]
        move[i] = np.repeat(np.concatenate([np.zeros(lead_windows), cls if n_targets == 2 else correct]), step)[:n_samples]
        acc[i] = correct.mean()
    return target, feedback, move, acc


def outcome_columns(acc, target, subject="S900", session=1, run=2):
    n = acc.size
    hit = acc >= 0.7; miss = acc < 0.4; abort = ~hit & ~miss
    fh = abort & (acc >= 0.5); fm = abort & (acc < 0.5)
    return {"subject_id": [subject] * n, "session_index": np.full(n, float(session)),
            "run_index": np.full(n, float(run)), "trial_index": np.arange(1, n + 1, dtype=float),
            "trial_start_sample": np.arange(n) * 13000.0, "trial_start_time_sec": np.arange(n) * 13.0,
            "target_label": np.asarray(target, float), "online_acc": acc,
            "hit": hit.astype(float), "miss": miss.astype(float), "abort": abort.astype(float),
            "forcehit": fh.astype(float), "forcemiss": fm.astype(float),
            "outcome": ["hit" if h else "miss" if m else "abort" for h, m in zip(hit, miss)],
            "force_label": ["forcehit" if a else "forcemiss" if b else "none" for a, b in zip(fh, fm)]}


def write_synthetic_run(path, seed=0, n_trials=30, as_table=True, transpose=False, **kw):
    """Write a synthetic run file (no EEG); returns the true per-trial accuracy array."""
    target, feedback, move, acc = make_run_arrays(seed, n_trials, **kw)
    write_run_file(path, {"trialTargetClass": target, "trialFeedbackLabel": feedback, "trialMoveRight": move},
                   outcome_columns(acc, target[:, 0]),
                   {"group": "SYNTHETIC", "subject_id": "S900", "run": "sess01_run02", "task_type": "1D",
                    "selected_channels": ["C3", "Cz", "C4"]},
                   {"n_trials": n_trials, "sampling_rate_hz": 1000}, as_table, transpose)
    return acc

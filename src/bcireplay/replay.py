"""Replay of the *recorded* decoder outputs. No decoder is re-run.

In the released files, ``trialFeedbackLabel`` holds the online decoder decision at
every sample, updated every 40 samples (40 ms at 1000 Hz); 0 means no decision yet.
``trialTargetClass`` holds the target (0/1). The mapping from decision codes (1/2)
to target codes (0/1) is not documented, so it is a parameter, and
:func:`fidelity_report` checks both mappings against the stored ``online_acc``.
"""
from __future__ import annotations

import numpy as np

DEFAULT_MAP = {1: 0, 2: 1}


def window_decisions(row, step: int = 40) -> np.ndarray:
    """Return the decision codes, one per update window, with 0 (no decision) removed."""
    d = np.asarray(row)[::step]
    return d[d != 0]


def _target(row) -> float:
    vals, counts = np.unique(np.asarray(row), return_counts=True)
    return float(vals[np.argmax(counts)])


def replay_accuracy(run, step: int = 40, label_map: dict | None = None):
    """Fraction of recorded decoder windows that matched the target, per trial.

    Returns (accuracy, n_windows) arrays of length n_trials; accuracy is NaN for a
    trial with no decision windows.
    """
    label_map = DEFAULT_MAP if label_map is None else label_map
    fb = run.arrays["trialFeedbackLabel"]; tg = run.arrays["trialTargetClass"]
    acc = np.full(fb.shape[0], np.nan); nwin = np.zeros(fb.shape[0], int)
    for i in range(fb.shape[0]):
        dec = window_decisions(fb[i], step)
        nwin[i] = dec.size
        if dec.size:
            mapped = np.array([label_map.get(int(x), np.nan) for x in dec])
            acc[i] = np.mean(mapped == _target(tg[i]))
    return acc, nwin


def fidelity_report(run, step: int = 40, tol: float | None = None) -> dict:
    """Compare replayed accuracy with the stored ``online_acc`` under both code mappings.

    ``tol`` defaults to one window (1 / median window count). This is the check the
    analysis plan calls gate G3. It says whether the stored value is internally
    consistent with the stored decisions, not whether it equals what ran live.
    """
    stored = run.column("online_acc")
    out = {}
    for name, m in (("1->0,2->1", {1: 0, 2: 1}), ("1->1,2->0", {1: 1, 2: 0})):
        acc, nwin = replay_accuracy(run, step, m)
        t = tol
        if t is None:
            t = 1.0 / np.median(nwin[nwin > 0]) if (nwin > 0).any() else 0.0
        ok = ~np.isnan(acc) & ~np.isnan(stored)
        diff = np.abs(acc[ok] - stored[ok])
        out[name] = dict(n_compared=int(ok.sum()), tol=t,
                         frac_within_tol=float(np.mean(diff <= t + 1e-12)) if ok.any() else float("nan"),
                         max_abs_diff=float(diff.max()) if ok.any() else float("nan"))
    best = max(out, key=lambda k: (out[k]["frac_within_tol"], -out[k]["max_abs_diff"]))
    return dict(mappings=out, best_mapping=best)


def cursor_path(move_right_row, feedback_row=None, step: int = 40) -> np.ndarray:
    """Reconstruct a 1-D cursor path in unit steps from the recorded direction flags.

    +1 for a rightward window (flag 1), -1 otherwise. If ``feedback_row`` is given,
    only windows with a decision are counted. Step size is in arbitrary units because
    the cursor gain is not released.
    """
    mv = np.asarray(move_right_row)[::step]
    if feedback_row is not None:
        mv = mv[np.asarray(feedback_row)[::step] != 0]
    return np.concatenate([[0.0], np.cumsum(np.where(mv > 0, 1.0, -1.0))])

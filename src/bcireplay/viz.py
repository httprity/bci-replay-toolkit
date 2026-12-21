"""Static figures for one run or for the synthetic policy demo (matplotlib)."""
from __future__ import annotations

from pathlib import Path

import matplotlib
import numpy as np

from .policy import SYNTHETIC_LABEL
from .replay import DEFAULT_MAP, cursor_path, window_decisions

INK, MUTED, GRID = "#1f2328", "#6e7781", "#d0d7de"
BLUE, ORANGE = "#2f6fb0", "#c4661f"


def _plt():
    import matplotlib.pyplot as plt
    return plt


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.grid(axis="y", color=GRID, linewidth=0.6); ax.set_axisbelow(True)


def plot_trial(run, i: int, step: int = 40, threshold: float = 0.70, label_map=None):
    """Recorded decoder decisions, running accuracy and reconstructed cursor for trial i."""
    plt = _plt()
    label_map = DEFAULT_MAP if label_map is None else label_map
    fb = run.arrays["trialFeedbackLabel"][i]; tg = run.arrays["trialTargetClass"][i]
    dec = window_decisions(fb, step)
    target = float(np.round(np.median(tg)))
    correct = np.array([label_map.get(int(x), np.nan) == target for x in dec], float)
    running = np.cumsum(correct) / np.arange(1, correct.size + 1)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 4.6), sharex=True)
    w = np.arange(1, correct.size + 1)
    a1.plot(w, running, color=BLUE, lw=2, label="running accuracy (replayed)")
    a1.axhline(threshold, color=MUTED, lw=1, ls="--")
    a1.text(w[-1] if w.size else 1, threshold, f" {threshold:.0%} threshold", color=MUTED, fontsize=8, va="bottom", ha="right")
    a1.set_ylim(0, 1.02); a1.set_ylabel("accuracy", color=INK, fontsize=9); _style(a1)
    if "online_acc" in run.trial_info:
        a1.set_title(f"{Path(run.path).name} | trial {i + 1} | stored online_acc = {run.trial_info['online_acc'][i]:.3f}",
                     fontsize=9, color=INK, loc="left")
    path = cursor_path(run.arrays["trialMoveRight"][i], fb, step) if "trialMoveRight" in run.arrays else None
    if path is not None:
        a2.plot(np.arange(path.size), path, color=ORANGE, lw=2)
        a2.set_ylabel("cursor (unit steps)", color=INK, fontsize=9)
    a2.set_xlabel("decoder window (40 ms each)", color=INK, fontsize=9); _style(a2)
    fig.tight_layout()
    return fig


def plot_run_accuracy(run, threshold: float = 0.70):
    """Stored online accuracy per trial, with first trials of consecutive pairs marked."""
    plt = _plt()
    acc = run.column("online_acc"); n = acc.size; t = np.arange(1, n + 1)
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.plot(t, acc, color=GRID, lw=1, zorder=1)
    first = (t % 2) == 1
    ax.scatter(t[first], acc[first], s=36, color=BLUE, edgecolor="white", linewidth=1.5, zorder=3, label="first trial of pair (assumed 1-2, 3-4, ...)")
    ax.scatter(t[~first], acc[~first], s=36, color=ORANGE, edgecolor="white", linewidth=1.5, zorder=3, label="second trial of pair")
    ax.axhline(threshold, color=MUTED, lw=1, ls="--")
    ax.set_ylim(0, 1.02); ax.set_xlabel("trial", fontsize=9, color=INK); ax.set_ylabel("online_acc", fontsize=9, color=INK)
    ax.legend(frameon=False, fontsize=8, loc="lower right"); _style(ax)
    ax.set_title(Path(run.path).name, fontsize=9, color=INK, loc="left")
    fig.tight_layout()
    return fig


def plot_policy_demo(sim: dict):
    """Naive within-pair change by assignment for a SYNTHETIC simulation."""
    plt = _plt()
    g = sim["second"] - sim["first"]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for k, col in (("COPY", BLUE), ("NEW", ORANGE)):
        m = sim["assignment"] == k
        ax.scatter(sim["first"][m], g[m], s=10, color=col, alpha=0.35, linewidth=0, label=f"{k} pairs (mean change {g[m].mean():+.3f})")
    ax.axvline(sim["threshold"], color=MUTED, lw=1, ls="--"); ax.axhline(0, color=GRID, lw=1)
    ax.set_xlabel("first-trial accuracy", fontsize=9, color=INK)
    ax.set_ylabel("second minus first", fontsize=9, color=INK)
    ax.legend(frameon=False, fontsize=8, loc="upper right"); _style(ax)
    ax.set_title(f"{SYNTHETIC_LABEL}\ntrue NEW effect on logit scale = {sim['effect_logit']}", fontsize=9, color=INK, loc="left")
    fig.tight_layout()
    return fig

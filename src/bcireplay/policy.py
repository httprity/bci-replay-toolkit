"""Clearly SYNTHETIC demonstration of a threshold COPY/NEW pairing policy.

The rule follows the published description (Wang et al., 2026): if the first trial
of a pair scores at or above the threshold, the second trial is COPY; otherwise it
is NEW (with tactile guidance in the original study). How a score exactly equal to
the threshold was handled is not documented, so ``tie`` is a parameter.

Nothing here uses or reproduces the study's data. The simulator exists to show one
point: comparing first and second trials within NEW pairs shows a "gain" even with
no intervention effect, because low first scores regress toward the mean.
"""
from __future__ import annotations

import numpy as np

SYNTHETIC_LABEL = "SYNTHETIC - simulated data, not results from Wang et al. (2026)"


def assign(acc, threshold: float = 0.70, tie: str = "copy") -> np.ndarray:
    """Return 'COPY'/'NEW' per first-trial accuracy. ``tie`` sets the label at equality."""
    a = np.asarray(acc, dtype=float)
    if tie not in ("copy", "new"):
        raise ValueError("tie must be 'copy' or 'new'")
    copy = a >= threshold if tie == "copy" else a > threshold
    return np.where(copy, "COPY", "NEW")


def simulate_policy(seed: int = 0, n_people: int = 15, n_pairs: int = 90, windows: int = 125,
                    mean_logit: float = 0.6, sd_person: float = 0.5, sd_trial: float = 0.8,
                    effect_logit: float = 0.0, threshold: float = 0.70, tie: str = "copy") -> dict:
    """Simulate pairs under the policy. ``effect_logit`` is the true effect of NEW on the
    paired second trial. Returns flat arrays plus ``label`` = SYNTHETIC_LABEL."""
    rng = np.random.default_rng(seed)
    first, second, person = [], [], []
    for i in range(n_people):
        ability = mean_logit + sd_person * rng.standard_normal()
        lat1 = ability + sd_trial * rng.standard_normal(n_pairs)
        a1 = rng.binomial(windows, 1 / (1 + np.exp(-lat1))) / windows
        new = assign(a1, threshold, tie) == "NEW"
        lat2 = ability + sd_trial * rng.standard_normal(n_pairs) + effect_logit * new
        a2 = rng.binomial(windows, 1 / (1 + np.exp(-lat2))) / windows
        first.append(a1); second.append(a2); person.append(np.full(n_pairs, i))
    first = np.concatenate(first); second = np.concatenate(second)
    return dict(first=first, second=second, person=np.concatenate(person),
                assignment=assign(first, threshold, tie), threshold=threshold,
                effect_logit=effect_logit, label=SYNTHETIC_LABEL)


def naive_pair_gains(sim: dict) -> dict:
    """Mean (second - first) within COPY and within NEW pairs: the naive comparison."""
    g = sim["second"] - sim["first"]
    return {k: float(np.mean(g[sim["assignment"] == k])) for k in ("COPY", "NEW")}

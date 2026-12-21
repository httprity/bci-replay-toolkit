"""BCI Learning Replay & Reproducibility Toolkit.

Independent, unofficial tools for the trial tables released with
Wang et al. (2026), Nature Communications, KiltHub doi:10.1184/R1/32293995.
Not affiliated with or endorsed by the original authors.
"""
from .loader import RunData, load_run
from .replay import replay_accuracy, fidelity_report, cursor_path, window_decisions
from .policy import assign, simulate_policy, naive_pair_gains, SYNTHETIC_LABEL

__version__ = "0.1.0"
__all__ = ["RunData", "load_run", "replay_accuracy", "fidelity_report", "cursor_path",
           "window_decisions", "assign", "simulate_policy", "naive_pair_gains", "SYNTHETIC_LABEL"]

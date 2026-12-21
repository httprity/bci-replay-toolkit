"""End-to-end demo on SYNTHETIC files only: write -> load -> replay -> plot -> policy demo.

Run from the toolkit folder:  python examples/demo_synthetic.py
Figures go to examples/out/.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import matplotlib
matplotlib.use("Agg")
import bcireplay as br
from bcireplay import viz
from bcireplay.synthetic import write_synthetic_run

out = ROOT / "examples" / "out"; out.mkdir(parents=True, exist_ok=True)
f = out / "SYNTHETIC_run.mat"
write_synthetic_run(f, seed=2026)
run = br.load_run(f)
print("trials:", run.n_trials, "| decoded columns:", len(run.trial_info), "| undecoded:", run.undecoded)
print("fidelity:", br.fidelity_report(run)["best_mapping"],
      br.fidelity_report(run)["mappings"]["1->0,2->1"]["frac_within_tol"])
viz.plot_trial(run, 0).savefig(out / "trial_replay.png", dpi=150)
viz.plot_run_accuracy(run).savefig(out / "run_accuracy.png", dpi=150)
sim = br.simulate_policy(seed=2026, effect_logit=0.0)
print("SYNTHETIC naive gains with zero true effect:", br.naive_pair_gains(sim))
viz.plot_policy_demo(sim).savefig(out / "policy_demo_SYNTHETIC.png", dpi=150)
f.unlink()

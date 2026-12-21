"""Tests use SYNTHETIC files only. Run: python -m unittest discover -s tests"""
import os, sys, tempfile, unittest
from pathlib import Path

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import matplotlib
matplotlib.use("Agg")
import bcireplay as br
from bcireplay.synthetic import write_synthetic_run, STRING_COLUMNS
from bcireplay import viz


class Tmp(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.p = Path(self.d.name)
    def tearDown(self):
        self.d.cleanup()


class TestLoader(Tmp):
    def test_table_layout(self):
        acc = write_synthetic_run(self.p / "r.mat", seed=1)
        run = br.load_run(self.p / "r.mat")
        self.assertEqual(run.n_trials, 30)
        np.testing.assert_allclose(run.column("online_acc"), acc)
        self.assertEqual(run.undecoded, [])
        self.assertEqual(run.meta["subject_id"], "S900")
        self.assertEqual(run.meta["selected_channels"], ["C3", "Cz", "C4"])
        self.assertEqual(list(run.column("outcome")[:1]), ["hit" if acc[0] >= .7 else "miss" if acc[0] < .4 else "abort"])
        self.assertEqual(run.arrays["trialFeedbackLabel"].shape, (30, 5000))
        self.assertNotIn("trialSignal", run.arrays)

    def test_struct_layout_and_transpose(self):
        acc = write_synthetic_run(self.p / "s.mat", seed=2, as_table=False, transpose=True)
        run = br.load_run(self.p / "s.mat")
        np.testing.assert_allclose(run.column("online_acc"), acc)
        self.assertEqual(run.arrays["trialTargetClass"].shape, (30, 5000))

    def test_string_count_mismatch_left_undecoded(self):
        write_synthetic_run(self.p / "r.mat")
        with h5py.File(self.p / "r.mat", "a") as f:
            mc = f["#subsystem#/MCOS"][()]
            del f["#subsystem#/MCOS"]
            f["#subsystem#"].create_dataset("MCOS", data=mc[:, :-1])
        run = br.load_run(self.p / "r.mat")
        self.assertIn("selected_channels", run.undecoded)
        self.assertIn("online_acc", run.trial_info)

    def test_missing_column_message(self):
        write_synthetic_run(self.p / "r.mat")
        with self.assertRaises(KeyError):
            br.load_run(self.p / "r.mat").column("copy_new")

    def test_ambiguous_table_raises(self):
        write_synthetic_run(self.p / "r.mat")
        with h5py.File(self.p / "r.mat", "a") as f:
            mc = f["#subsystem#/MCOS"][()]
            del f["#subsystem#/MCOS"]
            f["#subsystem#"].create_dataset("MCOS", data=np.concatenate([mc, mc], axis=1))
        with self.assertRaises(ValueError):
            br.load_run(self.p / "r.mat")

    def test_not_a_run_file(self):
        with h5py.File(self.p / "x.mat", "w") as f:
            f.create_dataset("other", data=[1])
        with self.assertRaises(ValueError):
            br.load_run(self.p / "x.mat")


class TestReplay(Tmp):
    def test_replay_matches_stored(self):
        acc = write_synthetic_run(self.p / "r.mat", seed=3)
        run = br.load_run(self.p / "r.mat")
        rep, nwin = br.replay_accuracy(run)
        np.testing.assert_allclose(rep, acc)
        self.assertTrue((nwin == 100).all())       # 125 windows minus 25 lead windows
        rpt = br.fidelity_report(run)
        self.assertEqual(rpt["best_mapping"], "1->0,2->1")
        self.assertEqual(rpt["mappings"]["1->0,2->1"]["frac_within_tol"], 1.0)
        self.assertLess(rpt["mappings"]["1->1,2->0"]["frac_within_tol"], 0.5)

    def test_window_and_cursor(self):
        row = np.repeat([0, 0, 2, 2, 1], 40)
        np.testing.assert_array_equal(br.window_decisions(row), [2, 2, 1])
        mv = np.repeat([0, 0, 1, 1, 0], 40)
        np.testing.assert_array_equal(br.cursor_path(mv, row), [0, 1, 2, 1])

    def test_no_decision_trial_is_nan(self):
        write_synthetic_run(self.p / "r.mat", seed=4)
        run = br.load_run(self.p / "r.mat")
        run.arrays["trialFeedbackLabel"][0] = 0
        rep, nwin = br.replay_accuracy(run)
        self.assertTrue(np.isnan(rep[0])); self.assertEqual(nwin[0], 0)


class TestUpDownCodes(Tmp):
    """Regression tests for 0.1.1: codes 3 (up) and 4 (down) were scored as wrong."""
    def _run(self, n_targets=4, **kw):
        acc = write_synthetic_run(self.p / "r.mat", seed=6, n_targets=n_targets, **kw)
        return acc, br.load_run(self.p / "r.mat")

    def test_default_map_is_code_minus_one(self):
        self.assertEqual(br.replay.DEFAULT_MAP, {1: 0, 2: 1, 3: 2, 4: 3})

    def test_four_targets_replay_exactly(self):
        acc, run = self._run()
        tg = run.arrays["trialTargetClass"][:, 0]
        self.assertEqual(set(tg), {0.0, 1.0, 2.0, 3.0})
        np.testing.assert_allclose(br.replay_accuracy(run)[0], acc)
        rpt = br.fidelity_report(run)
        self.assertEqual(rpt["best_mapping"], "1->0,2->1")
        self.assertEqual(rpt["mappings"]["1->0,2->1"]["frac_within_tol"], 1.0)

    def test_old_map_scored_up_down_as_zero(self):
        acc, run = self._run()
        old = br.replay_accuracy(run, label_map={1: 0, 2: 1})[0]
        ud = run.arrays["trialTargetClass"][:, 0] >= 2
        self.assertTrue((old[ud] == 0).all()); self.assertTrue((acc[ud] > 0).all())
        np.testing.assert_allclose(old[~ud], acc[~ud])

    def test_left_right_unchanged(self):
        acc, run = self._run(n_targets=2)
        new = br.replay_accuracy(run)[0]
        np.testing.assert_array_equal(new, br.replay_accuracy(run, label_map={1: 0, 2: 1})[0])
        np.testing.assert_allclose(new, acc)

    def test_figure_uses_the_same_map(self):
        acc, run = self._run(targets=[2, 3] * 15)
        fig = viz.plot_trial(run, 0)
        ends = [ln.get_ydata()[-1] for ax in fig.axes for ln in ax.lines if len(ln.get_ydata()) == 100]
        self.assertTrue(any(abs(e - acc[0]) < 1e-9 for e in ends), ends)


class TestPolicy(unittest.TestCase):
    def test_tie_rule(self):
        np.testing.assert_array_equal(br.assign([0.69, 0.70, 0.71]), ["NEW", "COPY", "COPY"])
        np.testing.assert_array_equal(br.assign([0.69, 0.70, 0.71], tie="new"), ["NEW", "NEW", "COPY"])
        with self.assertRaises(ValueError):
            br.assign([0.5], tie="x")

    def test_regression_to_mean_without_effect(self):
        sim = br.simulate_policy(seed=7, effect_logit=0.0)
        g = br.naive_pair_gains(sim)
        self.assertGreater(g["NEW"], 0.03)       # spurious "gain" with no effect
        self.assertLess(g["COPY"], -0.03)
        self.assertIn("SYNTHETIC", sim["label"])

    def test_deterministic(self):
        a, b = br.simulate_policy(seed=11), br.simulate_policy(seed=11)
        np.testing.assert_array_equal(a["first"], b["first"])


class TestViz(Tmp):
    def test_figures(self):
        write_synthetic_run(self.p / "r.mat", seed=5)
        run = br.load_run(self.p / "r.mat")
        for fig in (viz.plot_trial(run, 0), viz.plot_run_accuracy(run),
                    viz.plot_policy_demo(br.simulate_policy(seed=1))):
            out = self.p / "f.png"; fig.savefig(out); self.assertGreater(out.stat().st_size, 1000)
        self.assertIn("SYNTHETIC", fig.axes[0].get_title(loc="left"))


@unittest.skipUnless(os.environ.get("BCIREPLAY_REAL_FILE"), "opt-in: set BCIREPLAY_REAL_FILE to a released run file")
class TestRealFileOptIn(unittest.TestCase):
    def test_loads(self):
        run = br.load_run(os.environ["BCIREPLAY_REAL_FILE"])
        self.assertIn("online_acc", run.trial_info)


if __name__ == "__main__":
    unittest.main()

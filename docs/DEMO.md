# Five-minute technical demonstration

A short walk-through for someone deciding whether this work is worth their time. Everything runs on synthetic data; no dataset download is needed.

## 1. Install and test (about 1 minute)
```
python -m venv .venv
.venv/Scripts/python -m pip install .            # Windows; on macOS/Linux use .venv/bin/python
.venv/Scripts/python -m unittest discover -s tests
```
Expected: `OK (skipped=1)`. The skipped test is the opt-in test on a real release file.

## 2. Run the demo (about 30 seconds)
```
.venv/Scripts/python examples/demo_synthetic.py
```
Expected output (identical on every run):
```
trials: 30 | decoded columns: 15 | undecoded: []
fidelity: 1->0,2->1 1.0
SYNTHETIC naive gains with zero true effect: {'COPY': -0.1425767790262172, 'NEW': 0.09234313725490195}
```
What each line shows:
1. **The loader recovered all 15 columns of a MATLAB `table`**, including text columns, from a v7.3 file. MATLAB hides tables inside an undocumented object store; most Python readers return nothing for them.
2. **Replay works on the synthetic file.** Recomputing accuracy from its stored 40 ms decoder decisions reproduces its stored per-trial accuracy, and the report identifies which decision code means which target. Not yet checked on recorded human data (see [VALIDATION.md](VALIDATION.md)).
3. **The mechanism works and the obvious analysis fails.** With an intervention that does **nothing**, the naive first-versus-second-trial comparison still credits NEW pairs with about +9 points and debits COPY pairs by about 14. That is regression to the mean.

## 3. Look at the figures (about 2 minutes)
`examples/out/`:
- `policy_demo_SYNTHETIC.png`: the regression-to-the-mean picture;
- `trial_replay.png`: one trial's replayed decoder output and cursor path;
- `run_accuracy.png`: a run's per-trial accuracy against the threshold.

## 4. The research question it leads to (about 1 minute)
The released study assigned its feedback intervention by a sharp rule at 70% accuracy, and the decoder was fixed within each run. A fair test therefore compares trials *just below* and *just above* 70% on the **next** unstimulated trial (a regression-discontinuity design), instead of comparing trials within a pair. The one-page [research brief](RESEARCH_BRIEF.md) sets out that design and its limits; the toolkit is the reproducible foundation for it.

## What this is not
It does not reproduce the paper's findings, does not use or redistribute its data, and has not been reviewed or endorsed by its authors.

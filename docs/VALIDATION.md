# What has been validated, and what has not

## Validated
| Component | Evidence |
|---|---|
| Reading MATLAB v7.3 run files: arrays, `meta`, `trialInfo` table, MATLAB `string` values | 19 automated tests on synthetic files written in the same encoding. The loader also decoded the **layout** of a publicly released run file: all 15 table columns and all 62 channel names. |
| Ambiguous or damaged layouts | Tests confirm the loader raises an error, or lists the field as undecoded, instead of guessing |
| Replay of recorded decoder output | On synthetic files, replayed accuracy equals the stored accuracy exactly, and the decision-code mapping is identified correctly |
| Synthetic COPY/NEW policy | Deterministic for a given seed. With zero true effect it shows the expected regression-to-the-mean pattern (NEW pairs appear to gain, COPY pairs appear to lose) |
| Installation and reproducibility | `pip install .` into a fresh virtual environment (Python 3.14); all tests pass against the installed package; demo output and figures byte-identical across runs. GitHub Actions CI passed on Python 3.10, 3.12 and 3.13 (first run, 21 Dec 2026) |

## Known limit: replay is not exact for every run
In runs that mix left/right and up/down trials (session 3), and possibly some 2D runs, the stored `online_acc` can count a decision on the *other* axis (for example "up" on a left/right trial) as correct. The released decision codes do not say when. **Run `fidelity_report` on every file first, and do not use replayed accuracy where it does not match the stored score.**

## Not validated
- **Replay fidelity across the release.** No fidelity results are reported here; check each file as above.
- **Other groups.** The BCI2000-style cell arrays have not been tested.
- **The 40 ms update step.** Inferred from the timing of label changes in one file; not confirmed for every run.
- **Cursor path.** The real cursor gain is not released, so paths are in unit steps.
- **The pairing rule in the real data.** The toolkit demonstrates the published rule on simulated data. It does not establish that released trials follow it, or how scores of exactly 70% were handled. The paper describes only "above" and "below" the threshold.

## Data and tests
The automated tests use synthetic files only. No recorded values, participant-level data or results from the recordings are included in this repository.

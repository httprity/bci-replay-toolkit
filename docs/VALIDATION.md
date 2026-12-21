# What has been validated, and what has not

## Validated (synthetic files and file layout only)
| Component | Evidence |
|---|---|
| Reading MATLAB v7.3 run files: arrays, `meta`, `trialInfo` table, MATLAB `string` values | 14 automated tests on synthetic files written in the same encoding. The loader also decoded the **layout** of one publicly released run file: all 15 table columns and all 62 channel names. No recorded values from that file were analysed. |
| Ambiguous or damaged layouts | Tests confirm the loader raises an error, or lists the field as undecoded, instead of guessing |
| Replay of recorded decoder output | On synthetic files, replayed accuracy equals the stored accuracy exactly, and the decision-code mapping is identified correctly |
| Synthetic COPY/NEW policy | Deterministic for a given seed. With zero true effect it shows the expected regression-to-the-mean pattern (NEW pairs appear to gain, COPY pairs appear to lose) |
| Installation and reproducibility | `pip install .` into a fresh virtual environment (Python 3.14); all tests pass against the installed package; demo output and figures byte-identical across runs. GitHub Actions CI passed on Python 3.10, 3.12 and 3.13 (first run, 21 Dec 2026) |

## Not validated (untested on human recordings)
- **Replay fidelity on real data.** Whether replayed accuracy matches the released `online_acc` for recorded trials, and which decision code maps to which target, is unknown until real files are analysed.
- **Robustness across the release.** The loader has seen the layout of one run file (one participant, one session). Other runs, groups (BCI2000-style cell arrays) and 2D sessions may differ.
- **The 40 ms update step.** Inferred from the timing of label changes in one file; not confirmed for every run.
- **Cursor path.** The real cursor gain is not released, so paths are in unit steps.
- **The pairing rule in the real data.** The toolkit demonstrates the published rule on simulated data. It does not establish that released trials follow it, or how scores of exactly 70% were handled. The paper describes only "above" and "below" the threshold.

## Why recorded values have not been analysed
Analysing the human recordings is a secondary use of human data. The author is waiting for an ethics determination before doing so. The toolkit was therefore developed and tested on synthetic files only.

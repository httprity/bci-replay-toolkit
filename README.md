# bcireplay: BCI Learning Replay & Reproducibility Toolkit

[![tests](https://github.com/httprity/bci-replay-toolkit/actions/workflows/tests.yml/badge.svg)](.github/workflows/tests.yml)
![licence: MIT](https://img.shields.io/badge/licence-MIT-blue)
![python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)

Small, tested Python tools for inspecting the trial-level records released with:

> Wang et al. (2026). *Sensory-guided human–machine joint learning accelerates the acquisition of motor imagery brain–computer interface control.* Nature Communications 17, 6177 (Author Correction 17, 12125). Dataset: KiltHub, doi:10.1184/R1/32293995 (CC BY-NC 4.0).

> **Independent and unofficial.** Not affiliated with or endorsed by the authors. This repository contains **no data** from the study and none of the authors' code. All figures are synthetic.

![Synthetic COPY/NEW demonstration](docs/img/policy_demo_SYNTHETIC.png)

*Synthetic data with **zero** true intervention effect. NEW pairs still appear to improve and COPY pairs appear to decline: regression to the mean.*

## Why this exists
In the joint-learning paradigm, a trial pair's second trial is COPY or NEW (with tactile guidance) depending on whether the first trial's online accuracy is above or below 70%. Because NEW is assigned *after a low score*, a within-pair "gain" is expected even if the intervention does nothing. This toolkit makes the released records easy to read and replay, and shows that problem on simulated data. A fair test is a near-threshold comparison on the next unstimulated trial; see [docs/RESEARCH_BRIEF.md](docs/RESEARCH_BRIEF.md).

## Features
| Module | Purpose |
|---|---|
| `bcireplay.loader` | Reads MATLAB v7.3 run files: per-trial arrays, `meta`, the `trialInfo` **table** and MATLAB **string** values, which most Python readers cannot recover. EEG is loaded only on request. |
| `bcireplay.replay` | Replays **recorded** decoder outputs (no decoder is re-run): per-trial accuracy from 40 ms decisions, a fidelity report against stored `online_acc`, and a reconstructed cursor path. |
| `bcireplay.policy` | Clearly labelled **synthetic** COPY/NEW policy simulator, with the exactly-70% tie rule as a parameter. |
| `bcireplay.viz` | Figures for one trial, one run and the policy demo. |
| `bcireplay.synthetic` | Writes synthetic files in the release's layout, for tests and demos. |

## Quick start
```bash
python -m pip install .
python -m unittest discover -s tests      # expected: OK (skipped=1)
python examples/demo_synthetic.py         # figures in examples/out/
```
```python
import bcireplay as br
run = br.load_run("S001_sess01_run02.mat")   # a file from the public release
run.meta["selected_channels"][:4]           # channel names
run.column("online_acc")                    # stored per-trial accuracy
br.fidelity_report(run)                     # replayed vs stored accuracy
```

## Documentation
- [docs/DEMO.md](docs/DEMO.md): five-minute technical demonstration.
- [docs/METHOD.md](docs/METHOD.md): the mechanism, replay and regression to the mean.
- [docs/VALIDATION.md](docs/VALIDATION.md): **what has and has not been validated.** Replay is not exact for every run; check `fidelity_report` first.
- [docs/RESEARCH_BRIEF.md](docs/RESEARCH_BRIEF.md): one-page research brief.

## Assumptions to check before real use
- **Table and string decoding** relies on the undocumented MCOS layout. It raises an error, or lists fields as undecoded, rather than guessing.
- **Decision codes and update step.** Code c means target c - 1 (1 left, 2 right, 3 up, 4 down; 0 = no decision), as in the authors' released code. Version 0.1.0 lacked up/down. `fidelity_report` checks the mapping.
- **A fidelity match** shows internal consistency, not what the live system computed.
- **Pairing labels are not released.** The policy demo uses the published description.

## Citation and licence
- **Citation:** cite this software with [CITATION.cff](CITATION.cff), **and** the paper and dataset above.
- **Code:** MIT ([LICENSE](LICENSE)).
- **Dataset:** has its own licence (CC BY-NC 4.0) and is not distributed here.

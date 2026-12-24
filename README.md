# bcireplay

[![tests](https://github.com/httprity/bci-replay-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/httprity/bci-replay-toolkit/actions/workflows/tests.yml)
![licence: MIT](https://img.shields.io/badge/licence-MIT-blue)
![python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)

**Read and check a public brain–computer interface (BCI) dataset in Python, and see why help given after a bad trial can look effective even when it does nothing.**

The dataset comes from a study in which people learned to move a cursor by imagining movements:

> Wang et al. (2026). *Sensory-guided human–machine joint learning accelerates the acquisition of motor imagery brain–computer interface control.* Nature Communications 17, 6177. [Paper](https://doi.org/10.1038/s41467-026-75435-5) · [Dataset](https://doi.org/10.1184/R1/32293995)

This is an independent, unofficial project. It is not affiliated with or endorsed by the authors. The repository contains none of their data or code, and every figure here is simulated.

## The two problems it addresses

**1. The files are hard to read outside MATLAB.** Key trial information is stored in a MATLAB `table`, which most Python readers cannot open. `bcireplay` recovers it, then recalculates each trial's accuracy from the recorded decoder decisions, so you can check the stored scores.

**2. One natural comparison is misleading.** In the joint-learning group's training runs, trials came in pairs, and the first trial decided what happened in the second:

```mermaid
flowchart LR
    A["First trial<br/>no stimulation"] --> B{"Online accuracy<br/>vs 70%"}
    B -->|higher| C["COPY<br/>repeat the same mental strategy"]
    B -->|lower| D["NEW<br/>try a new strategy,<br/>with touch stimulation"]
```

It is tempting to measure the benefit of NEW as *second trial minus first trial*. But NEW always follows a low score, and a low score is partly bad luck. The next trial tends to be better anyway. This is **regression to the mean**.

The toolkit shows the size of the problem by simulating an intervention that has **no effect at all**:

| Simulated pairs, true effect = 0 | Average change, second minus first |
|---|---|
| NEW (after a low score) | **+9 points** |
| COPY (after a high score) | **−14 points** |

![Simulated trial pairs. Change from first to second trial is mostly positive after low first scores and mostly negative after high ones, although the simulated intervention does nothing.](docs/img/policy_demo_SYNTHETIC.png)

*Each dot is one simulated trial pair. The downward slope appears even though the simulated guidance does nothing.*

**This does not show that the paper is wrong.** Its conclusions rest on several analyses, including control groups. The point is narrower: a gain within pairs cannot, by itself, show that the guidance works. A fairer comparison looks at trials just below and just above 70%; see the [one-page research brief](docs/RESEARCH_BRIEF.md).

## Try it (no dataset needed)

```bash
git clone https://github.com/httprity/bci-replay-toolkit.git
cd bci-replay-toolkit
python -m pip install .
python examples/demo_synthetic.py
```

The demo writes a simulated recording, reads it back, checks its scores and saves three figures in `examples/out/`. The [demo guide](docs/DEMO.md) explains each line of output.

## Use it on the released files

Download and unpack the files from the [dataset page](https://doi.org/10.1184/R1/32293995), then:

```python
import bcireplay as br

run = br.load_run("S001_sess01_run02.mat")
run.column("online_acc")        # the stored accuracy of each trial
br.fidelity_report(run)         # does the replay agree with the stored accuracy?
```

**Always run `fidelity_report` first.** If the share of matching trials (`frac_within_tol`) is not close to 1, do not use the replayed accuracy for that file.

## What is inside

| Module | What it does |
|---|---|
| `loader` | Reads the run files, including MATLAB tables and text. EEG is loaded only if you ask for it. |
| `replay` | Recalculates accuracy from the recorded 40 ms decoder decisions and compares it with the stored score. It does not re-run the decoder. |
| `policy` | Simulates the COPY/NEW rule. You choose the true effect, the threshold and how ties are handled. |
| `viz` | Draws one trial, one run, or the simulation above. |
| `synthetic` | Writes simulated files in the dataset's layout, for tests and demos. |

## Known limits

- **Some runs cannot be replayed exactly.** This affects session 3, which mixes left/right and up/down targets, and possibly some later 2D runs.
- **COPY/NEW labels are not in the released files.** The simulation follows the published description of the rule.
- **The BCI2000-style files** from other groups have not been tested.
- **No results from the human recordings are reported here.** The automated tests use simulated files only.

[docs/VALIDATION.md](docs/VALIDATION.md) lists what has and has not been checked. If you used version 0.1.0 on up/down trials, please update: it scored them all as wrong ([changelog](CHANGELOG.md)).

## Read more

- [Research brief](docs/RESEARCH_BRIEF.md): the problem and a fairer comparison, on one page
- [Method](docs/METHOD.md): how the replay and the simulation work
- [Demo guide](docs/DEMO.md): a five-minute walk-through
- [Validation](docs/VALIDATION.md): what has and has not been checked

## Author and contact

Samprity Haque, independent researcher, Bangladesh. I am interested in how people learn to control BCIs, and in telling that learning apart from decoder changes and chance.

Corrections, questions and ideas for collaboration are welcome: please [open an issue](https://github.com/httprity/bci-replay-toolkit/issues).

## Citation and licence

If you use this software, please cite it ([CITATION.cff](CITATION.cff)) together with the paper and dataset above. The code is under the [MIT licence](LICENSE). The dataset has its own licence (CC BY-NC 4.0). The paper also has an Author Correction (Nature Communications 17, 12125).

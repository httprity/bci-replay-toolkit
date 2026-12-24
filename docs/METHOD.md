# How the toolkit works, and the mechanism it demonstrates

## The experiment being described (from the published paper)
In the joint-learning group of Wang et al. (2026), participants controlled a cursor by motor imagery. The decoder's parameters were **fixed during each online run** and updated offline between training runs. Training trials came in pairs with the same target:
- the **first** trial of a pair is unstimulated;
- if its online accuracy is **above 70%**, the second trial is a **COPY** trial (repeat the same mental strategy);
- if it is **below 70%**, the second trial is a **NEW** trial (try a new strategy, with touch stimulation).

The paper describes COPY as following a score that was "above" the threshold in one place and that "reached" it in another, so the handling of exactly 70% is unclear. The toolkit leaves it as a parameter (`tie="copy"` or `tie="new"`).

## Online accuracy, replayed
Each released trial stores the decoder's decision every 40 ms (`trialFeedbackLabel`: 0 = no decision yet, 1 to 4 = class) and the target (`trialTargetClass`: 0 left, 1 right, 2 up, 3 down; decision code = target + 1). `replay_accuracy` counts the share of decisions that matched the target. `fidelity_report` compares that with the stored `online_acc`, under both possible code mappings, within one decision window.

![Replay of one synthetic trial](img/trial_replay.png)

## Why the obvious comparison misleads
Comparing the first and second trials within NEW pairs seems to measure the benefit of NEW guidance. But NEW pairs are *selected* for a low first score, and a low score is partly bad luck, so the next trial tends to be better anyway (**regression to the mean**). COPY pairs show the mirror image. In the simulation below, the intervention has **zero** effect, yet NEW pairs "gain" and COPY pairs "lose".

![Synthetic policy demonstration](img/policy_demo_SYNTHETIC.png)

A fair estimate compares trials **just below** with trials **just above** 70% (a regression-discontinuity design), on an outcome measured *after* the pair, so the intervention trial itself is not the outcome.

## What this project does not claim
It does not reproduce the paper's results or include its data, and the authors have not reviewed or endorsed it. All figures here are synthetic.

# Research brief: did the guidance help, or was the first trial just unlucky?

**Samprity Haque, independent researcher, Bangladesh. December 2026.**

## In short
When help is given only after a poor score, the next score tends to rise even if the help does nothing. This brief explains how that applies to one BCI training design, and describes a comparison that avoids the problem.

## The study
Wang et al. (2026, *Nature Communications* 17:6177; Author Correction 17:12125) report that sensory-guided human–machine joint learning speeds up learning to control a motor-imagery BCI. In the joint-learning training runs, trials came in pairs with the same target. The first trial had no stimulation. Its online accuracy decided the second:
- **above 70%: COPY.** Repeat the same mental strategy.
- **below 70%: NEW.** Try a new strategy, with touch stimulation on the matching hand.

The decoder was fixed within each run and updated between runs. The data are public ([KiltHub](https://doi.org/10.1184/R1/32293995), CC BY-NC 4.0).

## The problem
NEW trials happen *because* the first trial scored low. Low scores are partly bad luck, so the next trial tends to improve with or without help. This is regression to the mean.

In a simulation with **zero** true effect, NEW pairs still gain about **9 accuracy points** on average, and COPY pairs lose about **14**.

This does not mean the published conclusions are wrong. They rest on several analyses, including control groups. It means that gains within pairs cannot, by themselves, isolate the effect of the guidance.

## A fairer comparison
The 70% rule is a sharp cutoff, which allows a **regression-discontinuity** design:
- **Compare** first trials scoring just below 70% with those scoring just above. Near the cutoff, chance largely decides which side a trial lands on.
- **Measure** the *next pair's first trial*, which has no stimulation. The outcome is then measured after the guidance, not during it.

Even then, the answer would be limited:
- It applies to performance near 70%, not to every trial.
- It covers the NEW instruction and the touch stimulation together. The design cannot separate them.
- It describes the effect of being *assigned* NEW, because stimulation logs are not released.

## What it would need
1. Trials that can be paired reliably.
2. Replayed accuracy that matches the stored score. This is not the case for every run (see [VALIDATION.md](VALIDATION.md)).
3. Enough trials close to 70%.
4. Evidence of which trials actually received NEW.

The COPY/NEW labels are not in the released files, so the public data alone may not be enough to answer the question. Recorded labels would help most.

## Status
This repository provides the file reader, the replay check and the simulation. It reports no results from the human recordings, and makes no claim about whether the guidance works.

## Open questions about the released data
- Was a score of exactly 70% treated as COPY or NEW?
- Are per-trial COPY/NEW labels or stimulation logs available?
- Is the released `online_acc` the value used during the experiment?

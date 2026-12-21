# Research brief: separating a feedback intervention's effect from regression to the mean in joint-learning MI-BCI

**Samprity Haque, Independent Researcher, Bangladesh. December 2026.**

**Context.** Wang et al. (2026, *Nature Communications* 17:6177; Author Correction 17:12125) report that sensory-guided human–machine joint learning speeds up acquisition of motor-imagery BCI control. In their joint-learning training runs, trials come in pairs with the same target:
- if the first, unstimulated trial scores **above 70%** online accuracy, the second is a COPY trial;
- if it scores **below 70%**, the second is a NEW trial with tactile guidance.

The decoder is fixed within each run and updated offline between runs. The EEG and behavioural data are public (KiltHub, doi:10.1184/R1/32293995, CC BY-NC 4.0).

**The problem.** Because NEW trials are assigned *because* the first trial scored low, comparing the first and second trials within NEW pairs builds in regression to the mean. Low scores are partly bad luck, so the next trial tends to improve with or without the intervention. In simulation with **zero** true effect, the naive comparison credits NEW pairs with about **+9 accuracy points** and debits COPY pairs by about **14**. This does not mean the published conclusions are wrong; they rest on several analyses. It does mean that within-pair gains, by themselves, cannot isolate the intervention's effect.

**The opportunity.** The assignment rule is a sharp threshold and the decoder is fixed within a run. That allows a **regression-discontinuity** comparison: first trials scoring just below 70% against those just above, on the **next pair's first, unstimulated trial**. That outcome is measured after the intervention, not during it. The estimate is local to people performing near 70%, concerns the combined NEW-instruction-plus-tactile assignment (the two cannot be separated), and is intention-to-treat, because delivery logs are not released.

**What exists now.**
1. **An open-source toolkit** (`bcireplay`, MIT licence). It reads the release's MATLAB files, including the `trialInfo` table and text fields, replays the recorded decoder outputs, and demonstrates the pairing policy and the regression-to-the-mean problem on synthetic data. It is tested and installable, and the demo is reproducible.
2. **A frozen analysis plan.** It sets data-internal checks before any causal claim:
   - pair alignment;
   - replay fidelity;
   - enough trials near the cutoff;
   - a tactile EEG signature at the cutoff, used as supporting evidence only.

   It also fixes participant-clustered inference, bias-aware intervals for the discrete accuracy scale, hypothetical tie-rule sensitivities, and explicit limits: no plasticity claims, and no decoder-learning claims.

**What has not been done.** No human recordings have been analysed; that waits for an ethics determination. Nothing here reproduces the paper's results.

**Questions for the original authors (optional; no step depends on them).**
- Were scores of exactly 70% assigned COPY or NEW?
- Are per-trial COPY/NEW and stimulation-delivery logs available?
- Is the released `online_acc` the value used live?

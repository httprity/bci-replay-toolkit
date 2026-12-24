# Changelog

## 0.1.1 (2026-12-25)
- **Fixed: up/down decisions were scored as wrong.** The default decision map covered only codes 1 (left) and 2 (right), so replayed accuracy was 0 on every up or down trial, in `replay_accuracy`, `fidelity_report` and `plot_trial`. The map is now code - 1 for all four targets, as in the authors' released online code and dataset README.
- **Who is affected:** anyone who used 0.1.0 on runs with up/down targets (sessions with up/down trials). Left/right-only results are unchanged.
- **Known limit:** runs that mix left/right and up/down trials may still not replay exactly; see docs/VALIDATION.md.
- `write_synthetic_run(..., n_targets=4)` writes up/down trials. Five regression tests added.
- README and research brief rewritten in plainer language, with the status of the work and the paper's threshold wording corrected.
- Documentation: `trialMoveRight` behaves as a "toward the target" flag in the released runs.

## 0.1.0 (2026-12-21)
- **Loader** for MATLAB v7.3 run files: `runData` arrays, `meta`, the `trialInfo` table, and MATLAB `string` values, recovered from the MCOS pool.
- **Replay** of recorded decoder outputs: per-trial accuracy, a fidelity report against the stored `online_acc` (both decision-code mappings tried), and a reconstructed cursor path.
- **Figures:** single trial, whole run, synthetic policy demo.
- **Synthetic COPY/NEW policy simulator** with a configurable tie rule.
- **Synthetic file writer** in the same layout.
- **Tests:** 14 (13 run by default, 1 opt-in on a real file).
- **Docs:** demo walkthrough, method, validation statement, research brief; CI workflow.
- **Checks done:** installation tested in a fresh virtual environment; demo byte-reproducible.
- **Known gap:** not validated on recorded human values.

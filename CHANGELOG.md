# Changelog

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

# Plan
## Decisions and unknowns
- Confirm whether upstream QTBUG-134784 plus its QTBUG-149612 correction match both observed crash families. A newer runtime is not assumed safe merely from its version.
- Prefer a coordinated Qt6.8.3 backport preserving the app pin; plugin-only replacement is inadequate if cache ownership changes in QtGui. No application-specific suppression of accessibility events.
- Reproduce with synthetic rows and no account data, model calls or network. If the baseline does not fail, report the experiment inconclusive and improve the trigger before claiming repair.
## Execution
1. Inspect upstream patches and exact runtime; choose the smallest complete fix through independent reviews.
2. Implement a real Cocoa accessibility reset/selection fixture and run baseline.
3. Build matched corrected components with at most two workers, run the same fixture and scope tests.
4. Stage a separate self-contained Fincept copy; verify CUA list refresh, transcript display and shutdown, then package rollback-ready update.
5. Push code/recipe/evidence privately and request installation only when concrete; clean finished worktree.

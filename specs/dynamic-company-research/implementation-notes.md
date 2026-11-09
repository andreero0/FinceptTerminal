# Implementation notes

## Deviations
- A package receives an exclusive on-disk reservation before native launch. Replaying it, including after a failed launch or restart, is refused; collecting a fresh package is the explicit retry. This is conservative because the CLI may have consumed usage before a crash.
- User clarified automatic start after Nodes; supersedes the earlier two-step configuration plan.

## Discovered edge cases
- Research input is pinned directly; changing CURRENT after collection cannot switch the company for an already-bound run. The node rejects symlinks, mismatched identity/hashes and all-failed coverage.
- Synchronous CLI launch failure can emit run_finished before start_run returns its ID. The operation binds the returned ID then inspects terminal status without relaunching.
- Native writer now acknowledges RESULT success/failure on the GUI thread after atomic non-follow-up persistence; the workflow waits for both model success and this acknowledgement. A 45-minute watchdog cancels only its associated child.
- Workbench composer does not persist folder/prompt. Direct native node removes that manual dependency.
- Native result persistence is asynchronous and follows run_finished. Node completion must distinguish model success from saved-report success.
- Qt accessibility model reset crashed the manual Workbench test. Do not navigate/reset the transcript automatically.
- Existing installed app loads libraries from development folders. New installation must not depend on a disposable worktree.

## Questions for review
- Repository CLAUDE.md requests confirmation before replacing apps; build and review the concrete artifact before the installation step.

## Native implementation handoff
- Native implementation deviation: one durable package reservation; failed or interrupted starts require fresh collection rather than an automatic paid retry.
- Most likely to revisit: explicit user-controlled retry/resume of a previously reserved package, only with accurate usage and completion state.
- Edge cases handled: symlink/root escapes, changed hashes/identity, empty coverage, synchronous launch failure, cancellation, unrelated child signals, missing/failed report save, and callback duplication.
- Validation: the registered QtCore research target builds and its 47 Qt cases pass; full app build and native end-to-end verification belong to the parent integration step.
- Next read: WorkbenchResearchPolicy, WorkbenchResearchOperation and the private confirmed NodeEditor → WorkflowService → WorkflowExecutor grant path; global MCP gates are unchanged.

## Integration verification
- Full FinceptTerminal Release target built successfully with two workers. The focused registered suite passes 72 cases. Offline Python checks pass for MU/ENB context switching, collector failure/partial routing, identity/hash/path rejection, and arithmetic. No model calls were made by these tests.
- The default ALL target also includes an unrelated pre-existing order-validator test missing QtSql include/link setup. Built the application and focused research target explicitly; did not change unrelated tests.
- CMake reused the exact pinned QGeoView commit through a separate local source copy after its shallow remote fetch failed. No dependency revision changed.
- Report buttons require native nonserialized provenance, canonical containment, and a saved regular RESULT.md. The viewer blocks embedded resource loads and permits explicit HTTP/HTTPS citation clicks only.
- Workflows with more than 15 research steps are refused before approval so no research step can be hidden by confirmation truncation. The generated company workflow has one research step.
- Existing origin is public. Created the private FinceptTerminal-personal backup repository per the user's repository policy; public origin is unchanged.
- Preserved the installed app in a dated rollback copy with the same executable SHA-256. Packaging and native end-to-end verification remain pending; installed app unchanged.

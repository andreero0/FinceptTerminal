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

## Native end-to-end result
- The self-contained staged app launched successfully. Native import/save created Company Research — Automatic; Execute and Collect and research collected ENB and automatically launched Codex without composer input.
- Run78967322-01fc-40d8-a23d-e9e38cdd10c3 completed in666.918seconds; Nodes completed39steps in689.7seconds. RESULT.md exists, and the native VIEW RESEARCH REPORT button opened its4392-word report with53source links. Broad permissions were unchanged.
- Bundle audit covers42Mach-O files: no non-system absolute dependencies or absolute rpaths; deep strict code-signature verification passed. The10EDGAR Python modules match the installed reader byte for byte. This is packaged for the current Mac, not tested on older macOS.
- UI caveat: the existing outer dock scrollbar can leave RunLog below the viewport. Scroll the far-right bar down, then the inner log to its last row. Cancellation remains tested offline, not by aborting paid research.
- Installed replacement awaits the explicit confirmation required by the main repo’s CLAUDE.md. The staged running app and saved research are usable; the original app remains unchanged and backed up.

## Macro, micro and event research refinement
- User's NVIDIA example revealed that macroeconomics and price-reaction attribution were not explicit required sections. The dynamic brief now requires material economic transmission, sector-appropriate unit economics, current-event/governance verification, event/publication timing and market/sector comparisons with consistent return definitions. It must withhold unsupported attribution and carry material findings into scenarios and monitoring.
- Independent prompt review identified dividend-adjustment and event-timing gaps; both were incorporated. Opening provenance IDs moved to an appendix to keep the decision brief readable; binding verification is unchanged. Compact context JSON preserves all fields and keeps MU/ENB fixture prompts at17728/18960characters below the20000limit.
- Edge case: importing a revised export with existing node IDs fails the globally unique workflow_nodes.id constraint. The failed save left the prior workflow intact. Assigned a new deterministic v7 namespace; import/save succeeded. Read-only database verification confirmed all39node parameters equal the export and59edges, while the earlier workflow remains saved.
- Current native saved workflow:2b487e8a-7181-4d01-baa0-6d54b80851a2. Prior0bb4d794-297d-4dd7-a66f-3251bb4c4e00 renamed Company Research — Automatic (previous brief). No live model run was repeated for prompt changes; the earlier ENB result verifies the native engine, not the expanded report's coverage.
- Installation remains pending explicit confirmation; the packaged binary is unchanged. Python dynamic-package and all-failed/partial/recorded routing checks pass. No new model/network calls in these checks.

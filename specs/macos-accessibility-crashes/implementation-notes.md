# Implementation notes
## Deviations
- The final QTBUG-149612 production fix is the merged removal of native interface deletion, not the earlier two ownership guards. Both official patches are backported together.
- Only the follow-up upstream test hunk locations and slot context were adapted for the shorter Qt 6.8.3 test file; its body and production hunks are unchanged.
- User replied to installation question by emphasizing crash repair; this is not installation approval. Prior automatic-research build remains staged, installed app unchanged.
## Discovered edge cases
- A BSD patch invocation can exit zero while saying an out-of-range hunk is ignored. The recipe rejects that output, verifies the regression-test body, and pins every final source-file hash before changing the real source.
- Source provenance is the official Qt GitHub v6.8.3 codeload tar.gz (SHA-256 cea5c8f2c20d9cbd684f8a402721e63b87a2886e906f6ec7e0f7e1ff69c83206), not the differently packaged Qt distribution tar.xz. README, manifest and help now name the exact archive.
- The07:00 crash is an invalid Objective-C selector inside QtGui cache removal during AgentRunPanel transcript reset; earlier crashes deallocate cached elements in Cocoa. Coordinated QtGui and Cocoa ownership must be considered.
## Questions for review
- Both coordinated patches now apply with zero fuzz and verified hashes. The baseline/patched native fixture and staged application still determine whether this repairs the observed crash families.

## Build compatibility findings
- Official v6.8.3 source tag tar.gz SHA256cea5c8f2c20d9cbd684f8a402721e63b87a2886e906f6ec7e0f7e1ff69c83206. Both coordinated upstream ownership patches apply and verify exact hashes; first was the6.8backport, second only test context adapted.
- Xcode21/SDK27 exposes the known qyieldcpu __yield declaration build problem. Supplying arm_acle.h for C,C++,Objective-C and Objective-C++ resolves that declaration without changing the ownership patch. Reused Fincept's existing OpenGL-only wrapper because Apple removed AGL.
- Generated public QtGui feature flags exactly match the installed6.8.3kit. Built Core differs in OpenSSL feature/global debug-info flags; intended deployment retains original Core and other frameworks and replaces both matched QtGui+Cocoa, subject to dependency/import and real runtime testing. Build-derived Core is a compilation dependency, not an automatic deployment choice.
- Fincept issue searches for accessibility and QMacAccessibilityElement found no exact report. Other Mac reports191/269 concern code signing or loading animation; upstream Qt ownership commits are the closer match. Do not imply all Mac crashes share a cause.

## Patch-series handoff
- Source backport deviations: test context/locations only; production changes match the two official commits.
- Most likely to revisit: a later supported Qt runtime containing both fixes could replace this pinned backport.
- Edge cases checked: both ownership components are required, final follow-up supersedes the guard-only proposal, partial patch application is refused, and repeated exact application is a no-op.
- Validation: staged check, apply and final source verification pass; runtime build and Cocoa regression execution are owned by the parent/test agent.
- Next read: patches/qt-6.8.3/README.md and series.json before configuring a matching QtGui/Cocoa build; the installed app and original kit remain unchanged.

## Verified outcome — 2026-11-09
- Built matching patched QtGui and Cocoa with two workers. Original QtCore, QtWidgets, QtDBus and application machine code are retained. Re-signing changes the main file signature, so only its __TEXT/__text comparison is byte-identical.
- Independent audit: all 8,559 QtGui exports retained; all 16,883 Qt imports across 41 consuming bundle binaries resolve; the 42-image dependency audit has zero errors. Original Core/Widgets/DBus are byte-identical. New components are arm64 and tested only on this Mac.
- Same fixture SHA-256 b02396dbc1e77fdf35c17aec143e09da6996fd0fc62d053eff91bf36ec04ae0d for the decisive comparison. With process-local NSZombieEnabled=YES and 10 iterations per scenario, the old runtime fails table_teardown at PID19486 with a release-to-deallocated-QMacAccessibilityElement message and the exact-PID native crash stack. The patched runtime passes all three scenarios. A separate ordinary patched run passes all three at 30 iterations each.
- Baseline-01 was invalid setup (accessibility inactive), not proof. Baseline-02 had an ordinary AppKit crash that did not match the ownership stack, also not proof. Selected-row coverage guards the regression introduced by the first patch and corrected by the second; stock 6.8.3 passing that case is expected.
- Historical result JSON does not capture NSZombieEnabled. The two zombie run names and environment values above are operator-recorded from execution, not fields inferred from the JSON. Optional edits to runner/results/README were rejected by automatic approval review under the review agent's original read-only scope; those files and historical logs were not rewritten.
- Real app UI 08:19–08:25 EST: Nodes loaded; News loaded 5,129 articles, filtered to Technology and refreshed; Settings/Security opened with destructive tools visibly off; Workbench loaded ENB and MU transcripts, replacing the model, and displayed the saved MU report; Cmd+Q and relaunch succeeded. A Keybindings navigation click did not establish a populated table test and is not counted as one. CUA screenshots recorded the tested screens.
- lsof confirmed the live app loaded its staged QtGui, Cocoa, Core and Widgets. No new Fincept crash report appeared: the latest remained 07:00:50. This is a bounded smoke test, not a long-duration guarantee or proof against every crash.
- Packaged app under outputs/Fincept-Crash-Fix-Update is byte-identical to the tested stage (1,351 file/symlink records) and passes deep strict signature verification. Raw fixture outputs were archived unchanged outside this temporary worktree.
- /Applications/FinceptTerminal.app remains unchanged; its executable and rollback copy both hash b941922ad4ee35ec1a2ac6b4d09b95394c1d3713ee987efe86c5ac360d2cb90d. Installation still requires Ero's approval under the repository's CLAUDE.md.
- Automatic research remains based on the previously live-tested feature. The expanded macro/micro/current-event brief has offline binding checks but has not yet produced a new live model report.

## Reproduce the decisive comparison
Build the standalone fixture against the original pinned Qt 6.8.3 kit, then use the same binary for both runs. Set NSZombieEnabled=YES only for each runner invocation, use --iterations 10, and supply --expected-framework-dir and --expected-cocoa-plugin for the intended runtime. For the patched invocation, also supply --framework-dir and --platform-plugin-dir pointing at the staged app. Use --expect baseline-failure for the original and --expect pass for the patched runtime. Do not mix old QtGui and new Cocoa. Ordinary patched coverage used the same runner without NSZombieEnabled, --iterations 30.

## Remaining limits
A supported future Qt version containing both fixes may replace this backport. Existing update scripts do not automatically apply this coordinated runtime patch, so a future rebuild/update must preserve the recipe. No Intel support or prolonged real-use stability is established. A new crash with a different stack changes the diagnosis. Private branch/PR backup and temporary worktree cleanup follow packaging; installation remains a separate user decision.

# Implementation notes
## Deviations
- Offline cached authentication retains the PIN requirement. Only the saved-session profile request succeeding online grants the one-time exception; this conservative choice can be revisited with a separate offline-trust design.
- While startup account validation is pending, keep the terminal shell hidden instead of showing the prior temporary app stack. This prevents the optional PIN path from exposing the terminal before authentication completes.
## Discovered edge cases
- Startup lock is hardcoded in several branches. A pure process-wide policy now owns one-shot eligibility and explicit local-unlock state; changing a preference never clears an active gate.
- Cached/offline authentication is not server validation; first PIN setup, new sign-in, read errors, timed lockout and exhausted attempts retain the PIN requirement.
- Fast validation before window construction must not turn the default unlocked flag into a presumed PIN success. Multiple windows created before delayed validation mirror the one successful exception.
- New manual/idle/minimize locks, logout/login and recovery close startup eligibility permanently, including late validation callbacks. Layout restoration checks for a new lock before completing an unlock.
- Review caught a sibling window observing the old lock flag during real PIN unlock. Closed startup policy must not revoke verified access merely from that observation; explicit new lock signals still revoke it. Added a regression test.
- The isolated QtTest build with system Apple clang required `-include arm_acle.h` for the pinned Qt 6.8.3 `__yield` declaration; this affects the standalone test command, not application source.
## Questions for review
- Full application build and real UI/restart/manual-lock verification remain with the parent task. Installed settings and PIN storage have not been changed.

Deviations: 2 conservative startup choices.
Most likely to be revisited: offline startup still asks for the PIN.
Edge cases: 6 groups recorded above, including the reviewed sibling-window regression.
Validation: 25 focused QtTest cases pass; independent wiring review has no remaining blockers. Real widget/restart checks remain pending.
Read first next session: StartupPinPolicy.h, WindowFrame_Auth.cpp and this note.

## Package verification

- Full application build completed with two workers using the pinned Qt 6.8.3 kit. Final CMake test targets passed: 25 startup policy cases plus 128 research cases.
- Package executable SHA-256: 74da5f5e067f6261cf089e593a39b698ee83b2ca6eafaa4ff93e81134768ba92. Repaired QtGui/Cocoa components are byte-identical to the installed app. All 42 Mach-O dependency/rpath checks and deep strict signature verification passed.
- Packaged --selftest-list startup smoke passed in a disposable profile. Existing profile manifest entries were preserved; temporary test data moved to Trash.
- Research update archive exactly matches all 1,351 installed files/symlinks and serves as rollback. The current app has not yet been replaced by this PIN package.
- Private draft PR4 created. Actual setting change and runtime reopening/manual-lock checks still pending action-time consent.

## Installed UI verification — 11 November 2026

- User explicitly approved installation and disabling the startup PIN. Installed package; old app retained in Trash, private SQLite backup saved. All seven workflow/research tables exactly matched the pre-update snapshot after launch.
- Default ON first launch showed the PIN gate, and the user unlocked directly. Saved Require PIN when opening Fincept OFF in the Security UI; readback false. No PIN value handled by the agent.
- An additional window opened without requesting another PIN. After full quit/relaunch, the saved session opened without PIN entry. Manual Command+L showed the PIN gate. A second full restart opened without PIN again; audit sequence recorded startup_pin_not_required, manual_lock, startup_pin_not_required.
- Closed the extra test window and left the original unlocked Settings window showing startup PIN off. The user correctly found the extra window and deliberate lock confusing: explain such visible tests before doing them and restore a single usable window promptly. Correction recorded in shared LEARNED.md.
- Live validation did not exhaustively inspect every secondary-window signal race or simulate offline authentication; focused policy tests and independent wiring review cover those cases. Existing inactivity/minimize policies remain unchanged (off).
- No new research runs, trades, credentials or broad tool permissions were changed during this installation. Repaired runtime and existing research functions retained.

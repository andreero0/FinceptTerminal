# Fincept macOS accessibility crash repair
As of 9 November 2026.

Fincept4.5.1 with Qt6.8.3 crashes during list/table model reset and accessibility-object cleanup on this Mac. Preserve screen-reader/computer-use access, saved workflows, reports and the automatic research feature. Do not disable accessibility or change user data/security settings. The installed app remains unchanged until explicit replacement approval.

Acceptance: a bounded real Qt/Cocoa test reproduces the baseline ownership failure, then passes with the coordinated runtime fix; inspect selection/content after reset, not merely survival. Package a separate test app with matched runtime dependencies, verify signatures and exercise relevant Fincept screens through CUA. State remaining limits rather than claim every crash is fixed.

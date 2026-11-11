# Implementation notes

## Deviations

- Keep automatic execution to Claude/Codex, the two existing native adapters; provide a portable brief for other agents. An arbitrary executable field would falsely imply tested output parsing, cancellation and permissions.

## Discovered edge cases

- The old prompt prohibited MCP. Claude additionally excluded global research servers with strict config, whereas Codex inherited global MCP config. Prompt-only edits cannot produce consistent tool access.
- Terminal tools off does not mean archived evidence did not come from Fincept; preserve source provenance.
- The saved app must keep the repaired QtGui/Cocoa pair; rebuilding against the unmodified pinned kit alone would restore the crash.

## Questions for review

- Exact provider capabilities and CLI authentication must be verified before a successful configuration claim. No API keys, new accounts or billing changes are needed.

- Metadata experiments refuted empty Codex MCP-table isolation. Explicit per-server disables need valid transport records for runtime-generated entries; disable apps/plugins/remote_plugin as well. Tool-name parser fails closed for unsupported names/transports, and metadata is bounded and never logged.
- Claude restricted mode preserves subscription authentication while excluding user/project settings; its archived evidence parent folder needs an explicit read directory.
- Shared database currently at schema 53 with no research profile column (read-only check); v054 applies here. The migration is idempotent if the column already exists. Older code against a future schema still needs normal upgrade compatibility review.
- New portable launcher has a v2 filename because an existing-asset integrity guard correctly rejects replacing v1. Prior launchers and report files remain unchanged.

- Verified both CLIs with the exact production configuration helper: bound-file reading plus Exa retrieval, You.com discovery and Bright Data retrieval succeeded. No paid synthesis call was made. Claude's larger visible catalog does not grant execution: a local canary proved both unapproved tools denied.
- The first bundle audit treated universal-binary architecture headings as dependencies; correcting the parser to actual load entries produced zero errors across 42 Mach-O files. QtGui/Cocoa hashes remain identical to the installed repair.
- QGeoView shallow fetch could not checkout its pinned SHA. Reused the existing local dependency at that exact SHA; no dependency version changed.

## Completion checkpoint

- Deviations: three (native adapters limited to existing two; versioned launcher; pinned dependency reused).
- Most likely revisit: add a tested adapter when another specific agent is requested.
- Edge cases: MCP config merge, generated server records, aliases, bounded preflight, Claude file scope, old launcher integrity and future database migration compatibility.
- Start next with Package-Status.json and Update-Notes.txt in the update output folder.
- Built and tested; installation and full real-screen v8 execution remain pending final replacement approval/unlock.

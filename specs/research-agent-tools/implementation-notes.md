# Implementation notes

## Deviations

- Keep automatic execution to Claude/Codex, the two existing native adapters; provide a portable brief for other agents. An arbitrary executable field would falsely imply tested output parsing, cancellation and permissions.

## Discovered edge cases

- The old prompt prohibited MCP. Claude additionally excluded global research servers with strict config, whereas Codex inherited global MCP config. Prompt-only edits cannot produce consistent tool access.
- Terminal tools off does not mean archived evidence did not come from Fincept; preserve source provenance.
- The saved app must keep the repaired QtGui/Cocoa pair; rebuilding against the unmodified pinned kit alone would restore the crash.

## Questions for review

- Exact provider capabilities and CLI authentication must be verified before a successful configuration claim. No API keys, new accounts or billing changes are needed.

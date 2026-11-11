# Plan

1. Reuse existing Claude/Codex adapters; expose a validated agent option on the node and bind it into local execution consent. Claude uses the existing preferred Opus model after identifier verification.
2. Add a run-scoped public research profile using only Exa, You.com and Bright Data wrappers and approved tool names. Keep global configs unchanged and Fincept tools off. Persist profile for report provenance and safe follow-ups. Test that Codex replaces inherited MCP config and Claude uses strict config.
3. Update generated brief, workflow export and guide. Prefer specialized research services; disclose ordinary web-search fallback and service failures. State You.com deep tier before paid research/finance calls; exhaustive only on explicit request. Never treat synthesized citations as verified original evidence.
4. Test package binding and provider/options rejection; runner configuration isolation; small real tool handshakes and both-agent smoke runs. Build with two workers, preserving the tested QtGui/Cocoa pair.
5. Show the real node controls and run/report handoff, prepare a private PR and concrete installable update, then honor the repository's final app-replacement approval rule. Remove finished temporary worktree after pushing; preserve unfinished work explicitly.

This extends the current adapter design. Arbitrary executable integration is deferred until an agent's invocation/output/cancellation contract is specified.

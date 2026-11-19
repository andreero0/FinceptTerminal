# Scorecard: ANT Full LLM Council (request 932f75fa-d565-4bac-b59c-ff517c1d71c8)

Status: completed full council. Five seats, four labs. Chair: Claude Opus 5.5 (Claude Code), not a seat. Runner: council-skill/run-seats.sh with SEAT_CWD = owned public worktree, X_VIA=cursor.

| Seat | Lab | Model | Route | Probe | Unknowns | Answer | Review | Verdict | Mean rank |
|---|---|---|---|---|---|---|---|---|---|
| C | OpenAI | gpt-6-astra (reasoning effort ultra) | review-codex (Codex CLI, approvals and sandbox bypassed by wrapper) | ok, attempt 1 | ok, attempt 1 | ok, attempt 1 (24,437 B) | ok, attempt 1 | L2 / S2 | 1.00 |
| T | OpenAI | gpt-6.1-terra | codex exec --sandbox read-only | ok, attempt 1 | ok, attempt 1 | ok, attempt 1 (21,691 B) | ok, attempt 1 | L2 / S2 | 2.00 |
| X | xAI | cursor-grok-4.5-high | Cursor agent (X_VIA=cursor) | ok, attempt 1 | ok, attempt 1 (one transient reconnect, self-recovered) | ok, attempt 1 (20,149 B) | ok, attempt 1 | L2 / S2 | 2.50 |
| M | Cursor | composer-2.5 | Cursor agent | ok, attempt 1 | ok, attempt 1 | ok, attempt 1 (20,451 B) | ok, attempt 1 | L2 / S2 (S2 medium) | 3.00 |
| G | Google | gemini-3.8-flash-high | review-gemini (agy, permissions skipped by wrapper) | ok, attempt 1 | ok, attempt 1 | ok, attempt 1 (53,032 B) | ok, attempt 1 | L2 / S2 | 4.00 |

- Read-only was enforced by prompt for all seats and by sandbox only for T (codex --sandbox read-only). C, M, X and G wrappers run with broader existing permissions. Worktree git status after all phases: only the two pre-existing untracked inputs; no seat writes found.
- Substitutions: none. Retries: none. Failed attempts: none.
- Not seated: Warp seats (none configured); Anthropic seats A and S (issuer is Anthropic; conflict; disclosed in REPORT).
- Verdict: L2 (watchlist) / S2 (no assessable setup), unanimous; top-ranked seat C's load-bearing claims verified (VERIFICATION.md).
- Phase timing (ET, 19 Nov 2026): probes 17:52; unknowns done 18:08; answers done 18:34; reviews done 18:39.

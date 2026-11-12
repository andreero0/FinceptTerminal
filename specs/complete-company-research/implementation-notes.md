# Implementation notes

## Deviations
- Preserve the existing stdio bridge/profile design; add a fixed public-only Fincept scope instead of enabling the terminal’s entire MCP catalogue.
- Use original registration filings when structured listed-stock data is unavailable. Automatic issuer binding remains SEC-only; non-SEC listings need a separate adapter.
- The generic M&A DCF was unsuitable because it fills financial assumptions silently; the new pure calculator requires all inputs explicitly.

## Discovered edge cases
- Earlier ANT run used US 10-K/10-Q collectors without an issuer/listing-aware gate; returned/partial adapters could contain mostly empty fields.
- Native research profile explicitly disabled live Fincept tools. Public-source tool integration alone did not supply the full relevant Fincept research path.
- Earlier illustrative valuation added assumed future residual cash to discounted terminal value without a clear present-value basis. Timestamp/source links also need checking.

## Questions for review
- Which relevant Fincept tools work without additional accounts/keys, and can native execution safely expose them with the existing local bridge?
- Which ANT financial and valuation inputs can actually be verified against original disclosures?

## Verification and packaging
- Repaired full SEC retrieval returned 1,643,382 characters from ANT's latest S-1/A and 1,571,460 from the original S-1. Actual news and macro data succeeded; quote unavailable, profile/statements/peer responses empty, periodic metrics/current-event forms not applicable. 8/14 source groups are usable including issuer identity/inventory. This is not 8 independent providers.
- CPI uses the matching calendar month, not the twelfth preceding row. Missing comparison months remain null with a reason.
- Native focused tests: 154 cases. Python backend/bridge/calculator: 44 cases. Independent collector/checker/package suites pass; final ANT brief is below 20,000 characters.
- Both real Claude Opus and Codex canaries called the exact production-configured scoped bridge, authenticated a synthetic upstream, completed async quote retrieval and were denied private portfolio access before upstream. No paid research or actual Fincept secret was used by those canaries. Codex initially failed despite exit 0 because missing read-only MCP annotations required approval; adding accurate annotations fixed it without weakening approval policy. Tests inspect actual calls rather than process exit alone.
- Final app executable SHA-256: 186c5a8b2c49805aa8fddab2ecd3f966b3eb341092741fd0a2d0a7cc41ecce45. Archive SHA-256: d6d01de914357c7eb5fb4aa76d5f250f5292f7f46c87d8b0b6c5bf6bb09c0545. All 42 Mach-O dependency/rpath checks and deep strict signature verification passed; repaired QtGui/Cocoa hashes match installed bytes. Six updated Python resources are included and individually signed, then the outer bundle signed.
- Rollback archive matches all 1,351 installed files/symlinks. App replacement approval requested after preparing the concrete package. Installed-app integration and fresh ANT report/valuation remain pending; no report-quality pass claimed.

## Backup correction
- I mistakenly pushed f26b0803 to origin, which is the public FinceptTerminal fork, instead of the private remote. The new public branch was removed immediately after visibility verification; ls-remote confirms it is absent. The private FinceptTerminal-personal branch contains the update and is now this task branch's explicit pushRemote/upstream. No collected report files or credentials were included in this update. Removing the ref does not guarantee GitHub has purged the briefly public commit objects.

## Approved installation and live run
- User approved installation and ANT rerun with Claude plus You.com Finance deep. Installed /Applications/FinceptTerminal.app at 2026-11-11 15:37 Toronto after a byte-identical, checkpointed SQLite backup and quick_check. Initial SQLite-backup API attempt failed before replacement; fallback copied the closed/checkpointed database, verified its SHA and integrity, then installed.
- Reopened successfully without startup PIN. All seven workflow/research tables matched the pre-install snapshot exactly (9 workflows, 386 nodes, 488 edges, 8 agent runs, 423 events, 563 workflow audit rows). Destructive-tool permission remains off.
- Via UI, renamed prior v8 workflow to Company Research — Before full Fincept data; imported/saved v9 as Company Research — Automatic. The native importer assigned workflow ID 70a64269-a747-4d32-96fd-da53d0f19b9f; 17 nodes. Confirmed ANT ticker and Claude selection on screen.
- Started real run d4aa4df1-34b2-400d-8ee9-b1750f52e4a2 at 20:41:00 UTC with public-research-v2. Package ANT-20261111T204100Z-ec04a61b. Actual installed collection returned full current/original prospectuses, company news and three macro groups; 8/14 usable groups, honest nonapplicable/empty/unavailable remainder.
- Evidence-read edge case: full filings are JSON strings, so unrestricted line reads exceed Claude's tool size limit. Agent recovered with bounded regex excerpts; actual final source coverage still needs review. Immutable plain-text companions with native hash validation are a future navigation improvement, not applied to this already-bound package.
- Fresh official source check at20:36UTC found no later amendment/EFFECT/424B after Nov10. Default cached You.com Contents omitted the known Nov10 amendment; max_age=0 plus official web retrieval corrected the stale response.

## Live review corrections
- Initial installed ANT run completed, but independent review rejected report quality: skipped Bright Data, missed functional expenses/RPO disclosures, double-subtracted IPO-adjusted RSU withholding, omitted disclosed finance-lease treatment, invented a future cutoff and emitted incomplete valuation JSON. Tool arithmetic success is not source/model validation.
- Tightened reusable brief and agent contract: selected Bright Data must retrieve a material original page or record a blocker; original page bodies support material claims; financial-note checks precede nondisclosure assertions; exact valuation-inputs fences retain every nested calculator output. Dynamic package tests preserve existing packages and remain below the 20,000-character brief limit; focused registration/graph checks pass. Only the two embedded package-helper workflow nodes need updating; preserve the installed workflow ID, ticker, agent, edges and history.
- Native correction attempt 23264bdc respected the read boundary and could not read review files outside its package. Staged the explicitly authorized review brief/audit/same-filing plaintext inside analysis/correction-inputs, rewrote those local references, and resumed as 94a72cee without expanding permissions or changing immutable evidence/manifest. Existing completed YDC Finance deep synthesis is reused; no further paid synthesis authorized.
- Final signing check exposed two generated Python bytecode cache files inside the installed signed bundle. Public research entrypoint now disables bytecode writes before local imports. Regression launches the real entrypoint with no PYTHON environment protection, exercises valuation schema discovery and confirms the script directory is unchanged. All 14 bridge tests pass; staged real entrypoint also leaves deep strict signature valid. Existing repaired QtGui/Cocoa hashes remain unchanged.
- Initial packaging omitted updated external data_connectors.json help metadata despite including repaired readers. Corrected catalog is staged and signed; final refresh will happen only after active research completes, together with the two reviewed workflow-node updates.

## Equity MCP timeout repair
- Deviation: the remaining peer/profile timeouts were not labelled an upstream outage. A cold-start Qt experiment using the real service type/constructor and production AsyncDispatch reproduced stranded dispatch on a pool thread; warm main-thread initialization completed. No network calls were made. Evidence: `fincept-qt/build/equity-thread-assumption/{snapshot.json,observed-original.json,regression-original.txt}`.
- Isolated EquityResearchService lifecycle into a leaf compiled separately from unity batches; both the app and focused regression use the same code. First access now initializes on the application thread before the singleton guard, so child timers and MCP callback holders have a running event loop.
- Edge case: a stopped event loop must not cause an indefinite shutdown wait. Queued initialization owns its state and fails after five seconds if the application cannot respond; late callbacks remain safe. Provider transport is deliberately absent from the test.
- Original lifecycle regression: two failures (pool-thread affinity, subsequently null thread). Repaired lifecycle: concurrent cold callers, queued main-thread signal/response delivery, warm calls and stopped-loop bounded failure all pass; CTest completed in 5.35 seconds. Build cap was two workers.
- Remaining verification: rebuild/install and test the actual public peer/profile calls; this regression proves the local dispatch defect and its repair, not Yahoo availability. Existing filings/news/macro remain independently verified.

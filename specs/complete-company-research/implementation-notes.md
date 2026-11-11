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

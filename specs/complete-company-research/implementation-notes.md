# Implementation notes

## Deviations
None yet.

## Discovered edge cases
- Earlier ANT run used US 10-K/10-Q collectors without an issuer/listing-aware gate; returned/partial adapters could contain mostly empty fields.
- Native research profile explicitly disabled live Fincept tools. Public-source tool integration alone did not supply the full relevant Fincept research path.
- Earlier illustrative valuation added assumed future residual cash to discounted terminal value without a clear present-value basis. Timestamp/source links also need checking.

## Questions for review
- Which relevant Fincept tools work without additional accounts/keys, and can native execution safely expose them with the existing local bridge?
- Which ANT financial and valuation inputs can actually be verified against original disclosures?

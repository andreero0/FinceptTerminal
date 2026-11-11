# Implementation notes
## Deviations
None yet.
## Discovered edge cases
Startup lock is currently hardcoded in several branches; inactivity settings do not control it. Changing a stored preference must not clear an active lock or bypass sign-in.
## Questions for review
The intended scope is reopening/restarting only. Keep all other lock controls available.

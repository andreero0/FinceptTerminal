# Implementation notes
## Deviations
- User replied to installation question by emphasizing crash repair; this is not installation approval. Prior automatic-research build remains staged, installed app unchanged.
## Discovered edge cases
- The07:00 crash is an invalid Objective-C selector inside QtGui cache removal during AgentRunPanel transcript reset; earlier crashes deallocate cached elements in Cocoa. Coordinated QtGui and Cocoa ownership must be considered.
## Questions for review
- Does the upstream correction apply cleanly to6.8.3, and can a bounded synthetic test establish the same failure before repair?

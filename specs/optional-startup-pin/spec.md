# Optional startup PIN

The user requests skipping Fincept's PIN when restarting/reopening. Add a visible per-profile Security setting named Require PIN when opening Fincept. Default enabled, preserving existing behavior. Disabling it changes only the initial local PIN gate after successful account/session authentication. Keep required first-time PIN setup, failed/expired-session sign-in, manual locks, idle/minimize locks and active-lock behavior intact. Never remove PIN storage or unlock an already locked session because of a preference change.

Unknowns to resolve: process-wide vs per-window gate, delayed authentication callbacks, additional windows, logout/login, offline/session validation. Tests must establish these distinctions. No account credentials change.

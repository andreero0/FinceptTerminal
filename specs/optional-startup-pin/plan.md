# Plan

1. Trace startup and lock state transitions, including asynchronous authentication and additional windows.
2. Add a per-profile preference with default true to Settings > Security and existing save flow, with clear description that reopening an already signed-in app can skip its local PIN while manual/idle locks still apply.
3. Honor it once at initial startup only after verified authenticated session and existing configured PIN; do not use it to clear an active or newly requested lock.
4. Add focused behavioral tests of startup policy and keep existing security flows intact. Review independently, build with two workers, retain repaired runtime and the research update.
5. Finish any ongoing research before replacement. Ask action-time confirmation before turning off the PIN requirement through the UI, then verify reopening and manual lock behavior. Keep rollback archive and private PR; clean worktree after completion.

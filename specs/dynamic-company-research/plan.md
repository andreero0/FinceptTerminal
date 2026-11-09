# Implementation plan

Architecture reviewed independently against WorkflowExecutor, WorkflowService, NodeEditorScreen and CodingAgentService. Existing API-agent and MCP nodes cannot provide this behavior with the broad permissions off. Implement a narrow native research node with an execution-scoped local-UI grant; do not bypass the existing MCP guards.

Use the current personal branch in an isolated worktree. Add the node, package validator, lifecycle/cancellation handling and report-persistence acknowledgement. Integrate the native confirmation/Execute path. Validate denied origins, forged metadata, wrong/tampered package, forced run settings, duplicate start, cancellation and write failure without paid research calls. Build with at most two workers, inspect the generated workflow, then test the native end-to-end flow.

Keep the existing app and data intact during build. An installed replacement must be reviewable and retain rollback; package libraries so finished worktree cleanup does not break the installed app. Document any install approval required by repository instructions before that final step.

# Automatic company research from Nodes

Ero enters a ticker, clicks Execute in Nodes and approves that research execution. Evidence collection is followed automatically by a Codex Analysis report through the existing authenticated Workbench service. No separate folder, prompt, starter template or Workbench Run action is required.

## Requirements
- A dedicated Workbench Research node accepts a pinned, complete evidence package and dynamic research brief. Validate paths, ticker, request identity and file hashes before starting.
- A transient local-UI authorization is created only by the actual confirmed Execute action. Workflow JSON, source data, external MCP and schedules cannot grant it. Other entry points default to denied; initially do not authorize hidden nested research nodes.
- Force Codex, Analysis mode and Fincept tools off. No arbitrary command, model override, editing mode, live-trading or permission changes.
- Use a fresh full-UUID analysis subfolder under the validated package; preserve earlier reports. Await that exact run and successful report persistence before marking the node complete.
- Show progress/run identity and a usable report path. Cancellation stops the associated child run; retries cannot duplicate model starts.
- Keep global destructive-tool and external-agent gates unchanged. No new MCP tool is needed.
- Dynamic briefs retain thorough company/news/valuation research and adapt from sourced business, exchange, currency and coverage fields; use primary disclosures for accounting reconciliation.

The existing Qt accessibility crash remains a separately diagnosed issue. Avoid automatically switching/resetting the Workbench transcript view during execution.

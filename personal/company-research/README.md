# Personal automatic company research workflow

Import Company-Research.workflow.json into a Fincept personal build containing agent.workbench_research. Enter the ticker, Save, then Execute and confirm Collect and research. The final native node waits for the Codex Analysis report to be saved.

This export is configured for the existing research workspace on Ero’s Mac; its absolute evidence and runtime paths are intentional personal configuration. It contains code and prompts but no API keys, collected company evidence or account holdings. Do not use it on another machine without reviewing those paths.

The collectors use the existing local Python/market-data environment and focus on US 10-K/10-Q filing coverage. Existing signed-in Codex access is required. Broad destructive-tool and external-agent permissions remain off.

Native ENB end-to-end test passed: collection, automatic launch, report persistence and report viewer. Installation is pending approval. The original manual collector remains saved separately in the app.

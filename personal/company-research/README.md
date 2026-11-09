# Personal automatic company research workflow

Import Company-Research.workflow.json into a Fincept personal build containing agent.workbench_research. Enter the ticker, Save, then Execute and confirm Collect and research. The final native node waits for the Codex Analysis report to be saved.

This export is configured for the existing research workspace on Ero’s Mac; its absolute evidence and runtime paths are intentional personal configuration. It contains code and prompts but no API keys, collected company evidence or account holdings. Do not use it on another machine without reviewing those paths.

The collectors use the existing local Python/market-data environment and focus on US 10-K/10-Q filing coverage. Existing signed-in Codex access is required. Broad destructive-tool and external-agent permissions remain off.

Native ENB end-to-end test passed: collection, automatic launch, report persistence and report viewer. Installation is pending approval. The original manual collector remains saved separately in the app.

The current v7 brief explicitly requires company-specific macroeconomic transmission, microeconomics/unit economics, recent-event verification and price-reaction analysis. It distinguishes price/total returns, event/publication timestamps and correlation from causation. Missing data limits the conclusion. Offline MU/ENB context and routing checks passed; a new full report has not been generated with this expanded brief. Every saved node parameter was compared with the export.

The native importer preserves node IDs, which are globally unique in the database. This revision uses its own deterministic UUID namespace so it can coexist with the previous saved workflow. Re-importing the same export as another workflow may require remapping all node and edge IDs.

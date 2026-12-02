#pragma once
// LegacyToolCompat.h — research build only: the named MCP tools Ero's clients
// call, restored on top of 4.5.3's eleven core tools.
//
// Upstream 4.5.2 replaced ~900 per-screen tools with the core ui_* / python
// tools. kentro-desk, the Company Research bridge (fincept_research_mcp.py) and
// the stdio clients still call tools by name and rely on 4.5.1's plumbing:
//
//   * a slow tool answers {job_id, status:"running"} after a short grace and is
//     collected with job_status / job_result;
//   * an oversized result answers {truncated:true, result_id, …} and is paged
//     with result_fetch;
//   * every successful result is ONE JSON text block (the data), so clients
//     that json.loads the joined text keep working.
//
// 4.5.3's server does none of that for registered tools, so this module does it
// per tool, inside the handler, without touching upstream server files.
// The handlers themselves are the 4.5.1 code (src/mcp/compat/legacy/), limited
// to the read-only names in compat_tool_names(). See
// ~/Dev/research/decisions-1026/council-fincept-453-mcp-restore-1202/REPORT.md.

#include "mcp/McpTypes.h"

#include <QJsonValue>
#include <QStringList>

#include <functional>
#include <vector>

namespace fincept::mcp::compat {

/// Grace window before a slow tool is backgrounded as a job (4.5.1's value).
inline constexpr int kGraceMs = 2500;
/// Results above this many bytes of compact JSON are parked for result_fetch.
/// 4.5.3's server parks above its own budget (default 32 KB, min 8 KB); parking
/// here first keeps the legacy receipt instead of the server's ui_read note.
inline constexpr int kParkThresholdBytes = 7 * 1024;

/// The data tools restored by name (read-only; no account, order or write tool).
const QStringList& compat_data_tool_names();
/// Plumbing restored with them.
const QStringList& compat_meta_tool_names();

/// Every compat tool, ready for McpProvider::register_tools(). Data tools come
/// from the legacy sources and are wrapped with the job/park/shape behaviour.
std::vector<ToolDef> get_compat_tools();

// ── Pieces exposed for unit tests ───────────────────────────────────────────

/// A finished tool result reshaped the 4.5.1 way: success → ok_data(data only;
/// a message with no data becomes {"message": …}); data over `threshold` bytes
/// is parked and replaced by the legacy truncated envelope.
ToolResult shape_legacy_result(const QString& tool, const ToolResult& tr, int threshold = kParkThresholdBytes);

/// job_status / job_result / result_fetch (legacy JobTools.cpp).
std::vector<ToolDef> get_job_compat_tools();

/// Wrap a legacy ToolDef: same name/schema; runs the inner handler, waits up to
/// `grace_ms`, then answers the result or a job receipt.
ToolDef wrap_legacy_tool(ToolDef inner, int grace_ms = kGraceMs);

} // namespace fincept::mcp::compat

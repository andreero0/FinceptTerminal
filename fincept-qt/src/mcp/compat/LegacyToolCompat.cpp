// LegacyToolCompat.cpp — see LegacyToolCompat.h.

#include "mcp/compat/LegacyToolCompat.h"

#include "core/logging/Logger.h"
#include "mcp/AsyncDispatch.h"
#include "mcp/McpProvider.h"
#include "mcp/ToolSchemaBuilder.h"
#include "mcp/compat/legacy/EdgarTools.h"
#include "mcp/core/CoreTools.h"
#include "mcp/compat/legacy/EquityResearchTools.h"
#include "mcp/compat/legacy/GovDataTools.h"
#include "mcp/compat/legacy/MarketsTools.h"
#include "mcp/compat/legacy/NewsTools.h"
#include "services/connectors/ConnectorCatalog.h"
#include "services/connectors/ConnectorService.h"
#include "services/equity/EquityResearchService.h"
#include "services/equity/MarketSentimentService.h"
#include "services/gov_data/GovDataService.h"
#include "services/markets/MarketDataService.h"
#include "services/news/NewsService.h"
#include "storage/repositories/PortfolioRepository.h"

#include <QCoreApplication>
#include <QThread>
#include <QMetaObject>
#include <QDateTime>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QProcess>
#include <QPromise>
#include <QRegularExpression>
#include <QSet>

#include <algorithm>
#include <atomic>
#include <memory>

namespace fincept::mcp::compat {

namespace {

constexpr const char* kTag = "LegacyToolCompat";

QByteArray compact(const QJsonValue& v) {
    if (v.isObject())
        return QJsonDocument(v.toObject()).toJson(QJsonDocument::Compact);
    return QJsonDocument(v.toArray()).toJson(QJsonDocument::Compact);
}

// ── data_* connectors (legacy MAAnalyticsTools.cpp append_data_connector_tools) ──

constexpr int kDataConnectorToolTimeoutMs = 120000;
constexpr int kDataConnectorDefaultMaxRows = 200;
constexpr int kDataConnectorMaxRowsCap = 5000;
constexpr int kDataConnectorCommandListChars = 1100;

QString data_connector_tool_description(const services::connectors::ConnectorInfo& c) {
    QString d = c.title;
    if (!c.description.isEmpty() && c.description != c.title)
        d += QStringLiteral(" — ") + c.description;
    d += QStringLiteral(" [%1; %2] ").arg(c.category, c.region);
    d += services::connectors::key_requirement_text(c);
    QStringList parts;
    int used = 0;
    int listed = 0;
    for (const auto& cmd : c.commands) {
        const QString item = cmd.args_hint.isEmpty() ? cmd.name : cmd.name + QLatin1Char(' ') + cmd.args_hint;
        if (used + item.size() > kDataConnectorCommandListChars)
            break;
        parts << item;
        used += int(item.size()) + 2;
        ++listed;
    }
    d += QStringLiteral(" Commands (args): ") + parts.join(QStringLiteral("; "));
    if (listed < c.commands.size()) {
        QStringList rest;
        for (int i = listed; i < c.commands.size(); ++i)
            rest << c.commands[i].name;
        d += QStringLiteral("; also: ") + rest.join(QStringLiteral(", "));
    }
    const int ttl_min = (c.ttl_sec > 0 ? c.ttl_sec : services::connectors::ConnectorService::kDefaultTtlSec) / 60;
    d += QStringLiteral(". <arg> = required, [arg=default] = optional, positional. Results are cached %1 min "
                        "(force_refresh=true fetches fresh data).")
             .arg(std::max(1, ttl_min));
    return d;
}

QJsonValue data_connector_trim_at(const QJsonValue& v, const QStringList& path, int max_rows) {
    if (path.isEmpty()) {
        if (!v.isArray())
            return v;
        QJsonArray a = v.toArray();
        while (a.size() > max_rows)
            a.removeLast();
        return a;
    }
    if (!v.isObject())
        return v;
    QJsonObject o = v.toObject();
    const QString head = path.first();
    if (!o.contains(head))
        return v;
    o.insert(head, data_connector_trim_at(o.value(head), path.mid(1), max_rows));
    return o;
}

QJsonObject data_connector_tool_payload(const services::connectors::ConnectorResult& r, int max_rows) {
    QJsonObject out{{"connector", r.connector}, {"command", r.command}, {"args", QJsonArray::fromStringList(r.args)}};
    QJsonValue data = r.data;
    const int total = int(r.table.size());
    const bool array_table = r.table_kind == QLatin1String("records") || r.table_kind == QLatin1String("values") ||
                             r.table_kind == QLatin1String("rows");
    if (array_table && total > max_rows) {
        if (r.table_path == QLatin1String("(root)")) {
            data = data_connector_trim_at(data, {}, max_rows);
        } else if (r.table_path == QLatin1String("[1]") && data.isArray()) {
            QJsonArray root = data.toArray();
            root[1] = data_connector_trim_at(root.at(1), {}, max_rows);
            data = root;
        } else {
            data = data_connector_trim_at(data, r.table_path.split(QLatin1Char('.')), max_rows);
        }
        out["truncated_rows"] = QStringLiteral("'%1' trimmed to the first %2 of %3 rows; pass max_rows (<= %4) or "
                                               "narrow the arguments for more")
                                    .arg(r.table_path)
                                    .arg(max_rows)
                                    .arg(total)
                                    .arg(kDataConnectorMaxRowsCap);
    }
    out["data"] = data;
    out["rows_total"] = total;
    if (!r.columns.isEmpty() && array_table)
        out["columns"] = QJsonArray::fromStringList(r.columns);
    if (!r.warning.isEmpty())
        out["upstream_warning"] = r.warning;
    out["cached"] = r.from_cache;
    if (r.from_cache && r.fetched_at_ms > 0)
        out["cached_age_s"] = double((QDateTime::currentMSecsSinceEpoch() - r.fetched_at_ms) / 1000);
    return out;
}

std::vector<ToolDef> data_connector_tools(const QSet<QString>& wanted) {
    using services::connectors::ConnectorCatalog;
    using services::connectors::ConnectorResult;
    using services::connectors::ConnectorService;
    std::vector<ToolDef> tools;
    auto& catalog = ConnectorCatalog::instance();
    if (!catalog.ensure_loaded()) {
        LOG_WARN(kTag, "Data connector tools not registered: " + catalog.load_error());
        return tools;
    }
    for (const auto& c : catalog.connectors()) {
        if (!wanted.contains(c.name) || !c.broken.isEmpty())
            continue;
        ToolDef t;
        t.name = c.name;
        t.description = data_connector_tool_description(c);
        t.category = QStringLiteral("data-connectors");
        t.input_schema.properties = QJsonObject{
            {"command",
             QJsonObject{{"type", "string"},
                         {"description", QStringLiteral("Command to run (default: %1).").arg(c.default_command)},
                         {"enum", QJsonArray::fromStringList(c.command_names())}}},
            {"args", QJsonObject{{"type", "array"},
                                 {"items", QJsonObject{{"type", "string"}}},
                                 {"description", "Positional arguments for the command, in order (see the "
                                                 "per-command list in the tool description)."}}},
            {"max_rows", QJsonObject{{"type", "integer"},
                                     {"description", QStringLiteral("Rows of the main result table to return "
                                                                    "(default %1, max %2).")
                                                         .arg(kDataConnectorDefaultMaxRows)
                                                         .arg(kDataConnectorMaxRowsCap)}}},
            {"force_refresh",
             QJsonObject{{"type", "boolean"}, {"description", "Bypass the cache and fetch fresh data."}}}};
        t.input_schema.required = {"command"};
        t.default_timeout_ms = kDataConnectorToolTimeoutMs;
        t.async_handler = [name = c.name](const QJsonObject& a, ToolContext ctx,
                                          std::shared_ptr<QPromise<ToolResult>> promise) {
            const QString command = a.value("command").toString().trimmed();
            QStringList list;
            const QJsonValue raw_args = a.value("args");
            if (raw_args.isString()) {
                list = QProcess::splitCommand(raw_args.toString());
            } else {
                for (const auto& v : raw_args.toArray()) {
                    if (v.isString())
                        list << v.toString();
                    else if (v.isDouble())
                        list << QString::number(v.toDouble(), 'g', 15);
                    else if (v.isBool())
                        list << (v.toBool() ? QStringLiteral("true") : QStringLiteral("false"));
                    else if (v.isObject() || v.isArray())
                        list << QString::fromUtf8(compact(v));
                }
            }
            const int max_rows =
                std::clamp(a.value("max_rows").toInt(kDataConnectorDefaultMaxRows), 1, kDataConnectorMaxRowsCap);
            const bool force = a.value("force_refresh").toBool(false);
            if (command.isEmpty()) {
                AsyncDispatch::callback_to_promise(
                    nullptr, ctx, promise, [](auto resolve) { resolve(ToolResult::fail("'command' is required")); });
                return;
            }
            AsyncDispatch::callback_to_promise(
                &ConnectorService::instance(), ctx, promise, [name, command, list, force, max_rows, ctx](auto resolve) {
                    ConnectorService::instance().run(
                        name, command, list, force, [resolve, max_rows, ctx](const ConnectorResult& r) {
                            if (ctx.cancelled()) {
                                resolve(ToolResult::fail("cancelled"));
                                return;
                            }
                            if (!r.success) {
                                resolve(ToolResult::fail(r.error));
                                return;
                            }
                            resolve(ToolResult::ok_data(data_connector_tool_payload(r, max_rows)));
                        });
                });
        };
        tools.push_back(std::move(t));
    }
    return tools;
}

// ── get_portfolio_assets (legacy PortfolioTools.cpp, the read tool only) ─────

ToolDef portfolio_assets_tool() {
    ToolDef t;
    t.name = "get_portfolio_assets";
    t.description = "Get all asset holdings for a named portfolio.";
    t.category = "portfolio";
    t.input_schema.properties =
        QJsonObject{{"portfolio_id", QJsonObject{{"type", "string"}, {"description", "Portfolio ID"}}}};
    t.input_schema.required = {"portfolio_id"};
    t.handler = [](const QJsonObject& args) -> ToolResult {
        const QString id = args["portfolio_id"].toString().trimmed();
        if (id.isEmpty())
            return ToolResult::fail("Missing 'portfolio_id'");
        auto r = PortfolioRepository::instance().get_assets(id);
        if (r.is_err())
            return ToolResult::fail("Failed to load assets: " + QString::fromStdString(r.error()));
        QJsonArray arr;
        for (const auto& a : r.value()) {
            arr.append(QJsonObject{{"id", a.id},
                                   {"symbol", a.symbol},
                                   {"quantity", a.quantity},
                                   {"avg_buy_price", a.avg_buy_price},
                                   {"cost_basis", a.quantity * a.avg_buy_price},
                                   {"sector", a.sector},
                                   {"first_purchase_date", a.first_purchase_date},
                                   {"last_updated", a.last_updated}});
        }
        return ToolResult::ok_data(arr);
    };
    return t;
}

// ── discovery (legacy MetaTools.cpp, scoped to the restored tools) ──

std::vector<ToolDef> discovery_tools() {
    std::vector<ToolDef> tools;
    {
        ToolDef t;
        t.name = "tool_list";
        t.description = "Search the restored named research tools (quotes, history, company info and financials, "
                        "SEC EDGAR filings, news, US Treasury, data connectors) by keywords. Returns {name, "
                        "category, description}. Call tool_describe(name) for the input schema.";
        t.category = core::kCategoryUiRead;
        t.input_schema = ToolSchemaBuilder()
                             .string("query", "Keywords describing the capability you need")
                             .required()
                             .length(1, 256)
                             .integer("top_k", "Maximum tools returned (1-20)")
                             .default_int(5)
                             .between(1, 20)
                             .build();
        t.handler = [](const QJsonObject& args) -> ToolResult {
            const QString query = args["query"].toString().trimmed().toLower();
            const int top_k = args["top_k"].toInt(5);
            static const QRegularExpression split(QStringLiteral("[^a-z0-9]+"));
            const QStringList words = query.split(split, Qt::SkipEmptyParts);
            struct Row {
                int score;
                McpProvider::ToolAuditInfo info;
            };
            std::vector<Row> rows;
            const QSet<QString> names(compat_data_tool_names().cbegin(), compat_data_tool_names().cend());
            for (const auto& info : McpProvider::instance().audit_all_tools()) {
                if (!names.contains(info.name) || !info.enabled)
                    continue;
                const QString hay = (info.name + QLatin1Char(' ') + info.description).toLower();
                int score = 0;
                for (const QString& w : words)
                    score += hay.contains(w) ? 1 : 0;
                rows.push_back({score, info});
            }
            std::stable_sort(rows.begin(), rows.end(), [](const Row& a, const Row& b) {
                return a.score != b.score ? a.score > b.score : a.info.name < b.info.name;
            });
            QJsonArray out;
            for (const auto& r : rows) {
                if (out.size() >= top_k)
                    break;
                out.append(QJsonObject{{"name", r.info.name},
                                       {"category", r.info.category},
                                       {"description", r.info.description.left(400)},
                                       {"score", r.score}});
            }
            return ToolResult::ok_data(QJsonObject{{"query", query}, {"count", out.size()}, {"tools", out}});
        };
        tools.push_back(std::move(t));
    }
    {
        ToolDef t;
        t.name = "tool_describe";
        t.description = "Return the full description and JSON Schema for one restored named tool.";
        t.category = core::kCategoryUiRead;
        t.input_schema = ToolSchemaBuilder()
                             .string("name", "Bare tool name")
                             .required()
                             .length(1, 128)
                             .string("server_id", "Optional; only the built-in server is served here")
                             .length(0, 128)
                             .build();
        t.handler = [](const QJsonObject& args) -> ToolResult {
            const QString name = args["name"].toString().trimmed();
            const QString server_id = args["server_id"].toString().trimmed();
            if (!server_id.isEmpty() && server_id != QLatin1String(INTERNAL_SERVER_ID))
                return ToolResult::fail("Only built-in tools are described here.");
            const QStringList& data = compat_data_tool_names();
            const QStringList& meta = compat_meta_tool_names();
            if (!data.contains(name) && !meta.contains(name))
                return ToolResult::fail("Tool not found: " + name + ". Use tool_list to search for tools.");
            for (const auto& info : McpProvider::instance().audit_all_tools()) {
                if (info.name != name)
                    continue;
                QJsonObject out{
                    {"name", info.name},
                    {"category", info.category},
                    {"description", info.description},
                    {"input_schema", info.input_schema},
                    {"server_id", QString::fromLatin1(INTERNAL_SERVER_ID)},
                    {"destructive", info.is_destructive},
                };
                return ToolResult::ok_data(out);
            }
            return ToolResult::fail("Tool not registered: " + name);
        };
        tools.push_back(std::move(t));
    }
    {
        ToolDef t;
        t.name = "tool_invoke";
        t.description = "Generic dispatcher: invokes one of the restored named research tools by its exact name "
                        "with a JSON arguments object. Returns that tool's own result.";
        t.category = core::kCategoryUiRead;
        t.default_timeout_ms = 900000;
        t.input_schema = ToolSchemaBuilder()
                             .string("tool", "Exact tool name, as returned by tool_list")
                             .required()
                             .length(1, 128)
                             .object("arguments", "Arguments object matching the tool's input schema")
                             .build();
        t.async_handler = [](const QJsonObject& args, ToolContext ctx, std::shared_ptr<QPromise<ToolResult>> promise) {
            auto resolved = ctx.resolve_guard ? ctx.resolve_guard : std::make_shared<std::atomic<bool>>(false);
            auto resolve = [promise, resolved](ToolResult r) {
                bool expected = false;
                if (!resolved->compare_exchange_strong(expected, true))
                    return;
                promise->addResult(std::move(r));
                promise->finish();
            };
            const QString inner = args.value("tool").toString().trimmed();
            const QJsonValue raw_args = args.value("arguments");
            if (!raw_args.isUndefined() && !raw_args.isNull() && !raw_args.isObject()) {
                resolve(ToolResult::fail("'arguments' must be a JSON object"));
                return;
            }
            // Only the restored read-only data tools: never a core ui_* / python
            // tool (that would skip the server's per-call approval gate) and never
            // the plumbing itself.
            if (!compat_data_tool_names().contains(inner)) {
                resolve(ToolResult::fail(QStringLiteral("tool_invoke only dispatches the restored research tools; "
                                                        "'%1' is not one of them.")
                                             .arg(inner)));
                return;
            }
            ToolContext inner_ctx;
            inner_ctx.on_progress = ctx.on_progress;
            inner_ctx.is_cancelled = ctx.is_cancelled;
            McpProvider::instance()
                .call_tool_async(inner, raw_args.toObject(), inner_ctx)
                .then([resolve, inner](QFuture<ToolResult> done) {
                    resolve(done.resultCount() > 0 ? done.result()
                                                   : ToolResult::fail("Tool '" + inner + "' produced no result"));
                });
        };
        tools.push_back(std::move(t));
    }
    return tools;
}

} // namespace

/// Every service the restored handlers dispatch to is a function-static singleton
/// constructed on the first calling thread. The handlers run on MCP worker threads,
/// which have no event loop, so a service first touched there drops every queued
/// call (seen live: EDGAR calls hung for their full budget). Construct them all on
/// the GUI thread before any tool can run.
static void construct_services_on_gui_thread() {
    auto touch = []() {
        (void)services::MarketDataService::instance();
        (void)services::equity::EquityResearchService::instance();
        (void)services::equity::MarketSentimentService::instance();
        (void)services::GovDataService::instance();
        (void)services::NewsService::instance();
        (void)services::connectors::ConnectorService::instance();
    };
    QCoreApplication* app = QCoreApplication::instance();
    if (!app || QThread::currentThread() == app->thread())
        touch();
    else
        QMetaObject::invokeMethod(app, touch, Qt::BlockingQueuedConnection);
}

std::vector<ToolDef> get_compat_tools() {
    construct_services_on_gui_thread();
    const QSet<QString> wanted(compat_data_tool_names().cbegin(), compat_data_tool_names().cend());
    std::vector<ToolDef> legacy;
    auto take = [&](std::vector<ToolDef> from) {
        for (auto& t : from) {
            if (wanted.contains(t.name))
                legacy.push_back(std::move(t));
        }
    };
    take(tools::get_markets_tools());
    take(tools::get_equity_research_tools());
    take(tools::get_news_tools());
    take(tools::get_gov_data_tools());
    take(tools::get_edgar_tools());
    take(data_connector_tools(wanted));
    legacy.push_back(portfolio_assets_tool());

    std::vector<ToolDef> out;
    QSet<QString> seen;
    for (auto& t : legacy) {
        if (seen.contains(t.name))
            continue; // first definition wins (legacy registration order)
        if (t.is_destructive) {
            LOG_WARN(kTag, "Skipping destructive legacy tool " + t.name);
            continue;
        }
        seen.insert(t.name);
        out.push_back(wrap_legacy_tool(std::move(t)));
    }
    for (const QString& n : compat_data_tool_names()) {
        if (!seen.contains(n))
            LOG_WARN(kTag, "Restored tool missing from the legacy sources: " + n);
    }
    for (auto& t : get_job_compat_tools())
        out.push_back(std::move(t));
    for (auto& t : discovery_tools())
        out.push_back(std::move(t));
    LOG_INFO(kTag, QString("Restored %1 named research tools (%2 data, %3 plumbing)")
                       .arg(out.size())
                       .arg(seen.size())
                       .arg(compat_meta_tool_names().size()));
    return out;
}

} // namespace fincept::mcp::compat

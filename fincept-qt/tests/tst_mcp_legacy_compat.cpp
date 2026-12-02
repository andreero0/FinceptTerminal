// tst_mcp_legacy_compat.cpp — research build: the restored named MCP tools'
// plumbing (src/mcp/compat/LegacyToolShape.cpp). The clients depend on three
// 4.5.1 behaviours that 4.5.3's server no longer provides:
//   * one JSON text block per success (data only),
//   * {truncated, result_id} for oversized results, paged by result_fetch,
//   * {job_id, status:"running"} after the grace window, collected by
//     job_status / job_result.
// The name list is checked against the inventory the clients use.

#include "mcp/JobRegistry.h"
#include "mcp/ResultStore.h"
#include "mcp/compat/LegacyToolCompat.h"
#include "mcp/core/CoreTools.h"

#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QPromise>
#include <QSet>
#include <QThread>
#include <QtTest>

#include <memory>

using namespace fincept::mcp;

namespace {

ToolDef sync_tool(const QString& name, std::function<ToolResult(const QJsonObject&)> fn) {
    ToolDef t;
    t.name = name;
    t.description = "test tool";
    t.category = "markets";
    t.input_schema.properties = QJsonObject{{"symbol", QJsonObject{{"type", "string"}}}};
    t.input_schema.required = {"symbol"};
    t.default_timeout_ms = 10000;
    t.handler = std::move(fn);
    return t;
}

/// Call a compat ToolDef the way McpProvider does for an async handler.
ToolResult call(const ToolDef& def, const QJsonObject& args, int wait_ms = 10000) {
    if (!def.async_handler)
        return def.handler(args);
    auto promise = std::make_shared<QPromise<ToolResult>>();
    promise->start();
    ToolContext ctx;
    ctx.resolve_guard = std::make_shared<std::atomic<bool>>(false);
    def.async_handler(args, ctx, promise);
    QFuture<ToolResult> f = promise->future();
    QElapsedTimer t;
    t.start();
    while (!f.isFinished() && t.elapsed() < wait_ms)
        QTest::qWait(10);
    if (!f.isFinished() || f.resultCount() == 0)
        return ToolResult::fail("test: no result");
    return f.result();
}

const ToolDef* find(const std::vector<ToolDef>& tools, const QString& name) {
    for (const auto& t : tools) {
        if (t.name == name)
            return &t;
    }
    return nullptr;
}

QByteArray compact(const QJsonValue& v) {
    return v.isObject() ? QJsonDocument(v.toObject()).toJson(QJsonDocument::Compact)
                        : QJsonDocument(v.toArray()).toJson(QJsonDocument::Compact);
}

} // namespace

class TstMcpLegacyCompat : public QObject {
    Q_OBJECT
  private slots:
    void names_match_client_inventory();
    void shape_keeps_data_only();
    void shape_parks_large_results_for_result_fetch();
    void shape_passes_failures_through();
    void wrap_returns_fast_results_inline();
    void wrap_backgrounds_slow_tools_as_jobs();
    void wrap_supports_async_inner_handlers();
    void wrap_reports_inner_exceptions();
    void wrap_is_read_only_and_keeps_schema();
    void job_tools_reject_unknown_and_running_jobs();
};

void TstMcpLegacyCompat::names_match_client_inventory() {
    // ~/Dev/research/decisions-1026/fincept-453/MCP-INVENTORY.md "Union to restore".
    const QStringList kentro = {"get_quote", "get_history", "get_equity_info", "get_portfolio_assets",
                                "edgar_8k_events", "edgar_key_financials", "edgar_insider_activity",
                                "get_equity_sentiment", "search_news", "get_news", "get_news_clusters",
                                "get_top_news", "get_news_summary", "gov_us_treasury_summary"};
    const QStringList research = {"edgar_filings_overview", "edgar_get_filing_text", "data_sec", "data_company_news",
                                  "data_federal_reserve", "data_wisesheets_macro", "get_equity_financials",
                                  "get_equity_info", "get_equity_peers", "edgar_get_company_facts",
                                  "edgar_get_financials", "edgar_get_xbrl_statements", "edgar_get_filing_documents",
                                  "get_quote", "get_history"};
    const QStringList plumbing = {"job_status", "job_result", "result_fetch", "tool_list", "tool_describe",
                                  "tool_invoke"};
    const QStringList& data = compat::compat_data_tool_names();
    const QStringList& meta = compat::compat_meta_tool_names();
    for (const QString& n : kentro + research)
        QVERIFY2(data.contains(n), qPrintable(n));
    for (const QString& n : plumbing)
        QVERIFY2(meta.contains(n), qPrintable(n));
    QCOMPARE(QSet<QString>(data.cbegin(), data.cend()).size(), data.size()); // no duplicates
    QCOMPARE(data.size() + meta.size(), 32);
    // Never a write, order or account tool, and never a core tool name.
    static const QRegularExpression writes(
        QStringLiteral("^(add|create|delete|remove|update|set|place|cancel|modify|buy|sell|execute|run)_"));
    // CoreTools.cpp core_tool_names() (literal here to keep this test QtCore-only).
    const QStringList kCoreNames = {"ui_overview", "ui_open",   "ui_snapshot",  "ui_act",    "ui_read", "ui_wait",
                                    "ui_screenshot", "ui_workspace", "ui_invoke", "python", "report"};
    for (const QString& n : data + meta) {
        QVERIFY2(!writes.match(n).hasMatch(), qPrintable(n));
        QVERIFY2(!kCoreNames.contains(n), qPrintable(n));
    }
}

void TstMcpLegacyCompat::shape_keeps_data_only() {
    const QJsonObject data{{"symbol", "MSFT"}, {"price", 1.5}};
    ToolResult r = compat::shape_legacy_result("get_quote", ToolResult::ok("Fetched quote", data));
    QVERIFY(r.success);
    QVERIFY(r.message.isEmpty()); // one text block: a client json.loads the joined text
    QCOMPARE(r.data.toObject(), data);

    r = compat::shape_legacy_result("x", ToolResult::ok("Nothing to return"));
    QVERIFY(r.success);
    QCOMPARE(r.data.toObject().value("message").toString(), QStringLiteral("Nothing to return"));

    const QJsonArray rows{QJsonObject{{"a", 1}}, QJsonObject{{"a", 2}}};
    r = compat::shape_legacy_result("get_portfolio_assets", ToolResult::ok_data(rows));
    QCOMPARE(r.data.toArray(), rows);
}

void TstMcpLegacyCompat::shape_parks_large_results_for_result_fetch() {
    QJsonArray rows;
    for (int i = 0; i < 600; ++i)
        rows.append(QJsonObject{{"i", i}, {"text", QString(40, QLatin1Char('x'))}});
    const QJsonObject data{{"bars", rows}};
    const ToolResult r = compat::shape_legacy_result("get_history", ToolResult::ok_data(data), 4096);
    QVERIFY(r.success);
    const QJsonObject env = r.data.toObject();
    QCOMPARE(env.value("truncated").toBool(), true);
    const QString rid = env.value("result_id").toString();
    QVERIFY(!rid.isEmpty());
    QVERIFY(env.value("note").toString().contains("result_fetch"));
    QVERIFY(compact(env).size() <= 4096 + 512);

    // Page it back with result_fetch exactly like kentro-desk's _fetch_full.
    const auto jobs = compat::get_job_compat_tools();
    const ToolDef* fetch = find(jobs, "result_fetch");
    QVERIFY(fetch);
    QByteArray text;
    int offset = 0;
    for (int guard = 0; guard < 500; ++guard) {
        const ToolResult page = call(*fetch, QJsonObject{{"result_id", rid}, {"offset", offset}, {"limit", 6000}});
        QVERIFY2(page.success, qPrintable(page.error));
        const QJsonObject p = page.data.toObject();
        text += p.value("text").toString().toUtf8();
        if (!p.value("has_more").toBool())
            break;
        offset = p.value("next_offset").toInt();
    }
    const QJsonObject full = QJsonDocument::fromJson(text).object();
    QCOMPARE(full.value("data").toObject(), data);
}

void TstMcpLegacyCompat::shape_passes_failures_through() {
    const ToolResult r = compat::shape_legacy_result("get_quote", ToolResult::fail("No quote data available"));
    QVERIFY(!r.success);
    QCOMPARE(r.error, QStringLiteral("No quote data available"));
}

void TstMcpLegacyCompat::wrap_returns_fast_results_inline() {
    const ToolDef outer = compat::wrap_legacy_tool(sync_tool("get_quote", [](const QJsonObject& a) {
        return ToolResult::ok("ok", QJsonObject{{"symbol", a.value("symbol")}, {"price", 2.0}});
    }));
    const ToolResult r = call(outer, QJsonObject{{"symbol", "AAPL"}});
    QVERIFY2(r.success, qPrintable(r.error));
    const QJsonObject o = r.data.toObject();
    QCOMPARE(o.value("symbol").toString(), QStringLiteral("AAPL"));
    QVERIFY(!o.contains("job_id"));
}

void TstMcpLegacyCompat::wrap_backgrounds_slow_tools_as_jobs() {
    const ToolDef outer = compat::wrap_legacy_tool(sync_tool("edgar_get_filing_text",
                                                             [](const QJsonObject&) {
                                                                 QThread::msleep(700);
                                                                 return ToolResult::ok_data(
                                                                     QJsonObject{{"text", "filing"}});
                                                             }),
                                                   /*grace_ms=*/100);
    const ToolResult receipt = call(outer, QJsonObject{{"symbol", "MSFT"}});
    QVERIFY(receipt.success);
    const QJsonObject rc = receipt.data.toObject();
    QCOMPARE(rc.value("status").toString(), QStringLiteral("running"));
    QCOMPARE(rc.value("tool").toString(), QStringLiteral("edgar_get_filing_text"));
    const QString job = rc.value("job_id").toString();
    QVERIFY(!job.isEmpty());

    const auto jobs = compat::get_job_compat_tools();
    const ToolResult status = call(*find(jobs, "job_status"), QJsonObject{{"job_id", job}, {"wait_ms", 5000}});
    QVERIFY2(status.success, qPrintable(status.error));
    QCOMPARE(status.data.toObject().value("status").toString(), QStringLiteral("succeeded"));
    const ToolResult result = call(*find(jobs, "job_result"), QJsonObject{{"job_id", job}});
    QVERIFY2(result.success, qPrintable(result.error));
    QCOMPARE(result.data.toObject().value("text").toString(), QStringLiteral("filing"));
}

void TstMcpLegacyCompat::wrap_supports_async_inner_handlers() {
    ToolDef inner = sync_tool("data_sec", {});
    inner.handler = {};
    inner.async_handler = [](const QJsonObject& args, ToolContext ctx, std::shared_ptr<QPromise<ToolResult>> p) {
        auto guard = ctx.resolve_guard;
        QThread* t = QThread::create([p, guard, args]() {
            QThread::msleep(50);
            bool expected = false;
            if (guard && !guard->compare_exchange_strong(expected, true))
                return;
            p->addResult(ToolResult::ok_data(QJsonObject{{"echo", args.value("symbol")}}));
            p->finish();
        });
        QObject::connect(t, &QThread::finished, t, &QObject::deleteLater);
        t->start();
    };
    const ToolDef outer = compat::wrap_legacy_tool(inner);
    const ToolResult r = call(outer, QJsonObject{{"symbol", "AMD"}});
    QVERIFY2(r.success, qPrintable(r.error));
    QCOMPARE(r.data.toObject().value("echo").toString(), QStringLiteral("AMD"));
}

void TstMcpLegacyCompat::wrap_reports_inner_exceptions() {
    const ToolDef outer = compat::wrap_legacy_tool(sync_tool("get_news", [](const QJsonObject&) -> ToolResult {
        throw std::runtime_error("boom");
    }));
    const ToolResult r = call(outer, QJsonObject{{"symbol", "X"}});
    QVERIFY(!r.success);
    QVERIFY(r.error.contains("boom"));
}

void TstMcpLegacyCompat::wrap_is_read_only_and_keeps_schema() {
    const ToolDef inner = sync_tool("get_quote", [](const QJsonObject&) { return ToolResult::ok_data(1); });
    const ToolDef outer = compat::wrap_legacy_tool(inner);
    QCOMPARE(outer.name, inner.name);
    QCOMPARE(outer.input_schema.required, inner.input_schema.required);
    QCOMPARE(outer.input_schema.properties, inner.input_schema.properties);
    QCOMPARE(outer.category, QString::fromLatin1(core::kCategoryUiRead)); // readOnlyHint over HTTP
    QVERIFY(!outer.is_destructive);
    QVERIFY(outer.async_handler);
    for (const auto& t : compat::get_job_compat_tools()) {
        QCOMPARE(t.category, QString::fromLatin1(core::kCategoryUiRead));
        QVERIFY(!t.is_destructive);
    }
}

void TstMcpLegacyCompat::job_tools_reject_unknown_and_running_jobs() {
    const auto jobs = compat::get_job_compat_tools();
    QVERIFY(!call(*find(jobs, "job_result"), QJsonObject{{"job_id", "job_nope"}}).success);
    QVERIFY(!call(*find(jobs, "job_status"), QJsonObject{{"job_id", "job_nope"}}).success);
    QVERIFY(!call(*find(jobs, "result_fetch"), QJsonObject{{"result_id", "res_nope"}}).success);
    const QString running = JobRegistry::instance().create("get_quote", 10000);
    const ToolResult r = call(*find(jobs, "job_result"), QJsonObject{{"job_id", running}});
    QVERIFY(!r.success);
    QVERIFY(r.error.contains("still running"));
    JobRegistry::instance().complete(running, ToolResult::ok_data(1));
}

QTEST_GUILESS_MAIN(TstMcpLegacyCompat)
#include "tst_mcp_legacy_compat.moc"

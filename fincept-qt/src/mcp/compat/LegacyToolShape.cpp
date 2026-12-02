// LegacyToolShape.cpp — the generic half of the research compat module: the
// legacy job/park/result shaping and the job_* / result_fetch tools. Depends
// only on JobRegistry and ResultStore so it is unit-tested on its own
// (tests/tst_mcp_legacy_compat.cpp). See LegacyToolCompat.h.

#include "core/logging/Logger.h"
#include "mcp/JobRegistry.h"
#include "mcp/ResultStore.h"
#include "mcp/ToolSchemaBuilder.h"
#include "mcp/compat/LegacyToolCompat.h"
#include "mcp/core/CoreTools.h"

#include <QCoreApplication>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QPromise>
#include <QSemaphore>
#include <QThreadPool>
#include <QTimer>
#include <QtConcurrent/QtConcurrentRun>

#include <algorithm>
#include <atomic>
#include <memory>

namespace fincept::mcp::compat {

namespace {

constexpr const char* kTag = "LegacyToolCompat";

QByteArray compact(const QJsonValue& v) {
    if (v.isObject())
        return QJsonDocument(v.toObject()).toJson(QJsonDocument::Compact);
    if (v.isArray())
        return QJsonDocument(v.toArray()).toJson(QJsonDocument::Compact);
    // Scalars: wrap to serialise, then strip the wrapper.
    const QByteArray wrapped = QJsonDocument(QJsonArray{v}).toJson(QJsonDocument::Compact);
    return wrapped.mid(1, wrapped.size() - 2);
}

/// Inner legacy handlers run here, never on the HTTP server's pool: a handler
/// that blocks on the GUI thread (run_async_wait) must not starve the server.
QThreadPool& compat_pool() {
    static QThreadPool* pool = [] {
        auto* p = new QThreadPool;
        p->setMaxThreadCount(8);
        p->setExpiryTimeout(30000);
        return p;
    }();
    return *pool;
}

/// Grace-window waits park here, apart from compat_pool(), so waiting calls can
/// never starve the handlers they are waiting for.
QThreadPool& waiter_pool() {
    static QThreadPool* pool = [] {
        auto* p = new QThreadPool;
        p->setMaxThreadCount(16);
        p->setExpiryTimeout(30000);
        return p;
    }();
    return *pool;
}

/// Run a ToolDef's own handler (sync or async) and return its future. Sync
/// handlers run on compat_pool(); async handlers get a fresh promise, a
/// resolve guard shared with a watchdog for their timeout budget.
QFuture<ToolResult> invoke_inner(const ToolDef& def, const QJsonObject& args, ToolContext ctx) {
    if (def.async_handler) {
        auto promise = std::make_shared<QPromise<ToolResult>>();
        promise->start();
        auto resolved = std::make_shared<std::atomic<bool>>(false);
        ctx.resolve_guard = resolved;
        const int budget = def.default_timeout_ms > 0 ? def.default_timeout_ms : kMcpDefaultTimeoutMs;
        ctx.timeout_ms = budget;
        auto resolve = [promise, resolved](ToolResult r) {
            bool expected = false;
            if (!resolved->compare_exchange_strong(expected, true))
                return;
            promise->addResult(std::move(r));
            promise->finish();
        };
        if (qApp) {
            auto* watchdog = new QTimer;
            watchdog->setSingleShot(true);
            watchdog->moveToThread(qApp->thread());
            QObject::connect(watchdog, &QTimer::timeout, watchdog, [watchdog, resolve, name = def.name]() {
                resolve(ToolResult::fail("Tool '" + name + "' timed out"));
                watchdog->deleteLater();
            });
            QMetaObject::invokeMethod(watchdog, [watchdog, budget]() { watchdog->start(budget); },
                                      Qt::QueuedConnection);
        }
        try {
            def.async_handler(args, ctx, promise);
        } catch (const std::exception& e) {
            resolve(ToolResult::fail(QString("Tool execution error: ") + e.what()));
        } catch (...) {
            resolve(ToolResult::fail("Unknown error during tool execution"));
        }
        return promise->future();
    }
    const ToolHandler handler = def.handler;
    return QtConcurrent::run(&compat_pool(), [handler, args]() -> ToolResult {
        try {
            return handler(args);
        } catch (const std::exception& e) {
            return ToolResult::fail(QString("Tool execution error: ") + e.what());
        } catch (...) {
            return ToolResult::fail("Unknown error during tool execution");
        }
    });
}

// ── job / result plumbing (legacy JobTools.cpp) ──

const QString kNotFoundHint = QStringLiteral(" (it may have expired — jobs are kept for 15 minutes)");

} // namespace

std::vector<ToolDef> get_job_compat_tools() {
    std::vector<ToolDef> tools;
    {
        ToolDef t;
        t.name = "job_status";
        t.description = "Check a background job started by a long-running tool. Pass wait_ms to block until the "
                        "job finishes instead of polling repeatedly. Returns {job_id, tool, status, elapsed_ms, "
                        "progress?, message?}. When status is 'succeeded' or 'failed', call job_result.";
        t.category = core::kCategoryUiRead;
        t.input_schema = ToolSchemaBuilder()
                             .string("job_id", "Job id returned by the long-running tool")
                             .required()
                             .length(1, 64)
                             .integer("wait_ms", "Block up to this many ms waiting for the job to finish "
                                                 "(0 = return immediately).")
                             .default_int(0)
                             .between(0, JobRegistry::max_wait_ms())
                             .build();
        t.default_timeout_ms = JobRegistry::max_wait_ms() + 5000;
        t.handler = [](const QJsonObject& args) -> ToolResult {
            const QString id = args["job_id"].toString();
            const int wait_ms = args["wait_ms"].toInt(0);
            auto snap = wait_ms > 0 ? JobRegistry::instance().wait_for(id, wait_ms) : JobRegistry::instance().status(id);
            if (!snap)
                return ToolResult::fail("Unknown job id: " + id + kNotFoundHint);
            QJsonObject out = snap->to_json();
            if (snap->is_finished() && !snap->result_collected)
                out["next"] = QStringLiteral("call job_result(job_id='%1') to collect the payload").arg(id);
            return ToolResult::ok_data(out);
        };
        tools.push_back(std::move(t));
    }
    {
        ToolDef t;
        t.name = "job_result";
        t.description = "Collect the payload of a finished background job. Fails while the job is still running — "
                        "use job_status(wait_ms=…) first.";
        t.category = core::kCategoryUiRead;
        t.input_schema = ToolSchemaBuilder().string("job_id", "Job id to collect").required().length(1, 64).build();
        t.handler = [](const QJsonObject& args) -> ToolResult {
            const QString id = args["job_id"].toString();
            auto snap = JobRegistry::instance().status(id);
            if (!snap)
                return ToolResult::fail("Unknown job id: " + id + kNotFoundHint);
            if (!snap->is_finished())
                return ToolResult::fail(QString("Job %1 is still running (%2 ms elapsed). Call job_status(job_id='%1', "
                                                "wait_ms=20000) to wait for it.")
                                            .arg(id)
                                            .arg(snap->elapsed_ms()));
            auto result = JobRegistry::instance().take_result(id);
            if (!result)
                return ToolResult::fail("Job " + id + " finished but its result is no longer available");
            return *result; // already shaped when the job completed
        };
        tools.push_back(std::move(t));
    }
    {
        ToolDef t;
        t.name = "result_fetch";
        t.description = "Page through the full payload of a tool result that was too large to include inline. Use "
                        "the result_id from a truncated result envelope. Returns a slice of the raw JSON text plus "
                        "has_more.";
        t.category = core::kCategoryUiRead;
        t.input_schema = ToolSchemaBuilder()
                             .string("result_id", "result_id from the truncated result envelope")
                             .required()
                             .length(1, 64)
                             .integer("offset", "Byte offset to start from")
                             .default_int(0)
                             .between(0, 100000000)
                             .integer("limit", "Bytes to return (max 20000)")
                             .default_int(6000)
                             .between(1, 20000)
                             .build();
        t.handler = [](const QJsonObject& args) -> ToolResult {
            const QString id = args["result_id"].toString();
            const auto page = ResultStore::instance().page(id, args["offset"].toInt(0), args["limit"].toInt(6000));
            if (!page.found)
                return ToolResult::fail("Unknown result_id: " + id + " (stored payloads expire after 15 minutes)");
            return ToolResult::ok_data(QJsonObject{
                {"result_id", id},
                {"tool", page.tool},
                {"offset", page.offset},
                {"returned", page.returned},
                {"total_bytes", page.total_bytes},
                {"has_more", page.has_more},
                {"next_offset", page.offset + page.returned},
                {"text", page.text},
            });
        };
        tools.push_back(std::move(t));
    }
    return tools;
}

const QStringList& compat_data_tool_names() {
    static const QStringList names = {
        // markets
        QStringLiteral("get_quote"),
        QStringLiteral("get_history"),
        // equity research
        QStringLiteral("get_equity_info"),
        QStringLiteral("get_equity_financials"),
        QStringLiteral("get_equity_peers"),
        QStringLiteral("get_equity_sentiment"),
        // portfolio (read only)
        QStringLiteral("get_portfolio_assets"),
        // news
        QStringLiteral("get_news"),
        QStringLiteral("search_news"),
        QStringLiteral("get_news_clusters"),
        QStringLiteral("get_top_news"),
        QStringLiteral("get_news_summary"),
        // government data
        QStringLiteral("gov_us_treasury_summary"),
        // SEC EDGAR
        QStringLiteral("edgar_8k_events"),
        QStringLiteral("edgar_key_financials"),
        QStringLiteral("edgar_insider_activity"),
        QStringLiteral("edgar_filings_overview"),
        QStringLiteral("edgar_get_filing_text"),
        QStringLiteral("edgar_get_company_facts"),
        QStringLiteral("edgar_get_financials"),
        QStringLiteral("edgar_get_xbrl_statements"),
        QStringLiteral("edgar_get_filing_documents"),
        // data connectors
        QStringLiteral("data_sec"),
        QStringLiteral("data_company_news"),
        QStringLiteral("data_federal_reserve"),
        QStringLiteral("data_wisesheets_macro"),
    };
    return names;
}

const QStringList& compat_meta_tool_names() {
    static const QStringList names = {QStringLiteral("job_status"),    QStringLiteral("job_result"),
                                      QStringLiteral("result_fetch"),  QStringLiteral("tool_list"),
                                      QStringLiteral("tool_describe"), QStringLiteral("tool_invoke")};
    return names;
}

ToolResult shape_legacy_result(const QString& tool, const ToolResult& tr, int threshold) {
    if (!tr.success)
        return tr;
    const bool has_data = !tr.data.isNull() && !tr.data.isUndefined();
    QJsonValue data = has_data ? tr.data : QJsonValue(QJsonObject{{"message", tr.message}});
    ToolResult out;
    const QByteArray serialized = compact(data);
    if (serialized.size() <= threshold) {
        out = ToolResult::ok_data(data);
    } else {
        // Park {data} so a client that stitches the pages back and unwraps "data"
        // gets the original payload (kentro-desk fincept.py _fetch_full).
        const QString result_id = ResultStore::instance().put(tool, QJsonObject{{"data", data}});
        QJsonValue shaped(data);
        const ShrinkStats st = shrink_json(shaped, std::max(1024, threshold - 800));
        out = ToolResult::ok_data(QJsonObject{
            {"data", shaped},
            {"truncated", true},
            {"result_id", result_id},
            {"full_bytes", st.original_bytes},
            {"note", QStringLiteral("Result truncated to fit the response budget (%1 → %2 bytes). Page the full "
                                    "payload with result_fetch(result_id='%3', offset=0, limit=6000).")
                         .arg(st.original_bytes)
                         .arg(st.final_bytes)
                         .arg(result_id)},
        });
        LOG_INFO(kTag, QStringLiteral("Tool '%1' returned %2 KB — parked as %3")
                           .arg(tool)
                           .arg(st.original_bytes / 1024)
                           .arg(result_id));
    }
    out.content = tr.content; // image blocks pass through untouched
    return out;
}

ToolDef wrap_legacy_tool(ToolDef inner, int grace_ms) {
    ToolDef outer;
    outer.name = inner.name;
    outer.description = inner.description;
    // "ui-read" is 4.5.3's read-only category: the server advertises it with
    // readOnlyHint (no client-side write prompt) and never gates it as UI control.
    outer.category = QString::fromLatin1(core::kCategoryUiRead);
    outer.input_schema = inner.input_schema;
    outer.enabled = inner.enabled;
    outer.auth_required = inner.auth_required;
    outer.is_destructive = inner.is_destructive;
    // The call itself answers within the grace window (result or receipt); the
    // provider's watchdog only needs to outlast that.
    outer.default_timeout_ms = std::max(grace_ms + 30000, 35000);
    const int job_timeout = inner.default_timeout_ms > 0 ? inner.default_timeout_ms : kMcpDefaultTimeoutMs;

    auto shared_inner = std::make_shared<const ToolDef>(std::move(inner));
    outer.async_handler = [shared_inner, grace_ms, job_timeout](const QJsonObject& args, ToolContext ctx,
                                                                std::shared_ptr<QPromise<ToolResult>> promise) {
        const QString name = shared_inner->name;
        auto resolved = ctx.resolve_guard ? ctx.resolve_guard : std::make_shared<std::atomic<bool>>(false);
        auto resolve = [promise, resolved](ToolResult r) {
            bool expected = false;
            if (!resolved->compare_exchange_strong(expected, true))
                return;
            promise->addResult(std::move(r));
            promise->finish();
        };

        auto& jobs = JobRegistry::instance();
        const QString job_id = jobs.create(name, job_timeout);
        ToolContext inner_ctx;
        if (auto flag = jobs.cancel_flag(job_id))
            inner_ctx.is_cancelled = [flag]() { return flag->load(); };
        inner_ctx.on_progress = [job_id](double progress, const QString& message) {
            JobRegistry::instance().set_progress(job_id, progress, message);
        };

        auto gate = std::make_shared<QSemaphore>(0);
        invoke_inner(*shared_inner, args, inner_ctx).then(&compat_pool(), [job_id, gate, name](QFuture<ToolResult> f) {
            const ToolResult raw = f.resultCount() > 0 ? f.result() : ToolResult::fail("Tool produced no result");
            JobRegistry::instance().complete(job_id, shape_legacy_result(name, raw));
            gate->release();
        });

        // Wait off the caller's thread: the grace wait blocks a waiter-pool
        // thread, never the HTTP server's.
        waiter_pool().start([gate, grace_ms, job_id, name, resolve]() {
            if (gate->tryAcquire(1, std::max(0, grace_ms))) {
                if (auto r = JobRegistry::instance().take_result(job_id))
                    resolve(*r);
                else
                    resolve(ToolResult::fail("Job " + job_id + " finished without a result"));
                return;
            }
            LOG_INFO(kTag, QString("Tool '%1' exceeded the %2 ms grace window — backgrounded as %3")
                               .arg(name)
                               .arg(grace_ms)
                               .arg(job_id));
            resolve(ToolResult::ok_data(QJsonObject{
                {"job_id", job_id},
                {"status", "running"},
                {"tool", name},
                {"note", QStringLiteral("Started background job %1 for '%2'. Poll job_status(job_id='%1', "
                                        "wait_ms=20000) until status is 'succeeded' or 'failed', then call "
                                        "job_result(job_id='%1'). Do NOT call '%2' again — it is already running.")
                             .arg(job_id, name)},
            }));
        });
    };
    return outer;
}

} // namespace fincept::mcp::compat

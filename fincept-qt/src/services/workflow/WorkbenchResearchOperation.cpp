#include "services/workflow/WorkbenchResearchOperation.h"
#include "services/workflow/WorkbenchResearchPolicy.h"
#include "services/workflow/WorkflowExecutor.h"
#include "services/coding_agents/CodingAgentService.h"
#include "services/coding_agents/PublicResearchTools.h"
#include "mcp/server/McpHttpServer.h"
#include "services/harness/HarnessRegistry.h"

#include <QDir>
#include <QFileInfo>
#include <QPointer>
#include <QTimer>

namespace fincept::workflow {
namespace research_operation_detail {
using namespace services::coding_agents;
class Operation final : public QObject {
  public:
    Operation(WorkflowExecutor* owner, QString node, QString root, AgentKind agent, research::ValidatedPackage package,
              std::function<void(bool, QJsonValue, QString, research::ReportBinding)> callback)
        : QObject(owner), owner_(owner), node_(std::move(node)), root_(std::move(root)), agent_(agent),
          package_(std::move(package)), callback_(std::move(callback)), service_(&CodingAgentService::instance()) {
        connect(owner, &WorkflowExecutor::research_cancel_requested, this, [this]() { cancel(); });
        connect(service_, &CodingAgentService::run_finished, this, [this](const QString& id) { finished(id); });
        connect(service_, &CodingAgentService::result_file_written, this,
                [this](const QString& id, const QString& path, const QString& error) {
                    QString actual_error = error;
                    if (id == state_.run_id() && actual_error.isEmpty() &&
                        !research::is_safe_report_path(root_, directory_, path))
                        actual_error = "Research report was not saved in its unique analysis folder.";
                    if (state_.accept_saved(id, path, actual_error))
                        settle();
                });
    }
    ~Operation() override {
        if (state_.cancel() && service_)
            service_->stop_run(state_.run_id());
    }
    void start() {
        QString error;
        // Resolve the selected CLI before consuming this package's one paid-run
        // reservation. A missing executable must not force evidence recollection.
        // Upstream v4.5.2+: the harness registry's cached detection replaces cli_info().
        if (!harness::HarnessRegistry::instance().status(services::coding_agents::research_harness_id(agent_))
                 .installation) {
            reported_ = true;
            state_.cancel();
            callback_(false, {}, harness::HarnessRegistry::instance().display_name(services::coding_agents::research_harness_id(agent_)) +
                                      " CLI is unavailable. Configure it in Agent Workbench, then run this package again.", {});
            deleteLater();
            return;
        }
        error = validate_research_wrappers(QDir::homePath());
        const auto& srv = mcp::McpHttpServer::instance();
        const auto bridge_dir = QFileInfo(srv.bridge_script_path()).dir();
        if (error.isEmpty() && (srv.python_for_bridge().isEmpty() ||
            !QFileInfo::exists(bridge_dir.filePath("fincept_research_mcp.py")) ||
            !QFileInfo::exists(bridge_dir.filePath("research_valuation.py"))))
            error = "The installed scoped Fincept research bridge is incomplete. Install the tested update before collecting again.";
        if (!error.isEmpty()) {
            reported_ = true;
            state_.cancel();
            callback_(false, {}, error, {});
            deleteLater();
            return;
        }
        directory_ = research::reserve_analysis_directory(package_, &error);
        if (directory_.isEmpty()) {
            reported_ = true;
            state_.cancel();
            callback_(false, {}, error, {});
            deleteLater();
            return;
        }
        // Signals may fire synchronously if a CLI cannot launch. Bind the returned
        // ID, then inspect its current status to cover that race without restarting.
        const QString id = service_->start_run(research::make_run_request(package_, directory_, agent_), &error);
        if (!state_.bind(id)) {
            reported_ = true;
            if (!id.isEmpty())
                service_->stop_run(id);
            state_.cancel();
            callback_(false, {}, error.isEmpty() ? "Research could not be queued; no retry was attempted." : error, {});
            deleteLater();
            return;
        }
        emit owner_->node_progress(node_, harness::HarnessRegistry::instance().display_name(services::coding_agents::research_harness_id(agent_)) + " company research started: " + id +
                                          ". Waiting for this run and its saved report.");
        finished(id);
        QTimer::singleShot(45 * 60 * 1000, this, [this]() {
            if (!state_.complete()) {
                const QString id = state_.run_id();
                const QString error = "Research exceeded 45 minutes and was stopped. No retry was started.";
                state_.accept_finished(id, false, error);
                state_.accept_saved(id, {}, error);
                service_->stop_run(id);
                settle();
            }
        });
    }
  private:
    void finished(const QString& id) {
        if (id != state_.run_id() || !service_)
            return;
        const auto* run = service_->find_run(id);
        if (!run || !is_terminal_status(run->status))
            return;
        if (state_.accept_finished(id, run->status == RunStatus::Succeeded, run->error)) {
            if (run->status == RunStatus::Succeeded)
                emit owner_->node_progress(node_, "Research finished; waiting for the report to be saved. Run: " + id);
            settle();
        }
    }
    void cancel() {
        if (state_.cancel() && service_)
            service_->stop_run(state_.run_id());
        settle();
    }
    void settle() {
        if (!state_.complete() || reported_)
            return;
        reported_ = true;
        QJsonObject output{{"record_kind", "workbench_research_result"}, {"ticker", package_.ticker},
                           {"request_id", package_.request_id}, {"run_id", state_.run_id()},
                           {"agent", services::coding_agents::research_harness_id(agent_)},
                           {"research_tool_profile", QString::fromLatin1(research::kResearchToolProfile)},
                           {"evidence_sha256", package_.evidence_sha256}, {"analysis_dir", directory_},
                           {"report_path", state_.report_path()}, {"research_recommendation_completed", state_.success()},
                           {"status", state_.success() ? "completed" : "failed"},
                           {"response", state_.success() ? package_.ticker + " research report saved: " + state_.report_path()
                                                         : state_.error()}};
        const research::ReportBinding binding = state_.success()
            ? research::ReportBinding{root_, directory_, state_.report_path()} : research::ReportBinding{};
        callback_(state_.success(), output, state_.error(), binding);
        deleteLater();
    }
    QPointer<WorkflowExecutor> owner_;
    QString node_, root_, directory_;
    AgentKind agent_;
    research::ValidatedPackage package_;
    std::function<void(bool, QJsonValue, QString, research::ReportBinding)> callback_;
    QPointer<CodingAgentService> service_;
    research::ChildRunState state_;
    bool reported_ = false;
};
} // namespace research_operation_detail

void execute_workbench_research(WorkflowExecutor* owner, const QString& node, const QString& root,
                               services::coding_agents::AgentKind agent,
                               const QVector<QJsonValue>& inputs,
                               std::function<void(bool, QJsonValue, QString, research::ReportBinding)> callback) {
    if (inputs.size() != 1 || !inputs.first().isObject()) {
        callback(false, {}, "Workbench Research needs exactly one completed collection_result object.", {});
        return;
    }
    const auto result = research::validate_package(root, inputs.first().toObject());
    if (!result.ok()) {
        callback(false, {}, result.error, {});
        return;
    }
    auto* operation = new research_operation_detail::Operation(owner, node, root, agent, result.package, std::move(callback));
    operation->start();
}
} // namespace fincept::workflow

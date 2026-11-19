#include "services/workflow/CouncilResearchService.h"

#include "python/PythonRunner.h"
#include "services/workflow/WorkflowExecutor.h"

#include <QCoreApplication>
#include <QDateTime>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QJsonDocument>
#include <QPointer>
#include <QProcess>
#include <QRegularExpression>
#include <QSettings>
#include <QTimer>

#include <algorithm>
#include <memory>

namespace fincept::workflow {
namespace council_service_detail {
constexpr auto kSettingsKey = "council_research/handoffs_v1";
QJsonObject receipt(const QJsonObject& request, const QString& state, const QString& message) {
    return {{"schema_version", 1},
            {"ok", false},
            {"state", state},
            {"completed", false},
            {"request_id", request.value("request_id")},
            {"ticker", request.value("ticker")},
            {"analysis_dir", request.value("analysis_dir")},
            {"backend", "external_council"},
            {"report_path", ""},
            {"message", message}};
}
bool structurally_valid_request(const QJsonObject& r) {
    const QString root = r.value("research_root").toString();
    const QString package = r.value("package_dir").toString();
    const QString directory = r.value("analysis_dir").toString();
    const QString ticker = r.value("ticker").toString();
    const QString request = r.value("request_id").toString();
    const QUuid id(request);
    const QString analysis_name = QFileInfo(directory).fileName();
    const QUuid analysis_id(analysis_name.mid(9));
    if (r.value("schema_version").toInt() != 1 || id.isNull() || id.toString(QUuid::WithoutBraces) != request ||
        !QRegularExpression("^[A-Z][A-Z0-9.\\-]{0,14}$").match(ticker).hasMatch() || !QDir::isAbsolutePath(root) ||
        QDir::cleanPath(root) != root || QFileInfo(package).dir().absolutePath() != root ||
        !QRegularExpression("^" + QRegularExpression::escape(ticker) + "-[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}$")
             .match(QFileInfo(package).fileName())
             .hasMatch() ||
        QFileInfo(directory).dir().absolutePath() != package || analysis_id.isNull() ||
        analysis_name != "analysis-" + analysis_id.toString(QUuid::WithoutBraces))
        return false;
    const QHash<QString, QString> files{{"evidence", "Company-Evidence.json"},
                                        {"prompt", "WORKBENCH-PROMPT.txt"},
                                        {"manifest", "Package-Manifest.json"}};
    for (auto it = files.cbegin(); it != files.cend(); ++it)
        if (r.value(it.key() + "_path").toString() != package + '/' + it.value() ||
            !QRegularExpression("^[a-f0-9]{64}$").match(r.value(it.key() + "_sha256").toString()).hasMatch())
            return false;
    return r.value("synthesis_policy") == "reuse_only" || r.value("synthesis_policy") == "deep_once";
}
} // namespace council_service_detail

CouncilResearchService& CouncilResearchService::instance() {
    static auto* service = new CouncilResearchService;
    return *service;
}
CouncilResearchService::CouncilResearchService() : QObject(QCoreApplication::instance()) {
    const QByteArray bytes = QSettings().value(council_service_detail::kSettingsKey).toByteArray();
    const auto array =
        bytes.size() <= qsizetype{4} * 1024 * 1024 ? QJsonDocument::fromJson(bytes).array() : QJsonArray{};
    for (const auto& value : array) {
        auto record = value.toObject();
        const auto request = record.value("request").toObject();
        if (!council_service_detail::structurally_valid_request(request))
            continue;
        const QString directory = request.value("analysis_dir").toString();
        // Stored status is a UI cache, not completion authority. Reopen observes
        // the existing handoff; it never calls start or invents a launch identity.
        record.insert("response",
                      council_service_detail::receipt(
                          request, "observation_unknown",
                          "Reopened an existing Council handoff. Refresh to reconcile its recorded external run."));
        records_.insert(directory, record);
    }
    auto* observation = new QTimer(this);
    observation->setInterval(30000);
    connect(observation, &QTimer::timeout, this, [this] { background_refresh(); });
    observation->start();
    QTimer::singleShot(0, this, [this] { background_refresh(); });
}
QString CouncilResearchService::availability_error() const {
    const auto& runner = python::PythonRunner::instance();
    if (!runner.is_available() || runner.python_path().isEmpty())
        return "Fincept's Python runtime is unavailable; no Council was launched.";
    if (!QFileInfo(QDir(runner.scripts_dir()).filePath("council_handoff.py")).isFile())
        return "The installed Full Council helper is missing. Install the tested update; no Council was launched.";
    return {};
}
QJsonArray CouncilResearchService::handoffs() const {
    QList<QJsonObject> values = records_.values();
    std::sort(values.begin(), values.end(), [](const auto& a, const auto& b) {
        return a.value("created_at").toString() > b.value("created_at").toString();
    });
    QJsonArray result;
    for (const auto& value : values)
        result.append(value);
    return result;
}
QJsonObject CouncilResearchService::handoff(const QString& directory) const {
    return records_.value(directory);
}
bool CouncilResearchService::persist() {
    QSettings settings;
    settings.setValue(council_service_detail::kSettingsKey, QJsonDocument(handoffs()).toJson(QJsonDocument::Compact));
    settings.sync();
    return settings.status() == QSettings::NoError;
}
void CouncilResearchService::update(const QString& directory, const QJsonObject& response) {
    auto it = records_.find(directory);
    if (it == records_.end())
        return;
    it->insert("response", response);
    it->remove("action_message");
    it->insert("updated_at", QDateTime::currentDateTimeUtc().toString(Qt::ISODateWithMs));
    if (!persist()) {
        auto altered = response;
        altered.insert(
            "message",
            response.value("message").toString() +
                " Fincept could not save its history index; the handoff receipt remains in the analysis folder.");
        it->insert("response", altered);
    }
    emit handoff_changed(directory);
}
bool CouncilResearchService::start(const QJsonObject& request, Callback callback, QString* error) {
    if (error)
        error->clear();
    auto fail = [&](const QString& message) {
        if (error)
            *error = message;
        return false;
    };
    const QString availability = availability_error();
    if (!availability.isEmpty())
        return fail(availability);
    const QString directory = request.value("analysis_dir").toString();
    if (!council_service_detail::structurally_valid_request(request) || records_.contains(directory))
        return fail(
            "Council request is invalid or already tracked. Refresh the existing handoff instead of launching again.");
    if (QFileInfo(directory).canonicalFilePath() != directory || QFileInfo(directory).isSymLink())
        return fail("Council analysis folder is not the reserved regular folder.");
    QFile file(directory + "/Council-Request.json");
    const QByteArray bytes = QJsonDocument(request).toJson(QJsonDocument::Indented);
    if (!file.open(QIODevice::WriteOnly | QIODevice::NewOnly) || file.write(bytes) != bytes.size() || !file.flush())
        return fail("Cannot save an exclusive Council request. No automatic retry was attempted.");
    file.close();
    const auto initial = council_service_detail::receipt(
        request, "launch_pending",
        "Starting the external Full Council in Orca. Research is not complete. Fincept Stop only stops waiting here.");
    const QString now = QDateTime::currentDateTimeUtc().toString(Qt::ISODateWithMs);
    records_.insert(directory, {{"request", request}, {"response", initial}, {"created_at", now}, {"updated_at", now}});
    if (!persist()) {
        records_.remove(directory);
        return fail("Cannot save the Council history index. The reserved request was kept; no Council was launched.");
    }
    emit handoff_changed(directory);
    invoke_helper(directory, "start", std::move(callback));
    return true;
}
void CouncilResearchService::refresh(const QString& directory, Callback callback) {
    if (!records_.contains(directory))
        return;
    if (busy_.contains(directory)) {
        if (callback)
            callback(council_service_detail::receipt(
                records_.value(directory).value("request").toObject(), "observation_unknown",
                "A Council check is already in progress. Wait for it to finish before opening the report."));
        return;
    }
    invoke_helper(directory, "status", std::move(callback));
}
void CouncilResearchService::open_in_orca(const QString& directory) {
    if (!records_.contains(directory) || busy_.contains(directory))
        return;
    invoke_helper(directory, "open", {});
}
void CouncilResearchService::invoke_helper(const QString& directory, const QString& command, Callback callback) {
    if (busy_.contains(directory) || !records_.contains(directory))
        return;
    busy_.insert(directory);
    pending_.enqueue({directory, command, std::move(callback)});
    emit handoff_changed(directory);
    start_next_helper();
}
void CouncilResearchService::start_next_helper() {
    if (helper_running_ || pending_.isEmpty())
        return;
    auto next = pending_.dequeue();
    helper_running_ = true;
    run_helper(next.directory, next.command, std::move(next.callback));
}
void CouncilResearchService::background_refresh() {
    // Status only: never call start on reopen/observation failure. Use one helper
    // at a time, with round-robin fairness across unfinished exact handoffs.
    if (helper_running_ || !pending_.isEmpty())
        return;
    const auto history = handoffs();
    if (history.isEmpty())
        return;
    for (int offset = 0; offset < history.size(); ++offset) {
        const int index = (observation_cursor_ + offset) % history.size();
        const auto record = history.at(index).toObject();
        const auto response = record.value("response").toObject();
        const QString state = response.value("state").toString();
        if (state == "failed" || state == "partial" ||
            (state == "completed" && !response.value("cleanup_pending").toBool()))
            continue;
        const QString directory = record.value("request").toObject().value("analysis_dir").toString();
        observation_cursor_ = (index + 1) % history.size();
        refresh(directory);
        return;
    }
}
void CouncilResearchService::run_helper(const QString& directory, const QString& command, Callback callback) {
    const QJsonObject request = records_.value(directory).value("request").toObject();
    const QString availability = availability_error();
    if (!availability.isEmpty()) {
        busy_.remove(directory);
        helper_running_ = false;
        if (command == "open") {
            records_[directory].insert("action_message", availability);
            persist();
            emit handoff_changed(directory);
        } else {
            const auto result = council_service_detail::receipt(request, "observation_unknown", availability);
            update(directory, result);
            if (callback)
                callback(result);
        }
        QTimer::singleShot(0, this, [this] { start_next_helper(); });
        return;
    }
    auto& runner = python::PythonRunner::instance();
    auto* process = new QProcess(this);
    auto environment = runner.build_python_env();
    // The detached helper must not accidentally inherit this app's caller/chat.
    for (const auto& key : environment.keys())
        if (key.startsWith("ORCA_") || key == "CLAUDECODE" || key == "CLAUDE_CODE_ENTRYPOINT" ||
            key == "CODEX_THREAD_ID" || key == "CODEX_SESSION_ID")
            environment.remove(key);
    process->setProcessEnvironment(environment);
    process->setWorkingDirectory(directory);
    process->setProgram(runner.python_path());
    QStringList args{QDir(runner.scripts_dir()).filePath("council_handoff.py"), command};
    args << (command == "start" ? "--request-file" : "--handoff")
         << (command == "start" ? directory + "/Council-Request.json" : directory);
    process->setArguments(args);
    struct Capture {
        QByteArray out;
        QByteArray err;
        bool settled = false;
        bool timeout = false;
        bool overflow = false;
    };
    auto capture = std::make_shared<Capture>();
    auto* timer = new QTimer(process);
    timer->setSingleShot(true);
    connect(process, &QProcess::readyReadStandardOutput, this, [process, capture] {
        const auto bytes = process->readAllStandardOutput();
        if (capture->out.size() + bytes.size() > qsizetype{1} * 1024 * 1024) {
            capture->overflow = true;
            process->kill();
        } else
            capture->out += bytes;
    });
    connect(process, &QProcess::readyReadStandardError, this,
            [process, capture] { capture->err += process->readAllStandardError().left(65536 - capture->err.size()); });
    auto finish = [this, process, timer, capture, request, directory, command, callback](int exit_code) {
        if (capture->settled)
            return;
        capture->settled = true;
        timer->stop();
        capture->out += process->readAllStandardOutput();
        QString error;
        QJsonObject response;
        if (!capture->timeout && !capture->overflow && capture->out.size() <= qsizetype{1} * 1024 * 1024)
            response = QJsonDocument::fromJson(capture->out).object();
        if (response.isEmpty() || !research::validate_council_response(request, response, &error)) {
            if (error.isEmpty())
                error = capture->timeout ? "Council helper timed out."
                        : capture->overflow
                            ? "Council helper response exceeded its limit."
                            : "Council helper returned no valid receipt (exit " + QString::number(exit_code) + ").";
            response = council_service_detail::receipt(
                request, command == "start" ? "start_unknown" : "observation_unknown",
                error +
                    " External work may still be running. Refresh this handoff; no duplicate launch was attempted.");
        }
        busy_.remove(directory);
        helper_running_ = false;
        if (command == "open") {
            // Navigation failure says nothing about the research outcome. Keep
            // the last validated lifecycle/report and surface only this action.
            const bool opened = response.value("action_ok").toBool(false);
            records_[directory].insert(
                "action_message",
                opened ? "Opened the owned Council terminal in Orca."
                       : response.value("action_message").toString(response.value("message").toString()));
            auto cached = records_[directory].value("response").toObject();
            cached.insert("can_open", response.value("can_open").toBool(false));
            records_[directory].insert("response", cached);
            persist();
            emit handoff_changed(directory);
        } else {
            update(directory, response);
        }
        if (callback)
            callback(response);
        process->deleteLater();
        QTimer::singleShot(0, this, [this] { start_next_helper(); });
    };
    connect(process, &QProcess::finished, this, [finish](int code, QProcess::ExitStatus) { finish(code); });
    connect(process, &QProcess::errorOccurred, this, [finish](QProcess::ProcessError error) {
        if (error == QProcess::FailedToStart)
            finish(-1);
    });
    connect(timer, &QTimer::timeout, this, [process, capture] {
        capture->timeout = true;
        process->kill();
    });
    timer->start(command == "start" ? 120000 : command == "status" ? 150000 : 25000);
    process->start();
}

namespace council_service_detail {
class HandoffOperation final : public QObject {
  public:
    HandoffOperation(WorkflowExecutor* owner, QString node, QString root, research::ValidatedPackage package,
                     std::function<void(bool, QJsonValue, QString, research::ReportBinding)> callback)
        : QObject(owner),
          owner_(owner),
          node_(std::move(node)),
          root_(std::move(root)),
          package_(std::move(package)),
          callback_(std::move(callback)) {
        connect(owner, &WorkflowExecutor::research_cancel_requested, this, [this] {
            settle(receipt(research::council_request(package_, root_, directory_), "observation_unknown",
                           "Stopped waiting in Fincept. The external Council launch or research may still be running; "
                           "open COUNCIL RUNS to check it."));
        });
    }
    void start() {
        auto& service = CouncilResearchService::instance();
        QString error = service.availability_error();
        if (!error.isEmpty()) {
            fail(error);
            return;
        }
        directory_ = research::reserve_analysis_directory(package_, &error);
        if (directory_.isEmpty()) {
            fail(error);
            return;
        }
        QPointer<HandoffOperation> self(this);
        if (!service.start(
                research::council_request(package_, root_, directory_),
                [self](const QJsonObject& response) {
                    if (self)
                        self->settle(response);
                },
                &error)) {
            fail(error);
            return;
        }
        emit owner_->node_progress(node_, "Full Council launch requested. It runs externally in Orca; Fincept Stop "
                                          "only stops waiting. Progress and reports: COUNCIL RUNS.");
    }

  private:
    void fail(const QString& error) {
        if (reported_)
            return;
        reported_ = true;
        callback_(false, {}, error, {});
        deleteLater();
    }
    void settle(const QJsonObject& response) {
        if (reported_)
            return;
        reported_ = true;
        const QString state = response.value("state").toString();
        const bool completed = response.value("completed").toBool();
        const bool accepted =
            response.value("ok").toBool() && (state == "launch_pending" || state == "handoff_accepted" ||
                                              state == "externally_running" || state == "validating" || completed);
        QJsonObject output = response;
        output.insert("record_kind", "external_council_handoff");
        output.insert("research_recommendation_completed", completed);
        output.insert(
            "response",
            completed ? "Full Council report validated and saved. Open COUNCIL RUNS for the report and member reviews."
                      : "Full Council is external: " + response.value("message").toString() +
                            " Open COUNCIL RUNS for progress and reports. Fincept Stop or quit does not stop its "
                            "external agents.");
        const research::ReportBinding binding =
            completed ? research::ReportBinding{root_, directory_, response.value("report_path").toString()}
                      : research::ReportBinding{};
        callback_(accepted, output, accepted ? QString() : output.value("response").toString(), binding);
        deleteLater();
    }
    QPointer<WorkflowExecutor> owner_;
    QString node_, root_, directory_;
    research::ValidatedPackage package_;
    std::function<void(bool, QJsonValue, QString, research::ReportBinding)> callback_;
    bool reported_ = false;
};
} // namespace council_service_detail
void execute_council_research(WorkflowExecutor* owner, const QString& node, const QString& root,
                              const QVector<QJsonValue>& inputs,
                              std::function<void(bool, QJsonValue, QString, research::ReportBinding)> callback) {
    if (inputs.size() != 1 || !inputs.first().isObject()) {
        callback(false, {}, "Full Council needs exactly one completed collection_result object.", {});
        return;
    }
    const auto result = research::validate_package(root, inputs.first().toObject());
    if (!result.ok()) {
        callback(false, {}, result.error, {});
        return;
    }
    (new council_service_detail::HandoffOperation(owner, node, root, result.package, std::move(callback)))->start();
}
} // namespace fincept::workflow

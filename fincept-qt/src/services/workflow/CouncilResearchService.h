#pragma once
#include "services/workflow/WorkbenchResearchPolicy.h"

#include <QJsonArray>
#include <QObject>
#include <QQueue>
#include <QSet>

#include <functional>

namespace fincept::workflow {
class WorkflowExecutor;
// A persistent index of external handoffs. It never impersonates a native
// CodingAgentService run and never stops the external council's processes.
class CouncilResearchService : public QObject {
    Q_OBJECT
  public:
    using Callback = std::function<void(const QJsonObject&)>;
    static CouncilResearchService& instance();
    QString availability_error() const;
    QJsonArray handoffs() const;
    QJsonObject handoff(const QString& directory) const;
    bool is_busy(const QString& directory) const { return busy_.contains(directory); }
    bool start(const QJsonObject& request, Callback callback, QString* error);
    void refresh(const QString& directory, Callback callback = {});
    void open_in_orca(const QString& directory);
  signals:
    void handoff_changed(const QString& directory);

  private:
    CouncilResearchService();
    bool persist();
    void invoke_helper(const QString& directory, const QString& command, Callback callback);
    void update(const QString& directory, const QJsonObject& response);
    void start_next_helper();
    void run_helper(const QString& directory, const QString& command, Callback callback);
    void background_refresh();
    struct PendingCommand {
        QString directory, command;
        Callback callback;
    };
    QQueue<PendingCommand> pending_;
    bool helper_running_ = false;
    int observation_cursor_ = 0;
    QHash<QString, QJsonObject> records_;
    QSet<QString> busy_;
};
void execute_council_research(WorkflowExecutor* owner, const QString& node_id, const QString& root,
                              const QVector<QJsonValue>& inputs,
                              std::function<void(bool, QJsonValue, QString, research::ReportBinding)> callback);
} // namespace fincept::workflow

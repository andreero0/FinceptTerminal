#pragma once
#include "services/workflow/WorkbenchResearchPolicy.h"
#include <QJsonValue>
#include <QVector>
#include <functional>

namespace fincept::workflow {
class WorkflowExecutor;
// Internal native entry point, called only after the executor's local-UI grant check.
void execute_workbench_research(WorkflowExecutor* owner, const QString& node_id, const QString& research_root,
                               services::coding_agents::AgentKind agent,
                               const QVector<QJsonValue>& inputs,
                               std::function<void(bool, QJsonValue, QString, research::ReportBinding)> callback);
} // namespace fincept::workflow

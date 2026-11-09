#pragma once

#include "services/coding_agents/CodingAgentTypes.h"
#include <QHash>
#include <QJsonObject>
#include <QString>
#include <QUuid>
#include <QUrl>

namespace fincept::workflow::research {

inline constexpr const char* kNodeType = "agent.workbench_research";
// Native-only provenance, never reconstructed from workflow/source JSON.
struct ReportBinding {
    QString research_root, analysis_dir, report_path;
};
bool is_safe_report_path(const QString& root, const QString& analysis_dir, const QString& report_path);
bool is_public_citation(const QUrl& url);

struct ValidatedPackage {
    QString request_id, ticker, package_dir, evidence_path, prompt_path, manifest_path;
    QString evidence_sha256, prompt_sha256, manifest_sha256, prompt;
};
struct ValidationResult {
    ValidatedPackage package;
    QString error;
    bool ok() const { return error.isEmpty(); }
};
// These functions do not read CURRENT: the input is one immutable, hash-pinned snapshot.
ValidationResult validate_package(const QString& research_root, const QJsonObject& collection_result);
bool permits_node(const QHash<QString, QString>& granted_roots, int depth, const QString& node_id,
                  const QString& configured_root);
QString analysis_directory(const ValidatedPackage& package, const QUuid& analysis_id);
// A durable, exclusive reservation makes replay/retry of this package fail closed.
QString reserve_analysis_directory(const ValidatedPackage& package, QString* error);
services::coding_agents::RunRequest make_run_request(const ValidatedPackage& package, const QString& analysis_dir);

// Small lifecycle state shared by production and no-model tests. Only the bound
// child can settle this node; model success alone is not report success.
class ChildRunState {
  public:
    bool bind(const QString& id);
    bool accept_finished(const QString& id, bool succeeded, const QString& error = {});
    bool accept_saved(const QString& id, const QString& path, const QString& error = {});
    bool cancel(); // true only when this transition owns a child to stop
    bool complete() const { return complete_; }
    bool success() const { return complete_ && succeeded_ && saved_ && error_.isEmpty(); }
    const QString& run_id() const { return run_id_; }
    const QString& report_path() const { return report_path_; }
    const QString& error() const { return error_; }
  private:
    QString run_id_, report_path_, error_;
    bool finished_ = false, succeeded_ = false, saved_ = false, complete_ = false;
};
} // namespace fincept::workflow::research

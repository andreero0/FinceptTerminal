// Existing runs retain their prior profile; only newly confirmed research runs opt in.
#include "storage/sqlite/migrations/MigrationRunner.h"
#include <QSqlError>
#include <QSqlQuery>
#include <QVariant>
namespace fincept {
namespace {
Result<void> apply_v054(QSqlDatabase& db) {
    QSqlQuery q(db);
    if (!q.exec("PRAGMA table_info(coding_agent_runs)"))
        return Result<void>::err(q.lastError().text().toStdString());
    while (q.next())
        if (q.value(1).toString() == QStringLiteral("research_tool_profile")) return Result<void>::ok();
    if (!q.exec("ALTER TABLE coding_agent_runs ADD COLUMN research_tool_profile TEXT NOT NULL DEFAULT ''"))
        return Result<void>::err(q.lastError().text().toStdString());
    return Result<void>::ok();
}
}
void register_migration_v054() {
    static bool done = false;
    if (done) return;
    done = true;
    MigrationRunner::register_migration({54, "research_tool_profile", apply_v054});
}
} // namespace fincept

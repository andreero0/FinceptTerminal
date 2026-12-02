// v067_research_tool_profile — research tool profile per coding-agent run.
//
// Existing runs retain their prior profile; only newly confirmed research runs opt in.
// This migration first shipped as v054 on the research build; upstream v4.5.3 took 54
// for watchlist_v2, so it now runs as 67. It checks for the column first, so a database
// that already has it (the old research v054) is left unchanged.
#include "storage/sqlite/migrations/MigrationRunner.h"
#include <QSqlError>
#include <QSqlQuery>
#include <QVariant>
namespace fincept {
namespace {
Result<void> apply_v067(QSqlDatabase& db) {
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
void register_migration_v067() {
    static bool done = false;
    if (done) return;
    done = true;
    MigrationRunner::register_migration({67, "research_tool_profile", apply_v067});
}
} // namespace fincept

// Public-company research policy tests. All fixtures are synthetic local files;
// no CLI, provider account, network, application singleton or database is used.
#include "services/workflow/WorkbenchResearchPolicy.h"
#include "services/coding_agents/CodingAgentTypes.h"

#include <QCryptographicHash>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QTemporaryDir>
#include <QTest>
#include <QUuid>
#include <QUrl>

namespace research = fincept::workflow::research;
namespace ca = fincept::services::coding_agents;

namespace {
QString sha256(const QByteArray& bytes) {
    return QString::fromLatin1(QCryptographicHash::hash(bytes, QCryptographicHash::Sha256).toHex());
}
bool write_bytes(const QString& path, const QByteArray& bytes) {
    QFile file(path);
    return file.open(QIODevice::WriteOnly | QIODevice::Truncate) && file.write(bytes) == bytes.size();
}
QByteArray json_bytes(const QJsonObject& value) {
    return QJsonDocument(value).toJson(QJsonDocument::Indented);
}

// Canonicalize the temporary directory because macOS's /var alias is itself a
// symlink. A valid fixture must not inadvertently exercise the escape case.
struct PackageFixture {
    QTemporaryDir temporary;
    QString root;
    QString package_dir;
    QString request_id = QStringLiteral("a292331c-1be0-4b22-aefe-188c5e300650");
    QString ticker = QStringLiteral("MU");
    QString package_id = QStringLiteral("MU-20261109T120000Z-1234abcd");
    QJsonObject evidence;
    QJsonObject manifest;
    QJsonObject collection;
    QByteArray prompt = "Research the bound public-company evidence. No account actions.\n";
    bool valid = false;

    PackageFixture() {
        if (!temporary.isValid())
            return;
        root = QFileInfo(temporary.path()).canonicalFilePath() + QStringLiteral("/company-research-runs");
        package_dir = root + QLatin1Char('/') + package_id;
        if (!QDir().mkpath(package_dir))
            return;
        const QJsonArray coverage{QJsonObject{{"source_id", "S01"}, {"status", "returned"}}};
        evidence = QJsonObject{
            {"config", QJsonObject{{"ticker", ticker}, {"request_id", request_id}}},
            {"assembled_at", "2026-11-09T12:00:00Z"},
            {"sources", QJsonArray{QJsonObject{{"source_id", "S01"}, {"status", "returned"},
                {"data", QJsonObject{{"symbol", ticker}, {"longName", "Synthetic Company"},
                                     {"quoteType", "EQUITY"}, {"currency", "USD"}}}}}}};
        manifest = QJsonObject{
            {"schema_version", 1}, {"status", "evidence_collected_only"}, {"handoff_status", "ready"},
            {"request_id", request_id}, {"ticker", ticker}, {"package_id", package_id},
            {"package_dir", package_dir}, {"package_created_utc", "2026-11-09T12:00:00Z"},
            {"evidence_as_of_utc", "2026-11-09T12:00:00Z"},
            {"evidence_path", package_dir + "/Company-Evidence.json"},
            {"prompt_path", package_dir + "/WORKBENCH-PROMPT.txt"},
            {"source_coverage", coverage}, {"usable_source_count", 1},
            {"identity_conflicts", QJsonArray{}}, {"ai_run_started", false},
            {"research_recommendation_completed", false}};
        collection = manifest;
        collection.insert("workdir", root);
        collection.insert("current_request_published", true);
        collection.insert("manifest_path", package_dir + "/Package-Manifest.json");
        valid = publish();
    }

    // Re-sign deliberately changed test data so semantic-validation tests cannot
    // pass merely because an unrelated digest comparison rejected the fixture.
    bool publish() {
        const QByteArray raw_evidence = json_bytes(evidence);
        const QString evidence_hash = sha256(raw_evidence);
        const QString prompt_hash = sha256(prompt);
        manifest.insert("evidence_sha256", evidence_hash);
        manifest.insert("prompt_sha256", prompt_hash);
        collection.insert("evidence_sha256", evidence_hash);
        collection.insert("prompt_sha256", prompt_hash);
        const QByteArray raw_manifest = json_bytes(manifest);
        collection.insert("manifest_sha256", sha256(raw_manifest));
        return write_bytes(package_dir + "/Company-Evidence.json", raw_evidence) &&
               write_bytes(package_dir + "/WORKBENCH-PROMPT.txt", prompt) &&
               write_bytes(package_dir + "/Package-Manifest.json", raw_manifest);
    }
};
} // namespace

class TstWorkbenchResearch : public QObject {
    Q_OBJECT
  private slots:
    void accepts_a_complete_pinned_package();
    void ignores_a_later_current_pointer();
    void rejects_missing_or_corrupt_artifacts_data();
    void rejects_missing_or_corrupt_artifacts();
    void rejects_re_signed_semantic_mismatches_data();
    void rejects_re_signed_semantic_mismatches();
    void rejects_paths_outside_the_approved_root();
    void rejects_symlinked_evidence();
    void rejects_symlinked_package();
    void rejects_unapproved_and_nested_nodes();
    void keeps_legacy_codex_and_accepts_supported_agents();
    void rejects_unknown_or_dynamic_agents_data();
    void rejects_unknown_or_dynamic_agents();
    void binds_confirmation_to_the_selected_agent();
    void run_choice_changes_only_the_execution_copy_data();
    void run_choice_changes_only_the_execution_copy();
    void rejects_incomplete_or_mismatched_run_choices_data();
    void rejects_incomplete_or_mismatched_run_choices();
    void partial_execution_grants_only_scheduled_research();
    void constructs_read_only_requests_from_trusted_selection_data();
    void constructs_read_only_requests_from_trusted_selection();
    void council_backend_defaults_and_grants();
    void council_backend_rejects_dynamic_and_invalid_values();
    void council_selection_preserves_native_default();
    void council_request_restricts_paid_synthesis_data();
    void council_request_restricts_paid_synthesis();
    void council_receipts_fail_closed_data();
    void council_receipts_fail_closed();
    void council_completed_receipt_requires_safe_artifacts_data();
    void council_completed_receipt_requires_safe_artifacts();
    void analysis_directories_preserve_previous_runs();
    void rejects_signed_invalid_or_oversized_briefs_data();
    void rejects_signed_invalid_or_oversized_briefs();
    void reserves_a_package_only_once();
    void reservation_failure_prevents_start();
    void binds_only_one_exact_child();
    void model_success_waits_for_report_persistence();
    void persistence_can_arrive_before_finished();
    void persistence_failure_cannot_become_success();
    void failed_model_cannot_become_success();
    void cancellation_is_owned_and_idempotent();
    void allows_only_public_web_citations_data();
    void allows_only_public_web_citations();
    void accepts_only_the_exact_native_report();
    void rejects_report_path_escapes_data();
    void rejects_report_path_escapes();
};

void TstWorkbenchResearch::accepts_a_complete_pinned_package() {
    PackageFixture f;
    QVERIFY(f.valid);
    const auto result = research::validate_package(f.root, f.collection);
    QVERIFY2(result.ok(), qPrintable(result.error));
    QCOMPARE(result.package.ticker, f.ticker);
    QCOMPARE(result.package.request_id, f.request_id);
    QCOMPARE(result.package.package_dir, f.package_dir);
    QCOMPARE(result.package.evidence_sha256, f.collection.value("evidence_sha256").toString());
    QCOMPARE(result.package.prompt, QString::fromUtf8(f.prompt));
}

void TstWorkbenchResearch::ignores_a_later_current_pointer() {
    PackageFixture f;
    QVERIFY(f.valid);
    // The approved node receives an immutable package payload. Changing a
    // convenience pointer must never redirect that run to another company.
    QVERIFY(write_bytes(f.root + "/CURRENT-RESEARCH.json", QByteArray("{\"ticker\":\"ENB\",\"status\":\"collecting\"}")));
    const auto result = research::validate_package(f.root, f.collection);
    QVERIFY2(result.ok(), qPrintable(result.error));
    QCOMPARE(result.package.ticker, QStringLiteral("MU"));
    QCOMPARE(result.package.request_id, f.request_id);
}

void TstWorkbenchResearch::rejects_missing_or_corrupt_artifacts_data() {
    QTest::addColumn<QString>("kind");
    for (const QString& kind : {QStringLiteral("evidence"), QStringLiteral("prompt"), QStringLiteral("manifest")}) {
        QTest::newRow(qPrintable(kind + "-missing")) << kind + "-missing";
        QTest::newRow(qPrintable(kind + "-tampered")) << kind + "-tampered";
        QTest::newRow(qPrintable(kind + "-missing-hash")) << kind + "-missing-hash";
    }
}
void TstWorkbenchResearch::rejects_missing_or_corrupt_artifacts() {
    QFETCH(QString, kind);
    PackageFixture f;
    QVERIFY(f.valid);
    const QString artifact = kind.section('-', 0, 0);
    const QString path = f.collection.value(artifact + "_path").toString();
    if (kind.endsWith("-missing-hash")) {
        f.collection.remove(artifact + "_sha256");
    } else if (kind.endsWith("-missing")) {
        QVERIFY(QFile::remove(path));
    } else {
        QVERIFY(write_bytes(path, QByteArray("tampered after collection")));
    }
    const auto result = research::validate_package(f.root, f.collection);
    QVERIFY2(!result.ok(), qPrintable(kind));
    QVERIFY(!result.error.isEmpty());
}

void TstWorkbenchResearch::rejects_re_signed_semantic_mismatches_data() {
    QTest::addColumn<QString>("mutation");
    for (const char* name : {"manifest-ticker", "manifest-request", "manifest-schema", "blocked-manifest",
                            "blocked-collection", "superseded-collection", "evidence-ticker", "evidence-request",
                            "source-ticker", "nested-source-ticker", "identity-conflict", "all-sources-failed",
                            "malformed-request", "wrong-package-name", "relative-evidence-path"})
        QTest::newRow(name) << QString::fromLatin1(name);
}
void TstWorkbenchResearch::rejects_re_signed_semantic_mismatches() {
    QFETCH(QString, mutation);
    PackageFixture f;
    QVERIFY(f.valid);
    if (mutation == "manifest-ticker") f.manifest.insert("ticker", "ENB");
    else if (mutation == "manifest-request") f.manifest.insert("request_id", QUuid::createUuid().toString(QUuid::WithoutBraces));
    else if (mutation == "manifest-schema") f.manifest.insert("schema_version", 2);
    else if (mutation == "blocked-manifest") f.manifest.insert("handoff_status", "blocked");
    else if (mutation == "blocked-collection") f.collection.insert("handoff_status", "blocked");
    else if (mutation == "superseded-collection") f.collection.insert("handoff_status", "superseded");
    else if (mutation == "evidence-ticker" || mutation == "evidence-request") {
        QJsonObject config = f.evidence.value("config").toObject();
        config.insert(mutation == "evidence-ticker" ? "ticker" : "request_id",
                      mutation == "evidence-ticker" ? "ENB" : "b292331c-1be0-4b22-aefe-188c5e300650");
        f.evidence.insert("config", config);
    } else if (mutation == "source-ticker" || mutation == "nested-source-ticker") {
        QJsonObject body{{"symbol", "ENB"}};
        if (mutation == "nested-source-ticker") body = QJsonObject{{"success", true}, {"data", body}};
        f.evidence.insert("sources", QJsonArray{QJsonObject{{"source_id", "S01"}, {"status", "returned"}, {"data", body}}});
    } else if (mutation == "identity-conflict") {
        f.manifest.insert("identity_conflicts", QJsonArray{"Issuer identity is inconsistent."});
    } else if (mutation == "all-sources-failed") {
        const QJsonArray failed{QJsonObject{{"source_id", "S01"}, {"status", "failed"}}};
        f.evidence.insert("sources", failed);
        f.manifest.insert("source_coverage", failed);
        f.manifest.insert("usable_source_count", 0);
        f.collection.insert("source_coverage", failed);
        f.collection.insert("usable_source_count", 0);
    } else if (mutation == "malformed-request") {
        f.collection.insert("request_id", "not-a-uuid");
    } else if (mutation == "wrong-package-name") {
        f.collection.insert("package_id", "ENB-20261109T120000Z-1234abcd");
    } else if (mutation == "relative-evidence-path") {
        f.collection.insert("evidence_path", "Company-Evidence.json");
    }
    QVERIFY(f.publish());
    const auto result = research::validate_package(f.root, f.collection);
    QVERIFY2(!result.ok(), qPrintable(mutation));
    QVERIFY(!result.error.isEmpty());
}

void TstWorkbenchResearch::rejects_paths_outside_the_approved_root() {
    PackageFixture f;
    PackageFixture other;
    QVERIFY(f.valid && other.valid);
    QVERIFY(!research::validate_package(other.root, f.collection).ok());
    f.collection.insert("evidence_path", other.collection.value("evidence_path"));
    QVERIFY(!research::validate_package(f.root, f.collection).ok());
}
void TstWorkbenchResearch::rejects_symlinked_evidence() {
#ifdef Q_OS_WIN
    QSKIP("Creating symlinks requires additional Windows privileges.");
#else
    PackageFixture f;
    QVERIFY(f.valid);
    const QString evidence_path = f.collection.value("evidence_path").toString();
    const QString target = f.package_dir + "/evidence-target.json";
    QVERIFY(QFile::rename(evidence_path, target));
    QVERIFY(QFile::link(target, evidence_path));
    QVERIFY(!research::validate_package(f.root, f.collection).ok());
#endif
}
void TstWorkbenchResearch::rejects_symlinked_package() {
#ifdef Q_OS_WIN
    QSKIP("Creating symlinks requires additional Windows privileges.");
#else
    PackageFixture f;
    QVERIFY(f.valid);
    const QString target = f.root + "/moved-package";
    QVERIFY(QDir().rename(f.package_dir, target));
    QVERIFY(QFile::link(target, f.package_dir));
    QVERIFY(!research::validate_package(f.root, f.collection).ok());
#endif
}

void TstWorkbenchResearch::rejects_unapproved_and_nested_nodes() {
    PackageFixture f;
    QVERIFY(f.valid);
    const QString node = QStringLiteral("approved-research");
    const auto agent = ca::AgentKind::Codex;
    const research::ResearchGrants grants{{node, {f.root, agent}}};
    QVERIFY(!research::permits_node({}, 0, node, f.root, agent));
    QVERIFY(research::permits_node(grants, 0, node, f.root, agent));
    QVERIFY(!research::permits_node(grants, 0, "another-node", f.root, agent));
    QVERIFY(!research::permits_node(grants, 0, node, f.root + "/other", agent));
    QVERIFY(!research::permits_node(grants, 1, node, f.root, agent));
    QVERIFY(!research::permits_node(grants, -1, node, f.root, agent));
    QVERIFY(!research::permits_node({{node, {"relative/root", agent}}}, 0, node, "relative/root", agent));
    const QString expression_root = f.root + "/{{input.package}}";
    QVERIFY(!research::permits_node({{node, {expression_root, agent}}}, 0, node, expression_root, agent));
}
void TstWorkbenchResearch::keeps_legacy_codex_and_accepts_supported_agents() {
    const auto legacy = research::configured_agent({});
    QVERIFY(legacy.has_value());
    QCOMPARE(*legacy, ca::AgentKind::Codex);
    const auto codex = research::configured_agent({{"agent", "codex"}});
    const auto claude = research::configured_agent({{"agent", "claude"}});
    QVERIFY(codex.has_value());
    QVERIFY(claude.has_value());
    QCOMPARE(*codex, ca::AgentKind::Codex);
    QCOMPARE(*claude, ca::AgentKind::Claude);
}
void TstWorkbenchResearch::rejects_unknown_or_dynamic_agents_data() {
    QTest::addColumn<QJsonValue>("value");
    QTest::newRow("unsupported-adapter") << QJsonValue("opencode");
    QTest::newRow("executable") << QJsonValue("/usr/local/bin/claude");
    QTest::newRow("arguments") << QJsonValue("claude --dangerously-skip-permissions");
    QTest::newRow("template") << QJsonValue("{{input.agent}}");
    QTest::newRow("case") << QJsonValue("Claude");
    QTest::newRow("whitespace") << QJsonValue(" claude ");
    QTest::newRow("empty") << QJsonValue("");
    QTest::newRow("null") << QJsonValue(QJsonValue::Null);
    QTest::newRow("boolean") << QJsonValue(true);
    QTest::newRow("number") << QJsonValue(0);
    QTest::newRow("object") << QJsonValue(QJsonObject{{"agent", "claude"}});
    QTest::newRow("array") << QJsonValue(QJsonArray{"claude"});
}
void TstWorkbenchResearch::rejects_unknown_or_dynamic_agents() {
    QFETCH(QJsonValue, value);
    QVERIFY(!research::configured_agent({{"agent", value}}).has_value());
}
void TstWorkbenchResearch::binds_confirmation_to_the_selected_agent() {
    PackageFixture f;
    QVERIFY(f.valid);
    const QString node = QStringLiteral("approved-research");
    const research::ResearchGrants codex_grant{{node, {f.root, ca::AgentKind::Codex}}};
    const research::ResearchGrants claude_grant{{node, {f.root, ca::AgentKind::Claude}}};
    QVERIFY(research::permits_node(codex_grant, 0, node, f.root, ca::AgentKind::Codex));
    QVERIFY(!research::permits_node(codex_grant, 0, node, f.root, ca::AgentKind::Claude));
    QVERIFY(research::permits_node(claude_grant, 0, node, f.root, ca::AgentKind::Claude));
    QVERIFY(!research::permits_node(claude_grant, 0, node, f.root, ca::AgentKind::Codex));
}
void TstWorkbenchResearch::run_choice_changes_only_the_execution_copy_data() {
    QTest::addColumn<QString>("saved_agent");
    QTest::addColumn<QString>("selected_agent");
    QTest::newRow("claude-to-codex") << QStringLiteral("claude") << QStringLiteral("codex");
    QTest::newRow("codex-to-claude") << QStringLiteral("codex") << QStringLiteral("claude");
    QTest::newRow("legacy-codex-to-claude") << QString() << QStringLiteral("claude");
    QTest::newRow("keep-saved-default") << QStringLiteral("claude") << QStringLiteral("claude");
}
void TstWorkbenchResearch::run_choice_changes_only_the_execution_copy() {
    QFETCH(QString, saved_agent);
    QFETCH(QString, selected_agent);
    PackageFixture f;
    QVERIFY(f.valid);
    fincept::workflow::NodeDef node;
    node.id = "research";
    node.type = research::kNodeType;
    node.parameters = {{"research_root", f.root}, {"model", "must-not-inherit-this-model"}};
    if (!saved_agent.isEmpty())
        node.parameters.insert("agent", saved_agent);
    fincept::workflow::WorkflowDef saved;
    saved.nodes.append(node);
    const auto original_parameters = node.parameters;
    const auto selected = *research::configured_agent({{"agent", selected_agent}});
    const research::ResearchGrants grants{{node.id, {f.root, selected}}};
    QString error;
    const auto runtime = research::confirmed_workflow(saved, {node.id}, grants, &error);
    QVERIFY2(runtime.has_value(), qPrintable(error));
    QCOMPARE(saved.nodes.first().parameters, original_parameters);
    QCOMPARE(runtime->nodes.first().parameters.value("agent").toString(), selected_agent);
    QCOMPARE(runtime->nodes.first().parameters.value("research_root").toString(), f.root);
    QVERIFY(research::permits_node(grants, 0, node.id, f.root,
                                   *research::configured_agent(runtime->nodes.first().parameters)));
    const auto other = selected == ca::AgentKind::Claude ? ca::AgentKind::Codex : ca::AgentKind::Claude;
    QVERIFY(!research::permits_node(grants, 0, node.id, f.root, other));
    const auto package = research::validate_package(f.root, f.collection);
    QVERIFY(package.ok());
    const auto request = research::make_run_request(package.package, "analysis", selected);
    QCOMPARE(request.harness, ca::research_harness_id(selected));
    QCOMPARE(request.model, selected == ca::AgentKind::Claude ? QStringLiteral("claude-opus-5-5") : QString());
    QCOMPARE(request.research_tool_profile, QStringLiteral("public-research-v2"));
}
void TstWorkbenchResearch::rejects_incomplete_or_mismatched_run_choices_data() {
    QTest::addColumn<QString>("mutation");
    for (const auto* value : {"missing-grant", "unknown-node", "outside-run", "wrong-root", "dynamic-root",
                             "relative-root", "disabled-node", "wrong-type", "invalid-agent", "dynamic-default",
                             "duplicate-id"})
        QTest::newRow(value) << QString::fromLatin1(value);
}
void TstWorkbenchResearch::rejects_incomplete_or_mismatched_run_choices() {
    QFETCH(QString, mutation);
    fincept::workflow::NodeDef node;
    node.id = "research";
    node.type = research::kNodeType;
    node.parameters = {{"research_root", "/public/company-research-runs"}, {"agent", "claude"}};
    fincept::workflow::WorkflowDef saved;
    saved.nodes.append(node);
    QSet<QString> scheduled{node.id};
    research::ResearchGrants grants{{node.id, {"/public/company-research-runs", ca::AgentKind::Codex}}};
    if (mutation == "missing-grant") grants.clear();
    else if (mutation == "unknown-node") {
        grants.insert("missing", grants.value(node.id));
        scheduled.insert("missing");
    } else if (mutation == "outside-run") scheduled.clear();
    else if (mutation == "wrong-root") grants[node.id].root += "/other";
    else if (mutation == "dynamic-root" || mutation == "relative-root") {
        const QString root = mutation == "dynamic-root" ? "/public/{{input.folder}}" : "relative/folder";
        grants[node.id].root = root;
        saved.nodes[0].parameters.insert("research_root", root);
    } else if (mutation == "disabled-node") saved.nodes[0].disabled = true;
    else if (mutation == "wrong-type") saved.nodes[0].type = "utility.set";
    else if (mutation == "invalid-agent") grants[node.id].agent = static_cast<ca::AgentKind>(999);
    else if (mutation == "dynamic-default") saved.nodes[0].parameters.insert("agent", "{{input.agent}}");
    else if (mutation == "duplicate-id") saved.nodes.append(node);
    const auto before = saved.nodes.first().parameters;
    QString error;
    QVERIFY(!research::confirmed_workflow(saved, scheduled, grants, &error));
    QVERIFY(!error.isEmpty());
    QCOMPARE(saved.nodes.first().parameters, before);
}
void TstWorkbenchResearch::partial_execution_grants_only_scheduled_research() {
    fincept::workflow::NodeDef first;
    first.id = "earlier-research";
    first.type = research::kNodeType;
    first.parameters = {{"research_root", "/public/company-research-runs"}, {"agent", "claude"}};
    auto second = first;
    second.id = "scheduled-research";
    fincept::workflow::WorkflowDef saved;
    saved.nodes = {first, second};
    const research::ResearchGrants grants{{second.id, {"/public/company-research-runs", ca::AgentKind::Codex}}};
    QString error;
    const auto runtime = research::confirmed_workflow(saved, {second.id}, grants, &error);
    QVERIFY2(runtime.has_value(), qPrintable(error));
    QCOMPARE(runtime->nodes[0].parameters.value("agent").toString(), QStringLiteral("claude"));
    QCOMPARE(runtime->nodes[1].parameters.value("agent").toString(), QStringLiteral("codex"));
    QVERIFY(!research::permits_node(grants, 0, first.id, "/public/company-research-runs", ca::AgentKind::Claude));
    QVERIFY(!research::confirmed_workflow(saved, {first.id, second.id}, grants, &error));
}

void TstWorkbenchResearch::constructs_read_only_requests_from_trusted_selection_data() {
    QTest::addColumn<QString>("selected_agent");
    QTest::newRow("codex") << QStringLiteral("codex");
    QTest::newRow("claude") << QStringLiteral("claude");
}
void TstWorkbenchResearch::constructs_read_only_requests_from_trusted_selection() {
    QFETCH(QString, selected_agent);
    PackageFixture f;
    QVERIFY(f.valid);
    f.prompt = (selected_agent == "claude" ? QByteArray("CODEX REVIEW") : QByteArray("CLAUDE REVIEW")) +
               ": Reuse supplied research; no new paid synthesis.\n";
    // Even re-signed evidence/metadata cannot override the locally approved
    // account, model or permissions. Unsupported option fields stay inert.
    const QString injected_agent = selected_agent == "codex" ? "claude" : "codex";
    const QJsonObject overrides{{"agent", injected_agent}, {"mode", "workspace_edits"},
                               {"use_fincept_tools", true}, {"model", "unapproved-model"},
                               {"research_tool_profile", "all-tools"}, {"max_budget_usd", 999}};
    for (auto it = overrides.begin(); it != overrides.end(); ++it) {
        f.collection.insert(it.key(), it.value());
        f.manifest.insert(it.key(), it.value());
        f.evidence.insert(it.key(), it.value());
    }
    QVERIFY(f.publish());
    const auto result = research::validate_package(f.root, f.collection);
    QVERIFY2(result.ok(), qPrintable(result.error));
    const QString directory = research::analysis_directory(result.package, QUuid::createUuid());
    QJsonObject node_parameters = overrides;
    node_parameters.insert("agent", selected_agent);
    const auto approved_agent = research::configured_agent(node_parameters);
    QVERIFY(approved_agent.has_value());
    const auto request = research::make_run_request(result.package, directory, *approved_agent);
    QCOMPARE(request.harness, ca::research_harness_id(*approved_agent));
    QCOMPARE(request.permission, ca::PermissionMode::ReadOnly);
    QVERIFY(request.use_fincept_tools);
    QCOMPARE(request.research_tool_profile, QStringLiteral("public-research-v2"));
    const QString expected_author = selected_agent == "claude" ? QStringLiteral("Claude Code") : QStringLiteral("Codex");
    QVERIFY(request.prompt.startsWith(QStringLiteral("Actual selected research agent: %1.").arg(expected_author)));
    QVERIFY(request.prompt.contains(QStringLiteral("Identify the report's authoring agent as %1.").arg(expected_author)));
    QVERIFY(request.prompt.contains("same-provider or unknown-provenance review"));
    QVERIFY(request.prompt.contains("Any reuse-only or no-new-paid-research restriction in the brief remains binding."));
    QCOMPARE(request.model, selected_agent == "claude" ? QStringLiteral("claude-opus-5-5") : QString());
    QCOMPARE(request.max_budget_usd, 0.0);
    QCOMPARE(request.origin, QStringLiteral("workflow_research"));
    QCOMPARE(request.workdir, directory);
    QVERIFY(request.prompt.contains(result.package.prompt));
    QVERIFY(request.prompt.contains(result.package.evidence_path));
    QVERIFY(request.title.contains(f.ticker));
}
void TstWorkbenchResearch::council_backend_defaults_and_grants() {
    using Backend = research::ResearchBackend;
    QCOMPARE(*research::configured_backend({}), Backend::NativeAgent);
    QCOMPARE(*research::configured_backend({{"research_backend", "native"}}), Backend::NativeAgent);
    QCOMPARE(*research::configured_backend({{"research_backend", "full_council"}}), Backend::ExternalCouncil);
    research::ResearchGrants grants{{"node", {"/public/research", ca::AgentKind::Claude, Backend::ExternalCouncil}}};
    QVERIFY(research::permits_node(grants, 0, "node", "/public/research", ca::AgentKind::Claude, Backend::ExternalCouncil));
    QVERIFY(!research::permits_node(grants, 0, "node", "/public/research", ca::AgentKind::Claude));
    QVERIFY(!research::permits_node(grants, 1, "node", "/public/research", ca::AgentKind::Claude, Backend::ExternalCouncil));
    QVERIFY(!research::permits_node(grants, 0, "node", "/public/research", ca::AgentKind::Codex, Backend::ExternalCouncil));
}
void TstWorkbenchResearch::council_backend_rejects_dynamic_and_invalid_values() {
    for (const QJsonValue& value : {QJsonValue("{{input.backend}}"), QJsonValue("council"), QJsonValue(""),
                                  QJsonValue(true), QJsonValue(QJsonValue::Null), QJsonValue(3)})
        QVERIFY(!research::configured_backend({{"research_backend", value}}));
}
void TstWorkbenchResearch::council_selection_preserves_native_default() {
    using Backend = research::ResearchBackend;
    for (const QString& saved_agent : {QString("claude"), QString("codex"), QString()}) {
        fincept::workflow::NodeDef node;
        node.id = "research";
        node.type = research::kNodeType;
        node.parameters = {{"research_root", "/public/research"}};
        if (!saved_agent.isEmpty()) node.parameters.insert("agent", saved_agent);
        fincept::workflow::WorkflowDef saved;
        saved.nodes = {node};
        const auto agent = *research::configured_agent(node.parameters);
        research::ResearchGrants grants{{node.id, {"/public/research", agent, Backend::ExternalCouncil}}};
        QString error;
        const auto runtime = research::confirmed_workflow(saved, {node.id}, grants, &error);
        QVERIFY2(runtime.has_value(), qPrintable(error));
        QCOMPARE(saved.nodes.first().parameters, node.parameters);
        QCOMPARE(runtime->nodes.first().parameters.value("agent"), node.parameters.value("agent"));
        QCOMPARE(*research::configured_backend(runtime->nodes.first().parameters), Backend::ExternalCouncil);
        grants[node.id].agent = agent == ca::AgentKind::Claude ? ca::AgentKind::Codex : ca::AgentKind::Claude;
        QVERIFY(!research::confirmed_workflow(saved, {node.id}, grants, &error));
        grants[node.id].agent = agent;
        grants[node.id].backend = static_cast<Backend>(999);
        QVERIFY(!research::confirmed_workflow(saved, {node.id}, grants, &error));
        grants[node.id] = {"/public/research", ca::AgentKind::Codex, Backend::NativeAgent};
        const auto back_to_native = research::confirmed_workflow(*runtime, {node.id}, grants, &error);
        QVERIFY(back_to_native.has_value());
        QCOMPARE(*research::configured_backend(back_to_native->nodes.first().parameters), Backend::NativeAgent);
        QCOMPARE(*research::configured_agent(back_to_native->nodes.first().parameters), ca::AgentKind::Codex);
    }
}
void TstWorkbenchResearch::council_request_restricts_paid_synthesis_data() {
    QTest::addColumn<QString>("brief");
    QTest::addColumn<bool>("binding_denies");
    QTest::addColumn<QString>("expected");
    QTest::newRow("ordinary-shared-deep") << QStringLiteral("Normal research brief") << false << QStringLiteral("deep_once");
    QTest::newRow("binding-denies") << QStringLiteral("Normal research brief") << true << QStringLiteral("reuse_only");
    QTest::newRow("review-policy") << QStringLiteral("REVIEW COST POLICY: reuse supplied evidence") << false << QStringLiteral("reuse_only");
    QTest::newRow("plain-ban") << QStringLiteral("No new paid synthesis.") << false << QStringLiteral("reuse_only");
    QTest::newRow("hyphenated-ban") << QStringLiteral("No-new-paid-research") << false << QStringLiteral("reuse_only");
    QTest::newRow("exact-ant-ban") << QStringLiteral("Do not submit or restart ANY You.com Finance or Research synthesis task.") << false << QStringLiteral("reuse_only");
}
void TstWorkbenchResearch::council_request_restricts_paid_synthesis() {
    QFETCH(QString, brief);
    QFETCH(bool, binding_denies);
    QFETCH(QString, expected);
    PackageFixture f;
    f.prompt = brief.toUtf8();
    if (binding_denies) f.evidence.insert("review_binding", QJsonObject{{"paid_synthesis_allowed", false}});
    QVERIFY(f.publish());
    const auto package = research::validate_package(f.root, f.collection);
    QVERIFY2(package.ok(), qPrintable(package.error));
    QString error;
    const QString directory = research::reserve_analysis_directory(package.package, &error);
    QVERIFY2(!directory.isEmpty(), qPrintable(error));
    const auto request = research::council_request(package.package, f.root, directory);
    QCOMPARE(request.value("synthesis_policy").toString(), expected);
    QCOMPARE(request.value("evidence_sha256"), f.collection.value("evidence_sha256"));
    QCOMPARE(request.value("analysis_dir").toString(), directory);
    QCOMPARE(request.value("request_id").toString(), f.request_id);
    QVERIFY(!request.contains("agent"));
    QVERIFY(!request.contains("model"));
    QVERIFY(!request.contains("command"));
    QVERIFY(!request.contains("research_tool_profile"));
}
void TstWorkbenchResearch::council_receipts_fail_closed_data() {
    QTest::addColumn<QString>("mutation");
    for (const auto* value : {"wrong-request", "wrong-ticker", "wrong-folder", "bad-schema", "missing-ok", "missing-completed",
                             "unknown-state", "handoff-is-not-complete", "report-before-complete", "partial-with-report"})
        QTest::newRow(value) << QString::fromLatin1(value);
}
void TstWorkbenchResearch::council_receipts_fail_closed() {
    QFETCH(QString, mutation);
    const QJsonObject request{{"request_id", "known"}, {"ticker", "MU"}, {"analysis_dir", "/bound/folder"}};
    QJsonObject response{{"schema_version", 1}, {"ok", true}, {"completed", false}, {"state", "handoff_accepted"},
                         {"request_id", "known"}, {"ticker", "MU"}, {"analysis_dir", "/bound/folder"}, {"report_path", ""}};
    QString error;
    QVERIFY(research::validate_council_response(request, response, &error));
    if (mutation == "wrong-request") response.insert("request_id", "other");
    else if (mutation == "wrong-ticker") response.insert("ticker", "ANT");
    else if (mutation == "wrong-folder") response.insert("analysis_dir", "/other/folder");
    else if (mutation == "bad-schema") response.insert("schema_version", 2);
    else if (mutation == "missing-ok") response.remove("ok");
    else if (mutation == "missing-completed") response.remove("completed");
    else if (mutation == "unknown-state") response.insert("state", "succeeded");
    else if (mutation == "handoff-is-not-complete") response.insert("completed", true);
    else if (mutation == "report-before-complete") response.insert("report_path", "/bound/folder/RESULT.md");
    else if (mutation == "partial-with-report") { response.insert("state", "partial"); response.insert("report_path", "/bound/folder/RESULT.md"); }
    QVERIFY(!research::validate_council_response(request, response, &error));
    QVERIFY(!error.isEmpty());
}
void TstWorkbenchResearch::council_completed_receipt_requires_safe_artifacts_data() {
    QTest::addColumn<bool>("with_worker_terminal");
    QTest::newRow("terminal-worker") << true;
    QTest::newRow("chat-worker-no-terminal") << false;
}
void TstWorkbenchResearch::council_completed_receipt_requires_safe_artifacts() {
    QFETCH(bool, with_worker_terminal);
    PackageFixture f;
    QVERIFY(f.valid);
    const auto package = research::validate_package(f.root, f.collection);
    QVERIFY(package.ok());
    QString error;
    const QString directory = research::reserve_analysis_directory(package.package, &error);
    QVERIFY(!directory.isEmpty());
    const auto request = research::council_request(package.package, f.root, directory);
    QJsonObject response{{"schema_version", 1}, {"ok", true}, {"completed", true}, {"state", "completed"},
                         {"request_id", f.request_id}, {"ticker", f.ticker}, {"analysis_dir", directory},
                         {"backend", "external_council"}, {"report_path", directory + "/RESULT.md"},
                         {"artifact_manifest_path", directory + "/council-artifacts/Imported-Manifest.json"},
                         {"run_id", "run"}, {"task_id", "task"}, {"dispatch_id", "dispatch"},
                         {"coordinator_terminal", "coordinator"}, {"worker_terminal", with_worker_terminal ? "worker" : ""}, {"can_open", false}};
    QVERIFY(!research::validate_council_response(request, response, &error));
    QVERIFY(write_bytes(directory + "/RESULT.md", "A synthetic validated helper result.\n"));
    QVERIFY(!research::validate_council_response(request, response, &error));
    QVERIFY(QDir().mkpath(directory + "/council-artifacts"));
    QVERIFY(write_bytes(directory + "/council-artifacts/Imported-Manifest.json", "{}\n"));
    QVERIFY2(research::validate_council_response(request, response, &error), qPrintable(error));
    auto missing_identity = response;
    missing_identity.remove("dispatch_id");
    QVERIFY(!research::validate_council_response(request, missing_identity, &error));
    response.insert("report_path", f.package_dir + "/RESULT.md");
    QVERIFY(!research::validate_council_response(request, response, &error));
}

void TstWorkbenchResearch::analysis_directories_preserve_previous_runs() {
    PackageFixture f;
    QVERIFY(f.valid);
    const auto result = research::validate_package(f.root, f.collection);
    QVERIFY2(result.ok(), qPrintable(result.error));
    const QUuid first_id = QUuid::createUuid();
    const QUuid second_id = QUuid::createUuid();
    const QString first = research::analysis_directory(result.package, first_id);
    const QString second = research::analysis_directory(result.package, second_id);
    QVERIFY(!first.isEmpty() && first != second);
    QVERIFY(first.startsWith(f.package_dir + '/'));
    QVERIFY(second.startsWith(f.package_dir + '/'));
    QVERIFY(first.contains(first_id.toString(QUuid::WithoutBraces)));
    QVERIFY(second.contains(second_id.toString(QUuid::WithoutBraces)));
    QVERIFY(QDir().mkpath(first));
    QVERIFY(write_bytes(first + "/RESULT.md", QByteArray("Existing research must survive.")));
    QVERIFY(QDir().mkpath(second));
    QFile previous(first + "/RESULT.md");
    QVERIFY(previous.open(QIODevice::ReadOnly));
    QCOMPARE(previous.readAll(), QByteArray("Existing research must survive."));
}


void TstWorkbenchResearch::rejects_signed_invalid_or_oversized_briefs_data() {
    QTest::addColumn<QByteArray>("brief");
    QTest::newRow("empty") << QByteArray();
    QTest::newRow("whitespace") << QByteArray("  \n\t");
    QTest::newRow("invalid-utf8") << QByteArray::fromHex("c328");
    QTest::newRow("over-design-limit") << QByteArray(20001, 'x');
    QTest::newRow("over-file-limit") << QByteArray(200001, 'x');
}
void TstWorkbenchResearch::rejects_signed_invalid_or_oversized_briefs() {
    QFETCH(QByteArray, brief);
    PackageFixture f;
    QVERIFY(f.valid);
    f.prompt = brief;
    QVERIFY(f.publish());
    QVERIFY(!research::validate_package(f.root, f.collection).ok());
}
void TstWorkbenchResearch::reserves_a_package_only_once() {
    PackageFixture f;
    QVERIFY(f.valid);
    const auto result = research::validate_package(f.root, f.collection);
    QVERIFY2(result.ok(), qPrintable(result.error));
    QString error;
    const QString first = research::reserve_analysis_directory(result.package, &error);
    QVERIFY2(!first.isEmpty(), qPrintable(error));
    QVERIFY(QFileInfo(first).isDir());
    QVERIFY(error.isEmpty());
    const QString second = research::reserve_analysis_directory(result.package, &error);
    QVERIFY(second.isEmpty());
    QVERIFY(!error.isEmpty());
    // A new in-memory validation after restart cannot replay the same paid run.
    const auto after_restart = research::validate_package(f.root, f.collection);
    QVERIFY2(after_restart.ok(), qPrintable(after_restart.error));
    error.clear();
    QVERIFY(research::reserve_analysis_directory(after_restart.package, &error).isEmpty());
    QVERIFY(!error.isEmpty());
    QCOMPARE(QDir(f.package_dir).entryList({"analysis-*"}, QDir::Dirs | QDir::NoDotAndDotDot).size(), 1);
}
void TstWorkbenchResearch::reservation_failure_prevents_start() {
    PackageFixture f;
    QVERIFY(f.valid);
    const auto result = research::validate_package(f.root, f.collection);
    QVERIFY2(result.ok(), qPrintable(result.error));
    auto missing = result.package;
    missing.package_dir += "/missing";
    QString error;
    QVERIFY(research::reserve_analysis_directory(missing, &error).isEmpty());
    QVERIFY(!error.isEmpty());
    QVERIFY(!QFileInfo(missing.package_dir).exists());
}
void TstWorkbenchResearch::binds_only_one_exact_child() {
    research::ChildRunState state;
    QVERIFY(!state.bind({}));
    QVERIFY(!state.accept_finished("unowned", true));
    QVERIFY(!state.accept_saved("unowned", "/unrelated/RESULT.md"));
    QVERIFY(state.bind("owned-child"));
    QVERIFY(!state.bind("second-child"));
    QVERIFY(!state.bind("owned-child"));
    QVERIFY(!state.accept_finished("other-child", true));
    QVERIFY(!state.accept_saved("other-child", "/unrelated/RESULT.md"));
    QVERIFY(!state.complete());
    QVERIFY(!state.success());
    QCOMPARE(state.run_id(), QStringLiteral("owned-child"));
    QVERIFY(state.report_path().isEmpty());
}
void TstWorkbenchResearch::model_success_waits_for_report_persistence() {
    research::ChildRunState state;
    QVERIFY(state.bind("child"));
    QVERIFY(state.accept_finished("child", true));
    QVERIFY(!state.complete());
    QVERIFY(!state.success());
    QVERIFY(!state.accept_finished("child", true));
    QVERIFY(state.accept_saved("child", "/analysis/RESULT.md"));
    QVERIFY(state.complete());
    QVERIFY(state.success());
    QCOMPARE(state.report_path(), QStringLiteral("/analysis/RESULT.md"));
    QVERIFY(!state.accept_saved("child", "/replacement/RESULT.md"));
    QCOMPARE(state.report_path(), QStringLiteral("/analysis/RESULT.md"));
}
void TstWorkbenchResearch::persistence_can_arrive_before_finished() {
    research::ChildRunState state;
    QVERIFY(state.bind("child"));
    QVERIFY(state.accept_saved("child", "/analysis/RESULT.md"));
    QVERIFY(!state.complete());
    QVERIFY(!state.success());
    QVERIFY(state.accept_finished("child", true));
    QVERIFY(state.complete());
    QVERIFY(state.success());
}
void TstWorkbenchResearch::persistence_failure_cannot_become_success() {
    research::ChildRunState state;
    QVERIFY(state.bind("child"));
    QVERIFY(state.accept_finished("child", true));
    QVERIFY(state.accept_saved("child", {}, "disk full"));
    QVERIFY(state.complete());
    QVERIFY(!state.success());
    QVERIFY(state.error().contains("disk full"));
    QVERIFY(!state.accept_saved("child", "/late/RESULT.md"));
    QVERIFY(!state.success());
    research::ChildRunState empty_path;
    QVERIFY(empty_path.bind("second"));
    QVERIFY(empty_path.accept_saved("second", {}));
    QVERIFY(empty_path.complete());
    QVERIFY(!empty_path.success());
    QVERIFY(!empty_path.error().isEmpty());
}
void TstWorkbenchResearch::failed_model_cannot_become_success() {
    research::ChildRunState state;
    QVERIFY(state.bind("child"));
    QVERIFY(state.accept_finished("child", false, "provider unavailable"));
    QVERIFY(state.complete());
    QVERIFY(!state.success());
    QVERIFY(state.error().contains("provider unavailable"));
    QVERIFY(!state.accept_finished("child", true));
    QVERIFY(!state.accept_saved("child", "/late/RESULT.md"));
    QVERIFY(!state.success());
}
void TstWorkbenchResearch::cancellation_is_owned_and_idempotent() {
    research::ChildRunState unbound;
    QVERIFY(!unbound.cancel());
    QVERIFY(unbound.complete());
    QVERIFY(!unbound.bind("late-child"));
    research::ChildRunState bound;
    QVERIFY(bound.bind("owned-child"));
    QVERIFY(bound.cancel());
    QCOMPARE(bound.run_id(), QStringLiteral("owned-child"));
    QVERIFY(bound.complete());
    QVERIFY(!bound.success());
    QVERIFY(!bound.cancel());
    QVERIFY(!bound.accept_finished("owned-child", true));
    QVERIFY(!bound.accept_saved("owned-child", "/late/RESULT.md"));
    QVERIFY(!bound.bind("new-child"));
}


void TstWorkbenchResearch::allows_only_public_web_citations_data() {
    QTest::addColumn<QString>("url");
    QTest::addColumn<bool>("allowed");
    QTest::newRow("https-primary") << QString("https://www.sec.gov/Archives/edgar/data/123/report.htm") << true;
    QTest::newRow("http-source") << QString("http://example.com/report#footnote") << true;
    QTest::newRow("scheme-case") << QString("HTTPS://example.com/report?q=1") << true;
    QTest::newRow("file") << QString("file:///private/etc/passwd") << false;
    QTest::newRow("relative-file") << QString("../private-report.txt") << false;
    QTest::newRow("relative-web") << QString("//example.com/report") << false;
    QTest::newRow("javascript") << QString("javascript:alert(1)") << false;
    QTest::newRow("data") << QString("data:text/html,content") << false;
    QTest::newRow("mail") << QString("mailto:someone@example.com") << false;
    QTest::newRow("app-command") << QString("fincept://trade/buy?ticker=MU") << false;
    QTest::newRow("credentials") << QString("https://user:password@example.com/report") << false;
    QTest::newRow("missing-host") << QString("https:/report") << false;
    QTest::newRow("anchor-only") << QString("#source") << false;
    QTest::newRow("empty") << QString() << false;
}
void TstWorkbenchResearch::allows_only_public_web_citations() {
    QFETCH(QString, url);
    QFETCH(bool, allowed);
    QCOMPARE(research::is_public_citation(QUrl(url)), allowed);
}
void TstWorkbenchResearch::accepts_only_the_exact_native_report() {
    PackageFixture f;
    QVERIFY(f.valid);
    const auto package = research::validate_package(f.root, f.collection);
    QVERIFY2(package.ok(), qPrintable(package.error));
    const QString directory = research::analysis_directory(package.package, QUuid::createUuid());
    QVERIFY(QDir().mkpath(directory));
    const QString report = directory + "/RESULT.md";
    QVERIFY(write_bytes(report, QByteArray("# Public company research\n")));
    QVERIFY(research::is_safe_report_path(f.root, directory, report));
    QVERIFY(!research::is_safe_report_path({}, directory, report));
    QVERIFY(!research::is_safe_report_path(f.root, {}, report));
    QVERIFY(!research::is_safe_report_path(f.root, directory, {}));
    QVERIFY(!research::is_safe_report_path(f.root, directory, f.collection.value("evidence_path").toString()));
}
void TstWorkbenchResearch::rejects_report_path_escapes_data() {
    QTest::addColumn<QString>("mutation");
    for (const char* name : {"wrong-root", "different-report-name", "different-analysis-dir", "short-analysis-id",
                            "wrong-package-name", "parent-traversal", "missing-report", "report-symlink",
                            "analysis-symlink", "root-symlink"})
        QTest::newRow(name) << QString::fromLatin1(name);
}
void TstWorkbenchResearch::rejects_report_path_escapes() {
    QFETCH(QString, mutation);
#ifdef Q_OS_WIN
    if (mutation.endsWith("symlink"))
        QSKIP("Creating symlinks requires additional Windows privileges.");
#endif
    PackageFixture f;
    QVERIFY(f.valid);
    const auto package = research::validate_package(f.root, f.collection);
    QVERIFY2(package.ok(), qPrintable(package.error));
    QString directory = research::analysis_directory(package.package, QUuid::createUuid());
    QString root = f.root;
    QVERIFY(QDir().mkpath(directory));
    QString report = directory + "/RESULT.md";
    QVERIFY(write_bytes(report, QByteArray("# Public company research\n")));
    if (mutation == "wrong-root") {
        root = QFileInfo(f.root).absolutePath();
    } else if (mutation == "different-report-name") {
        report = directory + "/private.txt";
        QVERIFY(write_bytes(report, "unrelated"));
    } else if (mutation == "different-analysis-dir") {
        directory = research::analysis_directory(package.package, QUuid::createUuid());
        QVERIFY(QDir().mkpath(directory));
    } else if (mutation == "short-analysis-id") {
        const QString shortened = f.package_dir + "/analysis-12345678";
        QVERIFY(QDir().rename(directory, shortened));
        directory = shortened;
        report = directory + "/RESULT.md";
    } else if (mutation == "wrong-package-name") {
        const QString wrong = f.root + "/unrelated-files";
        const QString child = QFileInfo(directory).fileName();
        QVERIFY(QDir().rename(f.package_dir, wrong));
        directory = wrong + '/' + child;
        report = directory + "/RESULT.md";
    } else if (mutation == "parent-traversal") {
        report = directory + "/../" + QFileInfo(directory).fileName() + "/RESULT.md";
    } else if (mutation == "missing-report") {
        QVERIFY(QFile::remove(report));
    } else if (mutation == "report-symlink") {
        const QString target = directory + "/other.md";
        QVERIFY(QFile::rename(report, target));
        QVERIFY(QFile::link(target, report));
    } else if (mutation == "analysis-symlink") {
        const QString target = f.package_dir + "/moved-analysis";
        QVERIFY(QDir().rename(directory, target));
        QVERIFY(QFile::link(target, directory));
    } else if (mutation == "root-symlink") {
        const QString target = f.root + "-moved";
        QVERIFY(QDir().rename(f.root, target));
        QVERIFY(QFile::link(target, f.root));
    }
    QVERIFY2(!research::is_safe_report_path(root, directory, report), qPrintable(mutation));
}

QTEST_GUILESS_MAIN(TstWorkbenchResearch)
#include "tst_workbench_research.moc"

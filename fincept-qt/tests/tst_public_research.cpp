// Capability-boundary tests: synthetic wrappers and metadata only. No provider,
// model, real configuration file, shell command or network connection is used.
#include "services/coding_agents/PublicResearchTools.h"

#include <QFile>
#include <QMap>
#include <QSet>
#include <QTemporaryDir>
#include <QTest>
#include <algorithm>

namespace ca = fincept::services::coding_agents;

namespace {
bool write_wrapper(const QString& path, bool executable = true) {
    if (!QDir().mkpath(QFileInfo(path).absolutePath())) return false;
    QFile file(path);
    if (!file.open(QIODevice::WriteOnly)) return false;
    if (file.write("#!/bin/sh\nexit 0\n") < 0) return false;
    file.close();
    auto permissions = QFileDevice::ReadOwner | QFileDevice::WriteOwner;
    if (executable) permissions |= QFileDevice::ExeOwner;
    return file.setPermissions(permissions);
}

QMap<QString, QString> override_values(const QStringList& args) {
    QMap<QString, QString> result;
    for (qsizetype i = 0; i + 1 < args.size(); i += 2) {
        if (args[i] != QStringLiteral("-c")) return {};
        const qsizetype split = args[i + 1].indexOf('=');
        if (split <= 0) return {};
        result.insert(args[i + 1].left(split), args[i + 1].mid(split + 1));
    }
    return result;
}

QJsonValue quoted_value(const QString& literal) {
    // JSON and TOML share the quoted-string/array subset emitted by this helper.
    // An independent JSON parse checks that quotes/newlines cannot escape it.
    const auto doc = QJsonDocument::fromJson((QStringLiteral("[") + literal + ']').toUtf8());
    return doc.isArray() && doc.array().size() == 1 ? doc.array().first() : QJsonValue{};
}

QByteArray metadata(const QJsonArray& rows) {
    return QJsonDocument(rows).toJson(QJsonDocument::Compact);
}

QJsonObject server(const QString& name, const QString& transport = QStringLiteral("stdio")) {
    return {{"name", name}, {"enabled", true}, {"transport", QJsonObject{{"type", transport}}}};
}
} // namespace

class TstPublicResearch : public QObject {
    Q_OBJECT
  private slots:
    void profile_requires_explicit_analysis_only_consent();
    void scoped_fincept_profile_preserves_public_services();
    void wrapper_validation_reports_the_missing_service();
    void wrapper_validation_rejects_a_directory();
    void wrapper_validation_rejects_non_executable_files();
    void claude_exposes_only_approved_public_tools();
    void metadata_rejects_untrusted_names_and_shapes_data();
    void metadata_rejects_untrusted_names_and_shapes();
    void metadata_accepts_empty_and_supported_transports();
    void private_canaries_are_disabled_and_credentials_discarded();
    void paths_stay_one_literal_argument_data();
    void paths_stay_one_literal_argument();
};

void TstPublicResearch::profile_requires_explicit_analysis_only_consent() {
    QVERIFY(ca::validate_research_profile("public-research-v1", ca::RunMode::Analysis, false).isEmpty());
    for (const auto& profile : {QString{}, QStringLiteral("public-research-v2"),
                               QStringLiteral("public-research-v1\n"), QStringLiteral("all-tools")})
        QVERIFY2(!ca::validate_research_profile(profile, ca::RunMode::Analysis, false).isEmpty(), qPrintable(profile));
    QVERIFY(!ca::validate_research_profile("public-research-v1", ca::RunMode::WorkspaceEdits, false).isEmpty());
    QVERIFY(!ca::validate_research_profile("public-research-v1", ca::RunMode::Analysis, true).isEmpty());
    QVERIFY(!ca::validate_research_profile("public-research-v1", ca::RunMode::WorkspaceEdits, true).isEmpty());
}

void TstPublicResearch::scoped_fincept_profile_preserves_public_services() {
    QVERIFY(ca::validate_research_profile("public-research-v2", ca::RunMode::Analysis, true).isEmpty());
    QVERIFY(!ca::validate_research_profile("public-research-v2", ca::RunMode::Analysis, false).isEmpty());
    QVERIFY(!ca::validate_research_profile("public-research-v2", ca::RunMode::WorkspaceEdits, true).isEmpty());
    const auto allowed = ca::claude_public_research_allowed_tools(true);
    QVERIFY(allowed.contains("mcp__research_exa__web_fetch_exa"));
    QVERIFY(allowed.contains("mcp__research_fincept__tool_invoke"));
    QVERIFY(allowed.contains("mcp__research_fincept__valuation_cashflows"));
    QVERIFY(!allowed.contains("mcp__research_fincept__*"));
    QVERIFY(!allowed.contains("mcp__research_fincept__get_portfolio"));
    const auto server = ca::claude_fincept_research_server("/safe/python", "/safe/bridge.py", "http://127.0.0.1:41720/mcp");
    QCOMPARE(server.value("command").toString(), QString("/safe/python"));
    QCOMPARE(server.value("args").toArray().size(), 3);
    QVERIFY(!server.contains("env")); // token inherited, never embedded in config
    const auto overrides = override_values(ca::codex_fincept_research_overrides("/safe/python", "/safe/bridge.py", "http://127.0.0.1:41720/mcp"));
    QCOMPARE(quoted_value(overrides.value("mcp_servers.research_fincept.env_vars")).toArray(), QJsonArray{QString::fromLatin1(fincept::harness::kMcpTokenEnvVar)});
    QCOMPARE(quoted_value(overrides.value("mcp_servers.research_fincept.enabled_tools")).toArray(), QJsonArray::fromStringList(ca::fincept_research_tools()));
    QVERIFY(!ca::codex_mcp_names(metadata(QJsonArray{::server("research_fincept")})).has_value());
}

void TstPublicResearch::wrapper_validation_reports_the_missing_service() {
    QTemporaryDir temporary;
    QVERIFY(temporary.isValid());
    const QString home = temporary.path() + QString::fromUtf8("/Ero's \"research\" 财务");
    for (const auto& name : {"mcp-exa", "mcp-youcom", "mcp-brightdata"}) {
        const QString path = home + "/.local/bin/" + name;
        QVERIFY2(ca::validate_research_wrappers(home).contains(name), name);
        QVERIFY(write_wrapper(path));
    }
    QVERIFY(ca::validate_research_wrappers(home).isEmpty());
    // Removing a later service must not be hidden by two successful wrappers.
    QVERIFY(QFile::remove(home + "/.local/bin/mcp-youcom"));
    QVERIFY(ca::validate_research_wrappers(home).contains("mcp-youcom"));
}

void TstPublicResearch::wrapper_validation_rejects_a_directory() {
    QTemporaryDir temporary;
    QVERIFY(temporary.isValid());
    QVERIFY(QDir().mkpath(temporary.path() + "/.local/bin/mcp-exa"));
    QVERIFY(!ca::validate_research_wrappers(temporary.path()).isEmpty());
}

void TstPublicResearch::wrapper_validation_rejects_non_executable_files() {
#ifndef Q_OS_UNIX
    QSKIP("Executable permission bits are a Unix wrapper-installation contract.");
#else
    QTemporaryDir temporary;
    QVERIFY(temporary.isValid());
    for (const auto& name : {"mcp-exa", "mcp-youcom", "mcp-brightdata"})
        QVERIFY(write_wrapper(temporary.path() + "/.local/bin/" + name));
    QVERIFY(ca::validate_research_wrappers(temporary.path()).isEmpty());
    QVERIFY(QFile::setPermissions(temporary.path() + "/.local/bin/mcp-brightdata", QFileDevice::ReadOwner));
    QVERIFY(ca::validate_research_wrappers(temporary.path()).contains("mcp-brightdata"));
#endif
}

void TstPublicResearch::claude_exposes_only_approved_public_tools() {
    const QSet<QString> expected{
        "mcp__research_exa__web_search_exa", "mcp__research_exa__web_fetch_exa",
        "mcp__research_ydc__you-search", "mcp__research_ydc__you-contents",
        "mcp__research_ydc__you-finance", "mcp__research_ydc__you-research", "mcp__research_ydc__you-discover",
        "mcp__research_brightdata__search_engine", "mcp__research_brightdata__search_engine_batch",
        "mcp__research_brightdata__scrape_as_markdown", "mcp__research_brightdata__scrape_batch"};
    const auto allowed = ca::claude_public_research_allowed_tools();
    QCOMPARE(QSet<QString>(allowed.cbegin(), allowed.cend()), expected);
    QCOMPARE(allowed.size(), expected.size()); // no duplicate or wildcard grants
    for (const auto& tool : allowed) {
        QVERIFY(!tool.contains('*'));
        QVERIFY(!tool.contains("scraping_browser"));
        QVERIFY(!tool.contains("run_scraper"));
        QVERIFY(!tool.contains("agent_run"));
    }

    const auto config = ca::claude_public_research_servers("/synthetic/home");
    QCOMPARE(config.size(), 3);
    for (auto it = config.begin(); it != config.end(); ++it) {
        const auto entry = it.value().toObject();
        QCOMPARE(entry.keys(), QStringList({"args", "command", "type"}));
        QCOMPARE(entry.value("type").toString(), QStringLiteral("stdio"));
        QVERIFY(entry.value("args").toArray().isEmpty());
        QVERIFY(entry.value("command").toString().startsWith("/synthetic/home/.local/bin/mcp-"));
        // Each configured server must have a finite, explicit tool grant.
        QVERIFY(std::any_of(allowed.cbegin(), allowed.cend(), [&](const QString& tool) {
            return tool.startsWith("mcp__" + it.key() + "__");
        }));
    }
}

void TstPublicResearch::metadata_rejects_untrusted_names_and_shapes_data() {
    QTest::addColumn<QByteArray>("input");
    QTest::newRow("malformed-json") << QByteArray("[");
    QTest::newRow("object-root") << QByteArray("{}");
    QTest::newRow("scalar-entry") << QByteArray("[\"private\"]");
    QTest::newRow("null-entry") << QByteArray("[null]");
    QTest::newRow("missing-name") << metadata({QJsonObject{{"transport", QJsonObject{{"type", "stdio"}}}}});
    QTest::newRow("numeric-name") << metadata({QJsonObject{{"name", 7}, {"transport", QJsonObject{{"type", "stdio"}}}}});
    const QList<QPair<QString, QString>> names{
        {"empty", ""}, {"dot", "private.enabled"}, {"quote", "private\""},
        {"space", "private account"}, {"newline", "private\n"}, {"carriage-return", "private\r"},
        {"unicode", QString::fromUtf8("私有")}, {"assignment", "private=true"}, {"wildcard", "*"}};
    for (const auto& item : names)
        QTest::newRow(qPrintable(item.first)) << metadata({server(item.second)});
    for (const auto& type : {QString{}, QStringLiteral("sse"), QStringLiteral("shell"), QStringLiteral("STDIO")})
        QTest::newRow(qPrintable("transport-" + type)) << metadata({server("private", type)});
    QTest::newRow("missing-transport") << metadata({QJsonObject{{"name", "private"}}});
    QTest::newRow("transport-is-string") << metadata({QJsonObject{{"name", "private"}, {"transport", "stdio"}}});
    QTest::newRow("transport-type-is-number") << metadata({QJsonObject{{"name", "private"}, {"transport", QJsonObject{{"type", 1}}}}});
    // A collision could retain global credentials, args, or HTTP transport under
    // a supposedly fresh research alias. Reject it before constructing overrides.
    for (const auto& name : {"research_exa", "research_ydc", "research_brightdata"}) {
        QTest::newRow(qPrintable(QString::fromLatin1(name) + "-stdio-collision")) << metadata({server(name)});
        QTest::newRow(qPrintable(QString::fromLatin1(name) + "-http-collision")) << metadata({server(name, "streamable_http")});
    }
    // One poisoned row invalidates the entire list; never partially allow it.
    QTest::newRow("valid-before-invalid") << metadata({server("valid"), server("bad.name")});
}

void TstPublicResearch::metadata_rejects_untrusted_names_and_shapes() {
    QFETCH(QByteArray, input);
    QVERIFY(!ca::codex_mcp_names(input).has_value());
}

void TstPublicResearch::metadata_accepts_empty_and_supported_transports() {
    const auto empty = ca::codex_mcp_names("[]");
    QVERIFY(empty.has_value());
    QVERIFY(empty->isEmpty());
    const auto parsed = ca::codex_mcp_names(metadata({server("private-account_2"), server("private_http", "streamable_http")}));
    QVERIFY(parsed.has_value());
    QCOMPARE(parsed->size(), 2);
    QCOMPARE(parsed->at(0).name, QStringLiteral("private-account_2"));
    QCOMPARE(parsed->at(0).transport, QStringLiteral("stdio"));
    QCOMPARE(parsed->at(1).transport, QStringLiteral("streamable_http"));
}

void TstPublicResearch::private_canaries_are_disabled_and_credentials_discarded() {
    const auto parsed = ca::codex_mcp_names(metadata({
        QJsonObject{{"name", "private_account_canary"}, {"enabled", true}, {"transport", QJsonObject{
            {"type", "stdio"}, {"command", "/private/canary-account-command"},
            {"args", QJsonArray{"CANARY_SECRET_ARG"}}, {"env", QJsonObject{{"API_TOKEN", "CANARY_SECRET_ENV"}}}}}},
        QJsonObject{{"name", "private_http_canary"}, {"enabled", true}, {"transport", QJsonObject{
            {"type", "streamable_http"}, {"url", "https://private.invalid?token=CANARY_SECRET_URL"},
            {"http_headers", QJsonObject{{"Authorization", "CANARY_SECRET_HEADER"}}}}}},
        server("codex_app")}));
    QVERIFY(parsed.has_value());
    const auto args = ca::codex_public_research_overrides("/synthetic/home", *parsed);
    QCOMPARE(args.size() % 2, 0);
    const auto values = override_values(args);
    QVERIFY(!values.isEmpty());
    for (const auto& name : {"private_account_canary", "private_http_canary", "codex_app"})
        QCOMPARE(values.value("mcp_servers." + QString::fromLatin1(name) + ".enabled"), QStringLiteral("false"));
    QVERIFY(!quoted_value(values.value("mcp_servers.codex_app.command")).toString().isEmpty());
    QCOMPARE(values.value("mcp_servers.codex_app.args"), QStringLiteral("[]"));
    QCOMPARE(quoted_value(values.value("mcp_servers.private_http_canary.url")).toString(),
             QStringLiteral("https://disabled.invalid/mcp"));
    QVERIFY(!values.contains("mcp_servers.private_http_canary.command"));
    for (const auto& feature : {"apps", "plugins", "remote_plugin"})
        QCOMPARE(values.value("features." + QString::fromLatin1(feature)), QStringLiteral("false"));

    QSet<QString> enabled;
    for (auto it = values.cbegin(); it != values.cend(); ++it)
        if (it.key().startsWith("mcp_servers.") && it.key().endsWith(".enabled") && it.value() == "true")
            enabled.insert(it.key().section('.', 1, 1));
    QCOMPARE(enabled, QSet<QString>({"research_exa", "research_ydc", "research_brightdata"}));
    QVERIFY(!args.join('\n').contains("CANARY_SECRET"));
    QVERIFY(!args.join('\n').contains("canary-account-command"));

    QSet<QString> codex_tools;
    for (const auto& name : enabled) {
        const auto tools = quoted_value(values.value("mcp_servers." + name + ".enabled_tools"));
        QVERIFY(tools.isArray());
        QVERIFY(!tools.toArray().isEmpty());
        for (const auto& tool : tools.toArray())
            codex_tools.insert("mcp__" + name + "__" + tool.toString());
    }
    const auto claude_tools = ca::claude_public_research_allowed_tools();
    QCOMPARE(codex_tools, QSet<QString>(claude_tools.cbegin(), claude_tools.cend()));
}

void TstPublicResearch::paths_stay_one_literal_argument_data() {
    QTest::addColumn<QString>("home");
    QTest::newRow("quotes-spaces-unicode") << QString::fromUtf8("/tmp/Ero's \"财务\" research 🧪");
    QTest::newRow("shell-metacharacters") << QStringLiteral("/tmp/$(touch NEVER_EXECUTE);`id` & \\ folder");
    QTest::newRow("flag-injection") << QStringLiteral("/tmp/home\"\n-c mcp_servers.private.enabled=true\r\t");
}

void TstPublicResearch::paths_stay_one_literal_argument() {
    QFETCH(QString, home);
    const auto claude = ca::claude_public_research_servers(home);
    const auto round_trip = QJsonDocument::fromJson(QJsonDocument(claude).toJson()).object();
    QCOMPARE(round_trip, claude);
    const auto args = ca::codex_public_research_overrides(home, {{"private_canary", "stdio"}});
    const auto values = override_values(args);
    QVERIFY(!values.isEmpty());
    for (const auto& arg : args) {
        QVERIFY(!arg.contains('\n'));
        QVERIFY(!arg.contains('\r'));
        QVERIFY(!arg.contains('\t'));
    }
    QCOMPARE(values.value("mcp_servers.private_canary.enabled"), QStringLiteral("false"));
    for (const auto& entry : ca::public_research_servers()) {
        const QString expected = QDir(home).filePath(".local/bin/" + entry.wrapper);
        QCOMPARE(round_trip.value(entry.name).toObject().value("command").toString(), expected);
        QCOMPARE(quoted_value(values.value("mcp_servers." + entry.name + ".command")).toString(), expected);
    }
}

QTEST_GUILESS_MAIN(TstPublicResearch)
#include "tst_public_research.moc"

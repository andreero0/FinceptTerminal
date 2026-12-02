#pragma once
// Public research capability profile. Paths come from the local installation,
// never from collected evidence. No keys are copied into run arguments/files.
#include "services/coding_agents/CodingAgentTypes.h"
#include "services/harness/HarnessTypes.h"
#include <QDir>
#include <QFileInfo>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QRegularExpression>

namespace fincept::services::coding_agents {
inline constexpr const char* kPublicResearchProfile = "public-research-v1";
inline constexpr const char* kFinceptResearchProfile = "public-research-v2";
inline constexpr const char* kResearchFinceptServer = "research_fincept";
inline QStringList fincept_research_tools() {
    return {"tool_list", "tool_describe", "tool_invoke", "job_status", "job_result", "result_fetch", "valuation_cashflows"};
}
struct PublicResearchServer {
    QString name, wrapper;
    QStringList tools;
};
inline QList<PublicResearchServer> public_research_servers() {
    return {
        {QStringLiteral("research_exa"), QStringLiteral("mcp-exa"),
         {QStringLiteral("web_search_exa"), QStringLiteral("web_fetch_exa")}},
        {QStringLiteral("research_ydc"), QStringLiteral("mcp-youcom"),
         {QStringLiteral("you-search"), QStringLiteral("you-contents"), QStringLiteral("you-finance"),
          QStringLiteral("you-research"), QStringLiteral("you-discover")}},
        {QStringLiteral("research_brightdata"), QStringLiteral("mcp-brightdata"),
         {QStringLiteral("search_engine"), QStringLiteral("search_engine_batch"),
          QStringLiteral("scrape_as_markdown"), QStringLiteral("scrape_batch")}}
    };
}
inline QString research_wrapper(const QString& home, const PublicResearchServer& server) {
    return QDir(home).filePath(QStringLiteral(".local/bin/") + server.wrapper);
}
inline QString validate_research_profile(const QString& profile, RunMode mode, bool fincept_tools) {
    if (profile != QLatin1String(kPublicResearchProfile) && profile != QLatin1String(kFinceptResearchProfile))
        return QStringLiteral("Unknown public research tool profile.");
    if (mode != RunMode::Analysis || fincept_tools != (profile == QLatin1String(kFinceptResearchProfile)))
        return QStringLiteral("Public research requires Analysis mode and the matching scoped Fincept tool setting.");
    return {};
}
inline QString validate_research_wrappers(const QString& home) {
    for (const auto& server : public_research_servers()) {
        const QFileInfo file(research_wrapper(home, server));
        if (!file.isFile() || !file.isExecutable())
            return QStringLiteral("Public research tool wrapper is missing or not executable: %1. Configure the "
                                  "existing service before running company research.").arg(file.filePath());
    }
    return {};
}
inline QJsonObject claude_public_research_servers(const QString& home) {
    QJsonObject result;
    for (const auto& server : public_research_servers())
        result.insert(server.name, QJsonObject{{QStringLiteral("type"), QStringLiteral("stdio")},
                                              {QStringLiteral("command"), research_wrapper(home, server)},
                                              {QStringLiteral("args"), QJsonArray{}}});
    return result;
}
inline QStringList claude_public_research_allowed_tools(bool fincept = false) {
    QStringList result;
    for (const auto& server : public_research_servers())
        for (const auto& tool : server.tools)
            result << QStringLiteral("mcp__%1__%2").arg(server.name, tool);
    if (fincept)
        for (const auto& tool : fincept_research_tools())
            result << QStringLiteral("mcp__research_fincept__%1").arg(tool);
    return result;
}
// JSON string/array escaping is also valid TOML basic-string/array syntax here.
inline QString research_toml_string(const QString& value) {
    const QByteArray json = QJsonDocument(QJsonArray{value}).toJson(QJsonDocument::Compact);
    return QString::fromUtf8(json.mid(1, json.size() - 2));
}
inline QString research_toml_strings(const QStringList& values) {
    return QString::fromUtf8(QJsonDocument(QJsonArray::fromStringList(values)).toJson(QJsonDocument::Compact));
}
// Parse only names. Never log the command's raw JSON: it may contain credentials.
struct CodexResearchMcpEntry { QString name, transport; };
using CodexResearchMcpList = QList<CodexResearchMcpEntry>;
inline std::optional<CodexResearchMcpList> codex_mcp_names(const QByteArray& json) {
    QJsonParseError error;
    const auto doc = QJsonDocument::fromJson(json, &error);
    if (error.error != QJsonParseError::NoError || !doc.isArray()) return std::nullopt;
    CodexResearchMcpList names;
    static const QRegularExpression safe(QStringLiteral("\\A[A-Za-z0-9_-]+\\z"));
    for (const auto& item : doc.array()) {
        const auto name = item.toObject().value(QStringLiteral("name"));
        if (!name.isString() || !safe.match(name.toString()).hasMatch() ||
            name.toString() == QLatin1String(kResearchFinceptServer)) return std::nullopt;
        for (const auto& reserved : public_research_servers())
            if (name.toString() == reserved.name) return std::nullopt;
        const auto transport = item.toObject().value(QStringLiteral("transport")).toObject()
                                   .value(QStringLiteral("type")).toString();
        if (transport != QLatin1String("stdio") && transport != QLatin1String("streamable_http")) return std::nullopt;
        names << CodexResearchMcpEntry{name.toString(), transport};
    }
    return names;
}
inline QStringList codex_public_research_overrides(const QString& home, const CodexResearchMcpList& inherited) {
    QStringList result;
    const auto add = [&result](const QString& value) { result << QStringLiteral("-c") << value; };
    // Empty table overrides MERGE with existing Codex config; disable each discovered name.
    for (const auto& entry : inherited) {
        const QString key = QStringLiteral("mcp_servers.%1.").arg(entry.name);
        // Runtime-generated servers may not exist in the bootstrap config. An
        // enabled-only override would create an invalid, transportless record.
        add(key + QStringLiteral("enabled=false"));
        if (entry.transport == QLatin1String("stdio")) {
            add(key + QStringLiteral("command=") + research_toml_string(QDir(home).filePath(QStringLiteral(".local/bin/mcp-exa"))));
            add(key + QStringLiteral("args=[]"));
        } else {
            add(key + QStringLiteral("url=\"https://disabled.invalid/mcp\""));
        }
    }
    add(QStringLiteral("features.apps=false"));
    add(QStringLiteral("features.plugins=false"));
    add(QStringLiteral("features.remote_plugin=false"));
    for (const auto& server : public_research_servers()) {
        const QString key = QStringLiteral("mcp_servers.%1.").arg(server.name);
        add(key + QStringLiteral("command=") + research_toml_string(research_wrapper(home, server)));
        add(key + QStringLiteral("args=[]"));
        add(key + QStringLiteral("enabled=true"));
        add(key + QStringLiteral("enabled_tools=") + research_toml_strings(server.tools));
        add(key + QStringLiteral("startup_timeout_sec=60"));
        add(key + QStringLiteral("tool_timeout_sec=120"));
    }
    return result;
}
inline QJsonObject claude_fincept_research_server(const QString& python, const QString& bridge, const QString& url) {
    return {{"type", "stdio"}, {"command", python}, {"args", QJsonArray{bridge, "--url", url}}};
}
inline QStringList codex_fincept_research_overrides(const QString& python, const QString& bridge, const QString& url) {
    QStringList out;
    const auto add = [&out](const QString& value) { out << "-c" << "mcp_servers.research_fincept." + value; };
    add("command=" + research_toml_string(python));
    add("args=" + research_toml_strings({bridge, "--url", url}));
    add("env_vars=" + research_toml_strings({QString::fromLatin1(harness::kMcpTokenEnvVar)}));
    add("enabled=true");
    add("enabled_tools=" + research_toml_strings(fincept_research_tools()));
    add("startup_timeout_sec=60");
    add("tool_timeout_sec=150");
    return out;
}
// Upstream harness model (v4.5.2+): the scoped profile as a RunSpec extension.
// The Fincept bridge is present only for public-research-v2; it reads the
// terminal's token from the edition's token variable in the child environment.
inline harness::ResearchToolProfile research_tool_profile_spec(const QString& home, const QString& python = {},
                                                              const QString& bridge = {}, const QString& url = {},
                                                              const QStringList& add_dirs = {}) {
    harness::ResearchToolProfile profile;
    for (const auto& server : public_research_servers()) {
        harness::ResearchStdioServer s;
        s.name = server.name;
        s.command = research_wrapper(home, server);
        s.tools = server.tools;
        profile.servers << s;
    }
    if (!bridge.isEmpty()) {
        harness::ResearchStdioServer s;
        s.name = QString::fromLatin1(kResearchFinceptServer);
        s.command = python;
        s.args = {bridge, QStringLiteral("--url"), url};
        s.env_vars = {QString::fromLatin1(harness::kMcpTokenEnvVar)};
        s.tools = fincept_research_tools();
        s.tool_timeout_s = 150;
        profile.servers << s;
    }
    profile.add_dirs = add_dirs;
    return profile;
}
} // namespace fincept::services::coding_agents

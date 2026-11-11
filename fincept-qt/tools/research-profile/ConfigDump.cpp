// Diagnostic for the production capability helper. It emits configuration only;
// it never starts a CLI/provider, reads credentials, or prints inherited fields.
#include "services/coding_agents/PublicResearchTools.h"

#include <QCoreApplication>
#include <QFile>
#include <QUrl>

namespace ca = fincept::services::coding_agents;

namespace {
int emit_json(const QJsonObject& value, int status = 0) {
    QFile output;
    if (!output.open(status == 0 ? stdout : stderr, QIODevice::WriteOnly)) return 3;
    output.write(QJsonDocument(value).toJson(QJsonDocument::Compact));
    output.write("\n");
    return status;
}
} // namespace

int main(int argc, char** argv) {
    QCoreApplication application(argc, argv);
    const auto args = application.arguments();
    if ((args.size() != 3 && args.size() != 6) || (args[1] != "claude" && args[1] != "codex") || !QDir::isAbsolutePath(args[2]))
        return emit_json({{"error", "Usage: research_profile_config <claude|codex> <absolute-home-path> [<absolute-python> <absolute-bridge> <http-loopback-mcp-url>]. Codex reads MCP metadata JSON from stdin."}}, 2);
    const bool fincept = args.size() == 6;
    if (fincept) {
        const QUrl url(args[5]);
        if (!QDir::isAbsolutePath(args[3]) || !QDir::isAbsolutePath(args[4]) ||
            !url.isValid() || url.scheme() != "http" ||
            (url.host() != "127.0.0.1" && url.host() != "::1") || url.path() != "/mcp" ||
            url.hasQuery() || url.hasFragment() || !url.userInfo().isEmpty())
            return emit_json({{"error", "Optional Fincept paths must be absolute and its URL must be a credential-free HTTP loopback /mcp endpoint."}}, 2);
    }
    if (args[1] == "claude") {
        auto servers = ca::claude_public_research_servers(args[2]);
        if (fincept)
            servers.insert(QString::fromLatin1(ca::kResearchFinceptServer), ca::claude_fincept_research_server(args[3], args[4], args[5]));
        return emit_json({{"mcpServers", servers},
                          {"allowedTools", QJsonArray::fromStringList(ca::claude_public_research_allowed_tools(fincept))}});
    }

    QFile input;
    if (!input.open(stdin, QIODevice::ReadOnly))
        return emit_json({{"error", "Could not read MCP metadata from stdin."}}, 2);
    constexpr qint64 limit = 4 * 1024 * 1024;
    const auto bytes = input.read(limit + 1);
    if (bytes.size() > limit)
        return emit_json({{"error", "MCP metadata exceeds the 4 MiB diagnostic limit."}}, 2);
    const auto inherited = ca::codex_mcp_names(bytes);
    if (!inherited)
        return emit_json({{"error", "MCP metadata has an invalid shape, server name, or transport type."}}, 2);
    auto overrides = ca::codex_public_research_overrides(args[2], *inherited);
    if (fincept)
        overrides += ca::codex_fincept_research_overrides(args[3], args[4], args[5]);
    return emit_json({{"args", QJsonArray::fromStringList(overrides)}});
}

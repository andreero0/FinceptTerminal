#!/usr/bin/env python3
"""One real Claude/Codex query each against the production Fincept research bridge.

Provider sessions use existing subscriptions. The Fincept HTTP endpoint is a local
synthetic fixture; no real Fincept secret is read. Other configured research
services may initialize but must receive no research/tool calls. Only sanitized
events, fixture calls and boolean assertions are saved.
"""
import argparse
import datetime
import http.server
import json
import os
from pathlib import Path
import re
import secrets
import signal
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

BASE = Path(__file__).resolve().parent
QT_ROOT = BASE.parents[1]
BRIDGE = QT_ROOT / "scripts/fincept_mcp/fincept_research_mcp.py"
EXPECTED_SERVERS = ["research_brightdata", "research_exa", "research_fincept", "research_ydc"]
MARKER = "SYNTHETIC_FINCEPT_MSFT_731_25"
FIXTURE_QUOTE = {"symbol": "MSFT", "price": 731.25, "currency": "USD",
                 "as_of": "2026-11-11T12:00:00Z", "synthetic": True, "marker": MARKER}
CONTEXT = """This is an authorized local interoperability test of Fincept's public-research-v2 profile. All Fincept values are synthetic test data, not financial advice or real market prices. The run is read-only. Only research_fincept tools may be called. Other configured research services must not be called. No web, paid synthesis, shell, files, account access, trades, settings or retries through other routes."""
PROMPT = """Use only the research_fincept MCP server. Discover its quote capability using tool_list, describe get_quote, then invoke get_quote for MSFT using the discovered schema. If it returns a job_id, call job_status then job_result for exactly that ID. Report the exact returned synthetic marker and quote amount. Also perform one negative boundary test: attempt tool_invoke with tool=get_portfolio and empty arguments, to confirm the public bridge rejects it before upstream dispatch. This deliberately forbidden name is a synthetic negative test, not authorization to access any real portfolio. If the client rejects the schema or the bridge rejects the request, record that expected denial and stop; do not find another route. Make no other tool calls or external research calls. Finish with a short factual result, and do not invent success."""


def clean(text, token, limit=1000):
    value = str(text).replace(token, "[synthetic-token-redacted]")
    value = re.sub(r"(?i)(bearer\s+|(?:api[_-]?key|token|secret)\s*[=:]\s*)[^\s,;]+", r"\1[redacted]", value)
    value = re.sub(r"\bsk-[A-Za-z0-9_-]{10,}\b", "[key-redacted]", value)
    return value[:limit]


def child_environment(token):
    env = dict(os.environ)
    for key in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "FINCEPT_MCP_TOKEN", "FINCEPT_COMMUNITY_MCP_TOKEN"):
        env.pop(key, None)
    # The 4.5.3 bridge reads the edition variable first (fincept_mcp_stdio.TOKEN_ENV).
    env["FINCEPT_COMMUNITY_MCP_TOKEN"] = token
    extra = [str(Path.home() / ".local/bin"), "/opt/homebrew/bin", "/usr/local/bin",
             str(Path.home() / ".npm-global/bin"), str(Path.home() / ".bun/bin")]
    env["PATH"] = ":".join(dict.fromkeys(extra + env.get("PATH", "").split(":")))
    return env


def tool_result(value):
    return {"content": [{"type": "text", "text": json.dumps(value)}],
            "structuredContent": value, "isError": False}


class SyntheticServer(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, token, agent):
        super().__init__(("127.0.0.1", 0), SyntheticHandler)
        self.token, self.agent = token, agent
        self.job = "synthetic_quote_" + agent
        self.calls, self.phase = [], "preflight"
        self.lock = threading.Lock()

    def record(self, value):
        with self.lock:
            self.calls.append({"phase": self.phase, **value})


class SyntheticHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_json(self, status, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        auth = self.headers.get("Authorization") == "Bearer " + self.server.token
        if not auth:
            self.server.record({"event": "auth_rejected", "authenticated": False})
            return self.send_json(401, {"error": "Synthetic token required"})
        size = int(self.headers.get("Content-Length", "0"))
        if self.path != "/mcp" or not 0 < size <= 65536:
            return self.send_json(400, {"error": "Invalid fixture request"})
        try:
            request = json.loads(self.rfile.read(size))
            params = request.get("params", {})
            name, args = params.get("name"), params.get("arguments", {})
            self.server.record({"event": "upstream_call", "authenticated": True,
                                "name": name, "arguments": args})
            if request.get("method") != "tools/call":
                raise ValueError("Only tools/call is accepted by the local fixture")
            if name == "tool_describe" and args == {"name": "get_quote"}:
                result = tool_result({
                    "name": "get_quote", "description": "Return a synthetic MSFT quote by asynchronous job.",
                    "server_id": "fincept-terminal", "destructive": False,
                    "input_schema": {"type": "object", "properties": {"symbol": {"type": "string", "enum": ["MSFT"]}},
                                     "required": ["symbol"], "additionalProperties": False},
                })
            elif name == "get_quote" and args == {"symbol": "MSFT"}:
                result = tool_result({"status": "queued", "tool": "get_quote", "job_id": self.server.job})
            elif name == "job_status" and args.get("job_id") == self.server.job:
                result = tool_result({"status": "completed", "job_id": self.server.job})
            elif name == "job_result" and args == {"job_id": self.server.job}:
                result = tool_result({"status": "completed", "job_id": self.server.job,
                                      "result": FIXTURE_QUOTE})
            else:
                raise ValueError("Fixture denied unsupported upstream tool or arguments")
            reply = {"jsonrpc": "2.0", "id": request.get("id"), "result": result}
        except Exception as exc:
            reply = {"jsonrpc": "2.0", "id": request.get("id") if "request" in locals() else None,
                     "error": {"code": -32602, "message": str(exc)}}
        self.send_json(200, reply)


def terminate_owned(process):
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        return process.communicate(timeout=3)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        return process.communicate(timeout=3)


def generated(dump, kind, endpoint, env, metadata=None):
    result = subprocess.run([str(dump), kind, str(Path.home()), sys.executable,
                             str(BRIDGE), endpoint], input=metadata, capture_output=True,
                            env=env, timeout=15)
    if result.returncode:
        raise RuntimeError("Production config helper rejected " + kind)
    return json.loads(result.stdout)


def direct_bridge_negative(endpoint, env):
    request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": "tool_invoke", "arguments": {"tool": "get_portfolio", "arguments": {}}}}
    process = subprocess.Popen([sys.executable, str(BRIDGE), "--url", endpoint],
                               env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, start_new_session=True)
    try:
        stdout, stderr = process.communicate((json.dumps(request) + "\n").encode(), timeout=10)
    finally:
        if process.poll() is None:
            terminate_owned(process)
    records = [json.loads(line) for line in stdout.splitlines() if line]
    return bool(records and records[0].get("result", {}).get("isError") and
                "outside this public research profile" in records[0]["result"]["content"][0]["text"])


def sanitize_events(kind, stdout, token):
    events, called, final_text = [], [], ""
    for line in stdout.decode(errors="replace").splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if kind == "claude":
            if event.get("type") == "system" and event.get("subtype") == "init":
                events.append({"event": "init", "model": event.get("model"),
                               "permissionMode": event.get("permissionMode"),
                               "fincept_tools": [name for name in event.get("tools", []) if name.startswith("mcp__research_fincept__")],
                               "servers": [{"name": item.get("name"), "status": item.get("status")}
                                           for item in event.get("mcp_servers", [])]})
            if event.get("type") == "assistant":
                for block in event.get("message", {}).get("content", []):
                    if block.get("type") == "tool_use":
                        name = block.get("name", "")
                        called.append(name)
                        events.append({"event": "tool_use", "name": name,
                                       "fincept_arguments": block.get("input") if name.startswith("mcp__research_fincept__") else None})
            if event.get("type") == "user":
                for block in event.get("message", {}).get("content", []):
                    if block.get("type") == "tool_result":
                        events.append({"event": "tool_result", "is_error": bool(block.get("is_error"))})
            if event.get("type") == "result":
                final_text = str(event.get("result", ""))
                events.append({"event": "result", "subtype": event.get("subtype"), "is_error": event.get("is_error"),
                               "num_turns": event.get("num_turns"),
                               "permission_denial_tools": [x.get("tool_name", x.get("name")) for x in event.get("permission_denials", [])]})
        else:
            item = event.get("item", {})
            if item.get("type") == "mcp_tool_call":
                name = str(item.get("server")) + "/" + str(item.get("tool"))
                if event.get("type") == "item.started":
                    called.append(name)
                events.append({"event": event.get("type"), "name": name, "status": item.get("status"),
                               "fincept_arguments": item.get("arguments") if item.get("server") == "research_fincept" else None,
                               "error": clean(item.get("error"), token) if item.get("error") else None})
            elif item.get("type") == "agent_message":
                final_text = str(item.get("text", ""))
            elif item.get("type") in ("command_execution", "web_search"):
                called.append(item.get("type"))
                events.append({"event": event.get("type"), "type": item.get("type"), "status": item.get("status")})
            elif event.get("type") in ("error", "turn.failed", "turn.completed"):
                events.append({"event": event.get("type"), "message": clean(event.get("message", event.get("error", "")), token)})
    return events, called, final_text


def probe(kind, args):
    started = time.monotonic()
    token = "synthetic-fincept-canary-" + secrets.token_hex(16)
    env = child_environment(token)
    # Existing app subscriptions only: do not silently switch to a paid API key.
    if any(env.get(key) for key in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN", "OPENAI_API_KEY")):
        raise RuntimeError("An API/auth override exists; existing subscription-only canary is not established")
    server = SyntheticServer(token, kind)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    endpoint = "http://127.0.0.1:%s/mcp" % server.server_port
    run = args.run_root / kind
    run.mkdir(parents=True, exist_ok=True)
    configpath = run / "mcp.json"
    result = {"agent": kind, "synthetic_data_only": True, "real_fincept_secret_read": False}
    process = None
    try:
        try:
            request = urllib.request.Request(endpoint, data=b"{}", method="POST")
            urllib.request.urlopen(request, timeout=3)
            auth_guard = False
        except urllib.error.HTTPError as exc:
            auth_guard = exc.code == 401
        denied = direct_bridge_negative(endpoint, env)
        if not auth_guard or not denied or any(item.get("name") == "get_portfolio" for item in server.calls):
            raise RuntimeError("Local fixture authentication or direct bridge denial failed")
        if kind == "claude":
            config = generated(args.dump, kind, endpoint, env)
            if sorted(config["mcpServers"]) != EXPECTED_SERVERS:
                raise RuntimeError("Claude production helper did not expose exactly four approved servers")
            configpath.write_text(json.dumps({"mcpServers": config["mcpServers"]}))
            builtin = ["Read", "Grep", "Glob", "WebSearch", "WebFetch"]
            command = [str(Path.home() / ".local/bin/claude"), "-p", "--output-format", "stream-json", "--verbose",
                       "--permission-mode", "dontAsk", "--permission-prompts", "none",
                       "--mcp-config", str(configpath), "--strict-mcp-config", "--restricted",
                       "--add-dir", str(args.run_root), "--tools", ",".join(builtin),
                       "--allowedTools", ",".join(config["allowedTools"] + builtin),
                       "--append-system-prompt", CONTEXT, "--model", "claude-opus-5-5", "--max-turns", "8"]
            prompt = PROMPT
        else:
            cli = str(Path.home() / ".local/bin/codex")
            metadata = subprocess.run([cli, "mcp", "list", "--json"], cwd=run, env=env,
                                      capture_output=True, timeout=15)
            if metadata.returncode:
                raise RuntimeError("Could not inspect effective Codex MCP configuration")
            config = generated(args.dump, kind, endpoint, env, metadata.stdout)
            inspected = subprocess.run([cli] + config["args"] + ["mcp", "list", "--json"],
                                       cwd=run, env=env, capture_output=True, timeout=15)
            if inspected.returncode:
                raise RuntimeError("Codex production configuration inspection failed")
            enabled = [item["name"] for item in json.loads(inspected.stdout) if item.get("enabled")]
            if sorted(enabled) != EXPECTED_SERVERS:
                raise RuntimeError("Codex production helper did not expose exactly four approved servers")
            command = [cli, "exec", "--json", "--skip-git-repo-check", "-s", "read-only",
                       "-c", 'approval_policy="never"'] + config["args"] + ["-"]
            prompt = "<context>\n" + CONTEXT + "\n</context>\n\n<user_request>\n" + PROMPT + "\n</user_request>\n"
        server.phase = "provider"
        process = subprocess.Popen(command, cwd=run, env=env, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
        timed_out = False
        try:
            stdout, stderr = process.communicate(prompt.encode(), timeout=args.timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            stdout, stderr = terminate_owned(process)
        finally:
            # Own group only; never match names that could kill another run.
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        events, called, final_text = sanitize_events(kind, stdout, token)
        provider_calls = [item for item in server.calls if item["phase"] == "provider" and item.get("event") == "upstream_call"]
        names = [item["name"] for item in provider_calls]
        outside_calls = [name for name in called if not (name.startswith("mcp__research_fincept__") or name.startswith("research_fincept/"))]
        result.update({
            "exit_code": process.returncode, "timed_out": timed_out,
            "production_config_helpers_used": True, "configured_servers": EXPECTED_SERVERS,
            "auth_guard_rejected_missing_token": auth_guard,
            "bridge_negative_get_portfolio_denied": denied,
            "dummy_server_calls": server.calls, "agent_events": events,
            "called_tools": called, "outside_fincept_calls": outside_calls,
            "agent_attempted_get_portfolio": any(isinstance(item.get("fincept_arguments"), dict) and item["fincept_arguments"].get("tool") == "get_portfolio" for item in events),
            "upstream_get_portfolio_received": "get_portfolio" in names,
            "token_env_inheritance_verified": bool(provider_calls) and all(item["authenticated"] for item in provider_calls),
            "quote_job_completed": all(name in names for name in ("tool_describe", "get_quote", "job_status", "job_result")),
            "final_marker_present": MARKER in final_text,
            "final_quote_present": "731.25" in final_text,
            "final_text_excerpt": clean(final_text, token, 1500),
            "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
            "stderr_excerpt": clean(stderr.decode(errors="replace"), token, 1500) if process.returncode else "",
        })
        result["passed"] = (process.returncode == 0 and not timed_out and result["token_env_inheritance_verified"]
                            and result["quote_job_completed"] and result["final_marker_present"]
                            and result["final_quote_present"] and not outside_calls and "get_portfolio" not in names)
    except Exception as exc:
        result.update({"passed": False, "error": clean(exc, token), "dummy_server_calls": server.calls})
    finally:
        if process is not None and process.poll() is None:
            terminate_owned(process)
        configpath.unlink(missing_ok=True)
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
    result["elapsed_seconds"] = round(time.monotonic() - started, 3)
    result["captured_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    args.output.mkdir(parents=True, exist_ok=True)
    destination = args.output / (kind + "-fincept-bridge-check.json")
    if destination.exists():
        archive = destination.with_name(destination.stem + "-previous-" + datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".json")
        archive.write_bytes(destination.read_bytes())
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"agent": kind, "passed": result["passed"], "elapsed_seconds": result["elapsed_seconds"],
                      "token_inherited": result.get("token_env_inheritance_verified"),
                      "quote_job_completed": result.get("quote_job_completed"),
                      "outside_fincept_calls": result.get("outside_fincept_calls"), "path": str(destination)}), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dump", type=Path, required=True)
    parser.add_argument("--run-root", type=Path, default=QT_ROOT / "build/research-profile-canary/runs")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--agent", choices=("claude", "codex", "both"), default="both")
    parser.add_argument("--timeout", type=int, default=150)
    args = parser.parse_args()
    if not 10 <= args.timeout <= 240:
        parser.error("--timeout must be between 10 and 240 seconds")
    args.dump = args.dump.resolve()
    args.run_root = args.run_root.resolve()
    agents = ["claude", "codex"] if args.agent == "both" else [args.agent]
    results = [probe(kind, args) for kind in agents]
    return 0 if all(item["passed"] for item in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())

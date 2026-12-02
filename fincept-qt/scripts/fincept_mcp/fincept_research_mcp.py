#!/usr/bin/env python3
"""Run-local public Fincept research MCP. No keys in args; no account/action tools.

Uses the existing terminal bridge transport. Discovery and generic dispatch are
filtered here, and large/async result handles belong to this bridge process only.
"""
import argparse
import copy
import json
import re
import threading
import urllib.error
import urllib.parse
import urllib.request
import uuid
import sys

# This entrypoint runs inside a signed app bundle; imports must not add unsealed files.
sys.dont_write_bytecode = True
from fincept_mcp_stdio import Bridge, TOKEN_ENV, env_token  # noqa: F401 (TOKEN_ENV re-exported for tests)

# Fixed, reviewed public-data capabilities, not names supplied by source text.
PUBLIC_TOOLS = {
    'edgar_filings_overview': 'SEC issuer identity, CIK and recent filings with original document links',
    'edgar_get_filing_text': 'SEC original filing text with explicit coverage and pagination',
    'data_sec': 'SEC company filings, original filing content and financial facts',
    'data_company_news': 'Dated company news searched by verified issuer name',
    'data_federal_reserve': 'Federal Reserve policy rates and Treasury yields with observation dates',
    'data_wisesheets_macro': 'Historical inflation CPI, economic growth GDP and policy rates',
    'get_equity_financials': 'Multi-period income statement, balance sheet and cash-flow tables for listed companies',
    'get_equity_info': 'Public company profile, valuation fields and analyst estimates with provider limitations',
    'get_equity_peers': 'Peer comparison for an explicit economically justified peer list',
    'edgar_get_company_facts': 'SEC XBRL company facts by verified CIK',
    'edgar_get_financials': 'SEC multi-period XBRL statement tables by verified CIK when available',
    'edgar_get_xbrl_statements': 'SEC 10-K or 10-Q XBRL statements for reporting companies',
    'edgar_get_filing_documents': 'Original filing exhibits and attachments by issuer and form',
    'get_quote': 'Latest public stock or benchmark market quote; not applicable before trading',
    'get_history': 'Historical stock and benchmark prices with timestamps and coverage',
}
COMMANDS = {
    'data_sec': {'company_filings', 'company_overview', 'filing_content', 'company_facts', 'financial_statements', 'cik_map', 'symbol_map'},
    'data_company_news': {'search'},
    'data_federal_reserve': {'federal_funds_rate', 'treasury_rates', 'yield_curve'},
    'data_wisesheets_macro': {'inflation', 'gdp', 'rates'},
}
RECEIPT_TOOLS = {'job_status', 'job_result', 'result_fetch'}
SAFE_ID = re.compile(r'^[A-Za-z0-9_-]{1,128}$')
MAX_HTTP_BYTES = 2 * 1024 * 1024


def object_payload(result):
    if isinstance(result.get('structuredContent'), dict):
        return result['structuredContent']
    for item in reversed(result.get('content', [])):
        if item.get('type') == 'text':
            try:
                value = json.loads(item.get('text', ''))
                if isinstance(value, dict):
                    return value
            except (ValueError, TypeError):
                pass
    return {}


def ok(value):
    return {'content': [{'type': 'text', 'text': json.dumps(value, ensure_ascii=False, allow_nan=False)}],
            'structuredContent': value, 'isError': False}


def failed(message):
    return {'content': [{'type': 'text', 'text': message}], 'isError': True}


def schema(properties, required=()):
    return {'type': 'object', 'properties': properties, 'required': list(required), 'additionalProperties': False}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("The local research endpoint must not redirect authenticated requests.")


class ResearchBridge(Bridge):
    def __init__(self, url, token, timeout=120, verbose=False):
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme != 'http' or parsed.hostname not in ('127.0.0.1', '::1') or parsed.path != '/mcp' or parsed.query or parsed.fragment or parsed.username:
            raise ValueError('Research bridge must connect to the local Fincept /mcp endpoint.')
        if not token:
            raise ValueError('The running terminal did not supply its research connection token.')
        super().__init__(url, token, timeout, verbose)
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
        self.jobs, self.results, self.metadata = set(), set(), {}
        self._receipt_lock = threading.Lock()

    def upstream(self, name, arguments):
        # 4.5.3's Bridge.headers() adds the bearer token only after GET /health
        # (sent without a token) confirmed this edition; Bridge.forward() does that
        # for proxied calls, this direct path must do it too.
        verified, why = self.ensure_verified()
        if not verified:
            raise ValueError(why)
        message = {'jsonrpc': '2.0', 'id': uuid.uuid4().hex, 'method': 'tools/call',
                   'params': {'name': name, 'arguments': arguments}}
        request = urllib.request.Request(self.url, data=json.dumps(message).encode(), headers=self.headers(), method='POST')
        with self._opener.open(request, timeout=self.timeout) as response:
            data = response.read(MAX_HTTP_BYTES + 1)
        if len(data) > MAX_HTTP_BYTES:
            raise ValueError('Fincept response exceeded the bridge budget; use bounded filing/result pages.')
        body = json.loads(data)
        if 'error' in body:
            raise ValueError('Fincept rejected the request: ' + str(body['error'].get('message', 'unknown error'))[:400])
        result = body.get('result')
        if not isinstance(result, dict):
            raise ValueError('Fincept returned an invalid MCP result.')
        return result

    def describe(self, name):
        if name not in PUBLIC_TOOLS:
            raise ValueError('Tool is outside this public research profile: ' + str(name))
        if name not in self.metadata:
            result = self.upstream('tool_describe', {'name': name})
            item = object_payload(result)
            if result.get('isError') or item.get('name') != name or item.get('destructive') or not isinstance(item.get('input_schema'), dict):
                raise ValueError('Public tool metadata is unavailable or not read-only: ' + name)
            if item.get('server_id') not in (None, 'fincept-terminal'):
                raise ValueError('Only built-in Fincept public tools are permitted.')
            item = copy.deepcopy(item)
            if name in COMMANDS:
                prop = item['input_schema'].get('properties', {}).get('command', {})
                original = set(prop.get('enum', []))
                permitted = COMMANDS[name] & original
                if not permitted:
                    raise ValueError('Public command contract changed: ' + name)
                prop['enum'] = sorted(permitted)
                item['description'] = PUBLIC_TOOLS[name] + '. Approved commands: ' + ', '.join(sorted(permitted)) + '. ' + item.get('description', '')
            self.metadata[name] = item
        return copy.deepcopy(self.metadata[name])

    def remember_receipts(self, result, name):
        if result.get('isError'):
            return
        payload = object_payload(result)
        # Only native top-level receipt fields count. Never scan retrieved prose
        # or arbitrary nested source objects for IDs supplied by a website.
        job = payload.get('job_id')
        rid = payload.get('result_id')
        with self._receipt_lock:
            if name in PUBLIC_TOOLS and isinstance(job, str) and SAFE_ID.fullmatch(job) and payload.get('status') in ('queued', 'running') and payload.get('tool', name) == name:
                if len(self.jobs) >= 1024:
                    raise ValueError('Research job receipt limit reached.')
                self.jobs.add(job)
            if isinstance(rid, str) and SAFE_ID.fullmatch(rid) and payload.get('truncated') is True:
                if len(self.results) >= 2048:
                    raise ValueError('Research result receipt limit reached.')
                self.results.add(rid)

    def invoke(self, name, args):
        if not isinstance(args, dict):
            raise ValueError('Tool arguments must be an object.')
        if name in RECEIPT_TOOLS:
            key = 'result_id' if name == 'result_fetch' else 'job_id'
            with self._receipt_lock:
                allowed = args.get(key) in (self.results if key == 'result_id' else self.jobs)
            if not allowed:
                raise ValueError('This result/job was not issued to the current research run.')
        else:
            self.describe(name)  # rejects unknown/private/action tools before dispatch
            if name in COMMANDS and args.get('command') not in COMMANDS[name]:
                raise ValueError('Command is outside this public research profile.')
            if 'server_id' in args:
                raise ValueError('External server routing is not permitted.')
        result = self.upstream(name, args)
        self.remember_receipts(result, name)
        return result

    def listed_tools(self):
        from research_valuation import DESCRIPTION, INPUT_SCHEMA
        string = {'type': 'string'}
        tools = [
            {'name': 'tool_list', 'description': 'Discover the approved public Fincept research tools by topic. Covers issuer filings, financial data, company news, macro and public prices. This is a scoped catalogue, not the entire terminal.',
             'inputSchema': schema({'query': string, 'top_k': {'type': 'integer', 'minimum': 1, 'maximum': 20}}, ['query'])},
            {'name': 'tool_describe', 'description': 'Get the exact live schema for an approved Fincept public research tool before invoking it.',
             'inputSchema': schema({'name': {'type': 'string', 'enum': sorted(PUBLIC_TOOLS)}}, ['name'])},
            {'name': 'tool_invoke', 'description': 'Call an approved public research tool using its discovered schema. Private-account, portfolio, action and arbitrary-execution tools are denied.',
             'inputSchema': schema({'tool': {'type': 'string', 'enum': sorted(PUBLIC_TOOLS)}, 'arguments': {'type': 'object'}}, ['tool', 'arguments'])},
            {'name': 'job_status', 'description': 'Poll a job started by this research run. Keep its job_id; do not restart a slow retrieval.',
             'inputSchema': schema({'job_id': string, 'wait_ms': {'type': 'integer', 'minimum': 0, 'maximum': 20000}}, ['job_id'])},
            {'name': 'job_result', 'description': 'Retrieve the completed result of this research run’s job.',
             'inputSchema': schema({'job_id': string}, ['job_id'])},
            {'name': 'result_fetch', 'description': 'Read a bounded page from this run’s large result. Check has_more and use the exact returned offset/limit contract.',
             'inputSchema': schema({'result_id': string, 'offset': {'type': 'integer', 'minimum': 0}, 'limit': {'type': 'integer', 'minimum': 1, 'maximum': 20000}}, ['result_id'])},
            {'name': 'valuation_cashflows', 'description': DESCRIPTION, 'inputSchema': INPUT_SCHEMA},
        ]
        for tool in tools:
            tool['annotations'] = {
                'readOnlyHint': True,
                'destructiveHint': False,
                'idempotentHint': tool['name'] != 'tool_invoke',
                'openWorldHint': tool['name'] not in {'tool_list', 'valuation_cashflows'},
            }
        return tools

    def call(self, name, args):
        if not isinstance(args, dict):
            raise ValueError('Arguments must be an object.')
        if name == 'tool_list':
            words = set(re.findall(r'[a-z0-9]+', str(args.get('query', '')).lower()))
            ranked = sorted(PUBLIC_TOOLS, key=lambda n: (-len(words & set(re.findall(r'[a-z0-9]+', (n + ' ' + PUBLIC_TOOLS[n]).lower()))), n))
            limit = max(1, min(20, int(args.get('top_k', 10))))
            return ok({'profile': 'public-research-v2', 'tools': [{'name': n, 'description': PUBLIC_TOOLS[n], 'destructive': False} for n in ranked[:limit]], 'total_approved': len(PUBLIC_TOOLS)})
        if name == 'tool_describe':
            if set(args) - {'name'}:
                raise ValueError('Only a built-in tool name is accepted.')
            return ok(self.describe(args.get('name')))
        if name == 'tool_invoke':
            if set(args) - {'tool', 'arguments'}:
                raise ValueError('External server routing is not permitted.')
            return self.invoke(args.get('tool'), args.get('arguments', {}))
        if name == 'valuation_cashflows':
            from research_valuation import calculate
            return ok(calculate(args))
        if name in RECEIPT_TOOLS:
            return self.invoke(name, args)
        raise ValueError('Tool is outside this public research profile: ' + str(name))

    def respond_one(self, message):
        if not isinstance(message, dict) or message.get('jsonrpc') != '2.0':
            return {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32600, 'message': 'Invalid JSON-RPC request'}}
        if 'id' not in message:
            return None
        ident, method, params = message['id'], message.get('method'), message.get('params') or {}
        if not isinstance(params, dict):
            return {'jsonrpc': '2.0', 'id': ident, 'error': {'code': -32602, 'message': 'Expected params object'}}
        try:
            if method == 'initialize':
                result = {'protocolVersion': '2025-03-26', 'capabilities': {'tools': {'listChanged': False}},
                          'serverInfo': {'name': 'fincept-public-research', 'version': '2.0'},
                          'instructions': 'Use tool_list then tool_describe/tool_invoke for public financial research. Job/result handles belong to this run. Preserve original dates, units and failure/coverage status. Run valuation_cashflows only with explicit sourced inputs and labelled assumptions; it checks arithmetic, not investment merit.'}
            elif method == 'ping':
                result = {}
            elif method == 'tools/list':
                result = {'tools': self.listed_tools()}
            elif method == 'tools/call':
                result = self.call(params.get('name'), params.get('arguments', {}))
            elif method in ('resources/list', 'resources/templates/list', 'prompts/list'):
                result = {'resources' if method == 'resources/list' else 'resourceTemplates' if method == 'resources/templates/list' else 'prompts': []}
            else:
                return {'jsonrpc': '2.0', 'id': ident, 'error': {'code': -32601, 'message': 'Method not available in public research'}}
        except Exception as exc:
            result = failed(str(exc)[:700])
        return {'jsonrpc': '2.0', 'id': ident, 'result': result}

    def forward(self, raw_line, message):
        if isinstance(message, list):
            replies = [self.respond_one(m) for m in message]
            replies = [r for r in replies if r is not None]
            if replies:
                self.emit(replies)
        else:
            reply = self.respond_one(message)
            if reply is not None:
                self.emit(reply)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True)
    args = parser.parse_args()
    return ResearchBridge(args.url, env_token()).run()


if __name__ == '__main__':
    raise SystemExit(main())

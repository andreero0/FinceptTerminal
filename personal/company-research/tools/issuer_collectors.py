"""Issuer-aware public collection using the installed Fincept Python resources.
Embedded into Nodes by build_workflow.py; no credentials, arbitrary commands or model calls.
Every expected absence is data with a reason, not a fabricated successful result.
"""
import datetime
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import urllib.parse

INSTALLED_SCRIPTS = Path('/Applications/FinceptTerminal.app/Contents/Resources/scripts')
SOURCE_STATES = {'success', 'partial', 'empty', 'not_applicable', 'unavailable', 'error'}
MAX_SOURCE_BYTES = 24 * 1024 * 1024
MAX_EVIDENCE_BYTES = 28 * 1024 * 1024
SCRIPT_NAMES = {'yfinance_data.py', 'fetch_company_news.py', 'fetch_peers.py',
                'federal_reserve_data.py', 'wisesheets_macro_data.py', 'sec_filing_content.py'}
EMPTY_STRINGS = {'', 'n/a', 'na', 'none', 'null', 'unknown'}
PERIODIC_ANNUAL = {'10-K', '20-F', '40-F'}
PERIODIC_QUARTERLY = {'10-Q', '6-K'}
REGISTRATION = {'S-1', 'F-1', 'S-3', 'F-3'}


def meaningful(value):
    if value is None or isinstance(value, bool): return False
    if isinstance(value, (int, float)): return math.isfinite(value)
    if isinstance(value, str):
        return value.strip().lower() not in EMPTY_STRINGS and not re.search(r'would be implemented here|^\s*(Section|SectionNode|Attachment)\s*\(', value, re.I)
    if isinstance(value, list): return any(meaningful(x) for x in value)
    if isinstance(value, dict): return any(meaningful(v) for k, v in value.items() if k not in {'symbol','ticker','timestamp','retrieved_at','currency','success','source','provider','count'})
    return False


def _clean(value):
    return str(value).strip() if meaningful(value) else ''


def _unwrap_result(value):
    for unused in range(5):
        if isinstance(value, dict) and isinstance(value.get('data'), (dict,list)) and ('success' in value or set(value) <= {'data','message','status'}): value=value['data']
        else: break
    return value


def fincept_call(script, args, timeout=40):
    """Fixed script allowlist; parameters are argv, never shell expressions."""
    if script == 'edgar':
        if not args or args[0] not in {'research_filings','research_financials'}: raise ValueError('Unsupported SEC command')
        command=[sys.executable, '-m', 'mcp.edgar.main', *map(str,args)]
    elif script in SCRIPT_NAMES:
        command=[sys.executable, str(INSTALLED_SCRIPTS/script), *map(str,args)]
    else: raise ValueError('Unsupported Fincept resource')
    if not INSTALLED_SCRIPTS.is_dir(): return {'success':False,'error':'Installed Fincept Python resources are unavailable','availability':'unavailable'}
    try:
        done=subprocess.run(command,cwd=str(INSTALLED_SCRIPTS),capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout,check=False)
    except subprocess.TimeoutExpired:
        return {'success':False,'error':f'{script} exceeded its {timeout}-second retrieval limit','availability':'unavailable'}
    except OSError as exc:
        return {'success':False,'error':f'{script} could not start: {str(exc)[:300]}','availability':'unavailable'}
    if len(done.stdout.encode('utf-8'))>MAX_SOURCE_BYTES: return {'success':False,'error':'Resource response exceeded archive limit','availability':'error'}
    result=None
    try: result=json.loads(done.stdout)
    except ValueError:
        for line in reversed(done.stdout.splitlines()):
            try: candidate=json.loads(line)
            except ValueError: continue
            if isinstance(candidate,(dict,list)): result=candidate;break
    if result is None: return {'success':False,'error':f'{script} returned no JSON (exit {done.returncode})','availability':'error'}
    if done.returncode and not (isinstance(result,dict) and (result.get('error') or result.get('success') is False)):
        return {'success':False,'error':f'{script} exited {done.returncode}','availability':'error','partial_response':result}
    return result


def source_result(sid,name,tool,payload,availability=None,reason=None,**extra):
    body=_unwrap_result(payload)
    error = payload.get('error') if isinstance(payload,dict) else None
    if availability is None:
        if isinstance(payload,dict) and (payload.get('success') is False or error): availability=payload.get('availability','unavailable' if payload.get('code') in {'no_data','not_found'} else 'error')
        else: availability='success' if meaningful(body) else 'empty'
    if availability not in SOURCE_STATES: availability='error'
    usable=availability in {'success','partial'} and meaningful(body)
    if availability in {'success','partial'} and not usable: availability='empty'
    # Legacy state retained for older consumers; availability is the explicit v9 contract.
    status={'success':'returned','unavailable':'unavailable'}.get(availability,availability)
    raw=payload  # Availability/reason live in the source envelope; preserve provider payload shape.
    stored=save_runtime_json(raw,sid)
    return {'record_kind':'source','source_id':sid,'name':name,'tool':tool,
            'status':status,'availability':availability,'usable':usable,
            'retrieved_at':utc_now(),'error':[str(error)[:800]] if error else [],
            'reason':reason,'requested_sections_missing_or_empty':[],**stored,**extra,
            'response':f'{sid} · {name}: {availability}'+(f' — {reason}' if reason else '')}


def base_form(form):
    return str(form or '').split('/')[0].upper()


def validate_filing(row,cik):
    if not isinstance(row,dict): return None
    accession=str(row.get('accession') or row.get('accessionNumber') or '')
    url=str(row.get('url') or row.get('filing_url') or '')
    parsed=urllib.parse.urlsplit(url)
    match=re.fullmatch(r'/Archives/edgar/data/(\d+)/(\d{18})/([^/]+)',parsed.path)
    if parsed.scheme!='https' or parsed.hostname!='www.sec.gov' or parsed.query or parsed.fragment or parsed.username or parsed.port not in (None,443) or not match: return None
    if int(match[1])!=int(cik) or match[2]!=accession.replace('-',''): return None
    if match[3].lower()==(accession+'-index.htm').lower(): return None  # Filing index is not the primary document.
    if not re.fullmatch(r'\d{10}-\d{2}-\d{6}',accession): return None
    filed=str(row.get('filed') or row.get('filingDate') or '')[:10]
    try: datetime.date.fromisoformat(filed)
    except ValueError: return None
    if filed>datetime.datetime.now(datetime.timezone.utc).date().isoformat(): return None
    return {'form':str(row.get('form') or ''),'filed':filed,'period':str(row.get('period') or row.get('reportDate') or ''),
            'accession':accession,'url':url,'index_url':row.get('index_url') or row.get('filing_detail_url'),
            'description':row.get('description') or row.get('primaryDocDescription') or ''}


def identify_company(config,call=fincept_call):
    ticker=config['ticker']
    raw=call('edgar',['research_filings',ticker,100],60)
    body=_unwrap_result(raw)
    if not isinstance(body,dict) or raw.get('success') is False: raise ValueError('SEC issuer identity could not be verified: '+str(raw.get('error','no issuer profile'))[:250])
    cik=body.get('cik');name=_clean(body.get('name'))
    observed=str(body.get('ticker') or '').upper()
    if not name or not str(cik).isdigit() or not 0<int(cik)<10**10 or observed!=ticker:
        raise ValueError('SEC profile has missing or conflicting issuer identity; collection stopped')
    filings=[valid for row in body.get('filings',[]) if (valid:=validate_filing(row,cik))]
    if not filings: raise ValueError('No issuer-bound SEC filing documents were returned; collection stopped')
    filings.sort(key=lambda row:(row['filed'],row['accession']),reverse=True)
    forms={base_form(x['form']) for x in filings}
    regime='periodic' if forms & PERIODIC_ANNUAL else 'registration' if forms & REGISTRATION or any(x.startswith('424B') for x in forms) else 'other'
    identity={'ticker':ticker,'name':name,'cik':int(cik),'sic':body.get('sic'),'industry':body.get('industry'),
              'exchanges':body.get('exchanges',[]),'fiscal_year_end':body.get('fiscal_year_end'),
              'reporting_regime':regime,'listing_status':'unverified',
              'listing_note':'SEC registration forms or an exchange field alone do not prove trading has begun or that it has not begun.',
              'source_url':f'https://data.sec.gov/submissions/CIK{int(cik):010d}.json','filings':filings,
              'filing_count_returned':len(filings),'filing_count_total':body.get('total_filings'),
              'rejected_filing_records':len(body.get('filings',[]))-len(filings)}
    identity_source=source_result('S00','SEC issuer identity and reporting regime','edgar_filings_overview',identity)
    index_source=source_result('S08','Issuer-bound SEC filing inventory','edgar_filings_overview',{'ticker':ticker,'cik':int(cik),'filings':filings},call_shared_with='S00')
    return {**config,'issuer':identity,'identity_sources':[identity_source,index_source],
            'response':f'Identified {name} (CIK {int(cik)}); {regime} filing route. Trading status must still be verified.'}


def filing_plan(issuer):
    filings=issuer['filings']; regime=issuer['reporting_regime']
    annual=[x for x in filings if base_form(x['form']) in PERIODIC_ANNUAL]
    registrations=[x for x in filings if base_form(x['form']) in REGISTRATION or base_form(x['form']).startswith('424B')]
    primary=(annual if regime=='periodic' else registrations) or filings
    chosen=primary[0]
    secondary=None
    if '/' in chosen['form']:
        secondary=next((x for x in primary if x['form']==base_form(chosen['form']) and x['filed']<=chosen['filed']),None)
    if secondary is None and regime=='periodic':
        secondary=next((x for x in filings if base_form(x['form']) in PERIODIC_QUARTERLY and x['filed']>=chosen['filed']),None)
    extras=[x for x in filings if x not in [chosen,secondary] and (base_form(x['form']) in {'8-K','6-K','DEF 14A','DEFA14A','SC 13D','SC 13G'} or (base_form(x['form']) in PERIODIC_QUARTERLY and x['filed']>=chosen['filed']))]
    # When an amendment consumes S06, a newer quarterly report still has priority.
    extras.sort(key=lambda x:(base_form(x['form']) in PERIODIC_QUARTERLY,x['filed']),reverse=True)
    return chosen,secondary,extras


def fetch_filing(row,issuer,call=fincept_call):
    checked=validate_filing(row,issuer['cik'])
    if not checked: return {'success':False,'error':'Filing URL/accession/CIK binding failed'}
    raw=call('sec_filing_content.py',[checked['url'],0,2000000],60)
    body=_unwrap_result(raw)
    if not isinstance(body,dict) or raw.get('success') is False: return raw
    expected=checked['accession'].replace('-','')
    actual=str(body.get('accession_number','')).replace('-','')
    if str(body.get('cik','')).lstrip('0')!=str(issuer['cik']) or actual!=expected or body.get('url')!=checked['url']:
        return {'success':False,'error':'Retrieved filing identity differs from selected SEC record'}
    text=body.get('text','')
    if not isinstance(text,str) or len(text.strip())<500 or not meaningful(text):
        return {'success':False,'error':'SEC reader did not return meaningful filing prose'}
    full_hash=body.get('text_sha256');total=body.get('total_characters')
    if not re.fullmatch('[0-9a-f]{64}',str(full_hash)) or not isinstance(total,int): return {'success':False,'error':'Filing text digest/length metadata missing'}
    pages=[text];offset=len(text)
    # One extra page bounds collection at four million characters/document.
    if body.get('has_more'):
        next_raw=call('sec_filing_content.py',[checked['url'],offset,2000000],60);next_body=_unwrap_result(next_raw)
        if isinstance(next_body,dict) and next_raw.get('success') is not False and next_body.get('text_sha256')==full_hash and next_body.get('offset')==offset and next_body.get('url')==checked['url'] and str(next_body.get('cik','')).lstrip('0')==str(issuer['cik']) and str(next_body.get('accession_number','')).replace('-','')==expected and isinstance(next_body.get('text'),str):
            pages.append(next_body.get('text',''))
    text=''.join(pages);complete=len(text)==total
    if complete and hashlib.sha256(text.encode()).hexdigest()!=full_hash: return {'success':False,'error':'Complete filing text checksum mismatch'}
    return {'success':True,'data':{**body,**checked,'ticker':issuer['ticker'],'name':issuer['name'],'cik':issuer['cik'],
            'text':text,'returned_characters':len(text),'complete':complete,'truncated':not complete,'has_more':not complete,
            'next_offset':None if complete else len(text),'coverage_note':'Full primary document text, including tables and footnotes; exhibits linked in the filing are separate documents.' if complete else 'Bounded text excerpt; additional pages remain and must be retrieved before claiming complete review.'}}


def collect_filings(config,call=fincept_call):
    issuer=config['issuer'];primary,secondary,extras=filing_plan(issuer);sources=[]
    for sid,label,row in [('S05','Primary annual or registration filing — full document',primary),('S06','Original amendment base or later quarterly filing',secondary)]:
        if row:
            raw=fetch_filing(row,issuer,call);body=_unwrap_result(raw)
            state=None if raw.get('success') is False else 'success' if body.get('complete') else 'partial'
            sources.append(source_result(sid,label,'SEC filing_content',raw,state,selected_filing=row))
        else:sources.append(source_result(sid,label,'SEC filing inventory',{},'not_applicable','No additional applicable quarterly/original-amendment document exists in the returned issuer filing inventory.'))
    selected=extras[:2]; docs=[fetch_filing(row,issuer,call) for row in selected]
    successful=sum(x.get('success') is True for x in docs)
    complete=sum(x.get('success') is True and _unwrap_result(x).get('complete') is True for x in docs)
    state='not_applicable' if not extras else 'success' if complete==len(extras) else 'partial' if successful else 'unavailable'
    sources.append(source_result('S09','Material current-event and governance filings','SEC filing_content',{'documents':docs,'remaining_candidates':extras[2:]},state,
                                 'No relevant 8-K/6-K/proxy/ownership filing was present.' if not extras else 'At most two documents collected; remaining candidates require live Fincept review.'))
    return {'record_kind':'source_bundle','sources':sources}


QUOTE_INFO_CODE = '''import contextlib,io,json,sys,yfinance as yf
with contextlib.redirect_stdout(io.StringIO()): d=dict(yf.Ticker(sys.argv[1]).get_info() or {})
print(json.dumps(d,default=str,allow_nan=False))
'''

def quote_info(ticker):
    try:
        p=subprocess.run([sys.executable,'-c',QUOTE_INFO_CODE,ticker],cwd=str(INSTALLED_SCRIPTS),capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=25,check=False)
        return json.loads(p.stdout) if p.returncode==0 else {}
    except (subprocess.TimeoutExpired,ValueError,OSError): return {}


def collect_market(config,call=fincept_call,info_reader=quote_info):
    ticker=config['ticker'];d=info_reader(ticker);sources=[]
    price=d.get('regularMarketPrice');stamp=d.get('regularMarketTime')
    valid=isinstance(price,(int,float)) and not isinstance(price,bool) and math.isfinite(price) and price>0
    q={k:d.get(k) for k in ['symbol','longName','shortName','currency','financialCurrency','exchange','fullExchangeName','quoteType','marketState','regularMarketTime','regularMarketPrice','marketCap','sharesOutstanding']}
    q.update(ticker=ticker,price=price if valid else None,market_timestamp=None,source_provider='Yahoo Finance via Fincept Python environment')
    if valid and isinstance(stamp,(int,float)) and 0<stamp<=datetime.datetime.now(datetime.timezone.utc).timestamp():q['market_timestamp']=datetime.datetime.fromtimestamp(stamp,datetime.timezone.utc).isoformat()
    sources.append(source_result('S01','Regular-session price and provider quote time','Fincept yfinance provider',q,('success' if q['market_timestamp'] else 'partial') if valid else 'unavailable',('Price has no valid provider observation time; current ratios and event returns are withheld.' if valid and not q['market_timestamp'] else None) if valid else 'Provider supplies no valid regular-session quote. A registration filing is not evidence of a live trading price.'))
    mapping={'company_name':'longName','description':'longBusinessSummary','country':'country','sector':'sector','industry':'industry','currency':'currency','financial_currency':'financialCurrency','exchange':'exchange','market_cap':'marketCap','enterprise_value':'enterpriseValue','total_cash':'totalCash','total_debt':'totalDebt','shares_outstanding':'sharesOutstanding','total_revenue':'totalRevenue','free_cashflow':'freeCashflow'}
    overview={'symbol':ticker,**{k:d.get(v) for k,v in mapping.items()}}
    profile_state='success' if any(meaningful(overview.get(k)) for k in ['company_name','description','country','sector','industry','market_cap','total_revenue','total_cash','total_debt']) else 'empty'
    sources.append(source_result('S02','Provider company profile and reported valuation fields','Fincept yfinance provider',overview,profile_state))
    raw=call('yfinance_data.py',['financials',ticker],25);body=_unwrap_result(raw)
    tables=['income_statement','balance_sheet','cash_flow'];present=[k for k in tables if isinstance(body,dict) and _has_number(body.get(k))]
    state=None if isinstance(raw,dict) and (raw.get('error') or raw.get('success') is False) else 'success' if len(present)==3 else 'partial' if present else 'empty'
    sources.append(source_result('S03','Provider annual financial statement tables','Fincept yfinance_data financials',raw,state,missing_statement_tables=[x for x in tables if x not in present]))
    return {'record_kind':'source_bundle','sources':sources}


def collect_financial_metrics(config,call=fincept_call):
    forms={base_form(x['form']) for x in config['issuer']['filings']}
    if not forms & (PERIODIC_ANNUAL|PERIODIC_QUARTERLY):
        source=source_result('S04','SEC annual/quarterly structured financial metrics','edgar_research_financials',{},'not_applicable',
            'The returned filing history has no periodic annual/quarterly anchor for this extractor. Financial statements must be read from the registration document S05; this does not imply that financial statements do not exist.')
    else:
        raw=call('edgar',['research_financials',config['ticker']],60);body=_unwrap_result(raw)
        periods=[body.get(k) for k in ('annual','quarterly')] if isinstance(body,dict) else []
        metric_rows=[m for period in periods if isinstance(period,dict) for m in period.get('metrics',[]) if isinstance(m,dict)]
        state=None if _failed(raw) else 'success' if any(_numeric(m.get('value')) for m in metric_rows) else 'empty'
        source=source_result('S04','SEC annual/quarterly structured financial metrics','edgar_research_financials',raw,state)
    return {'record_kind':'source_bundle','sources':[source]}


def _failed(raw):
    return isinstance(raw,dict) and (raw.get('success') is False or bool(raw.get('error')))


def _rows(raw):
    body=_unwrap_result(raw)
    if isinstance(body,dict):body=body.get('data',[])
    return body if isinstance(body,list) else []


def _numeric(value):
    return isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value)


def _has_number(value):
    if _numeric(value):return True
    if isinstance(value,dict):return any(_has_number(x) for x in value.values())
    if isinstance(value,list):return any(_has_number(x) for x in value)
    return False


def _macro_has_observations(raw):
    for row in _rows(raw):
        if not isinstance(row,dict) or not row.get('date'):continue
        if any(_numeric(v) for k,v in row.items() if k not in {'date','timestamp','count','year','month','prior_year_value'}):return True
    return False


def collect_news(config,call=fincept_call):
    issuer=config['issuer'];name=issuer['name']
    raw=call('fetch_company_news.py',['search',name,20,'30d','en','US'],35);body=_unwrap_result(raw)
    articles=[x for x in _rows(raw) if isinstance(x,dict) and meaningful(x.get('title')) and str(x.get('url','')).startswith(('https://','http://'))]
    state=None if _failed(raw) else 'empty' if not articles else 'success' if all(x.get('published_date') for x in articles) else 'partial'
    return {'record_kind':'source_bundle','sources':[source_result('S07','Dated company news discovered by verified issuer name','Fincept company_news',raw,state,
            query_company=name,coverage_note='Discovery headlines/links are leads. Retrieve original article bodies with the approved live research tools before relying on material claims.') ]}


def collect_macro(config,call=fincept_call):
    today=datetime.datetime.now(datetime.timezone.utc).date();start=today-datetime.timedelta(days=45);prior=today-datetime.timedelta(days=1)
    queries=[('S10A','Federal funds rate','federal_reserve_data.py',['federal_funds_rate',start.isoformat(),today.isoformat()]),
             ('S10B','US Treasury yield curve','federal_reserve_data.py',['yield_curve',prior.isoformat()]),
             ('S10C','US CPI inflation','wisesheets_macro_data.py',['inflation',str(today.year-1),str(today.year)])]
    sources=[]
    for sid,name,script,args in queries:
        raw=call(script,args,35)
        state=None if _failed(raw) else 'success' if _macro_has_observations(raw) else 'empty'
        sources.append(source_result(sid,name,'Fincept '+script,raw,state,requested_arguments=args,coverage_note='US macro baseline; selected issuer/geography may require additional central-bank, FX, commodity or industry data via live tools. Preserve each series observation date.'))
    return {'record_kind':'source_bundle','sources':sources}


def collect_peers(config,call=fincept_call):
    raw=call('fetch_peers.py',[config['ticker'],6],25)
    body=_unwrap_result(raw);peers=body.get('peers',[]) if isinstance(body,dict) else []
    state=None if _failed(raw) else 'success' if isinstance(peers,list) and any(isinstance(x,str) and x!=config['ticker'] and re.fullmatch(r'[A-Z][A-Z0-9.\-]{0,14}',x) for x in peers) else 'empty'
    return {'record_kind':'source_bundle','sources':[source_result('S11','Industry peer candidates','Fincept fetch_peers',raw,state,
            coverage_note='Provider-selected peer candidates are discovery only. Verify business comparability, valuation dates, share count, currency and financial periods. If empty/unavailable, use live issuer/industry research; do not manufacture a comparator list.') ]}


def assemble_collection(inputs):
    entries=list(records(inputs));cfg=next((x for x in entries if x.get('record_kind')=='config' and x.get('issuer')),None)
    if not cfg: raise ValueError('Verified issuer configuration missing before package assembly')
    collected=list(cfg['identity_sources'])
    for item in entries:
        if item.get('record_kind')=='source_bundle': collected.extend(item.get('sources',[]))
    unique={x['source_id']:x for x in collected};sources=[hydrate_source(unique[k]) for k in sorted(unique)]
    usable=sum(x.get('usable') is True for x in sources)
    limitations=['Collection coverage is explicit per source; absent/inapplicable data is not a successful retrieval.',
       'SEC issuer identity is bound by CIK and filing accession/URL. Listing/trading status still needs confirmation from the prospectus, exchange or issuer.',
       'Complete filing text includes tables/footnotes but retrieval does not establish that a human or model reviewed every statement. Linked exhibits require separate retrieval.',
       'Provider peer/news results are discovery leads. Verify material claims and comparisons against original sources.',
       'US macro is a baseline; the live research plan must add only economically relevant regional, industry, FX and commodity resources.',
       'Ratios/calculations are arithmetic guards, not a validation of accounting scope, forward forecasts or investment suitability.']
    config={k:v for k,v in cfg.items() if k not in {'identity_sources','response'}}
    raw={'workflow':'Company Research','config':config,'assembled_at':utc_now(),'sources':sources,
         'validated_calculations':annual_calculations(sources),'limitations':limitations,
         'archive_definition':'All bounded payloads returned by the issuer-aware collectors, including explicit truncation/absence metadata.'}
    compact={'config':config,'assembled_at':raw['assembled_at'],'sources':[compact_source(s,6000 if s['source_id'] not in {'S05','S06','S09'} else 14000) for s in sources],
             'validated_calculations':raw['validated_calculations'],'limitations':limitations}
    if len(json.dumps(raw,ensure_ascii=False,allow_nan=False,indent=2).encode('utf-8'))>MAX_EVIDENCE_BYTES:
        raise ValueError('Full evidence exceeds the 28 MiB package limit. Source files are preserved; reduce filing collection or retrieve remaining documents through scoped live tools. No silently truncated package was created.')
    raw_file=save_runtime_json(raw,'raw_packet');compact_file=save_runtime_json(compact,'compact_packet');receipt=save_latest_evidence(raw)
    return {'record_kind':'packet','config':config,'raw_evidence_path':raw_file['raw_path'],'raw_evidence_sha256':raw_file['raw_sha256'],
            'compact_evidence_path':compact_file['raw_path'],'compact_evidence_sha256':compact_file['raw_sha256'],'source_count':len(sources),
            'returned_count':usable,'has_evidence':usable>0,'archive_receipt':receipt,
            'response':f'{usable} of {len(sources)} source groups contain substantive data. Check availability/reasons for every other group. Research and valuation verification are next.'}

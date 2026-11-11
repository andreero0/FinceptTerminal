"""Focused offline package/binding checks; no network, model or live output writes."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from runtime_helpers import WORKSPACE_ROOT

HERE=Path(__file__).resolve().parent
WORKSPACE=WORKSPACE_ROOT
spec=importlib.util.spec_from_file_location('dynamic_package',HERE/'workbench_package.py')
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
FIXTURE_PATHS={
 'MU':WORKSPACE/'outputs/company-research-runs/MU-20261109T113507Z-5322a8e8/Company-Evidence.json',
 'ENB':WORKSPACE/'outputs/company-research-runs/ENB-20261109T114533Z-6d288cb9/Company-Evidence.json'}
ORIGINAL={key:path.read_bytes() for key,path in FIXTURE_PATHS.items()}
FIXTURES={key:json.loads(value) for key,value in ORIGINAL.items()}


def refuses(fn,needle=None):
    try:fn()
    except (ValueError,FileNotFoundError) as exc:
        if needle:assert needle.lower() in str(exc).lower(),str(exc)
        return str(exc)
    raise AssertionError('Binding unexpectedly accepted invalid state')


def collect(outputs,ticker,transform=None):
    request=module.begin_research_request(outputs,ticker)
    evidence=copy.deepcopy(FIXTURES[ticker])
    evidence['config']['request_id']=request['request_id']
    if transform:transform(evidence)
    return module.create_workbench_package(evidence,outputs),evidence


def pointer(root):return json.loads((root/'CURRENT-RESEARCH.json').read_text())


def write_pointer(root,value):
    (root/'CURRENT-RESEARCH.json').write_text(json.dumps(value))


def hashes(directory):
    return {str(p.relative_to(directory)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in directory.rglob('*') if p.is_file()}


checks=[]
with tempfile.TemporaryDirectory(prefix='dynamic-package-check-',dir=HERE) as temp:
    base=Path(temp)
    outputs=base/'outputs'
    mu,mu_evidence=collect(outputs,'MU')
    root=Path(mu['workdir'])
    assert root==outputs/'company-research-runs'
    assert mu['status']=='evidence_collected_only' and mu['handoff_status']=='ready'
    first_binding=module.verify_current_research(root)
    assert first_binding['ticker']=='MU' and first_binding['request_id']==mu_evidence['config']['request_id']
    assert 'Semiconductors' in first_binding['research_brief']
    assert 'For a cyclical memory business' not in first_binding['research_brief']
    assert 'Provider annual column' in first_binding['research_brief']
    assert 'Capex sign conventions differ' in first_binding['research_brief']
    brief=first_binding['research_brief']
    assert 'Exa' in brief and 'You.com/YDC Finance' in brief and 'Bright Data' in brief
    assert 'tier: deep' in brief and 'Exhaustive requires an explicit user request' in brief
    assert 'one paid synthesis task' in brief and 'task_id' in brief
    assert 'Bright Data to retrieve and verify a material original' in brief
    assert 'mark provider coverage incomplete' in brief and '"not needed" does not satisfy' in brief
    assert 'search highlights and Finance synthesis are discovery leads, not verification' in brief
    assert 'complete financial-statement footnote index' in brief and 'remaining performance obligations (RPO)' in brief
    assert 'One failed complex regex or truncated read is not evidence of absence' in brief
    assert 'exactly ```valuation-inputs on its own line' in brief
    assert 'COMPLETE returned nested result object' in brief and 'cash_debt_bridge' in brief
    assert 'narrative word target excludes these JSON blocks' in brief
    assert 'tools-used ledger' in brief and 'ordinary web search as fallback' in brief
    assert 'No MCP' not in brief and "Codex's existing" not in brief and 'self-reviewed Codex run' not in brief
    assert 'MACROECONOMICS, MICROECONOMICS AND EVENTS' in brief and 'bear, base and bull' in brief
    assert 'Do not claim you recomputed a hash' in brief and 'verify its hash and ticker' not in brief
    assert Path(mu['launcher_path']).name==module.LAUNCHER_NAME
    launcher=Path(mu['launcher_path']).read_text()
    assert 'No MCP' not in launcher and 'external agent' in launcher and 'returned brief' in launcher
    mu_files=hashes(Path(mu['package_dir']))
    guards={name:(root/name).read_bytes() for name in ('PROMPT.md','RESULT.md')}
    assert all(not b.startswith(module.NATIVE_MARKER) for b in guards.values())
    pending=module.begin_research_request(outputs,'ENB')
    refuses(lambda:module.verify_current_research(root),'collecting')
    enb_evidence=copy.deepcopy(FIXTURES['ENB']);enb_evidence['config']['request_id']=pending['request_id']
    enb=module.create_workbench_package(enb_evidence,outputs)
    bound=module.verify_current_research(root)
    assert bound['ticker']=='ENB' and enb['handoff_status']=='ready'
    assert 'Oil & Gas Midstream' in bound['research_brief']
    assert 'CURRENCY MISMATCH' in bound['research_brief']
    assert 'ACCOUNTING-SCOPE CONFLICT' in bound['research_brief']
    assert '29329000000' in bound['research_brief'] and '65194000000' in bound['research_brief']
    assert 'Capex magnitudes differ' in bound['research_brief']
    assert 'original annual' in bound['research_brief']
    assert len(bound['research_brief'])<=20000
    assert hashes(Path(mu['package_dir']))==mu_files
    assert all((root/name).read_bytes()==content for name,content in guards.items())
    assert first_binding['ticker']=='MU', 'A retained binding switched with the current pointer'
    cli=subprocess.run([sys.executable,str(root/module.BINDER_NAME)],capture_output=True,text=True,check=False)
    assert cli.returncode==0,cli.stderr
    assert json.loads(cli.stdout)['ticker']=='ENB'
    checks.append({'check':'MU to ENB switching, context, CLI binder and prior-file preservation','prompt_chars':{'MU':mu['prompt_chars'],'ENB':enb['prompt_chars']}})

    upgrade_outputs=base/'upgrade-outputs';upgrade_root=upgrade_outputs/'company-research-runs'
    upgrade_root.mkdir(parents=True)
    legacy=b'Previous immutable manual launcher: No MCP.\n'
    (upgrade_root/'WORKBENCH-LAUNCHER.txt').write_bytes(legacy)
    upgraded=module.begin_research_request(upgrade_outputs,'MU')
    assert (upgrade_root/'WORKBENCH-LAUNCHER.txt').read_bytes()==legacy
    assert Path(upgraded['launcher_path'])==upgrade_root/module.LAUNCHER_NAME
    assert Path(upgraded['launcher_path']).is_file()
    module.begin_research_request(upgrade_outputs,'ENB')
    assert (upgrade_root/'WORKBENCH-LAUNCHER.txt').read_bytes()==legacy
    checks.append({'check':'portable research policy, versioned launcher upgrade and repeated request preserve old launcher'})

    saved=pointer(root)
    for field,value,needle in [('evidence_path',str(base/'outside.json'),'exact package'),
                               ('ticker','MU','package identity'),
                               ('status','collecting','collecting')]:
        bad=copy.deepcopy(saved);bad[field]=value;write_pointer(root,bad)
        refuses(lambda:module.verify_current_research(root),needle)
    write_pointer(root,saved)
    for field in ('evidence_path','prompt_path','manifest_path'):
        path=Path(saved[field]);original=path.read_bytes();path.write_bytes(original+b' ')
        refuses(lambda:module.verify_current_research(root),'hash mismatch')
        path.write_bytes(original)
    evidence_path=Path(saved['evidence_path']);original=evidence_path.read_bytes()
    outside=base/'outside-evidence.json';outside.write_bytes(original)
    evidence_path.unlink();evidence_path.symlink_to(outside)
    refuses(lambda:module.verify_current_research(root),'symbolic links')
    evidence_path.unlink();evidence_path.write_bytes(original)
    bad=copy.deepcopy(saved);bad['request_id']='not-a-uuid';write_pointer(root,bad)
    refuses(lambda:module.verify_current_research(root))
    write_pointer(root,saved)
    # Even a consistently rehashed manifest cannot swap the request's evidence ticker.
    altered=json.loads(original);altered['config']['ticker']='MU';evidence_path.write_bytes(module._json_bytes(altered))
    manifest_path=Path(saved['manifest_path']);old_manifest=manifest_path.read_bytes()
    manifest=json.loads(old_manifest);new_hash=hashlib.sha256(evidence_path.read_bytes()).hexdigest()
    manifest['evidence_sha256']=new_hash;manifest_path.write_bytes(module._json_bytes(manifest))
    bad=copy.deepcopy(saved);bad['evidence_sha256']=new_hash;bad['manifest_sha256']=hashlib.sha256(manifest_path.read_bytes()).hexdigest();write_pointer(root,bad)
    refuses(lambda:module.verify_current_research(root),'ticker/request')
    evidence_path.write_bytes(original);manifest_path.write_bytes(old_manifest);write_pointer(root,saved)
    checks.append({'check':'pending, path escape, wrong ticker/request, symlink and three hash tamper refusals'})

    request_a=module.begin_research_request(outputs,'MU')
    request_b=module.begin_research_request(outputs,'ENB')
    stale=copy.deepcopy(FIXTURES['MU']);stale['config']['request_id']=request_a['request_id']
    stale_result=module.create_workbench_package(stale,outputs)
    assert stale_result['handoff_status']=='superseded'
    assert pointer(root)['request_id']==request_b['request_id'] and pointer(root)['status']=='collecting'
    refuses(lambda:module.verify_current_research(root),'collecting')
    before=pointer(root)['request_id']
    refuses(lambda:module.begin_research_request(outputs,'../BAD'),'Invalid ticker')
    assert pointer(root)['status']=='blocked' and pointer(root)['request_id']!=before
    refuses(lambda:module.verify_current_research(root),'blocked')
    def all_failed(evidence):
        for source in evidence['sources']:source.update(status='error',data={'error':'OFFLINE test unavailable'})
    failed,_=collect(outputs,'MU',all_failed)
    assert failed['handoff_status']=='blocked' and failed['usable_source_count']==0
    refuses(lambda:module.verify_current_research(root),'blocked')
    def wrong_security(evidence):
        next(s for s in evidence['sources'] if s['source_id']=='S01')['data']['symbol']='WRONG'
    mismatch,_=collect(outputs,'MU',wrong_security)
    assert mismatch['handoff_status']=='blocked' and mismatch['identity_conflicts']
    refuses(lambda:module.verify_current_research(root),'blocked')
    checks.append({'check':'stale completion, invalid new ticker, all-source failure and identity mismatch fail closed'})

    def missing_profile(evidence):
        next(s for s in evidence['sources'] if s['source_id']=='S02').update(status='error',data={})
    missing,_=collect(outputs,'ENB',missing_profile)
    assert missing['handoff_status']=='ready'
    assert 'Missing company profile/industry' in module.verify_current_research(root)['research_brief']
    other=base/'guard-outputs';guard_root=other/'company-research-runs';guard_root.mkdir(parents=True)
    native=module.NATIVE_MARKER+b'\nOriginal native report'
    (guard_root/'RESULT.md').write_bytes(native)
    refuses(lambda:module.begin_research_request(other,'MU'),'native-owned')
    assert (guard_root/'RESULT.md').read_bytes()==native and pointer(guard_root)['status']=='blocked'
    assert all(path.read_bytes()==ORIGINAL[key] for key,path in FIXTURE_PATHS.items())
    checks.append({'check':'missing-profile disclosure, native-owned guard refusal, live fixtures unchanged'})

print(json.dumps({'offline_dynamic_package_checks':'passed','checks':checks,'models_called':0,'network_calls':0},indent=2))

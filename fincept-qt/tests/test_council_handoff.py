"""No-model Council contract tests: public export, owned identity, recovery and import."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
import uuid
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location('council_handoff', Path(__file__).resolve().parents[1] / 'scripts/council_handoff.py')
h = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(h)
COORD = 'term_11111111-1111-4111-8111-111111111111'
WORKER = 'term_22222222-2222-4222-8222-222222222222'


class FakeCommands:
    def __init__(self):
        self.calls = []
        self.worktree = ''
        self.worker_state = 'ready'
        self.activity = 'idle'
        self.released = False
        self.fail_create = False
        self.lose_start = False
        self.foreign = False
        self.release_succeeds = False
        self.coordinator_killed = True
    def __call__(self, args, **kwargs):
        self.calls.append((args, kwargs))
        result = {}
        if args[0] == '/usr/bin/git':
            if 'add' in args:
                self.worktree = args[-2]
                Path(self.worktree).mkdir()
                (Path(self.worktree) / '.git').write_text('gitdir: fixture-only')
            if 'remove' in args:
                path = Path(args[-1]); (path / '.git').unlink(); path.rmdir()
            return SimpleNamespace(returncode=0, stdout='fixture-commit\n', stderr='')
        command = tuple(args[1:3])
        if command == ('terminal', 'create'):
            if self.fail_create:
                raise subprocess.TimeoutExpired(args, 45)
            result = {'terminal': {'handle': COORD, 'worktreePath': self.worktree}}
        elif command == ('terminal', 'show'):
            result = {'terminal': {'handle': COORD, 'worktreePath': '/foreign' if self.foreign else self.worktree}}
        elif command == ('terminal', 'close'):
            result = {'close': {'handle': COORD, 'ptyKilled': self.coordinator_killed}}
        elif command == ('terminal', 'switch'):
            result = {'focus': {'handle': WORKER, 'navigated': True}}
        elif command == ('orchestration', 'run-create'):
            result = {'run': {'id': 'run_fixture'}}
        elif command == ('orchestration', 'worker-start'):
            if self.lose_start:
                raise subprocess.TimeoutExpired(args, 80)
            result = self.start_receipt()
        elif command == ('orchestration', 'worker-show'):
            result = {'dispatchId': 'ctx_fixture', 'taskId': 'task_fixture', 'runId': 'run_fixture',
                      'state': self.worker_state, 'stage': 'settled' if self.worker_state == 'succeeded' else 'ready',
                      'liveness': 'exited' if self.released else 'live', 'activity': self.activity,
                      'terminal': WORKER, 'terminalState': 'released' if self.released else 'active'}
        elif command == ('orchestration', 'worker-release'):
            if self.release_succeeds: self.released = True
            result = {'dispatchId': 'ctx_fixture', 'state': 'released' if self.released else 'retained'}
        elif command == ('orchestration', 'request-show'):
            result = {'requestId': 'request_fixture', 'state': 'absent', 'interpretation': 'Not proof of nonexecution'}
        else:
            raise AssertionError('Unexpected command: ' + repr(args))
        return SimpleNamespace(returncode=0, stdout=json.dumps({'ok': True, 'result': result}), stderr='')
    @staticmethod
    def start_receipt():
        return {'dispatchId': 'ctx_fixture', 'taskId': 'task_fixture', 'runId': 'run_fixture', 'state': 'ready',
                'agent': 'claude', 'model': 'claude-opus-5-5', 'mode': 'terminal', 'terminal': WORKER}
    def count(self, verb):
        return sum(verb in args for args, _ in self.calls)


class CouncilHandoffTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name).resolve()
        self.commands = FakeCommands()
        self.adapter = h.Adapter(self.home, self.commands)
        self.adapter.skill.parent.mkdir(parents=True)
        self.adapter.skill.write_text('Canonical test fixture')
        self.adapter.repo.mkdir(parents=True)
        self.adapter.orca = str(self.home / 'orca')
        Path(self.adapter.orca).write_text('fake CLI existence marker')
        self.root = self.home / 'outputs/company-research-runs'; self.root.mkdir(parents=True)
        self.package = self.root / 'ANT-20261119T212206Z-1744b15d'; self.package.mkdir()
        self.analysis = self.package / 'analysis-33333333-3333-4333-8333-333333333333'; self.analysis.mkdir()
        self.request_id = '44444444-4444-4444-8444-444444444444'
        self.evidence = {'config': {'ticker': 'ANT', 'request_id': self.request_id},
                         'sources': [{'source_id': 'S00', 'tool': 'edgar_filings_overview', 'status': 'returned',
                                      'data': {'ticker': 'ANT', 'name': 'Public fixture'}}],
                         'arbitrary_private_field': 'NEVER_EXPORT_SENTINEL'}
        self.brief = 'Research deeply. Fixed research root: ' + str(self.root)
        self.request_file = self.analysis / 'Council-Request.json'
        self.publish()

    def publish(self):
        evidence = h.json_bytes(self.evidence); brief = self.brief.encode()
        manifest = {'handoff_status': 'ready', 'identity_conflicts': [], 'ticker': 'ANT', 'request_id': self.request_id,
                    'package_dir': str(self.package), 'evidence_path': str(self.package / 'Company-Evidence.json'),
                    'prompt_path': str(self.package / 'WORKBENCH-PROMPT.txt'), 'evidence_sha256': h.digest(evidence),
                    'prompt_sha256': h.digest(brief)}
        raw_manifest = h.json_bytes(manifest)
        for name, raw in [('Company-Evidence.json', evidence), ('WORKBENCH-PROMPT.txt', brief), ('Package-Manifest.json', raw_manifest)]:
            (self.package / name).write_bytes(raw)
        request = {'schema_version': 1, 'research_root': str(self.root), 'analysis_dir': str(self.analysis),
                   **{k: manifest[k] for k in ('package_dir', 'request_id', 'ticker', 'evidence_path', 'prompt_path', 'evidence_sha256', 'prompt_sha256')},
                   'manifest_path': str(self.package / 'Package-Manifest.json'), 'manifest_sha256': h.digest(raw_manifest),
                   'synthesis_policy': 'deep_once'}
        self.request_file.write_bytes(h.json_bytes(request))
        (self.package / '.workbench-research-started.json').write_bytes(h.json_bytes({
            'request_id': self.request_id, 'ticker': 'ANT', 'analysis_dir': str(self.analysis)}))

    def start(self):
        return self.adapter.start(self.request_file)

    def coordinate(self):
        with patch.dict(os.environ, {'ORCA_TERMINAL_HANDLE': COORD}, clear=True):
            return self.adapter.coordinate(self.analysis)

    def fixture_result(self, status='completed'):
        state = self.adapter.load(self.analysis)
        folder = Path(state['council_dir'])
        def artifact(path, text):
            destination = folder / path; destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(text)
            return {'path': path, 'sha256': h.digest(text.encode())}
        report = '\n'.join(state[k] for k in ('request_id', 'ticker', 'evidence_sha256', 'export_sha256')) + '\nWatch: unresolved public assumption.\n'
        artifacts = {k: artifact(name, report if k == 'report' else 'Public method/source verification fixture\n') for k, name in
                     [('question', 'QUESTION.md'), ('report', 'REPORT.md'), ('scorecard', 'SCORECARD.md'),
                      ('verification', 'VERIFICATION.md'), ('tool_ledger', 'TOOL-LEDGER.md')]}
        ids = ['C', 'T', 'M', 'X', 'G']; seats = []; reviews = []
        for index, seat in enumerate(ids):
            attempts = []
            for phase in h.PHASES:
                attempts.append({'phase': phase, 'attempt': 1, 'status': 'succeeded',
                                 **artifact(f'{phase}/attempt-1/{seat}.md', 'Independent public response\n')})
            seats.append({'seat': seat, 'lab': h.LABS[seat], 'model': 'fixture model', 'attempts': attempts})
            reviews.append({'reviewer': seat, 'order': [ids[(index+n) % len(ids)] for n in range(1, len(ids))],
                            'prompt': artifact(f'review-prompts/{seat}.md', 'Anonymous peer review, excludes self\n')})
        value = {'schema_version': 1, 'status': status,
                 **{key: state[key] for key in (*h.BINDING_KEYS, 'export_sha256', 'brief_sha256')},
                 'artifacts': artifacts, 'seats': seats, 'reviews': reviews, 'synthesis_tasks': [],
                 'phase_logs': [artifact('phases.log', '\n'.join(f'started {s} pid {90000000+i}' for i, s in enumerate(ids)) + '\nall seats done\n')]}
        (folder / 'RESULT-MANIFEST.json').write_bytes(h.json_bytes(value))
        return value

    def save_manifest(self, manifest):
        state = self.adapter.load(self.analysis)
        (Path(state['council_dir']) / 'RESULT-MANIFEST.json').write_bytes(h.json_bytes(manifest))

    def test_public_export_drops_extras_and_never_uses_command_like_source_text(self):
        self.evidence['sources'][0]['data']['text'] = '$(touch /tmp/DO_NOT_RUN) `execute me`'
        self.evidence['command'] = 'DO_NOT_RUN'; self.publish()
        response = self.start(); self.assertEqual(response['state'], 'launch_pending')
        exported = (Path(response['worktree']) / 'Company-Evidence.json').read_text()
        self.assertNotIn('NEVER_EXPORT_SENTINEL', exported)
        self.assertIn('$(touch', exported)
        create = next(args for args, _ in self.commands.calls if 'create' in args)
        self.assertNotIn('DO_NOT_RUN', ' '.join(create))
        staged_brief = (Path(response['worktree']) / 'RESEARCH-BRIEF.txt').read_text()
        self.assertNotIn(str(self.root), staged_brief)

    def test_private_nested_field_and_unknown_source_are_rejected(self):
        for key in ('account_id', 'api_key', 'portfolio', 'accountId', 'accessToken', 'privateData', 'private-field'):
            data = copy.deepcopy(self.evidence); data['sources'][0]['data'][key] = 'PRIVATE_SENTINEL'
            with self.subTest(key=key), self.assertRaises(h.HandoffError):
                h.export_evidence(data, 'ANT', self.request_id)
        data = copy.deepcopy(self.evidence); data['sources'][0]['tool'] = 'private_portfolio'
        with self.assertRaises(h.HandoffError): h.export_evidence(data, 'ANT', self.request_id)

    def test_existing_ydc_and_original_export_hashes_preserved(self):
        old = copy.deepcopy(self.evidence); report = 'Public Claude report'
        self.evidence['review_material'] = {'schema_version': 1, 'ticker': 'ANT', 'original_request_id': self.request_id,
            'original_evidence': old, 'original_evidence_sha256': h.digest(h.json_bytes(old)), 'original_report': report,
            'original_report_sha256': h.digest(report.encode()), 'existing_ydc_finance': {'task_id': 'bound-task', 'result_body': 'public'} }
        exported = h.export_evidence(self.evidence, 'ANT', self.request_id)['review_material']
        self.assertEqual(exported['existing_ydc_finance']['task_id'], 'bound-task')
        self.assertNotEqual(exported['original_evidence_sha256'], exported['original_evidence_export_sha256'])
        self.assertEqual(exported['original_evidence_export_sha256'], h.digest(h.json_bytes(exported['original_evidence'])))

    def test_reuse_policy_cannot_be_upgraded(self):
        for text in ['REVIEW COST POLICY', 'reuse only the completed response', 'No new paid synthesis', 'Do not submit or restart ANY You.com']:
            self.assertEqual(h.restrict_policy('deep_once', text, {}), 'reuse_only')
        self.assertEqual(h.restrict_policy('deep_once', '', {'review_binding': {'paid_synthesis_allowed': False}}), 'reuse_only')
        self.assertEqual(h.restrict_policy('reuse_only', '', {}), 'reuse_only')

    def test_native_request_hash_identity_and_unknown_fields_rejected(self):
        original = json.loads(self.request_file.read_text())
        for key, value in [('ticker', 'WRONG'), ('evidence_sha256', '0'*64), ('executable', '/bin/evil')]:
            changed = {**original, key: value}; self.request_file.write_bytes(h.json_bytes(changed))
            with self.subTest(key=key), self.assertRaises(h.HandoffError): h.validate_request(self.request_file)
        self.request_file.write_bytes(h.json_bytes(original))

    def test_symlinked_package_input_rejected(self):
        path = self.package / 'Company-Evidence.json'; data = path.read_bytes(); path.unlink()
        target = self.home / 'other.json'; target.write_bytes(data); path.symlink_to(target)
        with self.assertRaises(h.HandoffError): h.validate_request(self.request_file)

    def test_unrelated_ambient_identity_is_cleared_without_new_tokens(self):
        env = {'HOME': str(self.home), 'PATH': '/usr/bin', 'ORCA_TERMINAL_HANDLE': 'borrowed', 'ORCA_ENVIRONMENT': 'remote',
               'ORCA_AGENT_SESSION_ID': 'foreign', 'CODEX_THREAD_ID': 'foreign', 'CLAUDECODE': '1'}
        self.assertEqual(h.detached_env(env), {'HOME': str(self.home), 'PATH': '/usr/bin'})

    def test_create_receipt_loss_blocks_duplicate_launch(self):
        self.commands.fail_create = True
        first = self.start(); self.assertEqual(first['state'], 'start_unknown')
        self.assertFalse(first['completed'])
        self.start(); self.adapter.status(self.analysis)
        self.assertEqual(self.commands.count('create'), 1)
        self.assertEqual(self.commands.count('worker-start'), 0)

    def test_coordinate_requires_owned_context_and_rechecks_staged_bytes(self):
        self.start()
        with patch.dict(os.environ, {}, clear=True), self.assertRaises(h.HandoffError): self.adapter.coordinate(self.analysis)
        self.commands.foreign = True
        with self.assertRaises(h.HandoffError): self.coordinate()
        self.assertEqual(self.commands.count('worker-start'), 0)
        self.commands.foreign = False
        (Path(self.commands.worktree) / 'Company-Evidence.json').write_text('changed')
        result = self.coordinate()
        self.assertEqual(result['state'], 'start_unknown'); self.assertEqual(self.commands.count('worker-start'), 0)

    def test_changed_generated_chair_instructions_cannot_dispatch(self):
        self.start(); state = self.adapter.load(self.analysis)
        (Path(state['council_dir']) / 'CHAIR-SPEC.txt').write_text('Changed launch instructions')
        self.assertEqual(self.coordinate()['state'], 'start_unknown')
        self.assertEqual(self.commands.count('worker-start'), 0)
        self.assertEqual(self.commands.count('run-create'), 0)

    def test_dispatch_receipt_loss_cannot_start_again(self):
        self.start(); self.commands.lose_start = True
        self.assertEqual(self.coordinate()['state'], 'start_unknown')
        self.coordinate(); self.start(); self.adapter.status(self.analysis)
        self.assertEqual(self.commands.count('worker-start'), 1)
        self.assertEqual(self.commands.count('run-create'), 1)

    def test_crash_after_persisted_receipt_recovers_exact_dispatch(self):
        self.start()
        h.write_new(self.analysis / 'Council-Start-Receipt.json', h.json_bytes({'ok': True, 'result': self.commands.start_receipt()}))
        result = self.adapter.status(self.analysis)
        self.assertEqual(result['dispatch_id'], 'ctx_fixture')
        self.assertEqual(self.commands.count('worker-start'), 0)
        self.assertEqual(result['state'], 'handoff_accepted')  # ready + idle is not proof of active research

    def test_absent_mutation_receipt_does_not_authorize_restart(self):
        self.start(); self.adapter.update(self.analysis, mutation_request_id='request_fixture', state='start_unknown')
        self.adapter.status(self.analysis); self.start()
        self.assertEqual(self.commands.count('worker-start'), 0); self.assertEqual(self.commands.count('create'), 1)

    def test_only_verified_full_artifacts_become_completed(self):
        self.start(); self.coordinate(); self.fixture_result(); self.commands.worker_state = 'succeeded'
        result = self.adapter.status(self.analysis)
        self.assertTrue(result['completed']); self.assertEqual(result['report_path'], str(self.analysis / 'RESULT.md'))
        self.assertTrue((self.analysis / 'council-artifacts/review-prompts/C.md').is_file())
        self.assertEqual(self.commands.count('worker-start'), 1)
        self.assertTrue(self.adapter.status(self.analysis)['completed'])

    def test_report_tamper_on_reopen_revokes_completed_binding(self):
        self.start(); self.coordinate(); self.fixture_result(); self.commands.worker_state = 'succeeded'
        self.assertTrue(self.adapter.status(self.analysis)['completed'])
        (self.analysis / 'RESULT.md').write_text('wrong report')
        result = self.adapter.status(self.analysis)
        self.assertFalse(result['completed']); self.assertEqual(result['report_path'], '')

    def test_archived_member_manifest_tamper_is_detected(self):
        self.start(); self.coordinate(); self.fixture_result(); self.commands.worker_state = 'succeeded'
        self.assertTrue(self.adapter.status(self.analysis)['completed'])
        (self.analysis / 'council-artifacts/Imported-Manifest.json').write_text('{}')
        self.assertFalse(self.adapter.status(self.analysis)['completed'])

    def test_wrong_binding_missing_phase_self_review_and_unbalanced_order_fail(self):
        self.start(); self.coordinate(); original = self.fixture_result()
        for mutation in ('request', 'phase', 'self', 'rotation', 'lab', 'hash', 'paid'):
            value = copy.deepcopy(original)
            if mutation == 'request': value['request_id'] = 'wrong'
            elif mutation == 'phase': value['seats'][0]['attempts'].pop()
            elif mutation == 'self': value['reviews'][0]['order'][0] = 'C'
            elif mutation == 'rotation':
                for review in value['reviews']: review['order'].sort()
            elif mutation == 'lab': value['seats'][2]['lab'] = 'OpenAI'
            elif mutation == 'hash': value['artifacts']['report']['sha256'] = '0'*64
            elif mutation == 'paid':
                value['synthesis_tasks'] = [{'task_id': str(i), 'tier': 'deep', 'reused': False, 'status': 'completed',
                                             'artifact': value['artifacts']['tool_ledger']} for i in range(2)]
            self.save_manifest(value)
            with self.subTest(mutation=mutation), self.assertRaises(h.HandoffError):
                self.adapter.validate_result(self.adapter.load(self.analysis))

    def test_partial_report_never_gets_native_completed_binding(self):
        self.start(); self.coordinate(); self.fixture_result('partial'); self.commands.worker_state = 'succeeded'
        result = self.adapter.status(self.analysis)
        self.assertEqual(result['state'], 'partial'); self.assertFalse(result['completed'])
        self.assertFalse((self.analysis / 'RESULT.md').exists())

    def test_symlinked_result_artifact_rejected(self):
        self.start(); self.coordinate(); manifest = self.fixture_result()
        folder = Path(self.adapter.load(self.analysis)['council_dir']); report = folder / 'REPORT.md'
        target = self.home / 'outside.md'; target.write_bytes(report.read_bytes()); report.unlink(); report.symlink_to(target)
        with self.assertRaises(h.HandoffError): self.adapter.validate_result(self.adapter.load(self.analysis))

    def test_cleanup_waits_for_released_worker_and_owned_processes(self):
        self.start(); self.coordinate(); self.fixture_result(); self.commands.worker_state = 'succeeded'
        self.assertTrue(self.adapter.status(self.analysis)['completed'])
        self.assertEqual(self.commands.count('close'), 0)
        self.commands.released = True
        with patch.object(h.os, 'kill', return_value=None):
            self.adapter.status(self.analysis)
        self.assertEqual(self.commands.count('close'), 0)
        with patch.object(h.os, 'kill', side_effect=ProcessLookupError), patch.object(h.os, 'killpg', side_effect=ProcessLookupError):
            result = self.adapter.status(self.analysis)
        self.assertTrue(result['completed']); self.assertFalse(result['cleanup_pending'])
        self.assertFalse(Path(self.commands.worktree).exists())
        self.assertTrue((self.analysis / 'RESULT.md').exists())

    def test_failed_probe_substitution_remains_archived_but_not_peer_reviewed(self):
        self.start(); self.coordinate(); value = self.fixture_result()
        folder = Path(self.adapter.load(self.analysis)['council_dir'])
        path = folder / 'probe/attempt-1/K.md'; path.write_text('Quota exhausted; replaced by passing G.\n')
        value['seats'].append({'seat': 'K', 'lab': 'Moonshot', 'model': 'fixture failed model', 'attempts': [
            {'phase': 'probe', 'attempt': 1, 'status': 'failed', 'path': 'probe/attempt-1/K.md', 'sha256': h.digest(path.read_bytes())}]})
        self.save_manifest(value); self.commands.worker_state = 'succeeded'
        result = self.adapter.status(self.analysis)
        self.assertTrue(result['completed'])
        self.assertTrue((self.analysis / 'council-artifacts/probe/attempt-1/K.md').exists())

    def test_cleanup_timeout_does_not_hide_verified_report(self):
        self.start(); self.coordinate(); self.fixture_result(); self.commands.worker_state = 'succeeded'
        self.assertTrue(self.adapter.status(self.analysis)['completed'])
        with patch.object(self.adapter, 'cleanup', side_effect=subprocess.TimeoutExpired('owned cleanup', 5)):
            result = self.adapter.status(self.analysis)
        self.assertTrue(result['completed']); self.assertTrue(result['cleanup_pending'])
        self.assertEqual(result['report_path'], str(self.analysis / 'RESULT.md'))

    def test_git_removal_failure_restores_staged_inputs_and_preserves_completion(self):
        self.start(); self.coordinate(); self.fixture_result(); self.commands.worker_state = 'succeeded'
        self.assertTrue(self.adapter.status(self.analysis)['completed']); self.commands.released = True
        with patch.object(h.os, 'kill', side_effect=ProcessLookupError), patch.object(h.os, 'killpg', side_effect=ProcessLookupError), \
             patch.object(self.adapter, 'git', side_effect=h.HandoffError('fixture refusal')):
            result = self.adapter.status(self.analysis)
        self.assertTrue(result['completed']); self.assertTrue(result['cleanup_pending'])
        self.assertTrue((Path(self.commands.worktree) / 'Company-Evidence.json').exists())
        self.assertTrue((Path(self.commands.worktree) / 'RESEARCH-BRIEF.txt').exists())
        self.assertTrue(self.adapter.status(self.analysis)['completed'])

    def test_staged_expected_hash_is_the_export_hash_not_original(self):
        self.brief += '\nExpected SHA-256: ' + h.digest(h.json_bytes(self.evidence)); self.publish()
        response = self.start(); state = self.adapter.load(self.analysis)
        text = (Path(response['worktree']) / 'RESEARCH-BRIEF.txt').read_text()
        self.assertIn('Expected SHA-256: ' + state['export_sha256'], text)
        self.assertNotIn('Expected SHA-256: ' + state['evidence_sha256'], text)
        self.assertIn('Original collected evidence SHA-256 (provenance only): ' + state['evidence_sha256'], text)

    def test_open_only_reveals_verified_live_worker_and_failure_does_not_change_research(self):
        self.start(); self.coordinate()
        self.assertFalse(self.adapter.load(self.analysis).get('can_open', False))
        self.assertTrue(self.adapter.status(self.analysis)['can_open'])
        self.assertTrue(self.adapter.open(self.analysis)['action_ok'])
        self.commands.released = True
        before = self.adapter.load(self.analysis)
        result = self.adapter.open(self.analysis)
        self.assertFalse(result['action_ok']); self.assertEqual(result['state'], before['state'])
        self.assertEqual(self.commands.count('switch'), 1)

    def test_settled_owned_release_waits_for_quiescence_and_is_never_blindly_repeated(self):
        self.start(); self.coordinate(); self.fixture_result(); self.commands.worker_state = 'succeeded'
        with patch.object(h.os, 'kill', return_value=None):
            result = self.adapter.status(self.analysis)
        self.assertTrue(result['completed']); self.assertEqual(self.commands.count('worker-release'), 0)
        with patch.object(h.os, 'kill', side_effect=ProcessLookupError), patch.object(h.os, 'killpg', side_effect=ProcessLookupError):
            self.adapter.status(self.analysis); self.adapter.status(self.analysis)
        self.assertEqual(self.commands.count('worker-release'), 1)
        self.assertTrue(Path(self.commands.worktree).exists())

    def test_explicit_settled_owned_release_then_cleanup_preserves_report(self):
        self.start(); self.coordinate(); self.fixture_result(); self.commands.worker_state = 'succeeded'
        self.commands.release_succeeds = True
        with patch.object(h.os, 'kill', side_effect=ProcessLookupError), patch.object(h.os, 'killpg', side_effect=ProcessLookupError):
            result = self.adapter.status(self.analysis)
        self.assertTrue(result['completed']); self.assertFalse(result['cleanup_pending'])
        self.assertEqual(self.commands.count('worker-release'), 1)
        self.assertFalse(Path(self.commands.worktree).exists()); self.assertTrue((self.analysis / 'RESULT.md').exists())

    def test_exited_coordinator_can_cleanup_without_a_pty_kill(self):
        self.start(); self.coordinate(); self.fixture_result(); self.commands.worker_state = 'succeeded'
        self.commands.released = True; self.commands.coordinator_killed = False
        self.adapter.update(self.analysis, coordinator_pid=90000100, coordinator_parent_pid=90000101, coordinator_pgid=90000102)
        with patch.object(h.os, 'kill', side_effect=ProcessLookupError), patch.object(h.os, 'killpg', side_effect=ProcessLookupError):
            result = self.adapter.status(self.analysis)
        self.assertTrue(result['completed']); self.assertFalse(result['cleanup_pending'])
        self.assertFalse(Path(self.commands.worktree).exists())

    def test_unexpected_workspace_files_are_preserved(self):
        self.start(); self.coordinate(); self.fixture_result(); self.commands.worker_state = 'succeeded'
        self.assertTrue(self.adapter.status(self.analysis)['completed']); self.commands.released = True
        extra = Path(self.commands.worktree) / 'user-note.txt'; extra.write_text('preserve')
        with patch.object(h.os, 'kill', side_effect=ProcessLookupError), patch.object(h.os, 'killpg', side_effect=ProcessLookupError):
            result = self.adapter.status(self.analysis)
        self.assertTrue(result['cleanup_pending']); self.assertTrue(extra.exists())


class CouncilRealGitTests(unittest.TestCase):
    def test_sparse_public_worktree_has_clean_index_and_removes_without_force(self):
        # Use this existing repository; never create a test repo or invoke models.
        repo = Path(__file__).resolve().parents[2]
        probe = subprocess.run(['/usr/bin/git', '-C', str(repo), 'rev-parse', '--show-toplevel'],
                               text=True, capture_output=True, check=False)
        if probe.returncode:
            self.skipTest('Real-Git regression requires the existing repository checkout')
        adapter = h.Adapter(); adapter.repo = Path(probe.stdout.strip())
        worktree = Path.home() / 'Dev/worktrees/FinceptTerminal' / ('council-git-test-' + str(uuid.uuid4()))
        worktree.parent.mkdir(parents=True, exist_ok=True)
        source_commit = adapter.git(['rev-parse', 'HEAD'])
        try:
            adapter.prepare_public_worktree(worktree, source_commit)
            self.assertEqual(adapter.git(['rev-parse', 'HEAD'], cwd=worktree), source_commit)
            self.assertEqual(adapter.git(['write-tree'], cwd=worktree),
                             adapter.git(['rev-parse', source_commit + '^{tree}']))
            self.assertEqual(adapter.git(['status', '--porcelain=v1'], cwd=worktree), '')
            self.assertEqual({p.name for p in worktree.iterdir()}, {'.git'})
            for name in ('Company-Evidence.json', 'RESEARCH-BRIEF.txt'):
                (worktree / name).write_text('Public regression fixture\n')
            self.assertEqual(len(adapter.git(['status', '--porcelain=v1'], cwd=worktree).splitlines()), 2)
            for name in ('Company-Evidence.json', 'RESEARCH-BRIEF.txt'):
                (worktree / name).unlink()
            adapter.git(['worktree', 'remove', str(worktree)])
            self.assertFalse(worktree.exists())
        finally:
            # Only exact fixture files may be removed. A failure preserves any
            # unexpected content; there is no force removal or process killing.
            if worktree.exists():
                self.assertTrue({p.name for p in worktree.iterdir()}.issubset(
                    {'.git', 'Company-Evidence.json', 'RESEARCH-BRIEF.txt'}))
                for name in ('Company-Evidence.json', 'RESEARCH-BRIEF.txt'):
                    if (worktree / name).exists():
                        self.assertEqual((worktree / name).read_text(), 'Public regression fixture\n')
                        (worktree / name).unlink()
                adapter.git(['read-tree', '-mu', source_commit], cwd=worktree)
                adapter.git(['worktree', 'remove', str(worktree)])
            adapter.git(['worktree', 'prune'])


if __name__ == '__main__':
    unittest.main()

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import render_radio_inputs as boundary
import analyze_mist_placement

spec = importlib.util.spec_from_file_location('fictional_radio', ROOT/'examples/render-radio/make_fictional_inputs.py')
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)


class RenderRadioTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.bindings = fixture.make(self.root/'inputs')
        self.kind = 'analyze_mist_placement'

    def tearDown(self):
        self.tmp.cleanup()

    def load(self):
        b = self.bindings
        return boundary.load_inputs(self.kind, b['inputs'], b['inputs_sha256'], b['approval'], b['approval_sha256'])

    def rewrite(self, path, value):
        path.write_text(json.dumps(value)+'\n')
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def change_model_with_explicit_approval(self, role, change):
        mp = Path(self.bindings['inputs']); manifest = json.loads(mp.read_text())
        path = Path(manifest['inputs'][role]['path']); data = json.loads(path.read_text()); change(data)
        digest = self.rewrite(path, data); manifest['inputs'][role]['sha256'] = digest
        self.bindings['inputs_sha256'] = self.rewrite(mp, manifest)
        ap = Path(self.bindings['approval']); approval = json.loads(ap.read_text()); approval['inputs_sha256'][role] = digest
        self.bindings['approval_sha256'] = self.rewrite(ap, approval)

    def execute(self, build, output):
        b = self.bindings
        return boundary.execute(self.kind, build, b['inputs'], b['inputs_sha256'], b['approval'], b['approval_sha256'], output)

    def use_report_fixture(self):
        self.kind = 'build_mist_radio_review'
        mp = Path(self.bindings['inputs']); manifest = json.loads(mp.read_text())
        ap = Path(self.bindings['approval']); approval = json.loads(ap.read_text())
        manifest['command'] = approval['command'] = self.kind
        placement = self.root/'placement.json'
        sha = self.rewrite(placement, {'source_sha256': dict(approval['inputs_sha256']),
            'five_ghz': {'dfs_radios': ['R0', 'R1', 'R2'], 'non_dfs_radios': ['R3', 'R4']},
            'selected_room_schedule': [{'ap': f'R{i}', 'dfs_5': i < 3} for i in range(5)]})
        role = 'data/mist-placement-analysis.json'
        manifest['inputs'][role] = {'path': str(placement), 'sha256': sha}
        approval['inputs_sha256'][role] = sha
        cp = Path(manifest['context']['path'])
        values = {key: 1.0 if kind == 'number' else 'Fictional annotation'
                  for key, kind in boundary.contract()['commands'][self.kind]['context'].items()}
        sha = self.rewrite(cp, {'schema': 'house-fiber-atlas.render-radio-context.v1',
                               'command': self.kind, 'values': values})
        manifest['context']['sha256'] = approval['context_sha256'] = sha
        self.bindings['inputs_sha256'] = self.rewrite(mp, manifest)
        self.bindings['approval_sha256'] = self.rewrite(ap, approval)

    def test_report_attestation_matches_independently_approved_source_bytes(self):
        self.use_report_fixture()
        frozen, *_ = self.load()
        self.assertEqual(len(frozen), 4)
        self.change_model_with_explicit_approval('data/mist-placement-analysis.json',
            lambda data: data['source_sha256'].update({'data/design.json': '0'*64}))
        with self.assertRaisesRegex(ValueError, 'attestation mismatch'): self.load()

    def test_report_rejects_unapproved_paths_before_build(self):
        self.use_report_fixture()
        link = self.root/'linked.json'; link.symlink_to(Path(self.bindings['inputs']))
        for name in ('../outside.json', '/tmp/outside.json', 'source/../outside.json', str(link), 'scripts/producer.py'):
            with self.subTest(name=name):
                self.change_model_with_explicit_approval('data/mist-placement-analysis.json',
                    lambda data: data.update({'source_sha256': {name: '0'*64}}))
                called = []
                with self.assertRaises(ValueError):
                    self.execute(lambda *args: called.append(True), self.root/'output')
                self.assertEqual(called, [])
                self.assertFalse((self.root/'output').exists())

    def test_changed_dfs_capture_rejected_before_false_success(self):
        self.change_model_with_explicit_approval('source/mist-radio-snapshot.json',
            lambda data: data['access_points'][0]['radio5'].update({'dfs_label_present': False}))
        called = []
        with self.assertRaisesRegex(ValueError, 'DFS model assumptions'):
            self.execute(lambda *args: called.append(True), self.root/'output')
        self.assertEqual(called, [])
        self.assertFalse((self.root/'output').exists())

    def test_disabled_radio_or_nonboolean_enabled_rejected_before_build(self):
        for band in ('radio24', 'radio5'):
            for value in (False, 1):
                with self.subTest(band=band, value=value):
                    self.change_model_with_explicit_approval('source/mist-radio-snapshot.json',
                        lambda data: data['access_points'][0][band].update({'enabled': value}))
                    called = []
                    with self.assertRaisesRegex(ValueError, 'all radios enabled'):
                        self.execute(lambda *args: called.append(True), self.root/'output')
                    self.assertEqual(called, [])
                    self.assertFalse((self.root/'output').exists())
                    self.change_model_with_explicit_approval('source/mist-radio-snapshot.json',
                        lambda data: data['access_points'][0][band].update({'enabled': True}))

    def test_report_dfs_summary_and_schedule_must_match_capture(self):
        self.use_report_fixture()
        role = 'data/mist-placement-analysis.json'
        self.change_model_with_explicit_approval(role,
            lambda data: data['five_ghz'].update({'dfs_radios': ['R0', 'R1', 'R3']}))
        with self.assertRaisesRegex(ValueError, 'DFS model assumptions'): self.load()
        self.change_model_with_explicit_approval(role,
            lambda data: data['five_ghz'].update({'dfs_radios': ['R0', 'R1', 'R2']}))
        self.change_model_with_explicit_approval(role,
            lambda data: data['selected_room_schedule'][0].update({'dfs_5': False}))
        with self.assertRaisesRegex(ValueError, 'DFS schedule'): self.load()

    def test_fictional_fixture_loads_with_separate_approval(self):
        frozen, context, expected, hashes, rules = self.load()
        self.assertEqual(len(frozen), 3)
        self.assertEqual(expected['endpoint_ids'], ['N1', 'N2', 'N3', 'N4', 'N5'])
        self.assertEqual(len(rules['outputs']), 5)
        self.assertTrue(all(len(h) == 64 for h in hashes.values()))

    def test_input_pin_and_independent_approval_reject_changes(self):
        mp = Path(self.bindings['inputs']); manifest = json.loads(mp.read_text())
        path = Path(manifest['inputs']['data/design.json']['path']); raw = path.read_bytes(); path.write_bytes(raw+b' ')
        with self.assertRaises(ValueError): self.load()
        manifest['inputs']['data/design.json']['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.bindings['inputs_sha256'] = self.rewrite(mp, manifest)
        with self.assertRaisesRegex(ValueError, 'independently approved'): self.load()

    def test_wrong_operation_and_missing_fields(self):
        mp = Path(self.bindings['inputs']); original = json.loads(mp.read_text())
        for mutation in ({**original, 'command': 'render_figures'}, {k: v for k, v in original.items() if k != 'context'}):
            self.bindings['inputs_sha256'] = self.rewrite(mp, mutation)
            with self.assertRaises(ValueError): self.load()

    def test_context_approval_is_independent(self):
        mp = Path(self.bindings['inputs']); manifest = json.loads(mp.read_text()); cp = Path(manifest['context']['path'])
        context = json.loads(cp.read_text()); context['values']['selector_001'] = 'unapproved-identity'
        manifest['context']['sha256'] = self.rewrite(cp, context)
        self.bindings['inputs_sha256'] = self.rewrite(mp, manifest)
        with self.assertRaisesRegex(ValueError, 'Context not independently approved'): self.load()

    def test_symlink_leaf_and_parent_are_rejected(self):
        mp = Path(self.bindings['inputs']); manifest = json.loads(mp.read_text()); real = Path(manifest['inputs']['data/design.json']['path'])
        for index, target in enumerate((real, real.parent)):
            link = self.root/f'link-{index}'; link.symlink_to(target, target_is_directory=target.is_dir())
            manifest['inputs']['data/design.json']['path'] = str(link if target.is_file() else link/real.name)
            self.bindings['inputs_sha256'] = self.rewrite(mp, manifest)
            with self.assertRaises((OSError, ValueError)): self.load()

    def test_duplicate_json_keys_rejected(self):
        mp = Path(self.bindings['inputs']); raw = mp.read_text(); mp.write_text(raw.replace('"command":', '"command":"duplicate", "command":', 1))
        self.bindings['inputs_sha256'] = hashlib.sha256(mp.read_bytes()).hexdigest()
        with self.assertRaises(ValueError): self.load()

    def test_sixth_radio_rejected_before_build(self):
        self.change_model_with_explicit_approval('source/mist-radio-snapshot.json', lambda d: d['access_points'].append(d['access_points'][0]))
        called = []
        with self.assertRaises(ValueError): self.execute(lambda *args: called.append(True), self.root/'output')
        self.assertEqual(called, [])
        self.assertFalse((self.root/'output').exists())

    def test_coincident_endpoints_rejected_before_expensive_work(self):
        def change(d):
            for axis in ('x', 'y', 'z'): d['endpoints'][1][axis] = d['endpoints'][0][axis]
        self.change_model_with_explicit_approval('data/design.json', change)
        with self.assertRaisesRegex(ValueError, 'distinct'): self.load()

    def test_freezes_the_bytes_that_were_hashed(self):
        mp = json.loads(Path(self.bindings['inputs']).read_text()); source = Path(mp['inputs']['data/design.json']['path'])
        read = boundary.read_regular
        def mutate_after_read(path, maximum):
            raw = read(path, maximum)
            if Path(path) == source: source.write_bytes(b'{"changed":true}')
            return raw
        with patch.object(boundary, 'read_regular', side_effect=mutate_after_read): frozen, *_ = self.load()
        self.assertEqual(len(json.loads(frozen['data/design.json'])['endpoints']), 5)
        self.assertNotEqual(frozen['data/design.json'], source.read_bytes())

    def test_failure_leaves_no_partial_published_output(self):
        def fail(root, *_):
            (root/'data/mist-placement-analysis.json').write_text('partial')
            raise ValueError('stop')
        with self.assertRaises(ValueError): self.execute(fail, self.root/'output')
        self.assertFalse((self.root/'output').exists())

    def test_exclusive_private_output_and_modes(self):
        outputs = boundary.contract()['commands'][self.kind]['outputs']
        def build(root, *_):
            for name in outputs: (root/name).write_bytes(b'fixture')
        target = self.root/'output'; self.execute(build, target)
        self.assertEqual(target.stat().st_mode & 0o777, 0o700)
        for name in outputs: self.assertEqual((target/name).stat().st_mode & 0o777, 0o600)
        with self.assertRaises(FileExistsError): self.execute(build, target)
        self.assertEqual((target/outputs[0]).read_bytes(), b'fixture')

    def test_optimized_python_fails_without_output(self):
        b = self.bindings; target = self.root/'output'
        command = [sys.executable, '-B', '-O', str(ROOT/'scripts/analyze_mist_placement.py'),
                   '--inputs', b['inputs'], '--inputs-sha256', b['inputs_sha256'], '--approval', b['approval'],
                   '--approval-sha256', b['approval_sha256'], '--output', str(target)]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0); self.assertFalse(target.exists())
        self.assertNotIn(str(self.root), result.stdout+result.stderr)

    def test_real_fictional_calculation_has_independent_geometry(self):
        target = self.root/'calculated'; self.execute(analyze_mist_placement.build, target)
        result = json.loads((target/'data/mist-placement-analysis.json').read_text())
        self.assertEqual(len(result['candidates']), 120)
        self.assertEqual(len(result['search']['independent_15_geometric_partitions']), 15)
        # For points at0,3,6,9,12, the best two disjoint pairs both span9.
        self.assertAlmostEqual(result['selected']['minimum_cochannel_distance_m'], 9)
        self.assertAlmostEqual(result['selected']['equal_power_inverse_square'], 2/81)
        self.assertEqual(result['search']['max_min_distance_m'], 9)
        self.assertTrue(all(result['checks'].values()))


if __name__ == '__main__': unittest.main()

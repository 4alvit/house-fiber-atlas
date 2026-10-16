"""Independent fictional geometry and explicit ventilation input boundaries."""
import copy
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import ventilation_inputs as V

FIXTURE = ROOT / 'examples/ventilation'
DRIVERS = {'analysis': 'analyze_ventilation', 'layout': 'render_room_ventilation_layout',
           'circuits': 'render_air_circuits', 'verification': 'verify_ventilation'}


class VentilationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.paths = {role: FIXTURE / (role + '.json') for role in
                      ('architecture', 'design', 'furniture', 'ventilator', 'context', 'expected')}
        self.paths.update(study=FIXTURE / 'study.md', research=FIXTURE / 'study.md')

    def tearDown(self):
        self.temporary.cleanup()

    def manifest(self, kind, paths=None):
        paths = paths or self.paths
        value = {'schema': 'house-fiber-atlas.ventilation-inputs.v1', 'command': kind,
                 'inputs': {role: {'path': str(paths[role]), 'sha256': V.digest(paths[role].read_bytes())}
                            for role in (*V.COMMANDS[kind][0], 'context', 'expected')}}
        p = self.root / (kind + '-inputs.json')
        p.write_text(json.dumps(value))
        return p, V.digest(p.read_bytes())

    def execute(self, kind, output=None):
        path, pin = self.manifest(kind)
        output = output or self.root / kind
        result = V.execute(kind, importlib.import_module(DRIVERS[kind]).build, path, pin, output)
        return result, output

    def analysis(self):
        _, output = self.execute('analysis')
        self.paths['model'] = output / V.ROLES['model']
        for role in ('sensible', 'pressure', 'flow', 'transfer'):
            self.paths[role] = output / V.ROLES[role]
        return json.loads(self.paths['model'].read_text())

    def test_independent_fictional_analysis_and_verifier(self):
        model = self.analysis()
        self.assertEqual(model['geometry']['traced_footprint_m2'], 96)
        self.assertEqual(len(model['room_ventilation_scenarios']['pressure_cases']), 27)
        self.assertAlmostEqual(model['calculations']['nfa_examples'][0]['total_nfa_m2'], .32)
        receipt, output = self.execute('verification')
        self.assertEqual(len(receipt['output_sha256']), 1)
        checked = json.loads((output / V.COMMANDS['verification'][1][0]).read_text())
        self.assertEqual(checked['status'], 'passed')
        self.assertEqual(checked['case_counts'], {'pressure': 27, 'room_flow': 3, 'transfer': 3, 'sensible_heat': 12})
        self.assertEqual(output.stat().st_mode & 0o777, 0o700)
        self.assertTrue(all(p.stat().st_mode & 0o777 == 0o600 for p in output.rglob('*') if p.is_file()))

    def test_independent_fictional_geometry_and_figures(self):
        _, output = self.execute('layout')
        model = json.loads((output / V.COMMANDS['layout'][1][0]).read_text())
        self.assertEqual([o['terminal_count'] for o in model['options']], [8, 5])
        self.assertEqual(model['service_zone']['reference_xyz'], [6, 3, 6])
        self.assertEqual(len(model['furniture']), 5)
        self.assertTrue((output / V.COMMANDS['layout'][1][-1]).read_bytes().startswith(b'\x89PNG'))
        self.analysis()
        _, circuits = self.execute('circuits')
        self.assertTrue((circuits / V.COMMANDS['circuits'][1][0]).read_bytes().find(b'<svg') > 0)

    def test_bad_pin_missing_role_and_duplicate_json(self):
        p, pin = self.manifest('analysis')
        with self.assertRaises(ValueError):
            V.load_inputs('analysis', p, '0' * 64)
        value = json.loads(p.read_text()); del value['inputs']['architecture']
        p.write_text(json.dumps(value))
        with self.assertRaises(ValueError):
            V.load_inputs('analysis', p, V.digest(p.read_bytes()))
        p.write_text('{"schema":1,"schema":2}')
        with self.assertRaises(ValueError):
            V.load_inputs('analysis', p, V.digest(p.read_bytes()))

    def test_circuit_captions_use_only_the_approved_context(self):
        self.analysis()
        context = json.loads(self.paths['context'].read_text())
        rooms = ['alpha room', 'beta room', 'gamma room', 'delta room']
        context['analysis']['ventilator_proposed_supply_rooms'] = rooms
        captions = {'intro_caption': 'Independent test introduction & scope',
                    'air_recovery_title': 'Air recovery: synthetic comparison',
                    'air_recovery_caption': 'Synthetic selection — no installation',
                    'room_ventilation_caption': 'Illustrative terminals, separate paths'}
        context['circuits'].update(captions)
        path = self.root / 'caption-context.json'
        path.write_text(json.dumps(context))
        self.paths['context'] = path
        _, output = self.execute('circuits')
        svg = ET.fromstring((output / V.COMMANDS['circuits'][1][0]).read_bytes())
        rendered = {' '.join(node.itertext()) for node in svg.iter() if node.tag.endswith('}text')}
        for text in (*captions.values(), *(room[:1].upper() + room[1:] for room in rooms)):
            self.assertIn(text, rendered)

    def test_missing_or_invalid_circuit_captions_fail_before_computation(self):
        self.analysis()
        original = json.loads(self.paths['context'].read_text())
        fields = ('intro_caption', 'air_recovery_title', 'air_recovery_caption',
                  'room_ventilation_caption')
        mutations = []
        for field in fields:
            context = copy.deepcopy(original)
            del context['circuits'][field]
            mutations.append(context)
        for value in ('', '   ', 1, False, None, 'x' * 4097, 'invalid\x00caption'):
            context = copy.deepcopy(original)
            context['circuits']['intro_caption'] = value
            mutations.append(context)
        path = self.root / 'bad-caption-context.json'
        self.paths['context'] = path
        for index, context in enumerate(mutations):
            with self.subTest(index=index):
                path.write_text(json.dumps(context))
                manifest, pin = self.manifest('circuits')
                output = self.root / ('bad-captions-' + str(index))
                with self.assertRaises(ValueError):
                    V.execute('circuits', lambda *_: self.fail('computation before validation'),
                              manifest, pin, output)
                self.assertFalse(output.exists())

    def test_symlink_changed_input_and_immutable_snapshot(self):
        source = self.root / 'architecture.json'; source.write_bytes(self.paths['architecture'].read_bytes())
        self.paths['architecture'] = source
        p, pin = self.manifest('analysis')
        source.write_bytes(source.read_bytes() + b' ')
        with self.assertRaises(ValueError):
            V.load_inputs('analysis', p, pin)
        link = self.root / 'link.json'; link.symlink_to(source); self.paths['architecture'] = link
        p, pin = self.manifest('analysis')
        with self.assertRaises(OSError):
            V.load_inputs('analysis', p, pin)
        self.paths['architecture'] = source
        p, pin = self.manifest('analysis')
        original = importlib.import_module(DRIVERS['analysis']).build
        def changed_after_snapshot(root, context):
            source.write_text('destroyed after snapshot')
            return original(root, context)
        V.execute('analysis', changed_after_snapshot, p, pin, self.root / 'frozen-output')

    def test_verifier_rejects_wrong_geometry_csv_and_stale_source(self):
        self.analysis()
        original_model = self.paths['model'].read_bytes()
        for mutation in ('geometry', 'csv', 'source'):
            self.paths['model'].write_bytes(original_model)
            csv_bytes = self.paths['sensible'].read_bytes()
            data = json.loads(original_model)
            if mutation == 'geometry': data['geometry']['water_heater_model_anchor_xz_m'][0] += 1
            if mutation == 'source': data['geometry']['source_sha256'] = '0' * 64
            if mutation != 'csv': self.paths['model'].write_text(json.dumps(data))
            p, pin = self.manifest('verification'); out = self.root / ('bad-' + mutation)
            if mutation == 'csv':
                # Change a real numeric CSV cell, irrespective of float formatting.
                lines = self.paths['sensible'].read_text().splitlines(); parts = lines[1].split(',');parts[-1] = '999999';lines[1] = ','.join(parts)
                self.paths['sensible'].write_text('\n'.join(lines)+'\n');p,pin=self.manifest('verification')
            with self.assertRaises(ValueError):
                V.execute('verification', importlib.import_module(DRIVERS['verification']).build, p, pin, out)
            self.assertFalse(out.exists()); self.paths['sensible'].write_bytes(csv_bytes)

    def test_exclusive_output_source_change_and_partial_failure(self):
        self.execute('analysis')
        p, pin = self.manifest('analysis'); build = importlib.import_module(DRIVERS['analysis']).build
        with self.assertRaises(FileExistsError):
            V.execute('analysis', build, p, pin, self.root / 'analysis')
        real = V.source_snapshot; calls = [0]
        def changed():
            value = real(); calls[0] += 1
            if calls[0] == 2: value['analyze_ventilation.py'] += b'changed'
            return value
        with patch.object(V, 'source_snapshot', changed), self.assertRaises(ValueError):
            V.execute('analysis', build, p, pin, self.root / 'changed')
        self.assertFalse((self.root / 'changed').exists())
        def fail(root, context):
            (root / V.COMMANDS['analysis'][1][0]).write_text('partial')
            raise ValueError('failed computation')
        with self.assertRaises(ValueError): V.execute('analysis', fail, p, pin, self.root / 'partial')
        self.assertFalse((self.root / 'partial').exists())

    def test_context_and_geometry_bounds_fail_before_computation(self):
        original = json.loads(self.paths['context'].read_text())
        mutations = []
        for value in (float('nan'), float('inf'), True):
            data = copy.deepcopy(original); data['layout']['service'][0] = value; mutations.append(data)
        data = copy.deepcopy(original); data['layout']['proposals'][0][2] = 'unknown'; mutations.append(data)
        data = copy.deepcopy(original); data['layout']['options'][0][2][1] = data['layout']['options'][0][2][0]; mutations.append(data)
        data = copy.deepcopy(original); data['unexpected'] = 'field'; mutations.append(data)
        context = self.root / 'context.json'; self.paths['context'] = context
        for value in mutations:
            context.write_text(json.dumps(value)); p, pin = self.manifest('analysis')
            with self.assertRaises(ValueError):
                V.execute('analysis', lambda *_: self.fail('computation before validation'), p, pin, self.root / 'invalid')
            self.assertFalse((self.root / 'invalid').exists())
        self.paths['context'] = FIXTURE / 'context.json'
        architecture = json.loads(self.paths['architecture'].read_text())
        architecture['attic_footprint'] = [[0, 0]] * 513
        path = self.root / 'architecture.json';path.write_text(json.dumps(architecture));self.paths['architecture'] = path
        p, pin = self.manifest('analysis')
        with self.assertRaises(ValueError):
            V.execute('analysis', lambda *_: self.fail('unbounded polygon accepted'), p, pin, self.root / 'invalid')

    def test_import_is_side_effect_free_and_optimized_cli_refuses(self):
        for name in DRIVERS.values():
            module = importlib.import_module(name)
            with patch.object(V, 'execute', side_effect=AssertionError('executed during import')), \
                 patch.object(Path, 'write_text', side_effect=AssertionError('write during import')):
                importlib.reload(module)
        p, pin = self.manifest('analysis')
        out = self.root / 'optimized'
        r = subprocess.run([sys.executable, '-B', '-O', str(ROOT/'scripts/analyze_ventilation.py'),
                            '--inputs', str(p), '--inputs-sha256', pin, '--output', str(out)], capture_output=True)
        self.assertNotEqual(r.returncode, 0); self.assertFalse(out.exists())
        self.assertNotIn(str(p).encode(), r.stderr); self.assertNotIn(b'Traceback', r.stderr)


if __name__ == '__main__':
    unittest.main()

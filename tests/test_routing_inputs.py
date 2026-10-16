"""Independent fictional geometry, approval separation and private-output failures."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import routing_inputs as R
import calculate
import deep_route_analysis

FIXTURE = ROOT / 'examples/routing'


class RoutingInputTests(unittest.TestCase):
    def prepare_export(self, labels=None):
        context = {k: ['panel_a', 'panel_b', 'panel_c'] if isinstance(t, list) else 'fictional'
                   for k, t in R.contracts()['fields']['export_schedules']['context'].items()}
        context.update(labels or {})
        data = {
            'source/architecture.json': {'rooms': [{'id': 'room_a', 'name': 'Example', 'polygon': [[0, 0], [4, 0], [4, 3], [0, 3]]}]},
            'data/design.json': {'endpoints': [{'id': 'radio_a', 'kind': 'ap', 'name': 'Example radio'}],
                                 'shed': {'local_cables': [], 'ap': {'id': 'other_radio', 'x': 0, 'z': 0, 'height_above_yard_m': 1}},
                                 'parameters': {'yard_below_upper_floor_m': 0}, 'sensing': {'receivers': []}},
            'data/power-design.json': {'switch': {'manufacturer': 'Example', 'model': 'Synthetic', 'rj45_ports': 16, 'rj45_speed_gbps': 1, 'sfp_plus_ports': 2}},
            'data/dual-results.json': {'pairs': []}, 'data/dual-power-results.json': {'groupings': []},
            'data/dual-balanced-alternatives.json': {'scenarios': []}, 'data/dual-balanced-power-results.json': {'groupings': []}}
        files = {}
        for i, (name, value) in enumerate(data.items()):
            path = self.root / f'export-input-{i}.json'; path.write_bytes(R.encode(value))
            files[name] = {'path': str(path), 'sha256': R.digest(path.read_bytes())}
        path = self.root / 'export-context.json'; path.write_bytes(R.encode(context))
        manifest = self.root / 'export-inputs.json'
        manifest.write_bytes(R.encode({'schema': 'house-fiber-atlas.routing-inputs.v1', 'command': 'export_schedules',
                                      'files': files, 'context': {'path': str(path), 'sha256': R.digest(path.read_bytes())}}))
        approval = self.root / 'export-approval.json'
        approval.write_bytes(R.encode({'schema': 'house-fiber-atlas.routing-approval.v1', 'command': 'export_schedules',
                                      'inputs_sha256': R.digest(manifest.read_bytes()), 'checks': {}}))
        return manifest, R.digest(manifest.read_bytes()), approval, R.digest(approval.read_bytes())

    def test_export_service_labels_are_csv_data(self):
        import csv
        import export_schedules
        labels = {'service_entry_label': 'Example "entry", Ω', 'service_termination_label': 'Example\ntermination'}
        args = self.prepare_export(labels)
        result = R.execute('export_schedules', export_schedules.build, *args, self.root / 'exported')
        with (self.root / 'exported/exports/shed-connections.csv').open(newline='') as f:
            rows = list(csv.reader(f))
        self.assertEqual(rows[1], ['F-A', labels['service_entry_label'], labels['service_termination_label'],
                                  'single-mode strand A', '', 'passive PON extension; exact whole route unknown; no Ethernet switch'])
        self.assertEqual(len(result['output_sha256']), 7)
        # Existing routing text semantics deliberately permit empty labels.
        R.execute('export_schedules', export_schedules.build,
                  *self.prepare_export({'service_entry_label': '', 'service_termination_label': ''}),
                  self.root / 'empty-export')

    def test_export_label_contract_rejects_before_build(self):
        for key in ('service_entry_label', 'service_termination_label'):
            for bad in (None, 12, 'bad\x00text', 'x' * 65537):
                args = self.prepare_export({key: bad})
                if bad is None:
                    manifest, _, approval, _ = args
                    data = json.loads(manifest.read_text())
                    path = Path(data['context']['path']); context = json.loads(path.read_text()); del context[key]
                    path.write_bytes(R.encode(context)); data['context']['sha256'] = R.digest(path.read_bytes())
                    manifest.write_bytes(R.encode(data))
                    approved = json.loads(approval.read_text()); approved['inputs_sha256'] = R.digest(manifest.read_bytes())
                    approval.write_bytes(R.encode(approved))
                    args = manifest, R.digest(manifest.read_bytes()), approval, R.digest(approval.read_bytes())
                build = Mock()
                with self.subTest(key=key, bad_type=type(bad).__name__):
                    with self.assertRaises(ValueError):
                        R.execute('export_schedules', build, *args, self.root / 'bad-label')
                    build.assert_not_called(); self.assertFalse((self.root / 'bad-label').exists())
        args = self.prepare_export()
        manifest = json.loads(args[0].read_text()); path = Path(manifest['context']['path'])
        path.write_bytes(path.read_bytes() + b' ')
        build = Mock()
        with self.assertRaises(ValueError): R.execute('export_schedules', build, *args, self.root / 'changed-label')
        build.assert_not_called()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.fixture = {}
        for name in ('architecture', 'design', 'wall-comparison', 'context'):
            path = self.root / (name + '.json')
            path.write_bytes((FIXTURE / path.name).read_bytes())
            self.fixture[name] = path

    def tearDown(self):
        self.tmp.cleanup()

    def prepare(self):
        files = dict(zip(('source/architecture.json', 'data/design.json',
                          'data/snapshots/garage-wall-risers-v4.json'),
                         (self.fixture[k] for k in ('architecture', 'design', 'wall-comparison'))))
        entry = lambda p: {'path': str(p), 'sha256': R.digest(p.read_bytes())}
        manifest = {'schema': 'house-fiber-atlas.routing-inputs.v1', 'command': 'calculate',
                    'files': {k: entry(v) for k, v in files.items()}, 'context': entry(self.fixture['context'])}
        m = self.root / 'inputs.json'; m.write_bytes(R.encode(manifest))
        # Independent synthetic author expectation: this operation has no
        # site-count assertion, but authorization must bind its exact selection.
        a = self.root / 'approval.json'
        a.write_bytes(R.encode({'schema': 'house-fiber-atlas.routing-approval.v1',
                               'command': 'calculate', 'inputs_sha256': R.digest(m.read_bytes()), 'checks': {}}))
        return m, R.digest(m.read_bytes()), a, R.digest(a.read_bytes())

    def execute(self, build=calculate.build, output='output', args=None):
        return R.execute('calculate', build, *(args or self.prepare()), self.root / output)

    def test_fictional_geometry_outputs_and_changed_candidate(self):
        for index, x in enumerate((1, 2)):
            design = json.loads(self.fixture['design'].read_text())
            design['candidates'][0]['x'] = x
            self.fixture['design'].write_bytes(R.encode(design))
            receipt = self.execute(output=f'output-{index}')
            root = self.root / f'output-{index}'
            result = json.loads((root / 'data/results.json').read_text())
            upper = next(c for c in result['cables'] if c['floor'] == 'upper')
            # Independent horizontal + rise + drop, with separately given 10% and 1m slack.
            distance = abs(3-x) + 2 + 1
            self.assertEqual(upper['geometric_m'], distance)
            self.assertAlmostEqual(upper['design_m'], distance * 1.1 + 1)
            self.assertEqual(upper['cut_m'], math.ceil(distance * 1.1 + 1))
            self.assertEqual(len(receipt['output_sha256']), 6)
            self.assertEqual(result['grid_min']['endpoint_count'], 2)
            self.assertEqual(root.stat().st_mode & 0o777, 0o700)
            for path in root.rglob('*'):
                self.assertEqual(path.stat().st_mode & 0o777, 0o700 if path.is_dir() else 0o600)

    def test_changed_height_uses_actual_geometric_helpers(self):
        # Independent three-dimensional path: up, across a 3-4-5 span, down.
        for attic, mount in ((3.0, 1.4), (4.75, 1.25)):
            points = ((0, mount, 0), (0, attic, 0), (3, attic, 4), (3, mount, 4))
            expected = sum(math.dist(left, right) for left, right in zip(points, points[1:]))
            self.assertAlmostEqual(deep_route_analysis.inter_site_length(5, attic, mount), expected)
            self.assertAlmostEqual(deep_route_analysis.vertical_rise(attic, mount),
                                   math.dist(points[0], points[1]))
        # Both geometry paths must change when the independently selected height changes.
        self.assertEqual(deep_route_analysis.inter_site_length(5, 4.75, 1.25), 12)
        self.assertEqual(deep_route_analysis.vertical_rise(4.75, 1.25), 3.5)

    def test_plane_grid_limit_precedes_cell_allocation(self):
        np = deep_route_analysis.np
        low, high = np.array([0., 0.]), np.array([1e12, 1e12])
        with patch.object(np, 'array', side_effect=AssertionError('cell allocation reached')) as allocation:
            with self.assertRaises(ValueError):
                deep_route_analysis.plane_cells(low, high, .5)
            allocation.assert_not_called()
        cells, dx, dz = deep_route_analysis.plane_cells(low, np.array([1., 1.]), .5)
        self.assertEqual(cells.tolist(), [[.25, .25], [.25, .75], [.75, .25], [.75, .75]])
        self.assertEqual((dx, dz), (.5, .5))

    def test_scenario_contract_is_scoped_to_geometry_role(self):
        # This is a settings dictionary, not a list of geometry assignments.
        settings = {'source_voltages_v': [48, 54], 'temperatures_c': [25],
                    'switch_loads_w': [0, 10], 'curve_min_source_v': 48,
                    'curve_max_source_v': 54, 'curve_step_v': 1, 'note': 'fictional'}
        R.geometry_bounds({'data/power-design.json': {'scenarios': settings}})
        R.geometry_bounds({'data/dual-balanced-alternatives.json': {'scenarios': [
            {'switches': [{'endpoint_ids': [str(i) for i in range(16)]}]}]}})
        for malformed in (settings, None, [{}] * 121):
            with self.assertRaisesRegex(ValueError, 'Geometry scenario inventory limit'):
                R.geometry_bounds({'data/dual-balanced-alternatives.json': {'scenarios': malformed}})

    def test_nested_enumeration_limits_precede_build(self):
        def fictional(spec):
            if isinstance(spec, dict): return {k: fictional(v) for k, v in spec.items()}
            if isinstance(spec, list): return [fictional(v) for v in spec]
            return {'int': 1, 'number': 1.0, 'text': 'fictional', 'bool': False, 'null': None}[spec]
        entry = lambda path: {'path': str(path), 'sha256': R.digest(path.read_bytes())}
        cases = [('deep_power_analysis', 'data/deep-route-analysis.json',
                  {'dense_wall_search': {key: [{'endpoint_assignment': {str(i): 'site' for i in range(17)}}]}})
                 for key in ('fixed_baseline_assignment', 'refined_winners')]
        cases.append(('verify_dual_power', 'data/dual-balanced-alternatives.json',
                      {'scenarios': [{'switches': [{'endpoint_ids': [str(i) for i in range(17)]}]}]}))
        for index, (command, bad_role, bad_data) in enumerate(cases):
            with self.subTest(command=command, index=index):
                spec = R.contracts()['fields'][command]
                files = {}
                for number, role in enumerate(R.contracts()['operations'][command]['inputs']):
                    path = self.root / f'nested-{index}-{number}'
                    path.write_bytes(R.encode(bad_data if role == bad_role else {}) if role.endswith('.json') else b'header\n')
                    files[role] = entry(path)
                self.assertIn(bad_role, files)
                context = self.root / f'nested-context-{index}'
                context.write_bytes(R.encode(fictional(spec['context'])))
                manifest = self.root / f'nested-manifest-{index}'
                manifest.write_bytes(R.encode({'schema': 'house-fiber-atlas.routing-inputs.v1',
                    'command': command, 'files': files, 'context': entry(context)}))
                approval = self.root / f'nested-approval-{index}'
                approval.write_bytes(R.encode({'schema': 'house-fiber-atlas.routing-approval.v1',
                    'command': command, 'inputs_sha256': R.digest(manifest.read_bytes()),
                    'checks': fictional(spec['expected'])}))
                build = Mock()
                with self.assertRaisesRegex(ValueError, 'Switch enumeration limit'):
                    R.execute(command, build, manifest, R.digest(manifest.read_bytes()),
                              approval, R.digest(approval.read_bytes()), self.root / 'output')
                build.assert_not_called(); self.assertFalse((self.root / 'output').exists())

    def test_candidate_cannot_self_approve_changed_selection(self):
        args = self.prepare(); m, old_pin, a, ap = args
        data = json.loads(self.fixture['context'].read_text()); data['grid_x_stop'] = 7
        self.fixture['context'].write_bytes(R.encode(data))
        manifest = json.loads(m.read_text()); manifest['context']['sha256'] = R.digest(self.fixture['context'].read_bytes())
        m.write_bytes(R.encode(manifest))
        build = Mock()
        for pin in (old_pin, R.digest(m.read_bytes())):
            with self.assertRaises(ValueError):self.execute(build=build, args=(m, pin, a, ap))
        build.assert_not_called(); self.assertFalse((self.root / 'output').exists())

    def test_missing_duplicate_nonfinite_and_wrong_role_before_calculation(self):
        build = Mock()
        for variant in ('missing', 'duplicate', 'nonfinite', 'role', 'approval'):
            args = self.prepare(); m, _, a, _ = args
            value = json.loads(m.read_text())
            if variant == 'missing':del value['files']['data/design.json']
            if variant == 'role':value['files']['../../outside'] = value['files'].pop('data/design.json')
            raw = R.encode(value)
            if variant == 'duplicate':raw = raw[:-2] + b',"schema":"duplicate"}'
            if variant == 'nonfinite':raw = b'{"schema":NaN}'
            m.write_bytes(raw)
            approval = json.loads(a.read_text()); approval['inputs_sha256'] = R.digest(raw)
            if variant == 'approval':approval['command'] = 'verify_dual'
            a.write_bytes(R.encode(approval))
            with self.assertRaises((ValueError, KeyError)):
                self.execute(build=build, args=(m, R.digest(raw), a, R.digest(a.read_bytes())))
        build.assert_not_called(); self.assertFalse((self.root / 'output').exists())

    def test_verifier_expectation_is_not_derived_from_candidate_count(self):
        files = {}
        for index, name in enumerate(R.contracts()['operations']['verify_power']['inputs']):
            path = self.root / f'verifier-{index}'
            value = {'summary': [{'id': 'fictional-site'}]} if name == 'data/results.json' else {}
            path.write_bytes(R.encode(value) if name.endswith('.json') else b'header\n')
            files[name] = {'path': str(path), 'sha256': R.digest(path.read_bytes())}
        context = self.root / 'verifier-context'; context.write_bytes(b'{}')
        m = self.root / 'verifier-inputs'
        m.write_bytes(R.encode({'schema': 'house-fiber-atlas.routing-inputs.v1', 'command': 'verify_power',
                               'files': files, 'context': {'path': str(context), 'sha256': R.digest(b'{}')}}))
        a = self.root / 'verifier-approval'
        # Independently specified two-site expectation must reject a one-site candidate.
        a.write_bytes(R.encode({'schema': 'house-fiber-atlas.routing-approval.v1', 'command': 'verify_power',
                               'inputs_sha256': R.digest(m.read_bytes()), 'checks': {'candidate_count': 2}}))
        build = Mock()
        with self.assertRaises(ValueError):
            R.execute('verify_power', build, m, R.digest(m.read_bytes()), a, R.digest(a.read_bytes()), self.root/'output')
        build.assert_not_called(); self.assertFalse((self.root/'output').exists())

    def test_snapshot_hash_binds_actual_bytes_and_rejects_symlink(self):
        args = self.prepare(); real = R.read_regular
        changed = False
        def race(path, limit):
            nonlocal changed
            raw = real(path, limit)
            if Path(path) == self.fixture['design'] and not changed:
                changed = True
                Path(path).write_bytes(raw + b' ')
                return raw + b' '
            return raw
        with patch.object(R, 'read_regular', side_effect=race), self.assertRaises(ValueError):
            self.execute(args=args)
        target = self.root / 'saved-design.json'
        self.fixture['design'].rename(target); self.fixture['design'].symlink_to(target)
        with self.assertRaises((ValueError, OSError)):
            self.execute(args=self.prepare())
        self.assertFalse((self.root / 'output').exists())

    def test_model_reference_cannot_escape_and_grid_is_bounded(self):
        for variant in ('path', 'grid'):
            if variant == 'path':
                value = json.loads(self.fixture['design'].read_text())
                value['garage']['wall_riser_comparison_reference'] = '/private/outside.json'
                self.fixture['design'].write_bytes(R.encode(value))
            else:
                self.fixture['design'].write_bytes((FIXTURE / 'design.json').read_bytes())
                value = json.loads(self.fixture['context'].read_text()); value['grid_x_stop'] = 100000
                self.fixture['context'].write_bytes(R.encode(value))
            build = Mock()
            with self.assertRaises(ValueError):self.execute(build=build)
            build.assert_not_called()
        for count in (0, 2049):
            with self.assertRaises(ValueError):R.limit_samples(count)

    def test_no_partial_bundle_and_no_overwrite(self):
        def broken(root, context, approved):
            (root / 'data/results.json').write_text('private intermediate')
            raise ValueError('private failure')
        with self.assertRaises(ValueError):self.execute(build=broken)
        self.assertFalse((self.root / 'output').exists())
        self.execute(); before = {str(p):p.read_bytes() for p in (self.root / 'output').rglob('*') if p.is_file()}
        with self.assertRaises(FileExistsError):self.execute()
        self.assertEqual(before, {str(p):p.read_bytes() for p in (self.root / 'output').rglob('*') if p.is_file()})

    def test_cli_generic_failure_optimization_and_imports(self):
        args = self.prepare();m,mp,a,ap=args
        cmd = [sys.executable, '-B', str(ROOT / 'scripts/calculate.py'), '--inputs', str(m),
               '--inputs-sha256', '0'*64, '--approval', str(a), '--approval-sha256', ap,
               '--output', str(self.root / 'output')]
        for extra in ([], ['-O']):
            proc = subprocess.run(cmd[:1]+extra+cmd[1:], capture_output=True, text=True)
            self.assertNotEqual(proc.returncode, 0)
            self.assertNotIn(str(self.root), proc.stdout+proc.stderr)
            self.assertNotIn('Traceback', proc.stdout+proc.stderr)
            self.assertFalse((self.root / 'output').exists())
        code = 'import sys;sys.path.insert(0,sys.argv[1]);' + ';'.join(
            'import '+name for name in R.contracts()['operations'])
        proc = subprocess.run([sys.executable,'-B','-c',code,str(ROOT/'scripts')], cwd=self.root, capture_output=True,text=True)
        self.assertEqual(proc.returncode,0,proc.stderr);self.assertEqual(proc.stdout,'')


if __name__ == '__main__':
    unittest.main()

"""Independent fictional model fixtures; no repository household datasets are read."""
import copy
import csv
import hashlib
import io
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import thermal_report_inputs as M
from build_thermal_study import build as thermal
from build_improvement_study import build as improvement
from verify_thermal_study import verify as verify_thermal
from verify_improvement_study import verify as verify_improvement


def raw(value):
    return json.dumps(value, ensure_ascii=False).encode()


def csv_bytes(rows):
    stream = io.StringIO(); writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader(); writer.writerows(rows)
    return stream.getvalue().encode()


def fixture():
    source = b'fictional provenance source\n'
    provenance = {'fixture-model.py': M.digest(source)}
    cases = []
    for length, air, h, flow in itertools.product([25, 50, 100, 200], [35, 45, 55], [3, 6, 10], [4, 8, 12]):
        delta = (air - 20) / (flow + 1); energy = 992 * .150 * 4179 * delta / 3.6e6
        duration = 150 / flow / 60
        cases.append(dict(active_length_m=length, attic_effective_c=air, external_h_w_m2k=h,
                          total_potable_flow_lpm=flow, cold_inlet_c=20, steady_outlet_c=20 + delta,
                          draw_duration_h=duration, assumed_draw_l=150, steady_useful_heat_kwh=energy,
                          steady_heat_w=energy / duration * 1000, avoided_hpwh_electric_kwh_at_cop3=energy / 3,
                          pipe_and_assumed_local_loss_psi=flow / 6.894757293168,
                          pipe_and_assumed_local_loss_kpa=flow, nominal_one_inventory_passage_min=10 / flow,
                          total_added_pipe_water_l=10, circulation_pump_kwh=0, control_energy_kwh=None))
    direct = dict(scenarios=cases, dedicated_storage_l=0, heat_exchanger_count=0,
                  circulation_pump_count=0, source_sha256=provenance)
    points = [[0, 0, 0], [10, 0, 0], [10, 15, 0], [0, 15, 0], [0, 0, 0]]
    up = [[0, 0, 0], [0, 0, 13]]
    layout = dict(circuit_type='direct_potable_mains_preheat', loops=[dict(vertices_xyz_m=points, planning_cut_m=57)],
                  common_pipes=[dict(id='potable_up_riser', vertices_xyz_m=up, geometry_m=13),
                                dict(id='preheated_down_riser', vertices_xyz_m=list(reversed(up)), geometry_m=13)],
                  common_pair_geometry_m=26, common_one_way_geometry_m=13, heater_floor_point_xyz_m=[12, 34, 56],
                  collector_planning_cut_total_m=114, common_pair_planning_cut_m=26, source_sha256=provenance)
    ventilation = dict(room_ventilation_scenarios=dict(flow_modes=[dict(total_supply_m3_h=80, per_room_supply_m3_h=20, total_extract_m3_h=80)]),
                       options=[dict(id='D', name='Direct potable example', status='primary fixture'), dict(id='B', status='comparison fixture')])
    constraints = dict(buffer_volume_selected_l=0, heat_exchanger_count=0, circulation_pump_count=0,
                       primary_attic_heat_recovery='direct potable cold-inlet preheat through attic PEX')
    designs = [dict(id=x, name=x) for x in ('base', 'split', 'compact', 'slim', 'slim140', 'surface', 'extra')]
    schedules = [dict(id=x) for x in ('morning', 'sun', 'evening', 'distributed')]
    steady = [dict(design_id=d['id'], flow_lpm=f, steady_heat_w=992 * 4179 * f / 60000,
                   steady_outlet_c=21, pressure_20c_viscosity_kpa=1,
                   pressure_20c_viscosity_psi=1 / 6.894757293168, external_resistance_fraction=.5,
                   total_water_l=10) for d in designs for f in (4, 8, 12)]
    transient = []
    for d, schedule, peak in itertools.product(designs, schedules, (35, 45, 55)):
        transient.append(dict(design_id=d['id'], schedule_id=schedule['id'], attic_peak_c=peak,
                              inlet_volume_l=150, positive_heat_kwh=.5, negative_heat_kwh=0,
                              delivered_signed_heat_kwh=.5, environment_heat_kwh=.5, storage_change_kwh=0,
                              avoided_heater_electric_kwh_cop3=.5 / 3,
                              draw_volume_weighted_outlet_c=20 + .5 * 3.6e6 / (992 * .150 * 4179),
                              energy_residual_j=0, peak_draw_outlet_c=22,
                              draw_trace=[dict(cumulative_l=0, outlet_c=22), dict(cumulative_l=150, outlet_c=22)],
                              time_trace=[]))
    model = dict(designs=designs, schedules=schedules, steady=steady, transient=transient,
                 numerics=dict(heat_change_fraction=.001, heat_change_kwh_on_refinement=.0001), source_sha256=provenance)
    expdesigns = [dict(id=x, name=x) for x in ('two50', 'four50', 'six50', 'eight50', 'trial')]
    expansion = dict(designs=expdesigns,
                     steady=[dict(design_id=d['id'], flow_lpm=f, active_water_l=20, steady_outlet_c=22)
                             for d in expdesigns for f in (4, 8, 12)],
                     transient=[dict(design_id=d['id'], schedule_id=s, attic_peak_c=p,
                                     energy_residual_j=0, environment_heat_kwh=.5, storage_change_kwh=0,
                                     delivered_signed_heat_kwh=.5, approx_litres_at_or_above_30c=0,
                                     approx_draw_minutes_at_or_above_30c=0,
                                     draw_trace=[dict(cumulative_l=0, outlet_c=22), dict(cumulative_l=150, outlet_c=22)])
                                for d in expdesigns for s in ('sun', 'morning', 'evening') for p in (35, 45, 55)],
                     source_sha256=provenance)
    values = {'data/direct-potable-preheat.json': direct, 'data/thermal-layout.json': layout,
              'data/ventilation-heat-recovery.json': ventilation, 'data/room-ventilation-layout.json': {'source_sha256': provenance},
              'source/thermal-design-constraints.json': constraints,
              'source/heat-pump-water-heater.json': {'model': 'XE50T10HM00U0'},
              'source/room-ventilator.json': {'ordered_variant_verbatim': '1000, Ordinary type'},
              'data/preheat-improvements.json': model, 'data/parallel-preheat-expansion.json': expansion,
              'source/preheat-design-selection.json': {'selected_nominal_pex_size_in': '3/4', 'historical_comparison_only_design_ids': ['slim']}}
    files = {n: raw(v) for n, v in values.items()}
    files.update({'exports/direct-potable-preheat.csv': csv_bytes(cases),
                  'exports/room-ventilation-routes.csv': csv_bytes([{'route': i} for i in range(13)]),
                  'exports/preheat-design-comparison.csv': csv_bytes(steady),
                  'exports/preheat-transient-comparison.csv': csv_bytes([{k: v for k, v in t.items() if k not in ('draw_trace', 'time_trace')} for t in transient])})
    for figure in ('24-thermal-routing', '27-room-ventilation-layout', '28-independent-air-circuits', '30-direct-potable-preheat'):
        files[f'thermal-figures/{figure}.svg'] = b'<svg xmlns="http://www.w3.org/2000/svg"><path d="M 0 0 L 1 1"/></svg>'
    context = {'thermal': {k: 'Fictional observation.' for k in ('owner_use', 'winter_observation', 'existing_pipe_html', 'existing_pipe_canvas', 'partition_location', 'purchase_record', 'footprint_observation', 'heater_placement', 'heater_air_arrangement')},
               'improvement': {k: 'Fictional selection.' for k in ('owner_use_html', 'owner_use_canvas', 'stock_html', 'stock_comparison', 'stock_canvas', 'stock_heading', 'network_note')}}
    expected = dict(heater_floor_point_xyz_m=[12, 34, 56], loop_geometry_m=50, loop_planning_cut_m=57,
                    collector_planning_cut_total_m=114, common_pair_planning_cut_m=26, room_routes=13, rooms=4,
                    forbidden_text=['private-fixture-identity'])
    # Public logical names required by the retained reports; placeholder files contain no household data.
    extras = '''scripts/analyze_direct_preheat.py scripts/build_thermal_study.py scripts/verify_thermal_study.py scripts/analyze_parallel_preheat.py scripts/render_parallel_preheat.py scripts/analyze_preheat_improvements.py scripts/build_improvement_study.py scripts/render_preheat_improvements.py scripts/render_collector_improvements.py scripts/verify_improvement_study.py exports/parallel-preheat-expansion.csv research/direct-inlet-preheat.md research/preheat-improvement-decision.md research/direct-preheat-component-improvements.md research/attic-collector-improvements.md research/integrated-improvement-review.md research/parallel-preheat-expansion.md thermal-figures/31-collector-improvements.svg thermal-figures/32-preheat-improvement-comparison.svg thermal-figures/33-parallel-preheat-expansion.svg thermal-figures/34-parallel-preheat-process.svg'''.split()
    for name in extras: files.setdefault(name, b'Fictional fixture.\n')
    for name in M.RECEIPTS: files[name] = raw({'status': 'passed', 'scope': 'historical synthetic fixture'})
    for kind, builder in [('thermal', thermal), ('improvement', improvement)]:
        package = M.ReportFiles(files, context, expected, kind, '/fictional/report', sources={'fixture-model.py': source})
        builder(package); files.update(package.generated)
    # The test supplies every current relative HTML target as a synthetic attachment. A separate test removes one.
    import re
    from urllib.parse import urlsplit
    for name in ('thermal-study.html', 'improvement-study.html'):
        for ref in re.findall(r'(?:href|src)="([^"]+)"', files[name].decode()):
            if not urlsplit(ref).scheme and ref and not ref.startswith('#'):
                target = ref.split('#')[0]
                if target not in M.DIRECTORIES: files.setdefault(target, b'Fictional linked attachment.\n')
    return files, {'fixture-model.py': source}, context, expected


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.root = Path(self.temp.name).resolve()
        self.files, self.sources, self.context, self.expected = fixture()

    def tearDown(self):
        self.temp.cleanup()

    def manifest(self, files=None):
        files = self.files if files is None else files
        inputs = self.root / 'inputs'; inputs.mkdir(exist_ok=True)
        def binding(name, data):
            p = inputs / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)
            return {'path': str(p), 'sha256': M.digest(data)}
        manifest = {'schema': M.SCHEMA, 'files': {n: binding(n, b) for n, b in files.items()},
                    'attachments': list(files), 'directories': {d: [n for n in files if n.startswith(d + '/')] for d in M.DIRECTORIES},
                    'context': binding('context.json', raw(self.context)), 'expected': binding('expected.json', raw(self.expected)),
                    'source_files': {n: binding('provenance/' + n, b) for n, b in self.sources.items()}}
        path = self.root / 'manifest.json'; path.write_bytes(raw(manifest))
        return path, M.digest(path.read_bytes()), manifest

    def check(self, kind, files=None, expected=None):
        package = M.ReportFiles(files or self.files, self.context, expected or self.expected, kind, '/fictional/report', True, self.sources)
        (verify_thermal if kind == 'thermal' else verify_improvement)(package)
        return package

    def test_both_complete_synthetic_verifiers_and_exclusive_package(self):
        for kind in M.REPORTS:
            package = self.check(kind)
            self.assertEqual(json.loads(next(iter(package.generated.values())))['status'], 'passed')
        path, pin, _ = self.manifest()
        output = self.root / 'report'
        result = M.execute('thermal', thermal, path, pin, output)
        self.assertEqual(result['operation'], 'build')
        self.assertEqual(json.loads((output / M.RECEIPTS[0]).read_bytes())['status'], 'pending')
        self.assertEqual((output / 'historical' / M.RECEIPTS[0]).read_bytes(), self.files[M.RECEIPTS[0]])
        before = {p.relative_to(output).as_posix(): p.read_bytes() for p in output.rglob('*') if p.is_file()}
        with self.assertRaises(FileExistsError): M.execute('thermal', thermal, path, pin, output)
        self.assertEqual(before, {p.relative_to(output).as_posix(): p.read_bytes() for p in output.rglob('*') if p.is_file()})
        for p in output.rglob('*'): self.assertEqual(p.stat().st_mode & 0o777, 0o700 if p.is_dir() else 0o600)

    def test_strict_current_rebuild_and_receipt(self):
        path, pin, _ = self.manifest()
        output = self.root / 'verified'
        M.execute('improvement', verify_improvement, path, pin, output, True, '/fictional/report')
        self.assertEqual(json.loads((output / M.RECEIPTS[1]).read_bytes())['status'], 'passed')
        changed = dict(self.files); changed['improvement-study.canvas.tsx'] += b'\n// corrupt\n'
        path, pin, _ = self.manifest(changed)
        with self.assertRaises(ValueError): M.execute('improvement', verify_improvement, path, pin, self.root / 'bad', True, '/fictional/report')
        self.assertFalse((self.root / 'bad').exists())

    def test_physics_geometry_grid_csv_and_provenance_mutations_fail(self):
        changes = [('data/direct-potable-preheat.json', lambda v: v['scenarios'][0].update(steady_useful_heat_kwh=999), 'thermal'),
                   ('data/direct-potable-preheat.json', lambda v: v['scenarios'].pop(), 'thermal'),
                   ('data/thermal-layout.json', lambda v: v.update(heater_floor_point_xyz_m=[0, 0, 0]), 'thermal'),
                   ('data/thermal-layout.json', lambda v: v['loops'][0]['vertices_xyz_m'][1].__setitem__(0, 11), 'thermal'),
                   ('data/preheat-improvements.json', lambda v: v['transient'][0].update(energy_residual_j=1), 'improvement'),
                   ('data/preheat-improvements.json', lambda v: v['transient'][0].update(schedule_id='missing'), 'improvement'),
                   ('data/preheat-improvements.json', lambda v: v['numerics'].update(heat_change_fraction=.1), 'improvement'),
                   ('data/parallel-preheat-expansion.json', lambda v: v['transient'][0].update(approx_litres_at_or_above_30c=151), 'improvement')]
        for name, change, kind in changes:
            with self.subTest(name=name, change=change):
                files = dict(self.files); value = json.loads(files[name]); change(value); files[name] = raw(value)
                with self.assertRaises(AssertionError): self.check(kind, files)
        files = dict(self.files); files['exports/direct-potable-preheat.csv'] = files['exports/direct-potable-preheat.csv'].replace(b'25,35', b'26,35', 1)
        with self.assertRaises(AssertionError): self.check('thermal', files)
        self.sources['fixture-model.py'] = b'changed source'
        for kind in M.REPORTS:
            with self.assertRaises(AssertionError): self.check(kind)

    def test_input_digest_symlinks_missing_and_directory_membership(self):
        path, pin, manifest = self.manifest()
        with self.assertRaises(ValueError): M.load_inputs(path, '0' * 64)
        target = Path(manifest['files'][M.COMMON[0]]['path']); preserved = target.with_suffix('.saved'); target.rename(preserved); target.symlink_to(preserved)
        with self.assertRaises(OSError): M.load_inputs(path, pin)
        target.unlink(); preserved.rename(target)
        manifest['directories']['thermal-figures'].pop(); path.write_bytes(raw(manifest))
        with self.assertRaises(ValueError): M.load_inputs(path, M.digest(path.read_bytes()))
        del manifest['source_files']['fixture-model.py']; path.write_bytes(raw(manifest))
        with self.assertRaises(ValueError): M.load_inputs(path, M.digest(path.read_bytes()))

    def test_literal_context_is_escaped_and_never_recursively_substituted(self):
        self.context['thermal']['owner_use'] = '<b>{x}</b> __DATA__ __CONTEXT_winter_observation__'
        self.context['thermal']['existing_pipe_canvas'] = '</Text>{alert(1)} __ROOT__'
        package = M.ReportFiles(self.files, self.context, self.expected, 'thermal', '/fictional/quote"/report')
        thermal(package)
        self.assertIn(b'&lt;b&gt;{x}&lt;/b&gt; __DATA__ __CONTEXT_winter_observation__', package.generated['thermal-study.html'])
        self.assertIn(b'{"\\u003c/Text>{alert(1)} __ROOT__"}', package.generated['thermal-study.canvas.tsx'])
        self.assertIn(b'quote%22/report', package.generated['thermal-study.canvas.tsx'])

    def test_package_missing_attachment_and_write_failure_have_no_output(self):
        path, pin, _ = self.manifest(); files = dict(self.files); del files['research/direct-inlet-preheat.md']
        path, pin, _ = self.manifest(files)
        with self.assertRaises(ValueError): M.execute('thermal', thermal, path, pin, self.root / 'missing')
        self.assertFalse((self.root / 'missing').exists())
        import thermal_report_bundle as B
        with patch.object(B.os, 'fdopen', side_effect=OSError('injected write failure')):
            with self.assertRaises(OSError): B.write_bundle(self.root / 'partial', {'a/b.txt': b'data'}, ('a/b.txt',))
        self.assertFalse((self.root / 'partial').exists())
        with self.assertRaises(ValueError): B.write_bundle(self.root / 'depth', {'/'.join(['d'] * 9): b''}, ('/'.join(['d'] * 9),))

    def test_malformed_limits_snapshot_and_source_change(self):
        path, pin, manifest = self.manifest()
        for content in (b'{"schema":1,"schema":2}', b'[' * 2000 + b']' * 2000):
            path.write_bytes(content)
            with self.assertRaises((ValueError, RecursionError)):
                M.load_inputs(path, M.digest(content))
        path, pin, manifest = self.manifest()
        reserved = copy.deepcopy(manifest)
        reserved['files']['historical/exports/thermal-study-verification.json'] = next(iter(reserved['files'].values()))
        reserved['attachments'].append('historical/exports/thermal-study-verification.json')
        path.write_bytes(raw(reserved))
        with self.assertRaises(ValueError): M.load_inputs(path, M.digest(path.read_bytes()))
        path, pin, manifest = self.manifest()
        with patch.object(M, 'MAX_BYTES', 100):
            with self.assertRaises(ValueError): M.load_inputs(path, pin)
        source_path = Path(manifest['files']['data/direct-potable-preheat.json']['path'])
        def frozen_build(package):
            source_path.write_bytes(b'changed after snapshot')
            thermal(package)
        M.execute('thermal', frozen_build, path, pin, self.root / 'frozen')
        self.assertIn(b'active_length_m', (self.root / 'frozen/thermal-study.html').read_bytes())
        path, pin, _ = self.manifest()
        with patch.object(M, 'source_hashes', side_effect=[{'x': 'before'}, {'x': 'after'}]):
            with self.assertRaises(ValueError): M.execute('thermal', thermal, path, pin, self.root / 'changed-source')
        self.assertFalse((self.root / 'changed-source').exists())

    def test_optimized_mode_refuses_before_output(self):
        path, pin, _ = self.manifest(); output = self.root / 'optimized'
        r = subprocess.run([sys.executable, '-O', str(Path(M.__file__).with_name('build_thermal_study.py')),
                            '--inputs', str(path), '--inputs-sha256', pin, '--output', str(output)], capture_output=True)
        self.assertNotEqual(r.returncode, 0); self.assertFalse(output.exists()); self.assertNotIn(str(self.root).encode(), r.stderr)

    def test_additional_observation_fields_required_before_build(self):
        from unittest.mock import Mock
        keys = ('footprint_observation', 'heater_placement', 'heater_air_arrangement')
        original = dict(self.context['thermal'])
        for key in keys:
            for bad in (None, 7, 'x' * 8193, 'bad\ntext'):
                with self.subTest(key=key, bad_type=type(bad).__name__):
                    self.context['thermal'] = dict(original)
                    if bad is None: del self.context['thermal'][key]
                    else: self.context['thermal'][key] = bad
                    path, pin, _ = self.manifest()
                    build = Mock()
                    with self.assertRaises(ValueError):
                        M.execute('thermal', build, path, pin, self.root / 'bad-observation')
                    build.assert_not_called()
                    self.assertFalse((self.root / 'bad-observation').exists())

    def test_additional_observations_use_existing_single_pass_encoding(self):
        from html import escape
        value = '<&"Ω>{not_code}</script> __DATA__ __CONTEXT_owner_use__'
        for key in ('footprint_observation', 'heater_placement', 'heater_air_arrangement'):
            self.context['thermal'][key] = value
        package = M.ReportFiles(self.files, self.context, self.expected, 'thermal', '/fictional/report')
        thermal(package)
        self.assertEqual(package.generated['thermal-study.html'].decode().count(escape(value)), 2)
        encoded = '{' + json.dumps(value).replace('<', '\\u003c') + '}'
        self.assertEqual(package.generated['thermal-study.canvas.tsx'].decode().count(encoded), 1)
        self.assertIn('temperature protection', package.generated['thermal-study.html'].decode())


if __name__ == '__main__': unittest.main()

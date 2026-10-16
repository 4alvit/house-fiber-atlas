"""Construct a tiny fictional model from constants; never read real site inputs.

The emitted approval is explicitly a test/example authority. Production operators
must obtain their independently reviewed approval separately.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'scripts'))
from private_io import encode
from legacy_atlas_inputs import contract
from thermal_report_bundle import write_bundle


def make(output):
    output = Path(output).absolute(); spec = contract()
    context = {key: 'Example' for key in spec['context']}
    endpoints = [{'id': f'N{i}', 'name': f'Fictional endpoint {i}', 'kind': 'ap' if i < 5 else 'camera',
                  'floor': 'upper', 'room': 'example-room', 'power': 'PoE', 'x': i, 'y': 2, 'z': 1}
                 for i in range(6)]
    candidates = [{'id': 'Example', 'name': 'Fictional switch', 'x': 1, 'y': 1, 'z': 1}]
    cables = [{'candidate': 'Example', 'endpoint': e['id'], 'switch_id': 'Example', 'cut_m': 3,
               'geometric_m': 1, 'path_xz': [[1, 1], [e['x'], 1]], 'route_xyz': [[1,1,1],[e['x'],2,1]]}
              for e in endpoints]
    roof = {'roof_entry_xyz': [1,3,1], 'roof_turn_xyz': [1,2,1], 'garage_exit_xyz': [1,1,1]}
    design = {'version': 1, 'endpoints': endpoints, 'candidates': candidates,
              'garage': {'roof_route': roof}, 'parameters': {}}
    geometry = {'rooms': [{'id': 'example-room', 'name': 'Fictional room',
                           'polygon': [[0,0],[7,0],[7,3],[0,3]], 'label': [3,1]}]}
    power_design = {'switch': {'required_copper_lines': 6, 'rj45_ports': 16}, 'battery': {'minimum_v': 50}}
    summary = [{'id': 'Example', 'copper_cut_m': 18, 'fiber': {'design_m': 4, 'geometric_m': 2}}]
    switches = [{'id': 'Example', 'rj45_used': 3}, {'id': 'Second', 'rj45_used': 3}]
    pair = {'id': 'Pair', 'cables': cables, 'switches': switches}
    balanced_pair = {'id': 'Balanced', 'cables': cables, 'switches': switches}
    dual_design = {'source_design_sha256': hashlib.sha256(encode(design)).hexdigest()}
    dual = {'parameters': dual_design, 'pairs': [pair], 'ranked_pair_ids': ['Pair'],
            'choices': {k: 'Pair' for k in ('best_free','keep_v1','practical_compromise')},
            'choice_reasons': {}, 'candidates': candidates, 'single_switch_v6_comparison': {}}
    def power_rows(plan):
        return {'parameters': {}, 'input_sha256': {}, 'baselines': [],
                'groupings': [{'plan_id': plan},{'plan_id': plan}], 'scenarios': [],
                'energy_combined': [], 'uniform_camera_limits': [], 'unbudgeted_headroom_bounds': []}
    radios = []
    rows = []
    for i in range(5):
        radios.append({'ap_name': f'R{i}', 'archive': f'fictional-{i}.mhtml', 'design_endpoint_id': None,
                       'radio24': {'primary_channel': 1, 'statistics_power_dbm_per_chain': 10},
                       'radio5': {'primary_channel': 36+i*16, 'bonded_20mhz_channels': [36+i*16+j*4 for j in range(4)],
                                  'dfs_label_present': i < 3, 'configured_power_dbm_per_chain': 10,
                                  'statistics_power_dbm_per_chain': 10}})
        rows.append({'room_name': 'Fictional room', 'endpoint': f'N{i}', 'ap': f'R{i}',
                     'channel_24': 1, 'power_24_snapshot_dbm_per_chain': 10, 'primary_5': 36+i*16,
                     'bonded_5_channels': [36+i*16+j*4 for j in range(4)], 'dfs_5': i < 3})
    placement = {k: {} for k in ('schema','review_date','source_sha256','methods','selected','alternatives',
                                 'power_sensitivity','position_sensitivity','five_ghz','limits','sources','checks')}
    placement.update(selected_room_schedule=rows, search={'weighted_next_tier_excess_pct': 1.25})
    models = {
        'source/architecture.json': geometry, 'data/design.json': design,
        'data/results.json': {'summary': summary, 'cables': cables},
        'data/inventory.json': {'items': []}, 'data/power-design.json': power_design,
        'data/power-results.json': {'parameters': power_design, **{k: [] for k in ('baselines','scenarios','energy_examples','voltage_windows')}},
        'source/garage-context.json': {'garage_polygon_xz_m': [[0,0],[2,0],[2,2],[0,2]], 'elevations': {}},
        'data/dual-design.json': dual_design, 'data/dual-results.json': dual,
        'data/dual-power-results.json': power_rows('Pair'),
        'data/dual-balanced-alternatives.json': {'scenarios': [balanced_pair]},
        'data/dual-balanced-power-results.json': power_rows('Balanced'),
        'data/final-decision.json': {'source_sha256': {}, 'selected': {'cables': cables}},
        'data/deep-route-analysis.json': {'height_sensitivity': []},
        'data/deep-power-analysis.json': {'conductor_comparison': [], 'sources': []},
        'data/deep-network-review.json': {'failure_domains': [], 'root_options': []},
        'source/camera-registry-evidence.json': {'scope': 'Fictional fixture'},
        'data/feeder-options.json': {'scenarios': [], 'options': [], 'reference': [], 'sources': []},
        'source/mist-radio-snapshot.json': {'access_points': radios},
        'data/mist-placement-analysis.json': placement,
    }
    files = {n: encode(v) for n, v in models.items()}
    svg = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><title>Fictional geometry</title><path d="M1 1L8 1L1 8Z"/></svg>\n'
    for n in spec['required_inputs']:
        if n not in files:
            files[n] = svg if n.endswith('.svg') else b'endpoint,switch\nN0,Example\n'
    # Fixed public logical names for links; no discovery or actual site-file reads.
    for n in ATTACHMENTS:
        if n not in files:
            files[n] = svg if n.endswith('.svg') else encode({'status':'historical-example'}) if n.endswith('.json') else b'Fictional example attachment.\n'
    for n in spec['historical_receipts']:
        files[n] = encode({'status':'historical-example','scope':'Not current verification'})
    files['context.json'] = encode(context)
    sha = lambda raw: hashlib.sha256(raw).hexdigest()
    roles = {n: {'path': str(output/n), 'sha256': sha(raw)} for n,raw in files.items() if n!='context.json'}
    manifest = {'schema':'house-fiber-atlas.legacy-atlas-inputs.v1','files':roles,'attachments':ATTACHMENTS,
                'context':{'path':str(output/'context.json'),'sha256':sha(files['context.json'])}}
    expected = {'endpoint_ids': [e['id'] for e in endpoints], 'candidate_ids':['Example'], 'camera_ids':['N5'],
                'radio_names':[f'R{i}' for i in range(5)], 'dual_pair_count':1, 'balanced_scenario_count':1}
    approval = {'schema':'house-fiber-atlas.legacy-atlas-approval.v1', 'file_sha256':{n:v['sha256'] for n,v in roles.items()},
                'context_sha256':sha(files['context.json']), 'attachments':ATTACHMENTS, 'expected':expected}
    files.update({'inputs.json':encode(manifest),'approval.json':encode(approval)})
    write_bundle(output, files, files)
    return {k:str(output/n) for k,n in [('inputs','inputs.json'),('approval','approval.json')]} | {
        'inputs_sha256':sha(files['inputs.json']), 'approval_sha256':sha(files['approval.json'])}


ATTACHMENTS = ['BASELINE.md', 'README.md', 'atlas.html', 'data/deep-network-review.json', 'data/deep-power-analysis.json', 'data/deep-route-analysis.json', 'data/dual-balanced-alternatives.json', 'data/dual-power-results.json', 'data/dual-results.json', 'data/feeder-options.json', 'data/final-decision.json', 'data/inventory.json', 'data/mist-placement-analysis.json', 'data/parallel-preheat-expansion.json', 'data/preheat-improvements.json', 'data/room-ventilation-layout.json', 'data/snapshots/garage-wall-risers-v4.json', 'data/thermal-layout.json', 'data/ventilation-heat-recovery.json', 'docs/DESIGN_BUILD.md', 'docs/DUAL_POWER_INPUTS.md', 'docs/GEOMETRY_IMPORT.md', 'docs/NUMERICAL_MODELS.md', 'docs/POWER_INPUTS.md', 'docs/RADIO_IMPORT.md', 'docs/ROUTING_INPUTS.md', 'docs/THERMAL_FIGURE_INPUTS.md', 'docs/THERMAL_INPUTS.md', 'docs/THERMAL_LAYOUT_INPUTS.md', 'docs/THERMAL_REPORT_INPUTS.md', 'docs/VENTILATION_INPUTS.md', 'examples/dual-power/balanced-expected.json', 'examples/dual-power/balanced-geometry.json', 'examples/dual-power/context.json', 'examples/dual-power/design.json', 'examples/dual-power/power.json', 'examples/dual-power/regular-expected.json', 'examples/dual-power/regular-geometry.json', 'examples/routing/README.md', 'examples/routing/architecture.json', 'examples/routing/context.json', 'examples/routing/design.json', 'examples/routing/wall-comparison.json', 'examples/thermal-context.example.json', 'exports/deep-power-conductors.csv', 'exports/deep-power-scenarios.csv', 'exports/direct-potable-preheat.csv', 'exports/dual-balanced-alternatives.csv', 'exports/dual-balanced-power-scenarios.csv', 'exports/dual-cable-schedule.csv', 'exports/dual-candidate-placements.csv', 'exports/dual-dc-schedule.csv', 'exports/dual-fiber-schedule.csv', 'exports/dual-pair-summary.csv', 'exports/dual-power-scenarios.csv', 'exports/dual-route-vertices.csv', 'exports/dual-routes-3d.dxf', 'exports/dual-switch-capacity.csv', 'exports/dual-switch-port-schedule.csv', 'exports/feeder-branch-open.csv', 'exports/feeder-capacities.csv', 'exports/feeder-reference.csv', 'exports/feeder-scenarios.csv', 'exports/feeder-sensitivity.csv', 'exports/final-cable-schedule.csv', 'exports/final-dc-schedule.csv', 'exports/final-fiber-schedule.csv', 'exports/final-port-schedule.csv', 'exports/final-route-vertices.csv', 'exports/final-routes-3d.dxf', 'exports/improvement-study-verification.json', 'exports/mist-placement-candidates.csv', 'exports/mist-radio-schedule.csv', 'exports/parallel-preheat-expansion.csv', 'exports/power-route-vertices.csv', 'exports/preheat-design-comparison.csv', 'exports/preheat-transient-comparison.csv', 'exports/room-dimensions.csv', 'exports/room-ventilation-routes.csv', 'exports/routes-3d.dxf', 'exports/sensing-link-geometry.csv', 'exports/shed-connections.csv', 'exports/thermal-route-vertices.csv', 'exports/ventilation-room-flow.csv', 'exports/ventilation-room-pressure.csv', 'exports/ventilation-room-transfer.csv', 'exports/ventilation-sensible-heat.csv', 'figures/01-three-options.png', 'figures/01-three-options.svg', 'figures/02-preferred-routes.png', 'figures/02-preferred-routes.svg', 'figures/03-optimization.png', 'figures/03-optimization.svg', 'figures/04-fiber-site-section.png', 'figures/04-fiber-site-section.svg', 'figures/05-radio-plan.png', 'figures/05-radio-plan.svg', 'figures/06-cabinet-detail.png', 'figures/06-cabinet-detail.svg', 'figures/07-routes-3d.png', 'figures/07-routes-3d.svg', 'figures/08-network-topology.png', 'figures/08-network-topology.svg', 'figures/09-shed-sensing.png', 'figures/09-shed-sensing.svg', 'figures/10-garage-routes.png', 'figures/10-garage-routes.svg', 'figures/11-dc-power.png', 'figures/11-dc-power.svg', 'figures/12-dc-performance.png', 'figures/12-dc-performance.svg', 'figures/13-camera-additions.png', 'figures/13-camera-additions.svg', 'figures/14-dual-layout.png', 'figures/14-dual-layout.svg', 'figures/15-dual-comparison.png', 'figures/15-dual-comparison.svg', 'figures/16-dual-power.png', 'figures/16-dual-power.svg', 'house-fiber-atlas.canvas.tsx', 'improvement-study.html', 'infrastructure/README.md', 'radio-figures/22-mist-radio-snapshot.png', 'radio-figures/23-mist-placement-analysis.png', 'research/attic-collector-improvements.md', 'research/attic-hydronic-review.md', 'research/awg10-feeders.md', 'research/bidi-att-shed-review.md', 'research/camera-expansion-review.md', 'research/controller-power-review.md', 'research/deep-camera-power-review.md', 'research/deep-network-review.md', 'research/deep-power-analysis.md', 'research/deep-route-analysis.md', 'research/direct-inlet-preheat.md', 'research/direct-preheat-component-improvements.md', 'research/dual-switch-power-review.md', 'research/garage-roof-route-review.md', 'research/hydronic-constructability-review.md', 'research/integrated-improvement-review.md', 'research/lath-plaster-duct-installation.md', 'research/mist-placement-analysis.md', 'research/mist-radio-review.md', 'research/parallel-preheat-expansion.md', 'research/preheat-improvement-decision.md', 'research/purchased-cabling-review.md', 'research/room-ventilation-design.md', 'research/ruview-shed-ap-review.md', 'research/thermal-integration-design.md', 'research/ventilation-heat-recovery.md', 'research/water-heater-identification.md', 'review-figures/17-final-layout-and-topology.png', 'review-figures/17-final-layout-and-topology.svg', 'review-figures/18-geometry-and-sensitivity.png', 'review-figures/18-geometry-and-sensitivity.svg', 'review-figures/19-power-margins.png', 'review-figures/19-power-margins.svg', 'review-figures/20-failure-domains.png', 'review-figures/20-failure-domains.svg', 'review-figures/21-awg10-feeders.png', 'review-figures/21-awg10-feeders.svg', 'route-explorer.canvas.tsx', 'route-explorer.html', 'scripts/analyze_ventilation.py', 'scripts/routing_contracts.json', 'single-switch-comparison.canvas.tsx', 'single-switch-comparison.html', 'source/architecture.json', 'source/heat-pump-water-heater.json', 'source/mist-radio-snapshot.json', 'source/preheat-design-selection.json', 'source/provenance.json', 'source/room-ventilator.json', 'source/source-plan.png', 'source/thermal-design-constraints.json', 'thermal-figures/24-thermal-routing.png', 'thermal-figures/24-thermal-routing.svg', 'thermal-figures/25-hydronic-concept.png', 'thermal-figures/25-hydronic-concept.svg', 'thermal-figures/26-hydronic-performance.png', 'thermal-figures/26-hydronic-performance.svg', 'thermal-figures/27-room-ventilation-layout.png', 'thermal-figures/27-room-ventilation-layout.svg', 'thermal-figures/28-independent-air-circuits.png', 'thermal-figures/28-independent-air-circuits.svg', 'thermal-figures/29-water-loop-options.png', 'thermal-figures/29-water-loop-options.svg', 'thermal-figures/30-direct-potable-preheat.png', 'thermal-figures/30-direct-potable-preheat.svg', 'thermal-figures/31-collector-improvements.png', 'thermal-figures/31-collector-improvements.svg', 'thermal-figures/32-preheat-improvement-comparison.png', 'thermal-figures/32-preheat-improvement-comparison.svg', 'thermal-figures/33-parallel-preheat-expansion.png', 'thermal-figures/33-parallel-preheat-expansion.svg', 'thermal-figures/34-parallel-preheat-process.png', 'thermal-figures/34-parallel-preheat-process.svg', 'thermal-study.canvas.tsx', 'thermal-study.html']

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();print(json.dumps(make(args.output),indent=2))

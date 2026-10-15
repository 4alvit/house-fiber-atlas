'Enumerate 120 assignments in a fixed five-radio, five-endpoint model.\n\nNo live network changes. Metrics are geometric screening proxies, not RF forecasts.\nThe model cardinality is a calculation contract, not a claim about an installation.'
raise SystemExit("Historical private radio inputs are unavailable in this sanitized source; use the preserved private archive for reproduction.")
from pathlib import Path
import csv
import hashlib
import itertools
import json
import math
import random
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ['source/mist-radio-snapshot.json', 'data/design.json', 'source/architecture.json']
POWERS_N = (2, 3, 4)
PRIMARY = 'REQUIRES_PRIVATE_PRIMARY_AP_ASSIGNMENT'
CENTRAL = 'REQUIRES_PRIVATE_CENTRAL_AP_ASSIGNMENT'
SWAPPED = 'REQUIRES_PRIVATE_SWAPPED_AP_ASSIGNMENT'
DOCS = [
    {'title': 'Juniper transmit power notation', 'url': 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/mist-power-notation.html'},
    {'title': 'Juniper radio resource management', 'url': 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-radio-resource-management.html'},
    {'title': 'Juniper common Wi-Fi issues', 'url': 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-wifi-issues.html'},
    {'title': 'Cisco DFS channel identification', 'url': 'https://www.cisco.com/c/en/us/support/docs/smb/wireless/CB-Wireless-Mesh/kmgmt3539-dfs-channel-identification-cbw.html'},
]


def read(path):
    return json.loads((ROOT / path).read_text())


def distance(a, b):
    return math.dist([a[k] for k in ('x', 'y', 'z')], [b[k] for k in ('x', 'y', 'z')])


def main():
    source_hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in SOURCES}
    source = read(SOURCES[0])
    radios = sorted(source['access_points'], key=lambda a: a['ap_name'])
    ends = {e['id']: e for e in read(SOURCES[1])['endpoints'] if e['kind'] == 'ap'}
    names = [r['ap_name'] for r in radios]
    rb = dict(zip(names, radios))
    stats = {r['ap_name']: r['radio24']['statistics_power_dbm_per_chain'] for r in radios}
    cochannel = [(a, b) for a, b in itertools.combinations(names, 2)
                 if rb[a]['radio24']['primary_channel'] == rb[b]['radio24']['primary_channel']]
    assert cochannel == 'REQUIRES_PRIVATE_COCHANNEL_IDENTITY_PAIRS'
    assert set(ends) == {'A1', 'A2', 'A3', 'A4', 'A5'}

    def score(mapping, powers=stats, sites=ends, n=2):
        return sum((10 ** (powers[a] / 10) + 10 ** (powers[b] / 10)) /
                   distance(sites[mapping[a]], sites[mapping[b]]) ** n for a, b in cochannel)

    def pattern(mapping):
        return '|'.join(str(rb[a]['radio24']['primary_channel']) + ':' + '-'.join(sorted([mapping[a], mapping[b]]))
                        for a, b in cochannel)

    def characterize(mapping):
        pairs = [{'channel': rb[a]['radio24']['primary_channel'], 'aps': [a, b],
                  'endpoints': [mapping[a], mapping[b]], 'distance_m': distance(ends[mapping[a]], ends[mapping[b]])}
                 for a, b in cochannel]
        non_dfs_ends = [mapping[r['ap_name']] for r in radios if not r['radio5']['dfs_label_present']]
        nearest = {e: min(distance(ends[e], ends[t]) for t in non_dfs_ends) for e in ends}
        return {'assignment': mapping, 'channel_pattern': pattern(mapping), 'cochannel_pairs': pairs,
                'minimum_cochannel_distance_m': min(p['distance_m'] for p in pairs),
                'sum_cochannel_distance_m': sum(p['distance_m'] for p in pairs),
                'equal_power_inverse_square': sum(1 / p['distance_m'] ** 2 for p in pairs),
                'weighted_scores': {str(n): score(mapping, n=n) for n in POWERS_N},
                'worst_directed_score_n2': max(10 ** (stats[a] / 10) / distance(ends[mapping[a]], ends[mapping[b]]) ** 2
                                             for pair in cochannel for a, b in (pair, pair[::-1])),
                'non_dfs_endpoints': non_dfs_ends,
                'nearest_non_dfs_ap_distance_by_endpoint_m': nearest,
                'non_dfs_max_endpoint_distance_m': max(nearest.values()),
                'non_dfs_mean_endpoint_distance_m': sum(nearest.values()) / len(nearest)}

    candidates = [characterize(dict(zip(names, p))) for p in itertools.permutations(sorted(ends))]
    assert len(candidates) == 120
    ordered = sorted(candidates, key=lambda r: (r['weighted_scores']['2'], tuple(r['assignment'][a] for a in names)))
    best = ordered[0]['weighted_scores']['2']
    distinct_scores = sorted(set(round(r['weighted_scores']['2'], 12) for r in candidates))
    for r in candidates:
        r['score_tier_n2'] = distinct_scores.index(round(r['weighted_scores']['2'], 12)) + 1
        r['weighted_n2_excess_pct'] = 100 * (r['weighted_scores']['2'] / best - 1)
    find = lambda m: next(r for r in candidates if r['assignment'] == m)
    selected, central, swapped = [find(m) for m in (PRIMARY, CENTRAL, SWAPPED)]
    selected['decision_label'] = 'Practical selection: non-DFS radios follow the private service preference'
    central['decision_label'] = 'Equal-score alternative: a different non-DFS service preference'
    swapped['decision_label'] = 'Channel-pair reversal: same best distances, slightly higher captured-power score'
    rows = []
    for eid, e in ends.items():
        ap = next(a for a in names if PRIMARY[a] == eid)
        rows.append({'endpoint': eid, 'room': e['room'], 'room_name': e['name'].split(' — ')[-1],
                     'ap': ap, 'xyz_m': [e[k] for k in ('x', 'y', 'z')],
                     'channel_24': rb[ap]['radio24']['primary_channel'], 'width_24_mhz': 20,
                     'power_24_snapshot_dbm_per_chain': stats[ap],
                     'primary_5': rb[ap]['radio5']['primary_channel'],
                     'bonded_5_channels': rb[ap]['radio5']['bonded_20mhz_channels'],
                     'width_5_mhz': rb[ap]['radio5']['width_mhz'], 'dfs_5': rb[ap]['radio5']['dfs_label_present']})

    # Perturb only the four radios that contribute to the two cochannel pairs.
    involved = sorted({a for pair in cochannel for a in pair})
    sensitivity = []
    for n in POWERS_N:
        counts = Counter()
        selected_regrets = []
        for shifts in itertools.product((-3, 0, 3), repeat=len(involved)):
            p = dict(stats)
            p.update({a: stats[a] + shift for a, shift in zip(involved, shifts)})
            scores = [score(r['assignment'], p, n=n) for r in candidates]
            minimum = min(scores)
            win_patterns = sorted({r['channel_pattern'] for r, v in zip(candidates, scores) if math.isclose(v, minimum, rel_tol=1e-12)})
            for k in win_patterns:
                counts[k] += 1 / len(win_patterns)
            selected_regrets.append(100 * (score(PRIMARY, p, n=n) / minimum - 1))
        sensitivity.append({'exponent': n, 'scenarios': len(selected_regrets),
                            'winner_pattern_count_fractional_for_ties': dict(counts),
                            'selected_worst_regret_pct': max(selected_regrets),
                            'selected_median_regret_pct': sorted(selected_regrets)[len(selected_regrets) // 2],
                            'interpretation': 'Deterministic ±3 dB screening grid, not probabilities or confidence limits.'})

    rng = random.Random(20261015)
    jitter_counts = Counter()
    jitter_regrets = []
    for _ in range(500):
        sites = {eid: {**e, 'x': e['x'] + rng.uniform(-.25, .25), 'z': e['z'] + rng.uniform(-.25, .25)} for eid, e in ends.items()}
        scores = [score(r['assignment'], sites=sites) for r in candidates]
        minimum = min(scores)
        wins = {r['channel_pattern'] for r, s in zip(candidates, scores) if math.isclose(s, minimum, rel_tol=1e-12)}
        for k in wins:
            jitter_counts[k] += 1 / len(wins)
        jitter_regrets.append(100 * (score(PRIMARY, sites=sites) / minimum - 1))

    for n in POWERS_N:
        assert math.isclose(selected['weighted_scores'][str(n)], min(r['weighted_scores'][str(n)] for r in candidates), rel_tol=1e-12)
    blocks = [set(r['radio5']['bonded_20mhz_channels']) for r in radios]
    assert not any(a & b for a, b in itertools.combinations(blocks, 2))
    # Independent enumeration of the 15 possible unlabelled pair partitions.
    # This avoids using AP permutations to establish the geometric optimum.
    partitions = []
    for singleton in sorted(ends):
        a, b, c, d = [e for e in sorted(ends) if e != singleton]
        for pair_set in [((a, b), (c, d)), ((a, c), (b, d)), ((a, d), (b, c))]:
            lengths = [distance(ends[u], ends[v]) for u, v in pair_set]
            partitions.append({'singleton': singleton, 'pairs': pair_set, 'distances_m': lengths,
                               'inverse_square': sum(1 / x ** 2 for x in lengths),
                               'minimum_distance_m': min(lengths)})
    partitions.sort(key=lambda x: x['inverse_square'])
    assert len(partitions) == 15
    optimum_geom = min(r['equal_power_inverse_square'] for r in candidates)
    assert math.isclose(partitions[0]['inverse_square'], optimum_geom, rel_tol=1e-12)
    assert math.isclose(selected['minimum_cochannel_distance_m'], max(x['minimum_distance_m'] for x in partitions), rel_tol=1e-12)
    assert math.isclose(selected['equal_power_inverse_square'], optimum_geom, rel_tol=1e-12)
    all_equal = [r for r in candidates if math.isclose(r['equal_power_inverse_square'], optimum_geom, rel_tol=1e-12)]
    weighted_equal = [r for r in candidates if math.isclose(r['weighted_scores']['2'], best, rel_tol=1e-12)]
    second = next(r for r in ordered if r['weighted_n2_excess_pct'] > 1e-8)
    result = {
        'schema': 'house-fiber-atlas.mist-placement-analysis.v1', 'review_date': '2026-10-15',
        'source_sha256': source_hashes, 'scope': 'Fixed five-radio, five-endpoint assignment model. Private inputs and allocations are unavailable here. Proposal only; no live changes.',
        'archive_scope': 'May 6, 2026 snapshots; archived radio identities have no established existing room assignment. Statistics power is not fixed configuration.',
        'methods': {
            'enumeration': 'All 5! = 120 bijections, without changing endpoint coordinates or cable topology.',
            'geometric': 'Maximize minimum cochannel distance and minimize sum of inverse-square pair distances; both screened independently.',
            'weighted': 'J_n = sum over same-channel pairs (10^(P_i/10)+10^(P_j/10))/(d_ij/1m)^n, n=2,3,4; minimize.',
            'units': 'Relative geometric exposure proxy, not received mW, RSSI, SINR, airtime or throughput. No calibrated propagation constant.',
            'power': 'Archived per-chain dBm statistics; no EIRP, antenna pattern, wall attenuation or electrical power inferred.',
            'tie_break': 'Prefer non-DFS 5GHz radios according to the explicit private service preference. This is a tie-break, not an RF optimum.',
            'non_dfs_distance': 'Distance from each AP endpoint to nearest non-DFS AP center; not client coverage. Compare alternatives without treating these distances as client measurements.',
        },
        'selected': selected, 'selected_room_schedule': rows, 'alternatives': [central, swapped],
        'search': {'assignments': 120, 'cochannel_pairs': 2, 'weighted_n2_exact_ties': len(weighted_equal),
                   'equal_power_n2_exact_ties': len(all_equal),
                   'max_min_distance_m': max(r['minimum_cochannel_distance_m'] for r in candidates),
                   'weighted_next_tier_excess_pct': second['weighted_n2_excess_pct'],
                   'equal_power_optimal_channel_patterns': sorted({r['channel_pattern'] for r in all_equal}),
                   'weighted_optimal_assignments': [r['assignment'] for r in weighted_equal],
                   'independent_15_geometric_partitions': partitions},
        'power_sensitivity': sensitivity,
        'position_sensitivity': {'scenarios': 500, 'seed': 20261015, 'coordinate_uniform_shift_m': [-.25, .25],
                                 'winner_pattern_count_fractional_for_ties': dict(jitter_counts),
                                 'selected_worst_regret_pct': max(jitter_regrets),
                                 'interpretation': 'Assumed coordinate perturbations at constant archived powers; not measured uncertainty or probability.'},
        'five_ghz': {'blocks_disjoint': True, 'dfs_radios': 'REQUIRES_PRIVATE_DFS_RADIOS', 'non_dfs_radios': 'REQUIRES_PRIVATE_NON_DFS_RADIOS',
                    'placement_changes_cochannel_overlap': False,
                    'limits': 'The input is required to have disjoint blocks. Placement cannot remove DFS or prove client support, coverage, adjacent-channel rejection or freedom from other networks.'},
        'limits': [
            'Only the modelled internal cochannel pairs are scored; neighboring WLANs, other radios and Zigbee are outside this snapshot.',
            'No client locations, antenna patterns, ceiling loss, moving people, roof materials, attic ductwork or measured neighbor RSSI are modeled.',
            'A small relative proxy difference can be smaller than ordinary unmeasured propagation effects. A change in relative radio powers can reverse the preferred channel order.',
            'RRM can change channels and powers; radar-triggered channel changes can create a different cochannel graph.',
            'All five 2.4GHz radios remain enabled in this fixed-cardinality assignment model. It does not establish that all five should transmit.',
            'No claims of improved RuView sensing: moving a transmitter changes a measurement path and requires a controlled recalibration/test.',
            'No client roaming, throughput or thermal/PoE feasibility is proven; recorded power requests do not establish those outcomes.',
        ],
        'sources': DOCS, 'candidates': ordered,
    }
    # Independent consistency checks: enumerated assignment count and distance matrix symmetry.
    assert len({tuple(r['assignment'][a] for a in names) for r in candidates}) == 120
    assert all(set(r['assignment'].values()) == set(ends) for r in candidates)
    assert all(math.isclose(distance(a, b), distance(b, a)) for a in ends.values() for b in ends.values())
    for path, digest in source_hashes.items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
    result['checks'] = {'all_120_bijections': True, 'selected_optimal_n2_n3_n4_snapshot': True,
                        'selected_equal_power_optimal': True, 'independent_15_partitions_agree': True,
                        'selected_max_min_distance_optimal': True, 'five_ghz_blocks_disjoint': True,
                        'source_files_unchanged': True}
    (ROOT / 'data/mist-placement-analysis.json').write_text(json.dumps(result, indent=2) + '\n')
    with (ROOT / 'exports/mist-placement-candidates.csv').open('w', newline='') as f:
        fields = ['score_tier_n2', *names, 'channel_pattern', 'minimum_cochannel_distance_m', 'sum_cochannel_distance_m',
                  'equal_power_inverse_square', 'weighted_n2', 'weighted_n3', 'weighted_n4', 'weighted_n2_excess_pct',
                  'non_dfs_endpoints', 'non_dfs_max_endpoint_distance_m', 'non_dfs_mean_endpoint_distance_m']
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n"); writer.writeheader()
        for r in ordered:
            item = {k: r[k] for k in fields if k in r}
            item.update(r['assignment']); item.update({'weighted_n'+str(n): r['weighted_scores'][str(n)] for n in POWERS_N})
            item['non_dfs_endpoints'] = '|'.join(r['non_dfs_endpoints']); writer.writerow(item)
    write_report(result)
    render(result, ends, read(SOURCES[2]))
    print(json.dumps({k: result[k] for k in ('selected_room_schedule', 'search', 'power_sensitivity', 'position_sensitivity')}, indent=2))


def write_report(r):
    s = r['selected']; c, v = r['alternatives']; p = r['power_sensitivity'][0]
    lines = ['# Placement in the five-radio Mist AP63 model', '',
             'Use the preserved private assignment as the initial placement proposal. Cable endpoints, switch assignments and routes remain unchanged. This assigns radio packages; it does not infer their current rooms from their names.', '',
             'The geometric screen compares cochannel pair structure and the unpaired endpoint. Captured powers can break otherwise equal geometric scores. Non-DFS service preference is a practical tie-break, not a calculated coverage advantage.', '',
             '## Proposed room schedule', '']
    for x in r['selected_room_schedule']:
        lines.append(f"- **{x['endpoint']} {x['room_name']}: {x['ap']}**; 2.4 GHz channel {x['channel_24']} / 20 MHz, archived {x['power_24_snapshot_dbm_per_chain']:g} dBm per chain; 5 GHz primary {x['primary_5']} / 80 MHz, {'DFS' if x['dfs_5'] else 'non-DFS'}.")
    lines += ['', 'Cochannel distances use the supplied endpoint centers and assumed support plane. These are center-to-center straight distances, not cable routes or surveyed radio paths.', '',
              '## Exhaustive geometric and power screening', '',
              'All **120 bijections** are enumerated and cross-checked against an independent enumeration of the 15 unlabelled geometric pair partitions. The selected pair structure is checked for maximum minimum same-channel distance and minimum sum of inverse-square pair distances without power weighting. Exact ties and distances are recorded in the private result.', '',
              '`J_n = sum_same_channel [(10^(P_i/10) + 10^(P_j/10)) / (d_ij/1m)^n]`, for n=2, 3 and 4. Lower is better in this screening metric. The two directions of each cochannel pair are summed. This proxy omits the propagation constant and cannot be interpreted as received power, RSSI, SINR, airtime or throughput. Exponents 2–4 are sensitivity scenarios, not measured attic attenuation.', '',
              f"At n=2, the selected score is {s['weighted_scores']['2']:.6f}. Reversing the channel-pair order across the same two pairs gives {v['weighted_scores']['2']:.6f}, only **{v['weighted_n2_excess_pct']:.2f}% higher** (about {10 * math.log10(1 + v['weighted_n2_excess_pct'] / 100):.2f} dB). The selected order also wins at n=3 and n=4. The geometry does not justify claiming that this small power-weighted margin is physically meaningful.", '',
              'Juniper describes these power numbers as **per-chain** values; they are not EIRP or electrical consumption. The source is the May 6, 2026 archive, not a live query. Captured configuration and statistical power are different evidence; the cause of any discrepancy is unknown. [Juniper power notation](' + DOCS[0]['url'] + ')', '',
              '## Alternatives and robustness', '',
              f"The private equal-score alternative changes non-DFS service preference. Both alternatives have a maximum AP-endpoint-to-nearest-non-DFS-AP distance of **{s['non_dfs_max_endpoint_distance_m']:.3f} m**. The mean is **{s['non_dfs_mean_endpoint_distance_m']:.3f} m** for the selected layout versus **{c['non_dfs_mean_endpoint_distance_m']:.3f} m** for the alternative layout. This is not client coverage: select a service preference using actual client tests.", '',
              'A private channel-order alternative retains the best pair distances while reversing the channel-pair order. When all powers are equal it ties with the selection; a change in the small relative high-power difference can reverse its ranking.', '',
              f"For each exponent, all **81 combinations** of −3/0/+3 dB perturbations to the four contributing APs were checked. At n=2 the selected assignment has median regret {p['selected_median_regret_pct']:.2f}% and maximum regret {p['selected_worst_regret_pct']:.2f}% relative to the best permutation in that scenario. Scenario counts are deterministic sensitivity counts, not probabilities. Full winner-pattern counts for n=2/3/4 are in JSON.", '',
              f"A separate seeded test perturbed every X/Z center independently within ±0.25 m for 500 scenarios at fixed captured powers. The selected maximum regret was {r['position_sensitivity']['selected_worst_regret_pct']:.2f}%. These artificial perturbations are not survey confidence intervals. The conclusion depends much more on actual propagation and future radio settings than on millimeter precision in the floor model.", '',
              '## 5 GHz, DFS and client checks', '',
              'The model requires disjoint input channel blocks; permuting APs does not change that internal cochannel overlap. It does not prove that 80 MHz is best for the local environment; adjacent-channel effects and neighboring WLANs are unmodeled.', '',
              'The captured radio/channel DFS classifications must be read from the private source. DFS detections may interrupt clients and force channel changes, invalidating the original disjoint-block assumption. Confirm the actual regulatory profile and clients on the chosen channels. No client device model or DFS support can be inferred from archived client counts. [Juniper common Wi-Fi issues](' + DOCS[2]['url'] + '), [Cisco DFS channel identification](' + DOCS[3]['url'] + ')', '',
              'RRM can adjust power and channels, so this physical arrangement is only a starting point. After mounting, record actual channel/power values and neighbor RSSI, then test roaming, packet loss and throughput at occupied locations with doors and HVAC in representative states. Test non-DFS fallback where required. Do not copy a hypothetical fixed power prescription from this calculation. [Juniper RRM](' + DOCS[1]['url'] + ')', '',
              '## Limits and commissioning', '',
              'All five 2.4GHz radios stay enabled in this fixed-cardinality assignment exercise. This is not evidence that five simultaneous 2.4GHz radios outperform fewer; reducing radios or channel width would be a separate configuration task. Other radios, Zigbee and neighboring WLANs are not scored. Shared-channel APs may contend for airtime even at the best distances; walls can also create hidden-node conditions.', '',
              'The ceiling, roof, insulation, ductwork, antenna orientation, client locations and link asymmetry are not measured. Physical mounting must keep the AP off insulation and maintain its permitted thermal installation. Moving APs changes RuView transmitter paths and should be followed by a controlled recalibration if those paths are used. No live Mist, Home Assistant or RuView settings were changed.', '',
              'Historical reproduction requires the preserved private archive; this sanitized copy refuses execution before imports or IO. Original command: `.venv-atlas/bin/python scripts/analyze_mist_placement.py`. Outputs: `data/mist-placement-analysis.json`, this report, `exports/mist-placement-candidates.csv`, and `radio-figures/23-mist-placement-analysis.png/.svg`. Source hashes and internal checks are saved in JSON.']
    (ROOT / 'research/mist-placement-analysis.md').write_text('\n'.join(lines) + '\n')


def render(r, ends, architecture):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon
    out = ROOT / 'radio-figures'; out.mkdir(exist_ok=True)
    colors = {1: '#8765b0', 6: '#087c86', 11: '#b2692c'}
    ink = '#203d43'; muted = '#65797c'
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'svg.fonttype': 'none',
                         'axes.spines.top': False, 'axes.spines.right': False})
    fig = plt.figure(figsize=(16, 11), layout='constrained')
    gs = fig.add_gridspec(1, 2, width_ratios=[.85, 1.55])
    ax = fig.add_subplot(gs[0]); bx = fig.add_subplot(gs[1]); bx.axis('off')
    for room in architecture['rooms']:
        ax.add_patch(Polygon(room['polygon'], facecolor='#eef3f1', edgecolor='#a8b9b9', lw=.8))
        ax.text(*room['label'], room['id'], ha='center', fontsize=9, color=muted)
    for pair in r['selected']['cochannel_pairs']:
        a, b = [ends[e] for e in pair['endpoints']]
        ax.plot([a['x'], b['x']], [a['z'], b['z']], c=colors[pair['channel']], lw=2, ls='--')
        ax.text((a['x']+b['x'])/2+.25, (a['z']+b['z'])/2, f"ch {pair['channel']}\n{pair['distance_m']:.2f} m", color=colors[pair['channel']], fontsize=10)
    for x in r['selected_room_schedule']:
        e = ends[x['endpoint']]
        ax.scatter(e['x'], e['z'], s=85, marker='s', color=colors[x['channel_24']], zorder=5)
        offset = (12, -18) if x['endpoint'] == 'A4' else (12, 9)
        ax.annotate(f"{x['endpoint']} · {x['ap']}\n2.4: {x['channel_24']} / 5: {x['primary_5']}" + (' *' if not x['dfs_5'] else ''),
                    (e['x'], e['z']), xytext=offset, textcoords='offset points', color=ink, fontsize=10, weight='bold')
    ax.set(xlim=(-.5, 'REQUIRES_PRIVATE_PLOT_X_MAX'), ylim=('REQUIRES_PRIVATE_PLOT_Z_MAX', -1), xlabel='X, m', ylabel='Z, m → front facade')
    ax.set_aspect('equal'); ax.grid(alpha=.13); ax.set_title('Fixed attic cable endpoints\n* non-DFS 5 GHz radio', color=ink, fontsize=13)
    bx.text(0, 1, 'A useful starting layout, not an RF coverage proof', fontsize=19, weight='bold', color=ink, va='top')
    bx.text(0, .925, 'ROOM / ENDPOINT', fontsize=10, color=muted)
    bx.text(.41, .925, 'AP', fontsize=10, color=muted)
    bx.text(.51, .925, '2.4 GHz / dBm¹', fontsize=10, color=muted)
    bx.text(.76, .925, '5 GHz / 80 MHz', fontsize=10, color=muted)
    for i, row in enumerate(r['selected_room_schedule']):
        y = .877 - i * .054
        bx.text(0, y, row['room_name'] + ' · ' + row['endpoint'], color=ink)
        bx.text(.41, y, row['ap'], color=ink, weight='bold')
        bx.text(.53, y, f"{row['channel_24']} / {row['power_24_snapshot_dbm_per_chain']:g}", color=colors[row['channel_24']])
        bx.text(.77, y, str(row['primary_5']) + (' · DFS' if row['dfs_5'] else ' · non-DFS'), color=ink)
    bx.text(0, .58, 'What the 120 assignments establish', fontsize=15, color=ink, weight='bold')
    bx.text(0, .545, 'Cochannel pair structure and exact scores are in the private result.\nGeometry and captured-power objectives can have ties.\nThe input block-disjointness assumption is checked explicitly.', va='top', linespacing=1.6, color=ink)
    bx.text(0, .36, 'The power-weighted advantage is small', fontsize=15, color=ink, weight='bold')
    bx.text(0, .325, f"Reversing the channel-pair order raises the proxy only {r['search']['weighted_next_tier_excess_pct']:.2f}%.\nEqual powers make those orders tie. Unmeasured walls,\nantenna patterns and RRM changes can dominate this margin.", va='top', linespacing=1.6, color=ink)
    bx.text(0, .18, 'Practical tie-break: explicit non-DFS service preference', fontsize=15, color=ink, weight='bold')
    bx.text(0, .145, 'The private assignment and equal-score alternative use different service preferences.\nChoose between these using actual clients, not distance alone.', va='top', linespacing=1.6, color=ink)
    fig.suptitle('Mist AP63 · proposed assignment in a fixed five-radio model', fontsize=22, color=ink, weight='bold')
    fig.text(.5, -.025, '¹ May 6, 2026 per-chain statistics, not fixed power settings or EIRP. Dashed lines show same-channel distances, not cable routes.\nSource: mist-radio-snapshot.json and fixed A1–A5 model centers. No live network changes; field tests and client DFS checks required.', ha='center', fontsize=10, color=muted)
    for ext in ('png', 'svg'):
        fig.savefig(out / f'23-mist-placement-analysis.{ext}', dpi=170, bbox_inches='tight', facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    main()

# Normalize generated SVG whitespace without changing vector geometry.
for svg_path in (Path(__file__).resolve().parents[1] / 'radio-figures').glob('23-*.svg'):
    svg_path.write_text("\n".join(line.rstrip() for line in svg_path.read_text().splitlines()) + "\n")

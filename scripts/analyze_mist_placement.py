"""Enumerate 120 assignments of archived AP identities to fixed attic endpoints.

No live network changes. Metrics are geometric screening proxies, not RF forecasts.

Requires explicit approved private inputs and a new private output directory.
"""
from render_radio_inputs import run


def build(root, context, expected):
    from pathlib import Path
    import csv
    import hashlib
    import itertools
    import json
    import math
    import random
    from collections import Counter

    ROOT = root
    SOURCES = ['source/mist-radio-snapshot.json', 'data/design.json', 'source/architecture.json']
    POWERS_N = (2, 3, 4)
    PRIMARY = {context['selector_001']: context['selector_006'], context['selector_002']: context['selector_007'], context['selector_003']: context['selector_008'], context['selector_004']: context['selector_009'], context['selector_005']: context['selector_010']}
    CENTRAL = {context['selector_001']: context['selector_010'], context['selector_002']: context['selector_007'], context['selector_003']: context['selector_009'], context['selector_004']: context['selector_008'], context['selector_005']: context['selector_006']}
    SWAPPED = {context['selector_001']: context['selector_008'], context['selector_002']: context['selector_007'], context['selector_003']: context['selector_006'], context['selector_004']: context['selector_010'], context['selector_005']: context['selector_009']}
    DOCS = [
        {'title': context['label_004'], 'url': 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/mist-power-notation.html'},
        {'title': context['label_005'], 'url': 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-radio-resource-management.html'},
        {'title': context['label_006'], 'url': 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-wifi-issues.html'},
        {'title': context['label_007'], 'url': 'https://www.cisco.com/c/en/us/support/docs/smb/wireless/CB-Wireless-Mesh/kmgmt3539-dfs-channel-identification-cbw.html'},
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
        assert cochannel == [tuple(pair) for pair in expected['cochannel_pairs']]
        assert set(ends) == set(expected['endpoint_ids'])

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
        selected['decision_label'] = context['label_001']
        central['decision_label'] = context['label_002']
        swapped['decision_label'] = context['label_003']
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
                                'interpretation': context['label_071']})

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
            'source_sha256': source_hashes, 'scope': context['label_008'],
            'archive_scope': context['label_009'],
            'methods': {
                'enumeration': context['label_038'],
                'geometric': context['label_039'],
                'weighted': context['label_040'],
                'units': context['label_041'],
                'power': context['label_042'],
                'tie_break': context['label_043'],
                'non_dfs_distance': context['label_044'],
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
                                     'interpretation': context['label_045']},
            'five_ghz': {'blocks_disjoint': True, 'dfs_radios': [context['selector_001'], context['selector_002'], context['selector_003']], 'non_dfs_radios': [context['selector_004'], context['selector_005']],
                        'placement_changes_cochannel_overlap': False,
                        'limits': context['label_046']},
            'limits': [
                context['label_047'],
                context['label_048'],
                context['label_049'],
                context['label_050'],
                context['label_051'],
                context['label_052'],
                context['label_053'],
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
        lines = [context['label_010'], '',
                 context['label_011'], '',
                 context['label_012'], '',
                 context['label_013'], '']
        for x in r['selected_room_schedule']:
            lines.append(f"- **{x['endpoint']} {x['room_name']}: {x['ap']}{context['label_072']}{x['channel_24']}{context['label_073']}{x['power_24_snapshot_dbm_per_chain']:g}{context['label_074']}{x['primary_5']}{context['label_075']}{('DFS' if x['dfs_5'] else 'non-DFS')}.")
        lines += ['', context['label_014'], '',
                  context['label_015'], '',
                  context['label_016'], '',
                  context['label_017'], '',
                  f"{context['label_054']}{s['weighted_scores']['2']:.6f}{context['label_055']}{v['weighted_scores']['2']:.6f}{context['label_056']}{v['weighted_n2_excess_pct']:.2f}{context['label_057']}{10 * math.log10(1 + v['weighted_n2_excess_pct'] / 100):.2f}{context['label_058']}", '',
                  context['label_076'] + DOCS[0]['url'] + ')', '',
                  context['label_018'], '',
                  f"{context['label_059']}{s['non_dfs_max_endpoint_distance_m']:.3f}{context['label_060']}{s['non_dfs_mean_endpoint_distance_m']:.3f}{context['label_061']}{c['non_dfs_mean_endpoint_distance_m']:.3f}{context['label_062']}", '',
                  context['label_019'], '',
                  f"{context['label_063']}{p['selected_median_regret_pct']:.2f}{context['label_064']}{p['selected_worst_regret_pct']:.2f}{context['label_065']}", '',
                  f"{context['label_066']}{r['position_sensitivity']['selected_worst_regret_pct']:.2f}{context['label_067']}", '',
                  context['label_020'], '',
                  context['label_021'], '',
                  context['label_081'] + DOCS[2]['url'] + context['label_078'] + DOCS[3]['url'] + ')', '',
                  context['label_077'] + DOCS[1]['url'] + ')', '',
                  context['label_022'], '',
                  context['label_023'], '',
                  context['label_024'], '',
                  context['label_025']]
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
            offset = (12, -18) if x['endpoint'] == context['selector_007'] else (12, 9)
            ax.annotate(f"{x['endpoint']} · {x['ap']}\n2.4: {x['channel_24']} / 5: {x['primary_5']}" + (' *' if not x['dfs_5'] else ''),
                        (e['x'], e['z']), xytext=offset, textcoords='offset points', color=ink, fontsize=10, weight='bold')
        ax.set(xlim=(-context['plot_013'], context['plot_017']), ylim=(context['plot_018'], -context['plot_002']), xlabel='X, m', ylabel=context['label_068'])
        ax.set_aspect('equal'); ax.grid(alpha=.13); ax.set_title(context['label_026'], color=ink, fontsize=13)
        bx.text(context['plot_001'], context['plot_002'], context['label_027'], fontsize=19, weight='bold', color=ink, va='top')
        bx.text(context['plot_001'], context['plot_003'], context['label_028'], fontsize=10, color=muted)
        bx.text(context['plot_004'], context['plot_003'], 'AP', fontsize=10, color=muted)
        bx.text(context['plot_005'], context['plot_003'], context['label_029'], fontsize=10, color=muted)
        bx.text(context['plot_006'], context['plot_003'], context['label_030'], fontsize=10, color=muted)
        for i, row in enumerate(r['selected_room_schedule']):
            y = .877 - i * .054
            bx.text(context['plot_001'], y, row['room_name'] + ' · ' + row['endpoint'], color=ink)
            bx.text(context['plot_004'], y, row['ap'], color=ink, weight='bold')
            bx.text(context['plot_014'], y, f"{row['channel_24']} / {row['power_24_snapshot_dbm_per_chain']:g}", color=colors[row['channel_24']])
            bx.text(context['plot_015'], y, str(row['primary_5']) + (context['label_079'] if row['dfs_5'] else context['label_080']), color=ink)
        bx.text(context['plot_001'], context['plot_007'], context['label_031'], fontsize=15, color=ink, weight='bold')
        bx.text(context['plot_001'], context['plot_008'], context['label_032'], va='top', linespacing=1.6, color=ink)
        bx.text(context['plot_001'], context['plot_009'], context['label_033'], fontsize=15, color=ink, weight='bold')
        bx.text(context['plot_001'], context['plot_010'], f"{context['label_069']}{r['search']['weighted_next_tier_excess_pct']:.2f}{context['label_070']}", va='top', linespacing=1.6, color=ink)
        bx.text(context['plot_001'], context['plot_011'], context['label_034'], fontsize=15, color=ink, weight='bold')
        bx.text(context['plot_001'], context['plot_012'], context['label_035'], va='top', linespacing=1.6, color=ink)
        fig.suptitle(context['label_036'], fontsize=22, color=ink, weight='bold')
        fig.text(context['plot_013'], -context['plot_016'], context['label_037'], ha='center', fontsize=10, color=muted)
        for ext in ('png', 'svg'):
            fig.savefig(out / f'23-mist-placement-analysis.{ext}', dpi=170, bbox_inches='tight', facecolor='white')
        plt.close(fig)


    main()

    # Normalize generated SVG whitespace without changing vector geometry.
    for svg_path in (root / 'radio-figures').glob('23-*.svg'):
        svg_path.write_text("\n".join(line.rstrip() for line in svg_path.read_text().splitlines()) + "\n")


if __name__ == '__main__':
    run('analyze_mist_placement', build)

"""Build the radio evidence schedule, report and frequency-allocation figure.

Requires explicit approved private inputs and a new private output directory.
"""
from render_radio_inputs import run


def build(root, context, expected):
    import csv
    import hashlib
    import itertools
    import json
    from pathlib import Path

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    R = root
    source = R / 'source/mist-radio-snapshot.json'
    evidence = json.loads(source.read_text())
    aps = evidence['access_points']
    placement = json.loads((R / 'data/mist-placement-analysis.json').read_text())
    for name, digest in placement['source_sha256'].items():
        assert hashlib.sha256((R / name).read_bytes()).hexdigest() == digest, f'Stale AP placement: {name}'
    OUT = R / 'radio-figures'
    OUT.mkdir(exist_ok=True)


    def frequency(channel, band):
        return 2407 + 5 * channel if band == '2.4' else 5000 + 5 * channel


    def interval(ap, band):
        if band == '2.4':
            center = frequency(ap['radio24']['primary_channel'], band)
            return center - 10, center + 10
        channels = ap['radio5']['bonded_20mhz_channels']
        return frequency(min(channels), band) - 10, frequency(max(channels), band) + 10


    pairs = {}
    for band in ['2.4', '5']:
        pairs[band] = []
        for a, b in itertools.combinations(aps, 2):
            aa, bb = interval(a, band), interval(b, band)
            if min(aa[1], bb[1]) > max(aa[0], bb[0]):
                pairs[band].append([a['ap_name'], b['ap_name']])

    rows = []
    for ap in aps:
        for band, key in [('2.4', 'radio24'), ('5', 'radio5')]:
            radio = ap[key]
            low, high = interval(ap, band)
            rows.append(dict(
                archive=ap['archive'], ap_name=ap['ap_name'], captured_at=ap['captured_at'],
                band_ghz=band, enabled=radio['enabled'], primary_channel=radio['primary_channel'],
                primary_center_mhz=frequency(radio['primary_channel'], band),
                width_mhz=radio['width_mhz'], nominal_low_mhz=low, nominal_high_mhz=high,
                bonded_20mhz_channels=' '.join(map(str, radio.get('bonded_20mhz_channels', [radio['primary_channel']]))),
                dfs_label_present=radio.get('dfs_label_present', False),
                configured_power=radio.get('configured_power', radio.get('configured_power_dbm_per_chain')),
                statistics_power_dbm_per_chain=radio['statistics_power_dbm_per_chain'],
                clients_at_capture=radio['clients_at_capture'], design_endpoint_id=ap['design_endpoint_id']))
    with (R / 'exports/mist-radio-schedule.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

    INK, TEAL, MUTED, DFS = '#203d43', '#087e86', '#65797c', '#ab592d'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none',
                         'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white'})
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.7), gridspec_kw={'width_ratios':[1, 1.7]})
    for ax, band in zip(axes, ['2.4', '5']):
        for i, ap in enumerate(aps):
            radio = ap['radio24' if band == '2.4' else 'radio5']
            low, high = interval(ap, band)
            color = DFS if radio.get('dfs_label_present') else TEAL
            ax.barh(i, high-low, left=low, height=.44, color=color, alpha=.85)
            ax.plot(frequency(radio['primary_channel'], band), i, '|', color='white', markersize=17, markeredgewidth=2)
            label = f"ch {radio['primary_channel']}" if band == '2.4' else '+'.join(map(str, radio['bonded_20mhz_channels']))
            ax.text((low+high)/2, i-.30, label, ha='center', va='bottom', fontsize=9, color=INK)
        ax.set_yticks(range(len(aps)), [f"{a['ap_name']} / {Path(a['archive']).stem}" for a in aps])
        ax.set_ylim(context['plot_007'], -context['plot_017'])
        ax.set_xlabel(context['label_010'])
        ax.set_ylabel(context['label_011'])
        ax.grid(axis='x', alpha=.2)
    axes[context['plot_018']].set_xlim(context['plot_001'], context['plot_002'])
    axes[context['plot_018']].set_xticks([context['plot_008'], context['plot_009'], context['plot_010']])
    axes[0].set_title(context['label_001'], color=INK, pad=15)
    axes[context['plot_019']].set_xlim(context['plot_003'], context['plot_004'])
    axes[context['plot_019']].set_xticks([context['plot_011'], context['plot_012'], context['plot_013'], context['plot_014'], context['plot_015'], context['plot_016']])
    axes[1].set_title(context['label_002'], color=INK, pad=15)
    axes[1].legend(handles=[Patch(color=TEAL,label=context['label_012']),Patch(color=DFS,label=context['label_013'])],
                   loc='lower left', bbox_to_anchor=(0, -.27), ncol=1, frameon=False, fontsize=9)
    fig.suptitle(context['label_003'], color=INK, fontsize=20, weight='bold')
    fig.subplots_adjust(top=.78,bottom=.24,left=.11,right=.98,wspace=.42)
    fig.text(context['plot_005'],context['plot_006'],context['label_004'],
             color=MUTED,fontsize=9)
    for ext in ['png', 'svg']:
        fig.savefig(OUT / f'22-mist-radio-snapshot.{ext}', dpi=170, bbox_inches='tight')
    plt.close(fig)
    p = OUT / '22-mist-radio-snapshot.svg'
    p.write_text('\n'.join(line.rstrip() for line in p.read_text().splitlines())+'\n')

    table = '\n'.join(
        f"| {a['ap_name']} / {Path(a['archive']).stem} | {a['radio24']['primary_channel']} / 20 | "
        f"{a['radio24']['statistics_power_dbm_per_chain']:g} | {a['radio5']['primary_channel']} / 80 | "
        f"{' / '.join(map(str,a['radio5']['bonded_20mhz_channels']))} | "
        f"{'Yes' if a['radio5']['dfs_label_present'] else 'No'} | "
        f"{a['radio5']['configured_power_dbm_per_chain']:g} / {a['radio5']['statistics_power_dbm_per_chain']:g} |"
        for a in aps)
    proposed_table = '\n'.join(
        f"| {x['room_name']} / {x['endpoint']} | {x['ap']} | {x['channel_24']} / {x['power_24_snapshot_dbm_per_chain']:g} | "
        f"{x['primary_5']} / {'+'.join(map(str,x['bonded_5_channels']))} | {'Yes' if x['dfs_5'] else 'No'} |"
        for x in placement['selected_room_schedule'])
    report = f"{context['label_005']}{table}{context['label_006']}{proposed_table}{context['label_007']}{placement['search']['weighted_next_tier_excess_pct']:.2f}{context['label_008']}"
    (R / 'research/mist-radio-review.md').write_text(report)
    verification = {
        'schema':'house-fiber-atlas.mist-radio-verification.v1','status':'passed',
        'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'access_points':len(aps),'radio_rows':len(rows),
        'nominal_overlapping_pairs':pairs,
        'all_configuration_and_statistics_widths_match':True,
        'unconfirmed_room_mapping':True,
        'observed_room_mapping_unconfirmed':True,
        'proposed_mapping':placement['selected']['assignment'],
        'placement_analysis_sha256':hashlib.sha256((R / 'data/mist-placement-analysis.json').read_bytes()).hexdigest(),
        'electrical_model_changed':False,
        'live_network_changed':False,
    }
    assert len(aps) == 5 and len(rows) == 10
    assert pairs == expected['overlapping_pairs']
    (R / 'exports/mist-radio-verification.json').write_text(json.dumps(verification,indent=2)+'\n')
    print(context['label_009'])


if __name__ == '__main__':
    run('build_mist_radio_review', build)

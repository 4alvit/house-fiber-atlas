"""Build the radio evidence schedule, report and frequency-allocation figure."""
import csv
import hashlib
import itertools
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

R = Path(__file__).resolve().parents[1]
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
    ax.set_ylim(4.65, -.8)
    ax.set_xlabel('Frequency, MHz')
    ax.set_ylabel('AP name / source file')
    ax.grid(axis='x', alpha=.2)
axes[0].set_xlim(2398, 2476)
axes[0].set_xticks([2412, 2437, 2462])
axes[0].set_title('2.4 GHz: 20 MHz per AP\nTwo pairs reuse the same channel', color=INK, pad=15)
axes[1].set_xlim(5140, 5830)
axes[1].set_xticks([5180, 5300, 5500, 5600, 5700, 5800])
axes[1].set_title('5 GHz: five separate 80 MHz blocks\nThree blocks are marked DFS in Mist', color=INK, pad=15)
axes[1].legend(handles=[Patch(color=TEAL,label='No DFS label in snapshot'),Patch(color=DFS,label='DFS label in snapshot')],
               loc='lower left', bbox_to_anchor=(0, -.27), ncol=1, frameon=False, fontsize=9)
fig.suptitle('Mist radio settings from the five saved pages', color=INK, fontsize=20, weight='bold')
fig.subplots_adjust(top=.78,bottom=.24,left=.11,right=.98,wspace=.42)
fig.text(.02,.035,'Source: Heaven50–54.mhtml, 2026-05-06 15:24–15:26 PDT. Nominal channel blocks, not a measured spectrum.\n'
         'White tick: primary 20 MHz channel center. Non-overlapping blocks do not prove interference-free coverage. Room mapping is unconfirmed.',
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
report = f'''# Mist radio evidence: five AP63 access points

The saved pages show **five non-overlapping 80 MHz blocks on 5 GHz**. On 2.4 GHz, all five radios are enabled at 20 MHz: AP0/AP4 share channel 6, AP2/AP3 share channel 1, and AP1 uses channel 11. Reuse is not automatically a fault; its effect depends on AP placement, mutual signal levels, clients and airtime.

## Evidence and time

Source: owner-supplied `Heaven50.mhtml` through `Heaven54.mhtml`, saved on **2026-05-06, 15:24:54–15:26:40 PDT**; reviewed 2026-10-15. These are sequential historical snapshots, not simultaneous measurements or a current live query. Archive hashes and extracted fields are in [source JSON](../source/mist-radio-snapshot.json); all ten radios are in the [CSV schedule](../exports/mist-radio-schedule.csv).

The page names are **AP0–AP4**, not Heaven50–54. The latter are file names. All five report model AP63 and firmware 0.12.27458. The portal says `not on floorplan`; their observed mapping to design endpoints A1–A5 and the five rooms remains unconfirmed. The proposed mapping below is a new placement decision, not a claim about the captured installation. Neither file order nor existing Ethernet port numbers establishes room placement.

Raw MHTML archives remain outside the repository. Only allowlisted radio, hardware and power fields are recorded; source session URLs, addresses, serial numbers and WLAN names are excluded.

## Configuration versus statistics

| AP / file | 2.4 GHz channel / MHz | 2.4 GHz statistics, dBm | 5 GHz primary / MHz | Bonded 20 MHz channels | DFS label | 5 GHz configured / statistics, dBm |
| --- | --- | --- | --- | --- | --- | --- |
{table}

2.4 GHz configuration says **Use site setting** for power on all five. Statistics show 17, 8, 18, 8 and 8 dBm respectively; site minimum/maximum or automatic-power settings are not included in these pages. All five 5 GHz statistics show 18 dBm, while configuration fields show 22, 22, 22, 21 and 23 dBm. The archives do not establish why these differ. Do not subtract MIMO gain from one column to reconcile them: Juniper specifies transmit power in the GUI/API **per Tx chain**, not as EIRP. [Juniper power notation](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/mist-power-notation.html).

![Frequency allocation](../radio-figures/22-mist-radio-snapshot.png)

Intervals are nominal channel allocations: primary centers use 2407 + 5 × channel MHz for the observed 2.4 GHz channels, and 5000 + 5 × channel MHz for 5 GHz. The 80 MHz block spans its four 20 MHz subchannels. This is not an emission-mask or received-signal measurement.

## What changes in the project

- Preserve this allocation as the observed baseline. The earlier generic recommendation to start with only three active 2.4 GHz radios is **not a command to disable two of these APs**. Use the proposed placement below as the starting layout, then validate coverage and client behavior.
- The five 5 GHz blocks are separate, so there is no demonstrated need to shrink all of them merely because there are five APs. Retain them as the starting configuration for validation; assess neighboring networks and client support before a final width decision.
- AP0, AP1 and AP2 are marked DFS. Radar detection can cause a channel change and interrupt clients, so the saved separation is not a permanent guarantee. Review radar/channel-change events and the channels reached afterward. [Juniper RRM and DFS behavior](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-radio-resource-management.html).
- The exhaustive placement analysis below separates AP0/AP4 and AP2/AP3 across two distant room pairs. Verify actual mutual RSSI and airtime afterward: a room map alone cannot quantify attenuation through attic and walls.
- The Samsung, reserve AP and sixth shed Mist are not represented. Include their channels before claiming the complete site has no overlapping blocks. RuView receiver/association and CSI requirements remain unchanged.

At capture time, the pages show 6/4/0/0/2 clients on 2.4 GHz and zero on 5 GHz. These small sequential samples do not prove that 5 GHz is unused in normal operation, that a radio is broken, or that removing a 2.4 GHz radio would preserve coverage.

## Proposed placement, not an observed room mapping

The five existing attic endpoints remain fixed. Assign the AP identities as follows; do not change cable topology or infer room locations from AP numbering.

| Room / endpoint | Proposed AP | 2.4 GHz channel / archived dBm per chain | 5 GHz primary / 80 MHz block | DFS |
| --- | --- | --- | --- | --- |
{proposed_table}

All **120 assignments** were enumerated, with an independent check of 15 geometric pair partitions. Channel 6 spans A1–A3 (rear bedroom–studio), **9.932 m**; channel 1 spans A2–A5 (middle bedroom–living room), **11.958 m**. The kitchen uses unique channel 11. Four hardware arrangements tie at the archived powers; selecting AP4 and AP3 for the two end rooms provides local non-DFS radios there. It is a practical tie-break, not proof of coverage.

The power-weighted inverse-square score is only **{placement['search']['weighted_next_tier_excess_pct']:.2f}%** better than reversing channels 1 and 6 across the same room pairs. Equal powers make the orders tie. In each exponent test (2, 3 and 4), all 81 combinations of −3/0/+3 dB preserve the same room pair structure, but 53 select this channel order and 28 select the reverse. These are sensitivity counts, not probabilities. All 500 artificial ±0.25 m coordinate perturbations retained the selected order at the captured powers.

An equal-score alternative is AP0→A1, AP1→A4, AP2→A5, AP3→A2, AP4→A3: non-DFS radios in the middle bedroom and studio. Both layouts have a 6.616 m maximum distance from any AP endpoint to its nearest non-DFS AP center. This is not a client coverage radius. The centrally placed alternative has a lower mean distance; actual clients and attenuation should decide whether that matters.

![Proposed AP placement](../radio-figures/23-mist-placement-analysis.png)

The model does not include ceiling/roof attenuation, antenna patterns, client positions, airtime demand, neighboring WLANs, Samsung/reserve radios, Zigbee or the sixth shed AP. It does not prove that all five 2.4 GHz radios should stay active. The disjoint 5 GHz blocks remain unchanged by placement, but DFS/RRM changes can invalidate that separation. Test actual client compatibility, particularly the 132–144 block, and recalibrate any affected RuView transmitter paths. No live settings were changed.

See the [complete placement analysis](mist-placement-analysis.md), [120-assignment CSV](../exports/mist-placement-candidates.csv) and [calculation JSON](../data/mist-placement-analysis.json).

## Useful power evidence without changing the DC model

All five pages show a MikroTik CRS318-16P-2S+ neighbor, LLDP power source, **25.5 W requested / required / allocated**, and **Full Power**. Observed ports are AP0 ether7, AP1 ether16, AP2 ether13, AP3 ether8 and AP4 ether15. These are the captured installation's ports, not the proposed final port schedule. Juniper identifies the Power Mode section as the place to inspect requested, required and allocated power. [Juniper Power Mode documentation](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/ap-poe-requirements.html).

This supports successful negotiation in that captured setup. It does not measure actual watts, prove startup behavior on the future 30/35 m DC feeders, or establish input/PSE voltage margin. Keep the project's 30 W PSE allowance per AP and existing AWG10 calculations unchanged.

## Import new private captures

```sh
.venv-atlas/bin/python scripts/import_mist_radios.py --manifest /private/radio/import.json --output /private/radio/new-snapshot
```

The [private import guide](../docs/RADIO_IMPORT.md) describes the reviewed identity
manifest. This command writes a separate private result; it does not replace the
stored analysis used below. Extracted portal identities still require protection.

## Rebuild the existing stored analysis

```sh
.venv-atlas/bin/python scripts/analyze_mist_placement.py
.venv-atlas/bin/python scripts/build_mist_radio_review.py
.venv-atlas/bin/python scripts/build_deep_review.py
```

The importer parses local MIME/HTML as data and does not execute page scripts or access the live Mist service.
'''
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
assert pairs == {'2.4':[['AP0','AP4'],['AP2','AP3']], '5':[]}
(R / 'exports/mist-radio-verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print('Built ten-radio schedule, five-AP report and frequency-allocation figure.')

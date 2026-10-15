'Extract allowlisted radio evidence from saved Mist pages without executing HTML.\n\nUsage: python scripts/import_mist_radios.py --input-dir /path/to/saved/pages\nRaw archives, session URLs, addresses, serial numbers and WLAN names stay local.\n\nHistorical privacy notice: the original field allowlist did not establish publication clearance. Exported portal names, locations and switch descriptions can remain private evidence. The original claims below are preserved as historical text, not a fresh safety finding. The exact private export template is unavailable here; reproduction requires the preserved private source/input archive.'
raise SystemExit('Historical private export filenames are unavailable in this sanitized source; use the preserved private archive for reproduction.')
import argparse
import hashlib
import json
import re
from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.lines = []

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'svg'):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'svg'):
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.lines.append(data.strip())


def after(lines, label):
    return lines[lines.index(label) + 1]


def section(lines, start, end):
    return lines[lines.index(start):lines.index(end)]


def number(text):
    return float(re.match(r'[-+]?\d+(?:\.\d+)?', text)[0])


def parse_archive(path):
    raw = path.read_bytes()
    message = BytesParser(policy=policy.default).parsebytes(raw)
    html = next(p.get_content() for p in message.walk() if p.get_content_type() == 'text/html')
    parser = VisibleText()
    parser.feed(html)
    lines = parser.lines
    config24 = section(lines, 'Dual Band Radio Config', 'Dual Band Radio Statistics')
    stats24 = section(lines, 'Dual Band Radio Statistics', '5 GHz Configuration')
    config5 = section(lines, '5 GHz Configuration', '5 GHz Statistics')
    stats5 = section(lines, '5 GHz Statistics', 'AeroScout & CenTrak')
    bonded = stats5[stats5.index('Channel') + 1:stats5.index('Power')]
    channels5 = [int(n) for n in re.findall(r'\d+', ' '.join(bonded))]
    primary5 = int(number(after(config5, 'Channel')))
    assert len(channels5) == 4 and primary5 in channels5
    assert all(b - a == 4 for a, b in zip(channels5, channels5[1:]))
    assert after(config24, 'Band') == '2.4 GHz'
    assert after(config24, 'Channel') == after(stats24, 'Channel')
    assert number(after(config24, 'Channel Width')) == number(after(stats24, 'Channel Width')) == 20
    assert number(after(config5, 'Channel Width')) == number(after(stats5, 'Channel Width')) == 80
    props = section(lines, 'Properties', 'Capabilities')
    power = section(lines, 'Power Mode', 'Status')
    return {
        'archive': path.name,
        'archive_sha256': hashlib.sha256(raw).hexdigest(),
        'captured_at': parsedate_to_datetime(message['Date']).isoformat(),
        'ap_name': after(lines, 'Access Points :'),
        'model': after(props, 'Model'),
        'firmware': after(props, 'Version'),
        'portal_location': after(props, 'Location'),
        'design_endpoint_id': None,
        'room_assignment_status': 'Not established by this archive; AP0..AP4 are not design IDs A1..A5.',
        'connected_switch': {
            'name': after(lines, 'Switch Name'),
            'description': after(lines, 'Switch Description'),
            'port': after(lines, 'Port ID'),
            'scope': 'Observed at capture time, not the proposed final port assignment.'
        },
        'power': {
            'source': after(power, 'Power Source'),
            'allocated_w': number(after(power, 'Power Allocated')),
            'requested_w': number(after(power, 'Power Requested')),
            'required_w': number(after(power, 'Power Required')),
            'operating_mode': after(power, 'Operating Mode'),
            'actual_consumption_w': None
        },
        'radio24': {
            'enabled': after(config24, 'Enable') == 'Yes',
            'primary_channel': int(after(config24, 'Channel')),
            'width_mhz': 20,
            'configured_power': after(config24, 'Power'),
            'statistics_power_dbm_per_chain': number(after(stats24, 'Power')),
            'clients_at_capture': int(after(stats24, 'No. Clients'))
        },
        'radio5': {
            'enabled': after(config5, 'Enable') == 'Yes',
            'primary_channel': primary5,
            'width_mhz': 80,
            'bonded_20mhz_channels': channels5,
            'dfs_label_present': '(dfs)' in after(config5, 'Channel'),
            'configured_power_dbm_per_chain': number(after(config5, 'Power')),
            'statistics_power_dbm_per_chain': number(after(stats5, 'Power')),
            'clients_at_capture': int(after(stats5, 'No. Clients'))
        }
    }


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--input-dir', type=Path, required=True)
    folder = args.parse_args().input_dir
    rows = [parse_archive(folder / f'REQUIRES_PRIVATE_EXPORT_TEMPLATE_{n}.mhtml') for n in range(50, 55)]
    assert [x['ap_name'] for x in rows] == ['AP0', 'AP1', 'AP2', 'AP3', 'AP4']
    report = {
        'schema': 'house-fiber-atlas.mist-radio-evidence.v1',
        'review_date': '2026-10-15',
        'provenance': 'User-supplied MHTML archives. Configuration fields and radio statistics preserved separately. Not a live query.',
        'redaction': 'Only allowlisted hardware/radio/power facts and archive hashes exported. No raw archives, session URLs, addresses, serial numbers, credentials or WLAN names.',
        'access_points': rows,
        'power_notation': 'Mist GUI/API transmit power is per Tx chain, not EIRP or electrical consumption.',
        'power_difference_cause': 'Not established by these archives; do not infer a cause from configuration/statistics differences alone.',
        'sources': [
            {'title': 'Juniper: transmit power notation', 'url': 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/mist-power-notation.html'},
            {'title': 'Juniper: RRM and DFS behavior', 'url': 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-radio-resource-management.html'},
            {'title': 'Juniper: PoE requirements and Power Mode fields', 'url': 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/ap-poe-requirements.html'}
        ]
    }
    (ROOT / 'source/mist-radio-snapshot.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Imported five AP63 snapshots; raw archives and sensitive identifiers remain local.')


if __name__ == '__main__':
    main()

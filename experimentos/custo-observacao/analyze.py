#!/usr/bin/env python3
"""Re-extract decisions from transport stdout, then summarize complete pairs."""
import json
import hashlib
from pathlib import Path
import re
import statistics

ROOT = Path(__file__).resolve().parent
FLOWS = ['clab', 'kne', 'netlab', 'c9s']


def extract(observation):
    calls = observation['calls']
    if any(x['rc'] != 0 or x['timeout'] for x in calls):
        raise ValueError('transport failed')
    if observation['mode'] == 'separate':
        if len(calls) != 3:
            raise ValueError('expected three separate calls')
        return [x['stdout'] for x in calls]
    if observation['mode'] != 'batch' or len(calls) != 1:
        raise ValueError('invalid mode/count')
    parts = re.findall(r'__P34_BEGIN_(\d+)__\n(.*?)__P34_END_\1_(\d+)__', calls[0]['stdout'], re.S)
    if [p[0] for p in parts] != ['0','1','2'] or any(p[2] != '0' for p in parts):
        raise ValueError('incomplete batch or failed subcommand')
    return [p[1] for p in parts]


def decision(outputs):
    data = json.loads(outputs[0])
    peers = data.get('ipv4Unicast', data)['peers']
    route = re.search(r'^10\.34\.91\.2 via 10\.34\.0\.2 dev eth1\b', outputs[1], re.M)
    ping = re.search(r'(\d+) packets transmitted, (\d+) (?:packets )?received', outputs[2])
    if ping is None:
        raise ValueError('missing ping counters')
    return peers.get('10.34.0.2', {}).get('state') == 'Established' and bool(route) and ping.groups() == ('3','3')


def stats(values):
    return dict(n=len(values), median=statistics.median(values), minimum=min(values), maximum=max(values)) if values else dict(n=0)


def analyze():
    folder = Path(os.environ.get('P34_DATA_DIR', str(ROOT/'data/main')))
    manifest = json.loads((folder/'manifest.json').read_text())
    for name in ['PROTOCOLO.md','inputs/clab.yml','inputs/kne.pb.txt','inputs/c9s.yaml',
                 'inputs/protocol.sh','inputs/netlab/topology.yml']:
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == manifest[name], name
    done = json.loads((folder/'DONE.json').read_text())
    rows = [json.loads(p.read_text()) for p in sorted(folder.glob('[0-9]*.json'))]
    assert len(rows) == done['trials'] == 48
    summaries = {}
    for flow in FLOWS:
        group = [r for r in rows if r['flow'] == flow]
        assert sorted(r['block'] for r in group) == list(range(12))
        assert [sum(r['position']==i for r in group) for i in range(4)] == [3]*4
        pairs, controls = [], []
        for r in group:
            assert r['cleanup']['rc'] == 0
            expected = ['separate','batch'] if r['block']%2 == 0 else ['batch','separate']
            if 'error' in r:
                continue
            assert r['image']['rc'] == 0
            if flow == 'kne':
                pods = json.loads(r['image']['stdout'])['items']
                assert sorted(p['metadata']['name'] for p in pods) == ['node-a','node-b']
                expected_image = 'quay.io/frrouting/frr@sha256:97a281a1473cae1f762ceab87cbcc53a2e102053877421e8b4606422aae45442'
                assert all(p['status']['containerStatuses'][0]['imageID'] == expected_image for p in pods)
            else:
                assert r['image']['stdout'].strip() == 'sha256:f8c6e1e9b0a442bb66bdd3d0cced76129a6dbff6cf510928969581c7b065ec12'
            assert r['order'] == expected
            assert [o['mode'] for o in r['observations']] == expected
            assert [o['mode'] for o in r['controls']] == expected
            for o in r['observations'] + r['controls']:
                assert o['duration_ns'] >= sum(c['duration_ns'] for c in o['calls']) > 0
            checks = [decision(extract(o)) for o in r['observations']]
            assert checks == [o['contract_ok'] for o in r['observations']]
            assert all(checks) == r['ok']
            if not all(checks):
                continue
            pair = {o['mode']:o['duration_ns']/1e6 for o in r['observations']}
            pair.update(block=r['block'], first=r['order'][0], delta=pair['separate']-pair['batch'])
            pairs.append(pair)
            for o in r['controls']:
                assert extract(o) == ['', '', '']
            control = {o['mode']:o['duration_ns']/1e6 for o in r['controls']}
            control.update(block=r['block'], delta=control['separate']-control['batch'])
            controls.append(control)
        summaries[flow] = dict(attempts=len(group), complete_pairs=len(pairs), observations=len(pairs)*2,
             separate_ms=stats([p['separate'] for p in pairs]), batch_ms=stats([p['batch'] for p in pairs]),
             delta_ms=stats([p['delta'] for p in pairs]), positive_pairs=sum(p['delta']>0 for p in pairs),
             by_first={m:stats([p['delta'] for p in pairs if p['first']==m]) for m in ['separate','batch']},
             control_delta_ms=stats([p['delta'] for p in controls]), pairs=pairs, controls=controls)
    return dict(trials=len(rows), unit='milliseconds', flows=summaries)


if __name__ == '__main__':
    result = analyze()
    (ROOT/'summary.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({f:{k:v for k,v in r.items() if k not in ['pairs','controls']} for f,r in result['flows'].items()}, indent=2))

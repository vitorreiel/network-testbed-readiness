#!/usr/bin/env python3
"""Paired observation campaign. Run as the prepared lab's unprivileged operator."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import time

ROOT = Path(__file__).resolve().parent
FLOWS = ['clab', 'kne', 'netlab', 'c9s']
COMMANDS = ["vtysh -c 'show bgp ipv4 unicast summary json'",
            'ip route get 10.34.91.2', 'ping -I 10.34.91.1 -c 3 -W 2 10.34.91.2']
ENV = dict(os.environ)
ENV['PATH'] = os.environ.get('P34_NETLAB_BIN_DIR', '') + os.pathsep + os.environ['PATH']
KNE = os.environ.get('P34_KNE_BIN', 'kne')


def call(argv, cwd=ROOT, timeout=180):
    start = time.monotonic_ns()
    try:
        p = subprocess.run(argv, cwd=cwd, env=ENV, capture_output=True, text=True, timeout=timeout)
        result = dict(rc=p.returncode, stdout=p.stdout, stderr=p.stderr, timeout=False)
    except subprocess.TimeoutExpired as e:
        def txt(s):
            return s.decode(errors='replace') if isinstance(s, bytes) else (s or '')
        result = dict(rc=124, stdout=txt(e.stdout), stderr=txt(e.stderr), timeout=True)
    return dict(argv=argv, duration_ns=time.monotonic_ns()-start, **result)


def prefix(flow, node='a'):
    if flow == 'clab':
        return ['sudo', 'docker', 'exec', f'clab-p34-r2-observer-clab-node-{node}']
    if flow == 'netlab':
        return ['sudo', 'docker', 'exec', f'clab-p34r2netlab-{node}']
    if flow == 'kne':
        return ['kubectl', 'exec', '-n', 'p34-r2-observer-kne', f'node-{node}', '--']
    return ['kubectl', '-n', 'c9s', 'exec', f'deploy/p34-r2-observer-c9s-node-{node}', '--',
            'docker', 'exec', f'node-{node}']


def lifecycle(flow, create):
    d = ROOT/'inputs'
    if flow == 'clab':
        cmd = ['sudo', 'containerlab', 'deploy' if create else 'destroy', '-t', str(d/'clab.yml')]
        if not create:
            cmd += ['--cleanup']
    elif flow == 'kne':
        cmd = [KNE, 'create' if create else 'delete', str(d/'kne.pb.txt')]
    elif flow == 'netlab':
        return call(['netlab', 'up' if create else 'down'], cwd=d/'netlab')
    else:
        cmd = ['kubectl', '-n', 'c9s'] + (['apply', '-f', str(d/'c9s.yaml')] if create else
                ['delete', 'topology', 'p34-r2-observer-c9s', '--wait=true', '--timeout=120s'])
    return call(cmd)


def configure(flow):
    choices = '\n'.join(f'{n}) {shlex.join(prefix(flow,n))} "$@";;' for n in ['a','b'])
    script = f'set -euo pipefail\nrun() {{ local n=$1; shift; case "$n" in\n{choices}\nesac; }}\nsource {shlex.quote(str(ROOT/"inputs/protocol.sh"))}'
    return call(['bash', '-c', script], timeout=240)


def batch_script(commands):
    return '\n'.join(f"printf '__P34_BEGIN_{i}__\\n'; {cmd}; r=$?; printf '__P34_END_{i}_%s__\\n' \"$r\"" for i, cmd in enumerate(commands))


def observe(flow, mode, commands):
    begin = time.monotonic_ns()
    calls = ([call(prefix(flow)+['sh', '-c', cmd], timeout=30) for cmd in commands] if mode == 'separate'
             else [call(prefix(flow)+['sh', '-c', batch_script(commands)], timeout=60)])
    duration = time.monotonic_ns()-begin
    if mode == 'separate':
        outputs = [dict(rc=x['rc'], stdout=x['stdout']) for x in calls]
    else:
        text = calls[0]['stdout']
        outputs = []
        for i in range(len(commands)):
            m = re.search(rf'__P34_BEGIN_{i}__\n(.*?)__P34_END_{i}_(\d+)__', text, re.S)
            outputs.append(dict(rc=int(m[2]), stdout=m[1]) if m else dict(rc=125, stdout=''))
    return dict(mode=mode, duration_ns=duration, calls=calls, outputs=outputs)


def contract(outputs):
    try:
        bgp = json.loads(outputs[0]['stdout'])
        state = bgp.get('ipv4Unicast', bgp)['peers']['10.34.0.2']['state']
        ping = outputs[2]['stdout']
        return (all(x['rc'] == 0 for x in outputs) and state == 'Established' and
                'via 10.34.0.2' in outputs[1]['stdout'] and
                bool(re.search(r'3 packets transmitted, 3 (?:packets )?received', ping)))
    except (KeyError, ValueError, IndexError, TypeError):
        return False


def host():
    return dict(time_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                load=Path('/proc/loadavg').read_text(), memory=Path('/proc/meminfo').read_text(),
                cpu=Path('/proc/stat').read_text())


def inventory(flow):
    if flow in ('clab','netlab'):
        name = prefix(flow)[3]
        return call(['sudo','docker','inspect','--format','{{.Image}}',name])
    if flow == 'kne':
        return call(['kubectl','get','pods','-n','p34-r2-observer-kne','-o','json'])
    return call(['kubectl','-n','c9s','exec','deploy/p34-r2-observer-c9s-node-a','--',
                 'docker','inspect','--format','{{.Image}}','node-a'])


def guard():
    checks = [call(['sudo','docker','ps','-a','--format','{{.Names}}']),
              call(['kubectl','get','ns','-o','name']),
              call(['kubectl','get','topology','-n','c9s','-o','name'])]
    if any(x['rc'] or 'p34-r2-observer' in x['stdout'] or 'p34r2netlab' in x['stdout'] for x in checks):
        raise RuntimeError('Cannot establish absence of owned resources: '+json.dumps(checks))
    return checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('phase', choices=['qualification','qualification2','main'])
    args = ap.parse_args()
    out = Path(os.environ.get('P34_OUTPUT_ROOT', str(ROOT/'new_runs')))/args.phase
    out.mkdir(parents=True, exist_ok=False)
    (out/'guard.json').write_text(json.dumps(guard(), indent=2))
    manifest = {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in [ROOT/'run.py', ROOT/'PROTOCOLO.md', *sorted((ROOT/'inputs').rglob('*'))] if p.is_file()}
    (out/'manifest.json').write_text(json.dumps(manifest, indent=2))
    versions = [call(cmd) for cmd in [['uname','-a'],['python3','--version'],['sudo','docker','version'],
                ['sudo','containerlab','version'],[KNE,'version'],['netlab','version'],['kubectl','version'],
                ['kubectl','get','deployment','-n','c9s','-o','json']]]
    (out/'versions.json').write_text(json.dumps(versions, indent=2))
    blocks = 1 if args.phase != 'main' else 12
    failed = False
    for b in range(blocks):
        for pos, flow in enumerate(FLOWS[b%4:]+FLOWS[:b%4]):
            row = dict(block=b, position=pos, flow=flow, before=host(), observations=[], controls=[])
            path = out/f'{b:02d}-{pos}-{flow}.json'
            try:
                row['deploy'] = lifecycle(flow, True)
                if row['deploy']['rc']:
                    raise RuntimeError('deploy failed')
                row['configure'] = configure(flow)
                if row['configure']['rc']:
                    raise RuntimeError('configuration failed')
                row['image'] = inventory(flow)
                row['order'] = ['separate','batch'] if b%2 == 0 else ['batch','separate']
                for mode in row['order']:
                    obs = observe(flow, mode, COMMANDS)
                    obs['contract_ok'] = contract(obs['outputs'])
                    row['observations'].append(obs)
                for mode in row['order']:
                    row['controls'].append(observe(flow, mode, ['true']*3))
                row['ok'] = all(x['contract_ok'] for x in row['observations'])
            except Exception as e:
                row['error'] = str(e)
                row['ok'] = False
            finally:
                row['cleanup'] = lifecycle(flow, False)
                row['after'] = host()
                path.write_text(json.dumps(row, indent=2))
            print(json.dumps(dict(block=b,flow=flow,ok=row['ok'],cleanup_rc=row['cleanup']['rc'])),flush=True)
            failed |= not row['ok']
            if row['cleanup']['rc']:
                raise RuntimeError('cleanup failed, stopping campaign')
            time.sleep(2)
    (out/'DONE.json').write_text(json.dumps(dict(failed=failed, blocks=blocks, trials=blocks*4)))
    raise SystemExit(int(failed))


if __name__ == '__main__':
    main()

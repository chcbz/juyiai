"""Opt-in inputs and evidence for the isolated two-provider API regression.

No Gradle runner here. Use the same selectors for local_build's plan and run;
only the private test unit gets the additional environment variable.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import stat
import subprocess
import sys
import xml.etree.ElementTree as ET

import team_delivery_node as node

TASK = ':agent:jia-agent-service:taskQuoteRegression'
SUITE = 'cn.jia.agent.team.integration.TeamDeliveryCanaryTest'
CASE = 'indexedOrdinaryDualInstallBeforeTeamPreview'


def select(regressions):
    """Extend the existing Gradle Test task, not the last task in the build."""
    args = list(regressions)
    # Without the explicit index inputs JUnit can skip the selected case. The
    # Java fixture still owns checks against the actual ES instance and index.
    for key, pattern in (('-PteamDeliveryRegression', 'true'),
                         ('-PownedCapabilityEsPort', '[0-9]+'),
                         ('-PownedCapabilityEsCluster', 'cyf-rb-fixture-[a-f0-9]{32}')):
        values = [a.partition('=')[2] for a in args if a.partition('=')[0] == key]
        if len(values) != 1 or not re.fullmatch(pattern, values[0]):
            raise ValueError(f'expected one explicit {key} for dual installation')
    if args.count(TASK) != 1:
        raise ValueError('expected one team-enabled quote regression task')
    i = args.index(TASK) + 1
    if args[i:i+1] != ['--tests']:
        raise ValueError('refusing to narrow an unfiltered regression task')
    selector = SUITE + '.' + CASE
    while i + 1 < len(args) and args[i] == '--tests':
        if args[i+1] == selector:
            return args
        i += 2
    args[i:i] = ['--tests', selector]
    return args


def delivery_launcher(batch, env):
    """Check the staged copies before starting the API, without opening a session."""
    groups = Path('/proc/self/cgroup').read_text().splitlines()
    if socket.if_nameindex() != [(1, 'lo')] or not any(batch+'.service' in g.split('/') for g in groups):
        raise ValueError('not in the private API unit')
    runtime = node.SOURCE / batch / 'runtime'
    base = node.BASE / batch / 'delivery'
    launch = base / 'launch'
    if env['CYF_GSS_RUNTIME_TEST_SOURCE'] != str(runtime) or launch.resolve() != launch:
        raise ValueError('wrong delivery batch')
    management = Path(env['CYF_SM_NODE_BIN'])
    discovery = Path(env['CYF_GSS_NODE_BIN'])
    if launch.samefile(management) or launch.samefile(discovery) or management.samefile(discovery):
        raise ValueError('expected separate management, discovery and delivery launchers')
    info = launch.stat()
    if (info.st_uid != 0 or info.st_mode != (stat.S_IFREG | 0o700) or
            launch.read_bytes() != Path(node.__file__).read_bytes()):
        raise ValueError('expected a dedicated delivery launcher')
    if any(os.path.lexists(base / name) for name in ('work', 'pair')):
        raise ValueError('delivery requires a fresh batch')
    for root in (runtime, base / 'runtime'):
        if hashlib.sha256((root / node.ENTRY).read_bytes()).hexdigest() != node.ENTRY_SHA:
            raise ValueError('delivery fixture mismatch')
    return str(launch)


def verify_report(report, sha256):
    """Use only the hash-checked suite from this build's taskQuoteRegression reports."""
    data = Path(report).read_bytes()
    if hashlib.sha256(data).hexdigest() != sha256:
        raise ValueError('delivery report digest mismatch')
    suite = ET.fromstring(data)
    if suite.get('name') != SUITE or any(suite.get(k) != '0' for k in ('errors', 'failures', 'skipped')):
        raise ValueError('no clean delivery suite')
    cases = [c for c in suite.findall('testcase') if c.get('classname') == SUITE and c.get('name') == CASE+'(Path)']
    if len(cases) != 1 or len(cases[0]):
        raise ValueError('dual-install case missing, repeated or unsuccessful')
    # Prices, balances, ownership and replay are asserted by the Java test, not reimplemented here.
    lines = (suite.findtext('system-out') or '').splitlines()
    admission = [s for s in lines if s.startswith('DUAL_PAIR ')]
    if len(admission) != 1 or 'admitted=2' not in admission[0].split():
        raise ValueError('missing two-provider admission')
    if any(s.startswith('DUAL_PAIR_SINGLE ') for s in lines) or not all(
            sum(s.startswith(prefix) for s in lines) == 1
            for prefix in ('DUAL_PAIR_EARNINGS posted=2 ', 'DUAL_PAIR_CANCEL distinct=1 ')):
        raise ValueError('missing paired earnings or cancellation; single delivery does not qualify')


def verify_build(output, batch):
    result = json.loads((output / 'result.json').read_bytes())
    data = (output / 'build/build-evidence.json').read_bytes()
    if result['status'] != 'BUILT' or hashlib.sha256(data).hexdigest() != result['package']['buildEvidenceSha256']:
        raise ValueError('missing original package evidence')
    evidence = json.loads(data)
    if evidence['identity']['buildId'] != batch:
        raise ValueError('wrong evidence batch')
    report = output / 'build/jia/agent__jia-agent-service/test-results/taskQuoteRegression' / f'TEST-{SUITE}.xml'
    record, = (r for t in evidence['tests'] if t['task'] == TASK for r in t['reports'] if r['path'] == str(report))
    verify_report(report, record['sha256'])


def main(argv):
    # Keep the literal local_build.py argument for RemoteBuild's API environment selection.
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('builder', type=Path)
    parser.add_argument('--batch-id', required=True)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--regression-arg', action='append', required=True)
    parser.add_argument('--package', action='store_true', required=True)
    parser.add_argument('--plan-only', action='store_true')
    args, rest = parser.parse_known_args(argv)
    batch = args.batch_id
    if (args.builder != Path(__file__).resolve().with_name('local_build.py') or
            not re.fullmatch(r'cyf-[a-z0-9-]+-api', batch) or args.source != node.SOURCE / batch / 'api' or
            args.output != Path('/home/isp/state/cyf-local-build') / batch / 'api'):
        parser.error('expected the local API builder and same-batch paths')
    cmd = [sys.executable, str(args.builder), '--batch-id', batch, '--source', str(args.source),
           '--output', str(args.output), '--package', *rest]
    cmd.extend('--regression-arg='+a for a in select(args.regression_arg))
    env = os.environ.copy()
    if args.plan_only:
        cmd.append('--plan-only')
    else:
        env['CYF_TEAM_DELIVERY_NODE_BIN'] = delivery_launcher(batch, env)
    rc = subprocess.call(cmd, env=env)
    if not rc and not args.plan_only:
        verify_build(args.output, batch)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Measured fixed-source Web+API local release using original host transactions.

Explicit --install authorizes these exact CLI source pins, not arbitrary source
changes. Warm tool/dependency caches are recorded, tests and final JAR are fresh.
Only build units receive a kill deadline: never place the production JVM inside
one of those units, or blindly kill a recoverable installation mid-cutover.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request

from build_storage import require_disk, canonical_host_path, build_write_path
from remote_build import RemoteBuild

ROOT = Path(__file__).resolve().parents[2]
API_BUILDER = ROOT / 'ops/orchestration/local_build.py'
WEB_BUILDER = ROOT / 'ops/orchestration/local_web_build.py'
API_HELPER = Path('/usr/local/sbin/cyf-api-flow-deploy')
WEB_HELPER = Path('/usr/local/sbin/cyf-web-flow-deploy')
API_JAR = Path('/home/isp/hosts/cyf/api/cyf-api-kit.jar')
API_RECORD = Path('/home/isp/state/cyf-api-flow/record.json')
WEB_RECORD = Path('/home/isp/state/cyf-web-flow/record.json')
WEB_SITE = Path('/home/isp/hosts/cyf/web/kit')


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def fixed_source(path, expected):
    def git(*argv):
        return subprocess.check_output(['git', '-C', str(path)] + list(argv), text=True).strip()
    if (not path.is_absolute() or path.resolve() != path or git('rev-parse', '--show-toplevel') != str(path)
            or git('status', '--porcelain') or git('rev-parse', 'HEAD') != expected):
        raise ValueError('release requires an exact clean physical source root and commit')
    return dict(commit=expected, tree=git('rev-parse', 'HEAD^{tree}'))


def api_install_descriptor(package, previous_sha, rollback_policy):
    """Pure construction: no filesystem/install effects. The native helper validates the complete binding."""
    if rollback_policy not in ('compatible', 'forward-only'):
        raise ValueError('unknown LOCAL API rollback policy')
    descriptor = dict(schema_version=4, source_kind='LOCAL', source=package['identity'], package=package['package'],
                      receipt_sha256=package['receiptSha256'], jar_sha256=package['applicationJarSha256'],
                      expected_previous_sha256=previous_sha, consumed=False)
    if rollback_policy == 'forward-only':
        descriptor['rollback_policy'] = rollback_policy
    return descriptor


def private_json(path, value):
    temp = path.with_suffix('.tmp')
    with temp.open('w') as stream:
        os.fchmod(stream.fileno(), 0o600)
        json.dump(value, stream, indent=2)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def request(route):
    req = urllib.request.Request('http://127.0.0.1:10018' + route, headers={'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            return response.status, response.read(1048576)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(1048576)


def build_seconds(stages):
    """Only executed test/build/package units consume the user build budget."""
    return sum(stage.get('seconds', 0) for stage in stages if stage.get('build'))


def remaining_build_seconds(stages):
    value = 600 - build_seconds(stages)
    if value <= 0:
        raise RuntimeError('test/build/package budget exhausted; do not start another build')
    return value



def retire_deployed_transports(evidence_dir, result):
    """Hand off only this build's outer envelopes after evidence persistence."""
    archives = [evidence_dir / 'ssh' / (component + '-output.tar') for component in ('api', 'web')]
    present = [p for p in archives if os.path.lexists(str(p))]
    if not present:
        return {'status': 'no-return-archives'}
    # Do not make an installation depend on cleanup or invoke a global scan.
    cmd = ['/usr/bin/systemd-run', '--no-block', '--quiet', '--collect',
           '--property=Nice=19', '--property=IOSchedulingClass=idle',
           '/usr/bin/python3', '-IB', '/usr/local/libexec/cyf/deployed_transport_cleanup.py', 'clean']
    for p in present:
        if not re.fullmatch(r'/home/isp/tasks/[a-zA-Z0-9_./-]+', str(p)) or '..' in p.parts:
            return {'status': 'deferred', 'reason': 'outside ECS task scope'}
        cmd.extend(['--archive', str(p)])
    try:
        subprocess.run(cmd, check=True, timeout=5, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    except (OSError, subprocess.SubprocessError) as exc:
        return {'status': 'deferred', 'reason': type(exc).__name__}
    return {'status': 'submitted', 'archives': [str(p) for p in present]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['api-source', 'web-source', 'output', 'evidence-dir', 'cache-home', 'jdk']:
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ['task-id', 'batch-id', 'api-version', 'expected-api-commit', 'expected-web-commit']:
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--api-regression-arg', action='append', default=[])
    parser.add_argument('--web-regression-test', action='append', default=[])
    parser.add_argument('--install', action='store_true')
    parser.add_argument('--api-rollback-policy', choices=('compatible','forward-only'), default='compatible',
                        help='pin LOCAL API recovery; select forward-only when an older reader cannot consume retained data')
    parser.add_argument('--web-runtime-config', type=Path, help='expected public VITE configuration; required for SSH release')
    parser.add_argument('--build-host', help='explicit configured SSH worker; installation stays on this host')
    parser.add_argument('--remote-root', type=Path, help='fresh worker sources below /home/isp/wsps/cyf-build/')
    parser.add_argument('--ssh-known-hosts', type=Path, default=Path('/home/isp/conf/cyf-build/known_hosts'))
    parser.add_argument('--ssh-auth-file', type=Path, default=Path('/root/.codex/auth.json'))
    args = parser.parse_args()
    for field in ("api_source", "web_source"):
        setattr(args, field, canonical_host_path(getattr(args, field)))
    for field in ("output", "evidence_dir", "cache_home"):
        setattr(args, field, build_write_path(getattr(args, field), "cache" if field == "cache_home" else "task"))
    if args.build_host and not args.web_runtime_config:
        raise ValueError('SSH release requires an explicit expected public Web runtime configuration')
    if bool(args.build_host) != bool(args.remote_root):
        raise ValueError('--build-host and --remote-root must be supplied together')
    start = time.monotonic()
    remote = None
    os.umask(0o077)
    if not args.install or os.geteuid() != 0:
        raise ValueError('root and explicit --install required; builders alone never deploy')
    if not re.fullmatch('[A-Za-z][A-Za-z0-9_.-]{0,47}', args.batch_id):
        raise ValueError('invalid task-owned unit/build identifier')
    for path in (args.output, args.evidence_dir, args.jdk, args.cache_home):
        if not path.is_absolute() or path != path.resolve():
            raise ValueError('all paths must be physical and absolute')
    if args.output.exists() or args.evidence_dir.exists():
        raise ValueError('fresh output and evidence directories required')
    for forbidden in (args.api_source, args.web_source, Path('/home/isp/hosts'), Path('/opt/cyf/service')):
        if args.output == forbidden or forbidden in args.output.parents:
            raise ValueError('never build into source/production')
    for path in (args.api_source, args.web_source, args.output, args.evidence_dir, args.cache_home):
        require_disk(path)
    args.output.mkdir(mode=0o700, parents=True)
    args.evidence_dir.mkdir(mode=0o700, parents=True)
    result = dict(format='cyf-local-combined-release-v1', batchId=args.batch_id,
                  startedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  status='RUNNING', budgetSeconds=600, stages=[], cacheScope='warm verified tool/dependency/JavaCompile caches; no test/JAR evidence reuse')

    def save():
        result['wallSeconds'] = round(time.monotonic() - start, 3)
        result['buildSeconds'] = round(build_seconds(result['stages']), 3)
        result['under600Seconds'] = build_seconds(result['stages']) <= 600
        private_json(args.output / 'release.json', result)
        private_json(args.evidence_dir / 'release.json', result)

    env = os.environ.copy()
    for key in list(env):
        if key.startswith(('PIPELINE_', 'CI_COMMIT', 'CYF_FLOW_')) or key in ('CI', 'BUILD_NUMBER', 'CYF_API_STARTUP_DIAGNOSTICS', 'CYF_RELEASE_OFFLINE_TEST'):
            env.pop(key, None)

    def run(name, argv, build=False):
        if build:
            budget = remaining_build_seconds(result['stages'])
            if remote is not None:
                argv = remote.build_command(argv, args.batch_id + '-' + name, budget, args.api_source, args.web_source)
            else:
                argv = ['systemd-run', '--quiet', '--wait', '--pipe', '--collect',
                    '--unit=' + args.batch_id + '-' + name,
                    '--property=RuntimeMaxSec=' + str(int(budget)), '--property=KillMode=control-group'] + argv
        stage = dict(name=name, build=build, startedAfterSeconds=round(time.monotonic() - start, 3), argv=argv)
        result['stages'].append(stage)
        save()
        t = time.monotonic()
        rc = None
        try:
            with (args.evidence_dir / (name + '.log')).open('w') as log:
                rc = subprocess.call(argv, env=remote.environment() if build and remote is not None else env,
                                     stdout=log, stderr=subprocess.STDOUT)
            if build and remote is not None:
                remote.collect(name.split('-')[0], args.output / name.split('-')[0],
                               timeout=max(0, budget - (time.monotonic() - t)))
        finally:
            stage.update(seconds=time.monotonic() - t, exitCode=rc)
            save()
        if rc:
            raise RuntimeError(name + ' exit ' + str(rc))
        if build and not result['under600Seconds']:
            raise RuntimeError('test/build/package exceeded600 seconds; retain evidence and request exception')

    try:
        result['source'] = dict(api=fixed_source(args.api_source, args.expected_api_commit),
                                web=fixed_source(args.web_source, args.expected_web_commit))
        result['tools'] = {str(p): sha(p) for p in (Path(__file__).resolve(), API_BUILDER, WEB_BUILDER,
                            ROOT / 'ops/orchestration/local-web-build.mjs', ROOT / 'ops/orchestration/remote_build.py',
                            ROOT / 'ops/orchestration/build_storage.py', ROOT / 'ops/orchestration/web_dependencies.py',
                            API_HELPER, WEB_HELPER, args.jdk / 'bin/java')}
        before_api = sha(API_JAR)
        previous_api = json.loads(API_RECORD.read_text())
        if previous_api['status'] != 'installed' or previous_api['candidate_sha256'] != before_api:
            raise ValueError('API predecessor must be fully installed and hash-bound')
        before_web_record = sha(WEB_RECORD)
        before_web_index = sha(WEB_SITE / 'index.html')
        if args.build_host:
            preparation_start = time.monotonic()
            remote = RemoteBuild(args.build_host, args.remote_root, ROOT, args.evidence_dir / 'ssh',
                                 args.ssh_known_hosts, args.ssh_auth_file)
            remote.prepare({'controller': ROOT, 'api': args.api_source, 'web': args.web_source},
                           ROOT / 'docs/implementation/TASKS.yaml')
            for name in ('api', 'web'):
                if any(remote.receipt['sources'][name][k] != result['source'][name][k] for k in ('commit', 'tree')):
                    raise ValueError('remote source differs from the explicitly pinned candidate')
            plan = ['/home/isp/bin/cyf-build-env', '/usr/bin/python3',
                    str(remote.root / 'controller/ops/orchestration/local_build.py'),
                    '--task-id', args.task_id, '--source', str(remote.root / 'api'),
                    '--output', str(args.output / 'api'), '--cache-home', str(args.cache_home),
                    '--jdk', str(args.jdk), '--version', args.api_version,
                    '--batch-id', args.batch_id + '-api', '--package', '--offline', '--plan-only']
            for item in args.api_regression_arg:
                plan += ['--regression-arg', item]
            with (args.evidence_dir / 'api-plan.json').open('w') as stream:
                remote.call(plan, stdout=stream)
            with (args.evidence_dir / 'api-preflight.json').open('w') as stream:
                remote.call(['/home/isp/bin/cyf-build-env', '/usr/bin/python3',
                    str(remote.root / 'controller/ops/orchestration/cyf_orchestrator.py'),
                    'preflight', args.task_id, '--cwd', str(remote.root / 'api'),
                    '--component', 'api', '--baseline', 'HEAD'], stdout=stream)
            result['remoteBuild'] = {'host': args.build_host, 'root': str(args.remote_root),
                'transportReceipt': str(args.evidence_dir / 'ssh/transport.json'),
                'preparationSeconds': round(time.monotonic() - preparation_start, 3)}
        public_runtime_config = None
        if args.web_runtime_config:
            public_runtime_config = json.loads(args.web_runtime_config.read_text())
            if not public_runtime_config or any(not k.startswith('VITE_') for k in public_runtime_config):
                raise ValueError('expected Web runtime config must contain only public VITE keys')
            result['webRuntimeConfigInput'] = {'path': str(args.web_runtime_config), 'sha256': sha(args.web_runtime_config)}
        run('preflight-api-status', ['/usr/local/sbin/cyf-api-kit', 'status'])
        # Match the installed helper shebang and its system CA store. The
        # controller's Python may have a different/missing OpenSSL trust path.
        run('preflight-web-tls', ['/usr/bin/python3', '-I', '-B', '-c',
            "import urllib.request; r=urllib.request.urlopen('https://kit.chaoyoufan.cn/',timeout=10); assert r.status == 200; r.close()"])
        web = args.output / 'web'
        web_command = [sys.executable, '-u', str(WEB_BUILDER), '--source', str(args.web_source),
                       '--output', str(web), '--batch-id', args.batch_id + '-web', '--expected-commit', args.expected_web_commit]
        for test in args.web_regression_test:
            web_command += ['--regression-test', test]
        run('web-build', web_command, build=True)
        web_result = json.loads((web / 'result.json').read_text())
        if public_runtime_config is not None and json.loads((web / 'runtime-config.json').read_text()) != public_runtime_config:
            raise ValueError('remote Web public runtime config differs from the explicitly pinned production input')
        if web_result['status'] != 'BUILT' or not web_result['sourceUnchanged']:
            raise ValueError('Web build not publishable')
        api = args.output / 'api'
        api_command = [sys.executable, '-u', str(API_BUILDER), '--task-id', args.task_id,
                       '--source', str(args.api_source), '--output', str(api), '--cache-home', str(args.cache_home),
                       '--jdk', str(args.jdk), '--version', args.api_version, '--batch-id', args.batch_id + '-api', '--offline', '--package']
        for item in args.api_regression_arg:
            api_command += ['--regression-arg', item]
        run('api-build', api_command, build=True)
        api_result = json.loads((api / 'result.json').read_text())
        if api_result['status'] != 'BUILT' or api_result['exitCode'] != 0:
            raise ValueError('API build failed')
        p = api_result['package']
        if sha(API_JAR) != before_api or sha(WEB_RECORD) != before_web_record or sha(WEB_SITE / 'index.html') != before_web_index:
            raise ValueError('production changed during build; do not overwrite another owner')
        if any(sha(Path(path)) != digest for path, digest in result['tools'].items()):
            raise ValueError('release tools changed during build')
        descriptor = api_install_descriptor(p, before_api, args.api_rollback_policy)
        private_json(api / 'install-descriptor.json', descriptor)
        # Outside both timed build cgroups: the new production JVM must survive
        # their teardown. Installer retains its existing durable rollback/health.
        run('api-install', [str(API_HELPER), '--source-local', str(api / 'install-descriptor.json')])
        run('api-status', ['/usr/local/sbin/cyf-api-kit', 'status'])
        status = (args.evidence_dir / 'api-status.log').read_text()
        if 'HEALTH=UP' not in status or 'ARTIFACT_ATTESTATION=MATCH' not in status:
            raise ValueError('API runtime health/attestation mismatch')
        pid = int(re.search(r'^PID=(\d+)$', status, re.M).group(1))
        cmdline = Path('/proc/' + str(pid) + '/cmdline').read_bytes().replace(b'\0', b' ')
        if b'--cyf.startup-tracing.enabled=true' in cmdline or b'=DEBUG' in cmdline or b'=TRACE' in cmdline:
            raise ValueError('temporary startup diagnostics leaked into production JVM')
        api_record = json.loads(API_RECORD.read_text())
        if (api_record['source_kind'] != 'LOCAL' or api_record['status'] != 'installed'
                or api_record.get('rollback_policy','compatible') != args.api_rollback_policy
                or api_record['source'] != p['identity'] or sha(API_JAR) != p['applicationJarSha256']
                or sha(api_record['backup']) != before_api):
            raise ValueError('API installed source/artifact/backup mismatch')
        manifest = json.loads((web / 'manifest.json').read_text())
        artifact = web_result['artifact']
        web_descriptor = dict(schema_version=1, source_kind='LOCAL',
            source=dict(manifest['source'], version=manifest['version'], buildId=manifest['buildId']),
            package=dict(path=artifact['path'], size=Path(artifact['path']).stat().st_size, sha256=artifact['sha256']),
            previousIndexSha256=before_web_index, previousRecordSha256=before_web_record)
        private_json(web / 'install-descriptor.json', web_descriptor)
        # Installation uses the original helper recovery/transport limits, never
        # the remaining test/build/package budget. No alternate installer.
        run('web-install', ['/usr/bin/python3', '-I', '-B', '-c',
            "import runpy,sys; m=runpy.run_path('/usr/local/sbin/cyf-web-flow-deploy',run_name='cyf_local_release'); m['deploy_local'](sys.argv[1])",
            str(web / 'install-descriptor.json')])
        web_record = json.loads(WEB_RECORD.read_text())
        if (web_record['status'] != 'online_verified' or web_record['source_kind'] != 'LOCAL'
                or web_record['source'] != web_descriptor['source'] or web_record['artifact_sha256'] != artifact['sha256']):
            raise ValueError('Web source/online verification mismatch')
        t = time.monotonic()
        checks = []
        for route in ['/actuator/health', '/oauth2/jwks', '/agent/scenes/liangshan-hall/snapshot']:
            code, data = request(route)
            if route == '/actuator/health':
                if code != 200 or json.loads(data)['status']['code'] != 'UP':
                    raise ValueError('API health failed')
            elif route == '/oauth2/jwks':
                if code != 200 or not json.loads(data)['keys']:
                    raise ValueError('API signing readiness failed')
            elif code != 401:
                raise ValueError('protected scene accepted an unauthenticated request')
            checks.append(dict(path=route, status=code, bodySha256=hashlib.sha256(data).hexdigest()))
        if fixed_source(args.api_source, args.expected_api_commit) != result['source']['api'] or fixed_source(args.web_source, args.expected_web_commit) != result['source']['web']:
            raise ValueError('source changed during release')
        result['stages'].append(dict(name='final-smoke', seconds=round(time.monotonic() - t, 3)))
        result.update(apiBuild=api_result, webBuild=web_result, apiInstallRecord=api_record,
                      webInstallRecord=web_record, checks=checks, apiPid=pid, startupDiagnostics=False,
                      businessSmokeScope='real scene route auth refusal + signing readiness; no authenticated user mutation',
                      status='RELEASED', endedAt=datetime.datetime.now(datetime.timezone.utc).isoformat())
    except BaseException as exc:
        result.update(status='FAIL', error=type(exc).__name__ + ': ' + str(exc), endedAt=datetime.datetime.now(datetime.timezone.utc).isoformat())
        raise
    finally:
        # Preserve real inputs, logs, XML and proofs outside rebuildable packages.
        for component in ('api', 'web'):
            folder = args.output / component
            if not folder.exists():
                continue
            dest = args.evidence_dir / component
            dest.mkdir(exist_ok=True)
            for name in ('result.json', 'inputs.json', 'gradle.log', 'manifest.json', 'dependencies.log', 'tests.log', 'build.log'):
                if (folder / name).is_file():
                    shutil.copyfile(folder / name, dest / name)
            if component == 'api' and (folder / 'build').exists():
                for name in ('build-evidence.json', 'local-bootjar-proof.json', 'opencv-resolved.json'):
                    if (folder / 'build' / name).is_file():
                        shutil.copyfile(folder / 'build' / name, dest / name)
                for report in (folder / 'build' / 'jia').glob('*/test-results/*/TEST-*.xml'):
                    target = dest / report.relative_to(folder / 'build' / 'jia')
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(report, target)
            if component == 'web' and (folder / 'test-reports/mochawesome.json').exists():
                shutil.copyfile(folder / 'test-reports/mochawesome.json', dest / 'test-report.json')
        save()
        if remote is not None:
            result['transportCleanup'] = retire_deployed_transports(args.evidence_dir, result)
            save()
        if remote is not None:
            remote.close()
    print(json.dumps(dict(status=result['status'], wallSeconds=result['wallSeconds'],
                         buildSeconds=result['buildSeconds'], under600Seconds=result['under600Seconds'], evidence=str(args.evidence_dir / 'release.json')), indent=2))
    return 0 if result['under600Seconds'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

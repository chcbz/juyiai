"""Read-only design checks. Run: python3 -B verify.py (jsonschema, PyYAML)."""
from copy import deepcopy
from graphlib import TopologicalSorter, CycleError
from itertools import combinations
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import yaml
from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    out = dict(pairs)
    require(len(out) == len(pairs), 'duplicate key')
    return out


def load(path):
    return json.loads((ROOT / path).read_text(), object_pairs_hook=unique)


schema = load('plan.schema.json')
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)


def index(rows, key):
    return unique([(row[key], row) for row in rows])


def check(plan, p0=False, policy=None):
    validator.validate(plan)
    people = index(plan['participants'], 'slot')
    index(plan['participants'], 'agentId')
    files = index(plan['sources'], 'slot')
    index(plan['sources'], 'fileId')
    require(all(int(x['version']) <= 2**63 - 1 for x in files.values()), 'version')
    nodes = index(plan['nodes'], 'nodeId')
    require({n['slot'] for n in nodes.values()} == people.keys(), 'unused slot')
    require({s for n in nodes.values() for s in n['sources']} == files.keys(), 'source')
    leads = [s for s, p in people.items() if p['role'] == 'LEAD']
    finals = [n for n in nodes.values() if n['kind'] == 'FINAL']
    require(len(finals) == 1 and leads == [finals[0]['slot']], 'final owner')
    final = finals[0]
    parents = {k: set() for k in nodes}
    for k, node in nodes.items():
        require(node['sources'] or node['upstream'], 'empty input')
        for ref in node['upstream']:
            src = ref['nodeId']
            require(src in nodes and ref['port'] in nodes[src]['outputs'], 'port')
            parents[k].add(src)
    depth = {}
    for k in TopologicalSorter(parents).static_order():
        depth[k] = 1 + max((depth[x] for x in parents[k]), default=0)
    require(max(depth.values()) <= 8, 'depth')
    require(set(nodes) - set.union(*parents.values()) == {final['nodeId']}, 'disconnected')
    require(plan['parallelism'] <= len(people), 'capacity')
    if p0:
        policy = load('fixtures/policy.json') if policy is None else policy
        require(plan['template'] in policy['templates'], 'unregistered')
        require(len(people) <= policy['maxMembers'] <= 8 and plan['parallelism'] <= policy['maxParallel'] <= 8, 'policy limits')
        require(len(nodes) == len(people) + 1 and max(depth.values()) == 2, 'production then merge')
        work = index([n for n in nodes.values() if n['kind'] == 'WORK'], 'slot')
        require(set(work) == people.keys() and len(final['upstream']) == len(people), 'all producers')
        if plan['template'] == 'notice:1':
            require(set(nodes) == {'base', 'change', 'merge'} and final['nodeId'] == 'merge' and set(work) == set(files) == {'base', 'change'} and leads == ['base'], 'notice slots')
            require(all(n['nodeId'] == k and n['sources'] == [k] and n['outputs'] == ['card'] for k, n in work.items()), 'isolation')
            require(not final['sources'] and set(final['outputs']) == {'notice', 'basis'}, 'notice outputs')
        elif plan['template'] in ('campaign:1', 'campaign-trio:1'):
            trio = plan['template'] == 'campaign-trio:1'
            if trio:
                require('faq' in work and work['faq']['nodeId'] == 'questions' and work['faq']['outputs'] == ['answers'], 'faq branch')
            require(set(work) == ({'story','copy','faq'} if trio else {'story','copy'}) and leads == ['copy'], 'campaign slots')
            require(set(files) in ({'brief'}, {'brief', 'brand'}), 'brief')
            require((work['copy']['nodeId'], work['story']['nodeId'], final['nodeId']) == ('social', 'shots', 'merge'), 'registered node mapping')
            require(all(set(n['sources']) == files.keys() for n in nodes.values()), 'common inputs')
            require(work['story']['outputs'] == ['timeline'] and work['copy']['outputs'] == ['draft'], 'drafts')
            require(set(final['outputs']) == ({'social', 'shots', 'faq'} if trio else {'social', 'shots'}), 'campaign outputs')
        else:
            raise ValueError('unregistered template')
    return parents


def closure(parents, targets):
    changed = set(targets)
    require(changed and changed <= parents.keys(), 'unknown target')
    for k in TopologicalSorter(parents).static_order():
        if parents[k] & changed:
            changed.add(k)
    return changed


def schedule(data):
    jobs = index(data['jobs'], 'id')
    require(set(jobs) == set('CORE UX WEB BRIDGE MONEY DISPATCH NATIVE CHAT CLOSE SWAP JOIN'.split()), 'task set')
    require(data['capacity'] == 3, 'writer policy')
    aliases = data['paths']
    paths, ends, chains, ancestors = {}, {}, {}, {}
    graph = {k: set(v['needs']) for k, v in jobs.items()}
    require(all(s <= jobs.keys() for s in graph.values()), 'unknown dependency')
    for k in TopologicalSorter(graph).static_order():
        job = jobs[k]
        require(job['role'] == ('ux_designer' if k == 'UX' else 'developer'), 'role')
        require(job['lane'] in (1, 2, 3) and job['units'] > 0 and job['start'] >= 0, 'lane/window')
        ends[k] = job['start'] + job['units']
        require(all(ends[q] <= job['start'] for q in graph[k]), 'early start')
        chains[k] = job['units'] + max((chains[q] for q in graph[k]), default=0)
        ancestors[k] = graph[k].union(*(ancestors[q] for q in graph[k]))
        paths[k] = []
        for name in job['owns']:
            head, _, tail = name.partition('/')
            path = PurePosixPath(aliases[head[1:]] if head.startswith('$') else head, tail)
            require(not path.is_absolute() and path.parts[0] in ('api', 'runtime', 'web') and '..' not in path.parts, 'path')
            paths[k].append(path)
        require(paths[k], 'missing owner paths')
    require(ancestors['JOIN'] == jobs.keys() - {'JOIN'} and 'UX' in ancestors['WEB'], 'missing gate')
    for i, j in combinations(jobs, 2):
        for a in paths[i]:
            for b in paths[j]:
                require(a != b and a not in b.parents and b not in a.parents, 'path conflict')
    peak = 0
    for t in range(max(ends.values())):
        active = [k for k, j in jobs.items() if j['start'] <= t < ends[k]]
        if t == 0:
            require(set(active) == {'UX', 'BRIDGE', 'CORE'}, 'first wave')
        require(len(active) == len({jobs[k]['lane'] for k in active}) <= 3, 'oversubscription')
        peak = max(peak, len(active))
    return sum(j['units'] for j in jobs.values()), max(chains.values()), max(ends.values()), peak


def reject(fn, *args):
    try:
        fn(*args)
    except (ValidationError, CycleError, ValueError):
        return 1
    raise AssertionError('expected rejection')


def ownership_cases():
    # Synthetic admission only: rows are [executorOwner, binding, active external revision or 0].
    f = load('fixtures/ownership.json')
    def snapshot(ids, agents):
        rows = [agents[x] for x in ids]
        require(len(set(ids)) == len({r[1] for r in rows}) == 2, 'duplicate executor')
        require(all(r[0] == f['taskOwner'] or r[2] > 0 for r in rows), 'closed to new orders')
        return tuple((x, *agents[x]) for x in ids)
    agents = f['agents']
    cases = [snapshot(pair, agents) for pair in f['allowed']]
    require([(a[1], b[1]) for a, b in cases] == list(map(tuple, ['AA','AB','BA','BB','BC'])), 'owner combinations')
    failures = sum(reject(snapshot, pair, agents) for pair in f['rejected'])
    ids = f['allowed'][-1]
    external_only = {k: agents[k] for k in ids}
    require(snapshot(ids, external_only) == cases[-1], 'no owned agents required')
    def confirm(current):
        require(snapshot(ids, current) == cases[-1], 'stale plan')
    for change in (['C','bc1',0], ['C','bc1',3], ['C','new',1], ['C','bb1',1]):
        failures += reject(confirm, dict(external_only, c1=change))
    require(failures == 6, 'ownership negative cases')
    print('PASS synthetic owner combinations=5 incl. zero owned; rejections=6')


def policy_cases():
    # A small, isolated decision model, NOT a transaction or access-control test.
    cfg = load('fixtures/policy.json')
    trio = load('fixtures/campaign-trio.json')
    require(cfg['testOnly'] is True, 'test-only rates')
    require(closure(check(trio, True, cfg), ['questions']) == {'questions', 'merge'}, 'trio closure')
    n = reject(check, trio, True, dict(cfg, maxMembers=2))
    n += reject(check, trio, True, dict(cfg, maxParallel=1))

    def split(prices, rate):
        require(type(rate) is int and 0 <= rate < 10000, 'fee')
        require(all(re.fullmatch(r'[1-9][0-9]*', v) for v in prices.values()), 'quote')
        raw = {s: int(v) for s, v in prices.items()}
        gross = sum(raw.values())
        require(0 < gross < 2**63, 'overflow')
        fees = {s: v * rate // 10000 for s, v in raw.items()}
        net = {s: raw[s] - fees[s] for s in raw}
        require(sum(net.values()) + sum(fees.values()) == gross, 'conservation')
        return gross, sum(fees.values()), net

    prices = cfg['quotesWen']
    pair = {k: v for k,v in prices.items() if k != 'faq'}
    require(split(pair,cfg['feeBps']) == (160,7,{'copy':96,'story':57}), 'pair fees')
    gross, fee, net = split(prices,cfg['feeBps'])
    require((gross,fee,net) == (200,9,{'copy':96,'story':57,'faq':38}), 'trio fees')
    n += reject(split, prices, 10000) + reject(split, dict(prices, story='0'), 500)
    n += reject(split, dict(prices, story=str(2**63-1)), 500)

    def delegate(m):
        rows = trio['participants']
        require(len(rows) <= m['maxMembers'] and gross <= int(m['maxTotalWen']), 'limit')
        require({p['slot'] for p in rows} == prices.keys(), 'quote coverage')
        require(all(p['agentId'] in m['allowed'].get(p['slot'], []) for p in rows), 'scope')
        require([p['agentId'] for p in rows if p['role']=='LEAD'] == [m['lead']], 'lead')
    mandate = cfg['mandate']
    delegate(mandate)
    for change in ({'maxMembers':2},{'maxTotalWen':'199'},{'lead':'u2'},{'allowed':{}}):
        n += reject(delegate, dict(mandate, **change))

    def replace(r):
        require(all(r[x] for x in ('enabled','scopeOk','capacityOk','confirmedFailure')), 'not authorized')
        require(not any(r[x] for x in ('paused','inFlight','adopted')), 'unsafe to replace')
        require(r['grossWen'] == prices[r['slot']], 'reprice')
        require(r['alternate'] not in {x['agentId'] for x in trio['participants']}, 'duplicate')
    alt = cfg['replacement']
    replace(alt)
    for key in ['enabled','scopeOk','capacityOk','confirmedFailure','paused','inFlight','adopted']:
        n += reject(replace, dict(alt, **{key: not alt[key]}))
    for change in [{'grossWen':'58'}, {'grossWen':'60'}, {'alternate':'u1'}]:
        n += reject(replace, dict(alt, **change))
    require(n == 19, 'policy cases')
    print('PASS synthetic fee vectors=2 delegation + replacement + size; rejections=%d' % n)


def main():
    policy_cases()
    ownership_cases()
    notice, campaign, five = [load('fixtures/' + x + '.json') for x in ('notice', 'campaign', 'scale-five')]
    check(notice, True)
    graph = check(campaign, True)
    big = check(five)
    require(len(big) == 6 and len(five['participants']) == 5, 'scale fixture')
    require(closure(graph, ['shots']) == {'shots', 'merge'}, 'selective')
    require(closure(graph, ['merge']) == {'merge'}, 'final only')
    require(closure(graph, ['shots', 'social']) == set(graph), 'multi-target')
    require(closure(big, ['brand']) == {'brand', 'merge'}, 'scale closure')
    negatives = reject(check, five, True) + reject(closure, graph, ['retired'])
    for change in [
        lambda p, n: p.update(extra=True),
        lambda p, n: p['participants'][1].update(agentId='u1'),
        lambda p, n: p.update(template='unknown:1'),
        lambda p, n: p['sources'][0].update(byteLength=32769),
        lambda p, n: n['change'].update(sources=['base', 'change']),
        lambda p, n: n['merge'].update(slot='change'),
        lambda p, n: n['base'].update(kind='FINAL'),
        lambda p, n: n['base'].update(nodeId='merge'),
        lambda p, n: n['merge']['upstream'][0].update(port='missing'),
        lambda p, n: n['merge']['upstream'].pop(),
        lambda p, n: n['base'].update(upstream=[{'nodeId': 'merge', 'port': 'basis'}]),
        lambda p, n: n['change'].update(upstream=[{'nodeId': 'base', 'port': 'card'}]),
    ]:
        broken = deepcopy(notice)
        change(broken, index(broken['nodes'], 'nodeId'))
        negatives += reject(check, broken, True)
    deep = deepcopy(campaign)
    nodes = index(deep['nodes'], 'nodeId')
    prev = nodes['shots']
    for i in range(7):
        nxt = dict(prev, nodeId=f'x{i}', upstream=[{'nodeId':prev['nodeId'], 'port':'timeline'}])
        deep['nodes'].append(nxt)
        prev = nxt
    next(x for x in nodes['merge']['upstream'] if x['nodeId'] == 'shots')['nodeId'] = prev['nodeId']
    negatives += reject(check, deep)
    data = yaml.safe_load((ROOT / 'parallel-plan.yaml').read_text())
    stats = schedule(data)
    require(stats == (49, 19, 19, 3), 'schedule drift')
    for job, patch in [('CORE', {'needs':['JOIN']}), ('WEB', {'needs':[]}), ('BRIDGE', {'lane':1}),
                       ('CHAT', {'owns':['api/economy/sub']}), ('NATIVE', {'needs':['missing']})]:
        broken = deepcopy(data)
        index(broken['jobs'], 'id')[job].update(patch)
        negatives += reject(schedule, broken)
    meta = yaml.safe_load((ROOT / 'integration.yaml').read_text())
    pins = meta['pinned_revisions']
    modules = ('api', 'web', 'runtime')
    require(set(pins) == {'root_base_commit', *(m + '_commit' for m in modules)} and
            all(isinstance(x, str) and re.fullmatch('[0-9a-f]{40}', x) for x in pins.values()), 'bad pin')
    require(meta['status'] == 'isolated_candidate' and meta['acceptance']['status'] == 'not_released'
            and meta['acceptance']['all_scenarios_passed'] is False and meta['decisions']['production_fee_bps'] is None
            and set(meta['release']) == {'production','real_billing','paid_model','live_pilot'}
            and all(v is False for v in meta['release'].values()), 'unexpected release claim')
    require((ROOT / meta['acceptance']['evidence']).is_file(), 'missing verification report')
    repo = ROOT.parents[2]
    def git(folder, *args):
        return subprocess.check_output(['git','-C',str(folder),*args], text=True).strip()
    git(repo, 'merge-base','--is-ancestor',pins['root_base_commit'],'HEAD')
    for module in modules:
        pin = pins[module+'_commit']
        require(git(repo, 'ls-files','--stage','--',module) == f'160000 {pin} 0\t{module}', 'gitlink: '+module)
        require(git(repo / module,'rev-parse','HEAD') == pin, 'checkout: '+module)
    for doc in ROOT.glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)', doc.read_text()):
            target = (ROOT / link.split('#')[0]).resolve()
            require(ROOT in target.parents and target.is_file(), 'link: '+link)
    print('PASS plans=4 policy=3 offline=1 closures=5 rejected=%d' % negatives)
    print('PASS jobs=11 work=%dU critical=%dU planned=%dU peak_writers=%d' % stats)
    print('PASS base ancestor, 3 gitlinks/checkouts, no release, local links; not a deployment test')


if __name__ == '__main__':
    main()

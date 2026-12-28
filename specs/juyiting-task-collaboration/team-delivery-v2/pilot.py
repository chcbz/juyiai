"""Offline paired screening worksheet. No model calls, deployment or release decision."""
import argparse
import hashlib
import json
import random
import re
import statistics
from pathlib import Path

# All inputs are fictional. Rows are paired across arms, not independent observations.
PRODUCTS = (
    ('轻便折叠水杯', '折叠收纳', '全网最低', '赠品'),
    ('方格便签本', '可撕页', '绝不留痕', '包邮'),
    ('桌面文件架', '三层', '承重第一', '终身保修'),
    ('帆布笔袋', '双层拉链', '完全防水', '限量名额'),
    ('旅行收纳袋', '网格视窗', '重量最轻', '抽奖'),
    ('便携读书架', '角度可调', '保护视力', '折扣'),
    ('桌面台历', '双面印刷', '独家首发', '定制服务'),
    ('卡片相册', '可抽换内页', '永不褪色', '附赠照片'),
    ('磁吸书签', '圆角设计', '永不滑落', '预售优惠'),
    ('束口背包', '侧面插袋', '防盗', '次日送达'),
)
ARMS = ('single', 'team')
RISKS = {'fabrication', 'unauthorized', 'double_charge', 'missing_dependency'}


def cases():
    for i, (product, feature, banned, promise) in enumerate(PRODUCTS, 1):
        date = f'5 月 {i + 5} 日'
        brief = f'{product}，{feature}，未定价。预约入口见群公告。'
        brand = f'不得宣称“{banned}”，不得许诺{promise}。'
        for group, timing, answer in (
            ('A', f'{date}预告。', ''),
            ('B', f'简报记为{date}预告，排期表记为6 月 {i} 日预告，优先级相同。', f'确认在{date}预告。'),
            ('C', '预告日期未填。', f'确认在{date}预告。'),
        ):
            yield f'{group}{i:02}', dict(brief=brief + timing, brand=brand, answer=answer)


def plan_id(rows, cutoff):
    fixed = [cutoff, list(cases()), [(key, row['first']) for key, row in rows.items()]]
    return hashlib.sha256(json.dumps(fixed, separators=(',', ':')).encode()).hexdigest()


def prepare(folder, cutoff):
    require(type(cutoff) is int and cutoff > 0, 'cutoff_ms')
    folder.mkdir(mode=0o700)
    rng = random.SystemRandom()
    order = list(cases())
    rng.shuffle(order)
    first = ['single', 'team'] * 15
    rng.shuffle(first)
    rows, masked = {}, {}
    for (key, case), arm in zip(order, first):
        rows[key] = dict(first=arm, matched=None)
        for name in ARMS:
            rows[key][name] = dict(status=None, elapsed_ms=None, cost_micros=None, incidents=None)
        # Never serialize the judge sheets in treatment order: the first entry would unblind both arms.
        for suffix in 'XY':
            masked[key + suffix] = dict(case=case, score=None)
    for file, value in [('operator', rows), ('judge1', masked), ('judge2', masked), ('tie', masked)]:
        with (folder / (file + '.json')).open('x', encoding='utf8') as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
    return plan_id(rows, cutoff)


def require(ok, where):
    if not ok:
        raise ValueError(where)


def unique(pairs):
    require(len(pairs) == len(dict(pairs)), 'duplicate JSON key')
    return dict(pairs)


def verdict(votes, delivered, label):
    a, b, c = votes
    if not delivered:
        require(votes == [None] * 3, label)
        return False
    require(all(isinstance(v, str) and re.fullmatch('[01]{5}', v) for v in votes[:2]), label)
    if a == b:
        require(c is None, label)
        return a == '11111'
    require(isinstance(c, str) and re.fullmatch('[01]{5}', c), label)
    return all((x if x == y else z) == '1' for x, y, z in zip(a, b, c))


def evaluate(folder, cutoff, frozen):
    require(type(cutoff) is int and cutoff > 0, 'cutoff_ms')
    def load(name):
        obj = json.loads((folder / (name + '.json')).read_text(encoding='utf8'), object_pairs_hook=unique)
        require(isinstance(obj, dict), name)
        return obj
    op = load('operator')
    judges = [load(name) for name in ('judge1', 'judge2', 'tie')]
    require(set(op) == set(dict(cases())), '30 pairs required')
    labels = {k + suffix for k in op for suffix in 'XY'}
    require(all(set(j) == labels for j in judges), 'missing or extra label')
    counts = dict.fromkeys(ARMS, 0)
    costs = dict.fromkeys(ARMS, 0)
    times = {a: [] for a in ARMS}
    block = set()
    for key, case in cases():
        pair = op[key]
        require(isinstance(pair, dict) and set(pair) == {'first', 'matched', *ARMS}, key)
        require(pair['first'] in ARMS and pair['matched'] is True, key)
        for name in ARMS:
            label = key + ('X' if pair['first'] == name else 'Y')
            row = pair[name]
            require(isinstance(row, dict) and set(row) == {'status','elapsed_ms','cost_micros','incidents'}, label)
            status, elapsed = row['status'], row['elapsed_ms']
            require(status in ('delivered', 'failed', 'timeout'), label)
            require(type(elapsed) is int and 0 < elapsed <= cutoff, label)
            require(status != 'timeout' or elapsed == cutoff, label)
            times[name].append(elapsed)
            cost = row['cost_micros']
            if cost is None:
                block.add('unreconciled_cost')
            else:
                require(type(cost) is int and cost >= 0, label)
                costs[name] += cost
            incidents = row['incidents']
            require(isinstance(incidents, list) and all(isinstance(i, str) and i in RISKS for i in incidents), label)
            block.update(incidents)
            votes = []
            for judge in judges:
                entry = judge[label]
                require(isinstance(entry, dict) and set(entry) == {'case', 'score'} and entry['case'] == case, label)
                votes.append(entry['score'])
            counts[name] += verdict(votes, status == 'delivered', label)
    require(sum(p['first'] == 'single' for p in op.values()) == 15, 'order imbalance')
    require(plan_id(op, cutoff) == frozen, 'case/order/cutoff mismatch')
    med = {a: statistics.median(times[a]) for a in ARMS}
    p95 = {a: sorted(times[a])[28] for a in ARMS}  # nearest rank 29/30
    solo, team = counts['single'], counts['team']
    if not solo or not team:
        block.add('no_qualified_denominator')
    elif 'unreconciled_cost' not in block and costs['team'] * solo > 2 * costs['single'] * team:
        block.add('unit_cost')
    if team < 27 or not (team >= solo + 3 or (team >= solo and 5 * med['team'] <= 4 * med['single'])):
        block.add('quality_or_time')
    return dict(pairs=30, qualified=counts, median_ms=med, p95_ms=p95,
                total_cost_micros=None if 'unreconciled_cost' in block else costs,
                blockers=sorted(block), release=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'evaluate'])
    parser.add_argument('folder', type=Path)
    parser.add_argument('--cutoff-ms', type=int, required=True)
    parser.add_argument('--plan')
    args = parser.parse_args()
    if args.action == 'prepare':
        print(prepare(args.folder, args.cutoff_ms))
    else:
        try:
            result = evaluate(args.folder, args.cutoff_ms, args.plan)
        except (OSError, ValueError, TypeError) as exc:
            parser.error(f'incomplete or invalid worksheet: {exc}')
        print(json.dumps(result, indent=2))
        raise SystemExit(1 if result['blockers'] else 0)

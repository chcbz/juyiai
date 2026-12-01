#!/usr/bin/env python3
"""Show a single Juyi production case plan or render regression results offline."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


DEFAULT_CATALOG = Path(__file__).resolve().parents[2] / 'specs/juyiting-unified-experience/global-regression-cases.json'
FAILURES = {'行为不符', '依赖失败', '探针问题', '缺前置', '缺证据', '入口未启用'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def catalog(path):
    raw = path.read_bytes()
    doc = json.loads(raw.decode('utf-8'))
    ids = doc['executionSets']['FULL']['caseIds']
    cases = {c['id']: c for c in doc['cases']}
    require(len(cases) == len(doc['cases']), '用例目录 ID 重复')
    require(len(ids) > 0 and len(ids) == len(set(ids)) and set(ids) <= cases.keys(), 'FULL 清单无效')
    return ids, cases, doc.get('standalonePreparation', {}), hashlib.sha256(raw).hexdigest()


def standalone_case(case_id, ids, cases):
    require(case_id in ids, '单项必须是生产 FULL 清单中的 ID：' + case_id)
    case = cases[case_id]
    require(case.get('depends_on') == [], '单项须明确不依赖其他用例：' + case_id)
    return case


def plan(path, case_id):
    ids, cases, preparation, digest = catalog(path)
    case = standalone_case(case_id, ids, cases)
    fields = ('id', 'title', 'fixture_preconditions', 'steps', 'expected', 'verification_mode', 'risks', 'availability')
    return {'catalogSha256': digest, **{field: case[field] for field in fields},
            'standalonePreparation': preparation.get(case_id),
            'cleanup': case.get('cleanup', []),
            'evidence_requirements': case.get('evidence_requirements', [])}


def evidence_files(root, names):
    require(isinstance(names, list) and bool(names), '每条记录都须引用本轮证据')
    for name in names:
        relative = Path(name)
        require(not relative.is_absolute() and '..' not in relative.parts, '证据必须是批次内相对路径')
        path = (root / relative).resolve()
        require(root in path.parents and path.is_file() and path.stat().st_size > 0, '证据缺失或越界：' + name)


def render(path, run_path, case_id=None):
    ids, definitions, _, digest = catalog(path)
    if case_id is not None:
        standalone_case(case_id, ids, definitions)
        ids = [case_id]
    root = run_path.resolve().parent
    run = json.loads(run_path.read_text(encoding='utf-8'))
    require(run['catalogSha256'] == digest, '结果与固定清单 SHA 不匹配')
    require(isinstance(run['scope'], str) and run['scope'].strip(), '须说明本轮范围及线上版本')
    cases = run['cases']
    require([c['id'] for c in cases] == ids, '单项结果必须恰好包含 ' + case_id if case_id is not None else
            '结果必须按 FULL 顺序逐项覆盖，不得漏项、重复或混入专项')
    evidence_files(root, run['closingEvidence'])
    counts, failures = Counter(), Counter()
    table = []
    for case in cases:
        cid, result, kind = case['id'], case['result'], case.get('failureKind')
        require(result in {'成功', '失败'}, cid + ' 结果仅允许成功或失败')
        require((result == '成功' and kind is None) or (result == '失败' and kind in FAILURES), cid + ' 失败原因分类无效')
        require(isinstance(case['finding'], str) and case['finding'].strip(), cid + ' 必须记录实际观察或未执行原因')
        evidence_files(root, case['evidence'])
        counts[result] += 1
        if kind:
            failures[kind] += 1
        cells = [cid, definitions[cid]['title'], result, kind or '—', case['finding'], '；'.join(case['evidence'])]
        table.append('| ' + ' | '.join(str(c).replace('|', '\\|').replace('\n', ' ') for c in cells) + ' |')
    return '\n'.join([
        '# 聚义厅生产单项回归报告' if case_id is not None else '# 聚义厅生产 FULL 回归报告', '', run['scope'], '',
        '合计 **{} 项：成功 {}，失败 {}**。'.format(len(ids), counts['成功'], counts['失败']),
        '失败归因：' + ('；'.join('{} {}'.format(k, v) for k, v in sorted(failures.items())) or '无') + '。',
        '失败可表示未取得验收证据，不等于已确认产品缺陷；未执行的具体断言见逐项说明。', '',
        '固定清单 SHA-256：`' + digest + '`', '',
        '收尾证据：' + '；'.join(run['closingEvidence']), '',
        '| 用例 | 名称 | 结果 | 失败分类 | 观察与原因 | 本轮证据 |',
        '| --- | --- | --- | --- | --- | --- |', *table, '',
    ])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('results', nargs='?', type=Path, help='batch-local results JSON')
    cli.add_argument('--case', help='production FULL case ID (no results: print the standalone plan)')
    cli.add_argument('--catalog', type=Path, default=DEFAULT_CATALOG)
    args = cli.parse_args()
    try:
        if args.results is not None:
            print(render(args.catalog, args.results, args.case), end='')
        elif args.case is not None:
            print(json.dumps(plan(args.catalog, args.case), ensure_ascii=False, indent=2))
        else:
            cli.error('provide results or --case')
    except (OSError, ValueError, TypeError, KeyError) as exc:
        cli.exit(2, '回归未收口：{}\n'.format(exc))


if __name__ == '__main__':
    main()

"""Count tagged H5 document requests from the kit main log, not Mini Program searches or SPA events."""
import argparse
import collections
import datetime
import re
from urllib.parse import parse_qs, urlsplit

ENTRY = re.compile(r'^kit\.chaoyoufan\.cn (\S+) .*?\[([^:]+):.*?\] [\d.]+ "GET (\S+) HTTP/[\d.]+" (?:200|304) \d+ "([^"]+)"')
BOT = re.compile(r'bot|crawler|spider|health|preview|headless|JuyiAudit|curl/|wget/', re.I)


def count(lines, day, campaign):
    visits = collections.Counter()
    visitors = collections.defaultdict(set)
    for line in lines:
        match = ENTRY.match(line)
        if not match:
            continue
        addr, date, target, agent = match.groups()
        if date != day.strftime('%d/%b/%Y') or BOT.search(agent):
            continue
        if not target.startswith('/quick-tools/'):
            continue
        url = urlsplit(target)
        if not re.fullmatch(r'/quick-tools/t_[A-Za-z0-9_-]{22}', url.path):
            continue
        query = parse_qs(url.query, keep_blank_values=True)
        if query.get('utm_campaign') != [campaign]:
            continue
        sources = query.get('utm_source', [])
        if len(sources) != 1 or sources[0] not in ('xiaohongshu', 'douyin', 'bilibili', 'channels', 'wechat'):
            continue
        key = sources[0], url.path.split('/')[-1]
        visits[key] += 1
        visitors[key].add((addr, agent))
    return [(s, code, visits[s, code], len(visitors[s, code])) for s, code in sorted(visits)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('day', type=datetime.date.fromisoformat)
    parser.add_argument('campaign')
    parser.add_argument('--log', default='/home/isp/logs/access/kit.chaoyoufan.cn.log')
    args = parser.parse_args()
    with open(args.log, errors='replace') as log:
        print('channel tool PV estimated_UV')
        for row in count(log, args.day, args.campaign):
            print(*row)

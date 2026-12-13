from datetime import date
import unittest
from channel_visits import count


class Visits(unittest.TestCase):
    def test_daily_channel_scope_and_dedupe(self):
        tool = 't_' + 'a' * 22
        line = ('kit.chaoyoufan.cn 192.0.2.4 - - - [13/Dec/2026:17:50:32 +0800] 0.001 '
                f'"GET /quick-tools/{tool}?utm_source=wechat&utm_campaign=demo HTTP/2.0" 200 2012 "Mobile"')
        rows = [line, line, line.replace('Mobile', 'Browser'), line.replace('Mobile', 'JuyiAudit/1.0'),
                line.replace('demo', 'other'), line.replace('200 ', '404 '), line.replace('13/Dec', '12/Dec'),
                line.replace('wechat', 'wechat&utm_source=wechat'), line.replace('wechat', 'douyin')]
        self.assertEqual(count(rows, date(2026, 12, 13), 'demo'), [('douyin', tool, 1, 1), ('wechat', tool, 3, 2)])

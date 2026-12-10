from pathlib import Path
import unittest
from xml.etree import ElementTree

from tool_pages import ORIGIN, page

SHELL = (Path(__file__).resolve().parents[2] / 'web/index.html').read_text(encoding='utf-8')
LISTED = 't_' + 'a' * 22
UNLISTED = 't_' + 'b' * 22
MISSING = 't_' + 'c' * 22


class Tools:
    rows = {LISTED: '图片转 PDF & <图片>'}
    docs = {LISTED: {'title': rows[LISTED], 'description': '合并多张照片 → PDF。<script>test</script>',
                     'files': {'index.html': 'AGENT_PAYLOAD'}},
            UNLISTED: {'title': 'DIRECT_ONLY', 'description': 'UNLISTED_DESCRIPTION'}}

    def catalog(self):
        return self.rows

    def get(self, code):
        return self.docs.get(code)


class ToolPagesTest(unittest.TestCase):
    def setUp(self):
        self.tools = Tools()

    def render(self, path, status=200):
        actual, kind, result = page(path, SHELL, self.tools)
        self.assertEqual(actual, status)
        self.assertEqual(kind, 'text/html')
        return result.decode()

    def test_homepage_has_a_static_path_to_tools_without_api_or_shell_changes(self):
        status, kind, payload = page('/', SHELL, None)
        self.assertEqual((status, kind), (200, 'text/html'))
        html = payload.decode()
        before, fallback = html.split('<noscript>')
        noscript, ending = fallback.split('</noscript>')
        self.assertIn('<a href="/quick-tools">', noscript)
        self.assertIn('<div id="app"></div>', ending)
        self.assertEqual(before + ending, SHELL)
        self.assertNotIn('<noscript>', self.render('/quick-tools'))

    def test_catalog_links_and_canonical(self):
        html = self.render('/quick-tools/')
        self.assertIn('<h1>顺手小工具</h1>', html)
        self.assertIn(f'<a href="/quick-tools/{LISTED}">图片转 PDF &amp; &lt;图片&gt;</a>', html)
        self.assertIn(f'rel="canonical" href="{ORIGIN}/quick-tools"', html)
        self.assertEqual(html.count('rel="canonical"'), 1)
        self.assertNotIn(UNLISTED, html)

    def test_tool_is_crawlable_and_keeps_client_bootstrap(self):
        html = self.render('/quick-tools/' + LISTED)
        self.assertIn('<h1>图片转 PDF &amp; &lt;图片&gt;</h1>', html)
        self.assertIn('合并多张照片 → PDF。&lt;script&gt;test&lt;/script&gt;', html)
        self.assertIn(f'rel="canonical" href="{ORIGIN}/quick-tools/{LISTED}"', html)
        self.assertIn('<script type="module" src="/src/main.js"></script>', html)
        self.assertNotIn('<script>test</script>', html)
        self.assertNotIn('AGENT_PAYLOAD', html)
        self.assertEqual(html.count('<title>'), 1)
        self.assertEqual(html.count('name="description"'), 1)

    def test_unlisted_and_missing_status(self):
        for code, status in [(UNLISTED, 200), (MISSING, 404)]:
            html = self.render('/quick-tools/' + code, status)
            self.assertIn('noindex,follow', html)
            self.assertNotIn('canonical', html)
            self.assertNotIn('DIRECT_ONLY', html)
            self.assertNotIn('UNLISTED_DESCRIPTION', html)

    def test_sitemap_updates_with_visibility(self):
        _, kind, payload = page('/sitemap.xml', '', self.tools)
        self.assertEqual(kind, 'application/xml')
        self.assertEqual([x.text for x in ElementTree.fromstring(payload).findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')],
                         [ORIGIN + '/', ORIGIN + '/quick-tools', ORIGIN + '/quick-tools/' + LISTED])
        self.tools.rows = {UNLISTED: 'New publication'}
        _, _, updated = page('/sitemap.xml', '', self.tools)
        self.assertNotIn(LISTED.encode(), updated)
        self.assertIn(UNLISTED.encode(), updated)
        self.assertIn('noindex,follow', self.render('/quick-tools/' + LISTED))

    def test_failed_catalog_does_not_become_empty(self):
        def fail():
            raise OSError('unavailable')
        self.tools.catalog = fail
        for path in ['/sitemap.xml', '/quick-tools', '/quick-tools/' + LISTED]:
            with self.assertRaises(OSError):
                page(path, SHELL, self.tools)


if __name__ == '__main__':
    unittest.main()

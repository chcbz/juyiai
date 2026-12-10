"""Render the public tool entry points using the installed Vue shell and public API."""
import argparse
import json
import re
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from socketserver import ThreadingMixIn
from threading import BoundedSemaphore
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree as XML

CODE = r't_[A-Za-z0-9_-]{22}'
DETAIL = re.compile(r'/quick-tools/(' + CODE + r')/?\Z')
DIRECTORY = '/quick-tools'
ORIGIN = 'https://kit.chaoyoufan.cn'
BASE_TITLE = '顺手小工具｜聚义'
BASE_DESCRIPTION = '在手机或电脑上使用聚义的在线工具，处理图片和 PDF，或玩一局益智小游戏。'
HEAD = re.compile(r'<title>[^<]*</title>|<meta (?:name="(?:description|robots|twitter:(?:title|description|image:alt))"|property="og:(?:title|description|url|image:alt)")[^>]*>|<link rel="canonical"[^>]*>')
APP = '<div id="app"></div>'
HOME_FALLBACK = ('<noscript><main><h1>聚义 AI 协作工作台</h1>'
                 '<p>使用在线工具处理图片、PDF，或玩益智小游戏。</p>'
                 '<p><a href="/quick-tools">查看顺手小工具</a></p></main></noscript>')


class PublicTools:
    def __init__(self, base):
        self.base = base.rstrip('/') + '/agent/public-tools'

    def get(self, code=None):
        url = self.base + ('/' + code if code else '')
        try:
            with urlopen(Request(url, headers={'Accept': 'application/json'}), timeout=2) as response:
                body = response.read(5 * 1024 * 1024 + 1)
        except HTTPError as exc:
            if code and exc.code == 404:
                return None
            raise
        reply = json.loads(body)
        if reply.get('protocolVersion') != 1 or reply.get('code') != 'E0' or len(body) > 5 * 1024 * 1024:
            raise ValueError('Invalid public-tool response')
        return reply['data']

    def catalog(self):
        rows = self.get()
        if not isinstance(rows, list):
            raise ValueError('Invalid public catalog')
        return {row['code']: row['title'] for row in rows if re.fullmatch(CODE, row['code'])}


def render(shell, title, description, body, canonical=None):
    if shell.count(APP) != 1 or shell.count('</head>') != 1:
        raise ValueError('Unsupported Vue shell')
    title, description = escape(title), escape(description)
    tags = [f'<title>{title}</title>', f'<meta name="description" content="{description}">',
            f'<meta name="robots" content="{"index,follow" if canonical else "noindex,follow"}">']
    if canonical:
        url = escape(ORIGIN + canonical)
        tags += [f'<link rel="canonical" href="{url}">', f'<meta property="og:url" content="{url}">']
    for prefix, attr in [('og', 'property'), ('twitter', 'name')]:
        tags += [f'<meta {attr}="{prefix}:title" content="{title}">',
                 f'<meta {attr}="{prefix}:description" content="{description}">']
    return HEAD.sub('', shell).replace('</head>', '\n'.join(tags) + '\n</head>', 1).replace(
        APP, '<div id="app">' + body + '</div>', 1)


def sitemap(catalog):
    root = XML.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for path in ['/', DIRECTORY] + [DIRECTORY + '/' + code for code in sorted(catalog)]:
        XML.SubElement(XML.SubElement(root, 'url'), 'loc').text = ORIGIN + path
    return b'<?xml version="1.0" encoding="UTF-8"?>\n' + XML.tostring(root, encoding='utf-8')


def page(path, shell, api):
    """One response for real users and crawlers; Vue mounts in the same shell."""
    if path == '/':
        if shell.count(APP) != 1:
            raise ValueError('Unsupported Vue shell')
        return 200, 'text/html', shell.replace(APP, HOME_FALLBACK + APP, 1).encode()
    if path == '/sitemap.xml':
        return 200, 'application/xml', sitemap(api.catalog())
    if path.rstrip('/') == DIRECTORY:
        items = ''.join(f'<li><a href="{DIRECTORY}/{code}">{escape(title)}</a></li>'
                        for code, title in api.catalog().items())
        body = '<main><h1>顺手小工具</h1><p>' + BASE_DESCRIPTION + '</p>'
        body += '<ul>' + items + '</ul>' if items else '<p>暂无公开工具。</p>'
        body += '<p><a href="/">聚义首页</a></p></main>'
        return 200, 'text/html', render(shell, BASE_TITLE, BASE_DESCRIPTION, body, DIRECTORY).encode()
    detail = DETAIL.fullmatch(path)
    if not detail:
        return 404, 'text/plain', b'Not found'
    code = detail.group(1)
    doc = api.get(code)
    back = '<p><a href="/quick-tools">查看其他工具</a></p></main>'
    if doc is None:
        text = '工具不存在或已下架。'
        return 404, 'text/html', render(shell, '工具不可用｜聚义', text, '<main><h1>' + text + '</h1>' + back).encode()
    if code not in api.catalog():
        # Keep direct-link behavior but do not promote the unlisted metadata.
        return 200, 'text/html', render(shell, '聚义工具', '', '<main><p>请启用 JavaScript 使用工具。</p>' + back).encode()
    title, description = doc['title'], doc['description']
    body = '<main><h1>' + escape(title) + '</h1><p>' + escape(description) + '</p>' + back
    return 200, 'text/html', render(shell, title + '｜聚义', description, body, DIRECTORY + '/' + code).encode()


class Handler(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = urlsplit(self.path).path
        if not self.server.slots.acquire(blocking=False):
            self.reply(503, 'text/plain', b'Temporarily unavailable')
            return
        try:
            shell = '' if path == '/sitemap.xml' else self.server.shell.read_text(encoding='utf-8')
            result = page(path, shell, self.server.api)
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            # Do not advertise an empty sitemap or mark existing tools missing during an outage.
            result = (503, 'text/plain', b'Temporarily unavailable')
        finally:
            self.server.slots.release()
        self.reply(*result)

    def reply(self, status, content_type, body):
        self.send_response(status)
        self.send_header('Content-Type', content_type + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        if status == 503:
            self.send_header('Retry-After', '60')
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def log_message(self, *_):
        # The edge has the access log; don't duplicate share query strings.
        pass


class Server(ThreadingMixIn, HTTPServer):
    daemon_threads = True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=18763)
    parser.add_argument('--shell', type=Path, required=True)
    parser.add_argument('--api', default='http://127.0.0.1:10018')
    config = parser.parse_args()
    with Server(('127.0.0.1', config.port), Handler) as server:
        server.shell = config.shell
        server.api = PublicTools(config.api)
        server.slots = BoundedSemaphore(12)
        server.serve_forever()


if __name__ == '__main__':
    main()

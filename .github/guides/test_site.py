"""Offline checks for the public website. No installer or device commands run."""
import base64
import hashlib
from html.parser import HTMLParser
import json
import re
import unittest
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

from build import PAGES, ROOT, SCREENS, URL
from content import inline, section
from releases import select


class Links(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.ids = []
        self.urls = []
        self.current = []
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if 'id' in attr:
            self.ids.append(attr['id'])
        for key in ['href', 'src']:
            if key in attr:
                self.urls.append(attr[key])
        if tag == 'a' and attr.get('aria-current') == 'page':
            self.current.append(attr['href'])


class Site(unittest.TestCase):
    pages = {slug: (ROOT / slug / 'index.html').read_text() for slug in ['', *PAGES]}

    def test_navigation_and_metadata(self):
        sitemap = ElementTree.parse(ROOT / 'sitemap.xml')
        locations = [node.text for node in sitemap.findall('.//{*}loc')]
        self.assertCountEqual(locations, [URL] + [URL + slug + '/' for slug in PAGES])
        parsed = {slug: Links(page) for slug, page in self.pages.items()}
        for slug, page in self.pages.items():
            path = f'/{slug}/' if slug else '/'
            with self.subTest(page=path):
                links = parsed[slug]
                self.assertEqual(links.current, [path])
                self.assertEqual(len(set(links.ids)), len(links.ids))
                self.assertIn(f'rel="canonical" href="{URL.rstrip("/")}{path}"', page)
                self.assertEqual(page.count('<h1>'), 1)
                self.assertNotIn('{{', page)
                for schema in re.findall(r'<script type="application/ld\+json".*?>(.*?)</script>', page, re.S):
                    self.assertIn('@context', json.loads(schema))
                for raw in links.urls:
                    link = urlsplit(urljoin(path, raw))
                    if link.netloc:
                        continue
                    if link.path.endswith('/'):
                        target = parsed[link.path.strip('/')]
                        if link.fragment:
                            self.assertIn(link.fragment, target.ids, raw)
                    else:
                        self.assertTrue((ROOT / link.path.lstrip('/')).is_file(), raw)
                script = re.search('<script>(.*?)</script>', page)[1]
                digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
                self.assertIn('sha256-' + digest, (ROOT / '_headers').read_text())

    def test_copy_buttons(self):
        def commands(slug):
            return re.findall(r'<div class="command">\s*<code[^>]*>([^<]*)</code>', self.pages[slug])
        install, = commands('')
        self.assertIn(install, (ROOT / 'INSTALL.md').read_text())
        self.assertIn(install, (ROOT / 'README.md').read_text())
        self.assertEqual(commands('install'), [install, 'sudo poweracorn -up'])
        self.assertEqual(commands('updates'), ['sudo poweracorn -up'])
        self.assertEqual(commands('troubleshooting'), ['sudo poweracorn reset-password'])

    def test_manual_reference(self):
        source = '## Setup\nSave your work.\n\n<details>Reference</details>'
        self.assertEqual(section(source, 'Setup', 'manual', None), '<p>Save your work.</p>')
        for invalid in [source + '\nMore steps', source + '<details>Extra</details>',
                        source.removesuffix('</details>'), '## Setup\n<details>Only details</details>']:
            with self.assertRaises(ValueError):
                section(invalid, 'Setup', 'manual', None)
        for slug in PAGES:
            self.assertNotIn('Technical details', self.pages[slug])
        self.assertIn('Words used here', self.pages['ssh'])

    def test_screenshot_themes(self):
        # Desktop and phone crops use the same pixel coordinates in both themes.
        for name, *_ in SCREENS.values():
            with self.subTest(image=name):
                def dimensions(suffix):
                    with (ROOT / 'screenshots' / f'{name}{suffix}.png').open('rb') as png:
                        self.assertEqual(png.read(8), b'\x89PNG\r\n\x1a\n')
                        png.seek(16)
                        return png.read(8)
                self.assertEqual(dimensions(''), dimensions('-dark'))

    def test_static_notes(self):
        for slug in ['', 'releases']:
            page = self.pages[slug].split('<!-- published builds -->')[1].split('<!-- end builds -->')[0]
            self.assertIn('<details open>', page)
            self.assertGreaterEqual(page.count('/releases/tag/'), 1)
            self.assertLessEqual(page.count('/releases/tag/'), 5)
        self.assertNotIn('<img', inline('<img src=x> [test](javascript:bad)'))
        self.assertNotIn('href=', inline('[test](javascript:bad)'))

    def test_release_selection(self):
        base = dict(draft=False, published_at='2026-01-01T10:00:00Z', body='First line')
        betas = [dict(base, tag_name=f'v0.1.0-preview.{i}', id=i) for i in range(1, 8)]
        self.assertEqual([e['tag'] for e in select(betas)], [r['tag_name'] for r in list(reversed(betas))[:5]])
        stable = dict(base, tag_name='v1.0.0', id=10)
        rows = select(betas + [stable, dict(stable, draft=True), dict(stable, tag_name='bad')])
        self.assertEqual([e['tag'] for e in rows], ['v1.0.0'])


if __name__ == '__main__':
    unittest.main()

"""Generate static guides and the sitemap. Requires only Python 3.9+."""
import argparse
from html import escape
import json
from pathlib import Path
import re
import struct
from string import Template
from textwrap import dedent, indent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
URL = 'https://poweracorn.justasquirrelinaround.com/'
REPO = 'https://github.com/JustASquirrelinAround/PowerAcorn'
HOME = (ROOT / 'index.html').read_text()
# Slug, navigation label, title, search description and opening paragraph.
PAGES = {
    'install': (
        'Install', 'Install PowerAcorn on Linux',
        'Set up a USB UPS or use an existing Network UPS Tools configuration. Connect devices over SSH and update PowerAcorn from the terminal.',
        'Run one command on the computer connected to your UPS. You can finish setup from a phone or laptop on the same network.'),
    'compatibility': (
        'Compatibility', 'Which devices work with PowerAcorn?',
        'Check UPS support in Network UPS Tools, see which Linux distributions have been tested and find SSH setup instructions for a NAS, Windows PC or Mac.',
        'Start with the model number on your UPS. Then check the Linux computer that will monitor it and the devices you want to shut down.'),
    'releases': (
        'Releases', 'PowerAcorn release notes',
        'Read PowerAcorn release notes, compare beta and stable updates and find out how to update your Linux server.',
        'Open a build to see what changed. You can check your installed version under Settings → About in PowerAcorn.'),
}


def between(start, end):
    """Reuse the homepage markup so the commands, gallery and header stay in sync."""
    first = HOME.index(start)
    return HOME[first:HOME.index(end, first)]


def command(text=None):
    markup = between('        <div class="command">', '        <p class="release"')
    markup = dedent(markup)
    if text:
        markup = re.sub(r'<code>.*?</code>', f'<code>{escape(text)}</code>', markup)
    return '<div>\n' + indent(markup, '  ') + '  <div role="status" class="message"></div>\n</div>'


def screenshot(name):
    path = f'screenshots/{name}.png'
    alt = re.search(f'href="{re.escape(path)}" data-alt="([^"]+)"', HOME)[1]
    with (ROOT / path).open('rb') as png:
        png.seek(16)  # The first eight bytes in the PNG header chunk.
        width, height = struct.unpack('>II', png.read(8))
    return (f'<a class="guide-screen" href="/{path}">\n'
            f'  <img src="/{path}" width="{width}" height="{height}" loading="lazy" alt="{alt}">\n</a>')


def guide_body(slug):
    notes = between('    <section class="wrap faq releases"', '    <section class="wrap faq" id="faq"')
    notes = notes.replace('Release notes</h2>', 'Build history</h2>')
    notes = re.sub(r' +<a class="release-guide".*?\n', '', notes)
    parts = dict(
        repo=REPO, manual=REPO + '/blob/main/INSTALL.md', notes=dedent(notes).strip(),
        install=command(),
        update=command('sudo poweracorn -up'),
        distros=dedent(between('        <table class="distros">', '        <p class="note">')).strip(),
        checklist=screenshot('setup-checklist'), devices=screenshot('device-shutdown'))
    source = (HERE / f'{slug}.html').read_text()
    # Keep multiline blocks aligned with the rest of the fragment.
    for name, value in parts.items():
        if '\n' in value and f'  ${name}' in source:
            parts[name] = indent(value, '  ').lstrip()
    body = Template(source).substitute(parts).strip()
    if slug == 'releases':
        return body
    headings = re.findall(r'<section id="([^"]+)">\s*<h2>([^<]+)</h2>', body)
    links = '\n'.join(f'    <li><a href="#{anchor}">{title}</a></li>' for anchor, title in headings)
    return f"""<div class="wrap faq guide-copy">
  <ol class="contents" aria-label="On this page">
{links}
  </ol>
  <div>
{indent(body, '    ')}
  </div>
</div>"""


def render(slug):
    label, title, description, intro = PAGES[slug]
    url = URL + slug + '/'
    breadcrumb = {
        '@context': 'https://schema.org', '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'PowerAcorn', 'item': URL},
            {'@type': 'ListItem', 'position': 2, 'name': label, 'item': url},
        ],
    }
    assets = between('  <meta name="theme-color"', '  <script src="site/page.js')
    if slug == 'releases':
        assets += between('  <script src="site/releases.js', '  <script type="application/ld+json"')
    header = between('  <svg xmlns=', '      <nav aria-label="Main">').replace('href="./"', 'href="/"')
    header = header.replace('href="#releases"', 'href="/releases/"')
    nav = ['        <a href="/">Home</a>']
    for key, (name, *_) in PAGES.items():
        current = ' aria-current="page"' if key == slug else ''
        nav.append(f'        <a href="/{key}/"{current}>{name}</a>')
    template = Template((HERE / 'layout.html').read_text())
    return template.substitute(
        title=escape(title), description=escape(description), intro=escape(intro), label=label,
        url=url, share=between('  <meta property="og:image"', '  <meta name="theme-color"').rstrip(),
        assets=assets.replace('"site/', '"/site/').rstrip(),
        breadcrumb=indent(json.dumps(breadcrumb, indent=2), '  '),
        header=header.rstrip(), links='\n'.join(nav),
        controls=between('      </nav>', '  <main id="main">').rstrip(),
        body=indent(guide_body(slug), '    '), footer=HOME[HOME.index('  <footer>'):].rstrip())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='report stale output without writing')
    args = parser.parse_args()
    files = {f'{slug}/index.html': render(slug) for slug in PAGES}
    locations = [URL] + [f'{URL}{slug}/' for slug in PAGES]
    files['sitemap.xml'] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                            + ''.join(f'  <url><loc>{loc}</loc></url>\n' for loc in locations)
                            + '</urlset>\n')
    for name, content in files.items():
        path = ROOT / name
        if args.check:
            if not path.exists() or path.read_text() != content:
                raise SystemExit(f'{name} is stale. Run python3 .github/guides/build.py')
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_text(content)


if __name__ == '__main__':
    main()

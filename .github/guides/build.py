"""Generate static guides and the sitemap. Requires only Python 3.9+."""
import argparse
from datetime import date, datetime, timezone
import hashlib
from html import escape
import json
from pathlib import Path
import re
import struct
from string import Template
from textwrap import dedent, indent

import content
import releases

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
    'ssh': (
        'SSH shutdown', 'Set up shutdown over SSH',
        'Set up automatic UPS shutdown for Synology NAS, UniFi consoles, Linux, Windows and Mac. Check SSH access and test a shutdown on your local network.',
        'Start with the device you want to protect. You’ll need its network address and a login that can shut it down.'),
    'shutdown-timing': (
        'Shutdown timing', 'When should each device shut down?',
        'Set UPS battery and runtime limits for a NAS and router. Check the low battery warning, CyberPower outlet delays and shutdown history in PowerAcorn.',
        'Start with the settings PowerAcorn suggests. It uses the limits your UPS reports when they’re available.'),
    'power-recovery': (
        'Power recovery', 'Automatic power recovery',
        'Learn when PowerAcorn can ask NUT to cycle UPS power after an outage, how long it waits and what to check before enabling automatic power recovery.',
        'Automatic power recovery can restart equipment that stayed off after a short outage. It only works with some UPS models. Without it, you may need to turn devices back on yourself.'),
    'troubleshooting': (
        'Troubleshooting', 'Troubleshoot PowerAcorn',
        'Fix common PowerAcorn installation, USB and SSH problems, reset a dashboard password and check which devices came back online after an outage.',
        'Start with what you see on the dashboard. If the page won’t open, check the address the installer printed.'),
    'updates': (
        'Backups and updates', 'Back up and update PowerAcorn',
        'Save your PowerAcorn settings, back up NUT separately, choose stable or beta releases and update your Linux server from the terminal.',
        'Check the release notes on the dashboard, then run the update on your server while utility power is steady.'),
    'security': (
        'Security', 'PowerAcorn security',
        'Learn how PowerAcorn identifies devices, encrypts passwords and protects shutdown settings. Find out what leaves your server and how to report a problem.',
        'PowerAcorn is designed for a private network. Anyone who can reach your dashboard can see UPS readings unless you require a login.'),
    'releases': (
        'Releases', 'PowerAcorn release notes',
        'Read PowerAcorn release notes, compare beta and stable updates and find out how to update your Linux server.',
        'Open a build to see what changed. You can check your installed version under Settings → About in PowerAcorn.'),
}


TITLES = {
    'compatibility': 'PowerAcorn Compatibility – UPS Models, Linux and SSH Devices',
    'ssh': 'UPS Shutdown over SSH – Synology, UniFi, Linux, Windows and Mac',
    'shutdown-timing': 'UPS Shutdown Timing and Low Battery Limits – PowerAcorn',
    'power-recovery': 'Automatic UPS Power Recovery with NUT – PowerAcorn',
}


def manual_section(match):
    document, heading = match.groups()
    path = ROOT / f'{document}.md'
    body = content.section(path.read_text(), heading, f'{REPO}/blob/main/{path.name}', command)
    if heading == 'Add a device over SSH':
        for anchor, local in [('synology-nas', 'synology'), ('unifi-os-console', 'unifi'),
                              ('linux-computer', 'linux'), ('windows-10-or-11', 'windows'), ('macos', 'mac')]:
            body = body.replace(f'{REPO}/blob/main/INSTALL.md#{anchor}', f'#{local}')
    return indent(body, '  ').lstrip()


def between(start, end):
    """Reuse the homepage markup so the commands, gallery and header stay in sync."""
    first = HOME.index(start)
    return HOME[first:HOME.index(end, first)]


def command(text=None):
    markup = between('        <div class="command">', '        <p class="release"')
    markup = dedent(markup)
    if text:
        markup, count = re.subn(r'<code[^>]*>.*?</code>', lambda _: f'<code>{escape(text)}</code>', markup)
        if count != 1:
            raise ValueError("The shared command box must contain one code element")
    return '<div>\n' + indent(markup, '  ') + '  <div role="status" class="message"></div>\n</div>'


# Source-pixel rectangles (left, top, width, height). A phone focuses on
# the relevant controls or columns. The link always opens the original PNG.
SCREENS = {
    'devices': ('device-shutdown', 'NAS connection test and preview controls',
                (264, 296, 976, 170), (264, 296, 388, 170)),
    'switch': ('device-shutdown', 'Automatic shutdown enabled for the NAS',
               (264, 296, 976, 170), (650, 296, 590, 108)),
    'checklist': ('setup-checklist', 'UPS connection and setup checklist',
                  (262, 218, 980, 306), (262, 218, 408, 306)),
    'timing': ('outage-timing', 'Shutdown results for a desktop, NAS and router',
               (230, 224, 822, 406), (238, 358, 394, 266)),
    'events': ('history-events', 'Power restored and low battery events',
               (264, 322, 976, 224), (508, 322, 450, 224)),
    'shutdowns': ('history-shutdowns', 'An unconfirmed shutdown and an accepted command',
                  (264, 324, 976, 346), (636, 324, 430, 346)),
}


def screenshot(key):
    name, alt, wide, narrow = SCREENS[key]
    path = f'screenshots/{name}.png'
    with (ROOT / path).open('rb') as png:
        png.seek(16)
        width, height = struct.unpack('>II', png.read(8))
    style = [f'--source:{width}']
    for prefix, rect in [('', wide), ('phone-', narrow)]:
        x, y, w, h = rect
        if min(x, y) < 0 or min(w, h) <= 0 or x + w > width or y + h > height:
            raise ValueError(f'Check the guide crop for {name}')
        style.extend(f'--{prefix}{prop}:{value}' for prop, value in zip('xywh', rect))
    return (f'<a class="guide-screen" href="/{path}">\n'
            f'  <span class="screen-crop" style="{";".join(style)}">\n'
            f'    <img src="/{path}" width="{width}" height="{height}" loading="lazy" alt="{escape(alt)}">\n'
            '  </span>\n'
            '  <span class="screen-link"><svg aria-hidden="true"><use href="#expand"/></svg>View full screenshot</span>\n'
            '</a>')


def guide_body(slug):
    notes = between('    <section class="wrap faq releases"', '    <section class="wrap faq" id="faq"')
    notes = notes.replace('Release notes</h2>', 'Build history</h2>')
    notes = re.sub(r' +<a class="release-guide".*?\n', '', notes)
    parts = dict(
        repo=REPO, manual=REPO + '/blob/main/INSTALL.md', notes=dedent(notes).strip(),
        install=command(),
        update=command('sudo poweracorn -up'),
        distros=dedent(between('        <table class="distros">', '        <p class="note">')).strip(),
        **{key: screenshot(key) for key in SCREENS})
    source = (HERE / f'{slug}.html').read_text()
    # Keep multiline blocks aligned with the rest of the fragment.
    for name, value in parts.items():
        if '\n' in value and f'  ${name}' in source:
            parts[name] = indent(value, '  ').lstrip()
    body = Template(source).substitute(parts).strip()
    body = re.sub(r'\{\{(INSTALL|SECURITY):([^}]+)\}\}', manual_section, body)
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
    # Keep one navigation for every page. Only the current link changes.
    header = between('  <svg xmlns=', '  <main id="main">')
    header = header.replace('href="/" aria-current="page"', 'href="/"')
    link = f'<a href="/{slug}/">'
    if header.count(link) != 1:
        raise ValueError(f'Add one {link} link to the navigation in index.html')
    header = header.replace(link, f'<a href="/{slug}/" aria-current="page">')
    template = Template((HERE / 'layout.html').read_text())
    return template.substitute(
        title=escape(TITLES.get(slug, title)), heading=escape(title), description=escape(description), intro=escape(intro), label=label,
        url=url, share=between('  <meta property="og:image"', '  <meta name="theme-color"').rstrip(),
        assets=assets.replace('"site/', '"/site/').rstrip(),
        breadcrumb=indent(json.dumps(breadcrumb, indent=2), '  '),
        header=header.rstrip(),
        body=indent(guide_body(slug), '    '), footer=HOME[HOME.index('  <footer>'):].rstrip())


def sitemap(files):
    # Preserve dates for unchanged pages across rebuilds and shallow CI checkouts.
    saved = HERE / 'lastmod.json'
    previous = json.loads(saved.read_text()) if saved.exists() else {}
    revisions = {}
    locations = []
    for name, page in files.items():
        path = name.removesuffix('index.html')
        digest = hashlib.sha256(page.encode()).hexdigest()
        old = previous.get(name, {})
        modified = date.fromisoformat(old['date']) if old.get('hash') == digest else datetime.now(timezone.utc).date()
        revisions[name] = dict(date=str(modified), hash=digest)
        locations.append(f'  <url><loc>{URL}{path}</loc><lastmod>{modified}</lastmod></url>')
    files['.github/guides/lastmod.json'] = json.dumps(revisions, indent=2) + '\n'
    files['sitemap.xml'] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                            + '\n'.join(locations) + '\n</urlset>\n')


def main():
    global HOME
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='report stale output without writing')
    mode.add_argument('--refresh-releases', action='store_true', help='fetch the current public release highlights')
    args = parser.parse_args()
    snapshot = HERE / 'releases.json'
    if args.refresh_releases:
        releases.refresh(snapshot, REPO)
    first = HOME.index('          <!-- published builds -->') + len('          <!-- published builds -->')
    last = HOME.index('          <!-- end builds -->', first)
    HOME = HOME[:first] + '\n' + indent(releases.render(snapshot, REPO), '          ') + '\n' + HOME[last:]
    files = {'index.html': HOME}
    files.update({f'{slug}/index.html': render(slug) for slug in PAGES})
    sitemap(files)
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

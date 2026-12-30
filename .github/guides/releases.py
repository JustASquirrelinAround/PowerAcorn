"""Offline release highlights. Only --refresh-releases talks to GitHub."""
from datetime import datetime
from html import escape
import json
import re
from urllib.request import urlopen

from content import inline

TAG = re.compile(r'v[0-9]+\.[0-9]+\.[0-9]+(?:-preview\.[1-9][0-9]*)?')


def highlights(body):
    lines = re.sub(r'^## PowerAcorn Build .*\n', '', body.replace('\r', '')).strip().splitlines()
    result = []
    for line in lines:
        if re.match(r"^#+ What['’]s new$", line, re.I):
            continue
        if line.startswith(('#', '```')):
            break
        if not line.strip():
            continue
        bullet = re.match(r'^(?:[-*]|\d+\.) ', line)
        if result and bool(bullet) != result[0].startswith('- '):
            break
        result.append('- ' + line[bullet.end():] if bullet else line)
        if len(result) == (3 if bullet else 2):
            break
    return result


def select(records):
    entries = []
    for r in records:
        tag = r.get('tag_name')
        if r.get('draft') is not False or not isinstance(tag, str) or not TAG.fullmatch(tag):
            continue
        try:
            published = datetime.strptime(r['published_at'], '%Y-%m-%dT%H:%M:%SZ')
        except (TypeError, ValueError, KeyError):
            continue
        entries.append(dict(tag=tag, date=published.date().isoformat(),
                            beta=bool(r.get('prerelease') or '-' in tag),
                            lines=highlights(r.get('body') or ''),
                            order=(published, r['id'])))
    entries.sort(key=lambda e: e['order'], reverse=True)
    for entry in entries:
        del entry['order']
    if not entries:
        raise ValueError('No published releases found. Keeping the existing snapshot.')
    stable = [e for e in entries if not e['beta']]
    return (stable or entries)[:5]


def refresh(path, repo):
    url = repo.replace('https://github.com/', 'https://api.github.com/repos/') + '/releases?per_page=100'
    with urlopen(url, timeout=20) as response:
        entries = select(json.load(response))
    path.write_text(json.dumps(entries, ensure_ascii=False, indent=2) + '\n')


def render(path, repo):
    rows = []
    for entry in json.loads(path.read_text()):
        tag = entry['tag']
        if not TAG.fullmatch(tag):
            raise ValueError('Invalid release tag')
        title = 'Build ' + tag.split('.')[-1] if '-preview.' in tag else tag
        date = datetime.fromisoformat(entry['date'])
        month = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[date.month - 1]
        when = f'{month} {date.day}, {date.year}'
        badge = '<span class="preview">Beta</span>' if entry['beta'] else '<span class="stable">Stable</span>'
        rows.append('<details open>' if not rows else '<details>')
        rows.append(f'  <summary><b>{escape(title)}</b>{badge}<time datetime="{date.date()}">{when}</time></summary>')
        lines = entry['lines']
        if lines and lines[0].startswith('- '):
            rows.append('  <ul>' + ''.join(f'<li>{inline(line[2:])}</li>' for line in lines) + '</ul>')
        else:
            rows.extend(f'  <p>{inline(line)}</p>' for line in lines)
        rows.append(f'  <div class="links"><a href="{repo}/releases/tag/{tag}">Full notes on GitHub</a></div>')
        rows.append('</details>')
    if not rows:
        raise ValueError('Missing release snapshot')
    return '\n'.join(rows)

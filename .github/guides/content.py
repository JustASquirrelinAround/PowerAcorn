"""Render the subset of Markdown used by the selected manual sections."""
from html import escape
import re

TOKEN = re.compile(r'\*\*([^*]+)\*\*|`([^`]+)`|\[([^\]]+)\]\(([^\s)]+)\)')


def inline(text, manual=''):
    """Treat unrecognized markup (including HTML) as text, even in GitHub notes."""
    parts = []
    start = 0
    for match in TOKEN.finditer(text):
        parts.append(escape(text[start:match.start()], quote=False))
        bold, code, label, href = match.groups()
        if bold:
            parts.append(f'<strong>{escape(bold, quote=False)}</strong>')
        elif code:
            parts.append(f'<code>{escape(code)}</code>')
        else:
            if manual and href.startswith('#'):
                href = manual + href
            if manual and href.startswith('INSTALL.md#'):
                href = '/troubleshooting/#password' if href.endswith('#reset-the-dashboard-password') else manual.rsplit('/', 1)[0] + '/' + href
            if href.startswith(('https://', '/troubleshooting/')):
                parts.append(f'<a href="{escape(href)}">{escape(label)}</a>')
            else:
                parts.append(escape(label))
        start = match.end()
    return ''.join(parts) + escape(text[start:], quote=False)


def section(source, heading, manual, command):
    """Read through the next heading. Never silently publish an empty section."""
    split = re.split(r'^#{2,4} ' + re.escape(heading) + r'$', source, flags=re.M)
    if len(split) != 2:
        raise ValueError(f'Expected one section named {heading} in {manual}')
    text = re.split(r'^#{2,4} ', split[1], 1, flags=re.M)[0].strip()
    # Manuals keep the reference after the instructions. Only publish the steps.
    text, marker, details = text.partition('<details>')
    if marker and ('<details>' in details or details.count('</details>') != 1
                   or not details.endswith('</details>')):
        raise ValueError(f'Manual details must come last: {heading}')
    text = text.strip()
    if not text:
        raise ValueError(f'Empty section: {heading}')
    blocks = []
    for block in re.split(r'\n\s*\n(?! )', text):
        lines = block.splitlines()
        if block.startswith('```sh\n') and lines[-1] == '```':
            blocks.append(command('\n'.join(lines[1:-1])))
        elif block.startswith('|'):
            # The troubleshooting table reads better as a stacked list on a phone.
            pairs = []
            for row in lines[2:]:
                issue, answer = row.strip('|').split('|')
                pairs.append(f'<dt>{inline(issue.strip(), manual)}</dt><dd>{inline(answer.strip(), manual)}</dd>')
            blocks.append('<dl>\n' + '\n'.join(pairs) + '\n</dl>')
        elif re.match(r'(-|\d+\.) ', block):
            tag = 'ul' if block.startswith('-') else 'ol'
            items = re.split(r'^(?:-|\d+\.) ', block, flags=re.M)[1:]
            rows = []
            for item in items:
                first, *rest = re.split(r'\n\n +', item.strip())
                extra = ''.join(f'<p>{inline(part, manual)}</p>' for part in rest)
                rows.append(f'  <li>{inline(first, manual)}{extra}</li>')
            blocks.append(f'<{tag}>\n' + '\n'.join(rows) + f'\n</{tag}>')
        else:
            blocks.append(f'<p>{inline(block, manual)}</p>')
    return '\n'.join(blocks)

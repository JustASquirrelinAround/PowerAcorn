(() => {
  'use strict';

  const repo = 'JustASquirrelinAround/PowerAcorn';
  const section = document.querySelector('#releases');
  const versions = section.querySelector('.versions');
  const older = section.querySelector('.older');
  const betas = section.querySelector('input');
  const status = section.querySelector('[role=status]');
  const dialog = section.querySelector('dialog');
  const article = dialog.querySelector('article');
  const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' });

  function element(tag, text) {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    return node;
  }

  function link(text, url) {
    const a = element('a', text);
    a.href = url;
    return a;
  }

  // Release notes are remote text. Only build the formatting used in the
  // release checklist, never inject HTML or load resources from the notes.
  function inline(node, text) {
    const tokens = /\*\*([^*]+)\*\*|`([^`]+)`|\[([^\]]+)\]\((https:\/\/[^\s)]+)\)/g;
    let start = 0;
    for (const match of text.matchAll(tokens)) {
      const [token, bold, code, label, url] = match;
      node.append(text.slice(start, match.index));
      node.append(url ? link(label, url) : bold ? element('strong', bold) : element('code', code));
      start = match.index + token.length;
    }
    node.append(text.slice(start));
  }

  function notes(body, highlights = false) {
    const fragment = document.createDocumentFragment();
    const lines = body.replace(/\r/g, '').replace(/^## PowerAcorn Build .*\n/, '').trim().split('\n');
    let block;
    let pre;
    for (const line of lines) {
      if (line.startsWith('```')) {
        if (highlights) break;
        pre = pre ? null : element('pre');
        if (pre) fragment.append(pre);
        block = null;
      } else if (pre) {
        pre.append(line + '\n');
      } else if (!line.trim()) {
        block = null;
      } else if (/^#{1,4} /.test(line)) {
        const title = line.replace(/^#+ +/, '');
        if (highlights && /^what['’]s new$/i.test(title)) continue;
        if (highlights) break;
        block = null;
        fragment.append(element('h3', title));
      } else if (/^([-*]|\d+\.) /.test(line)) {
        const type = /^\d/.test(line) ? 'OL' : 'UL';
        if (highlights && fragment.childElementCount && block?.tagName !== type) break;
        if (block?.tagName !== type) {
          block = element(type);
          fragment.append(block);
        }
        const item = element('li');
        inline(item, line.slice(line.indexOf(' ') + 1));
        block.append(item);
        if (highlights && block.childElementCount === 3) break;
      } else {
        if (block?.tagName !== 'P') {
          if (highlights && fragment.childElementCount >= 2) break;
          block = element('p');
          fragment.append(block);
        } else block.append(' ');
        inline(block, line);
      }
    }
    return fragment;
  }

  function github(release) {
    return link('View on GitHub', `https://github.com/${repo}/releases/tag/${release.tag_name}`);
  }

  function showFull(release, title) {
    dialog.querySelector('strong').textContent = title;
    article.replaceChildren(notes(release.body), github(release));
    dialog.showModal();
    article.scrollTop = 0;
  }

  dialog.querySelector('button').onclick = () => dialog.close();
  dialog.onclick = event => { if (event.target === dialog) dialog.close(); };

  function entry(release, latest) {
    const row = element('details');
    const summary = element('summary');
    const title = release.tag_name.includes('-preview.')
      ? 'Build ' + release.tag_name.split('.').pop() : release.tag_name;
    const date = element('time', dateFormat.format(Date.parse(release.published_at)));
    date.dateTime = release.published_at;
    const badge = element('span', release.beta ? 'Beta' : 'Stable');
    badge.className = release.beta ? 'preview' : 'stable';
    summary.append(element('b', title), badge);
    if (release === latest) summary.append(element('span', 'Latest'));
    summary.append(date);
    row.append(summary, notes(release.body, true));
    const actions = element('div');
    actions.className = 'links';
    if (release.body.trim()) {
      const full = element('button', 'View full release notes');
      full.type = 'button';
      full.setAttribute('aria-label', `View full release notes for ${title}`);
      full.onclick = () => showFull(release, title);
      actions.append(full);
    }
    actions.append(github(release));
    row.append(actions);
    return row;
  }

  function show(releases) {
    // The installer and both download callouts prefer the newest stable
    // release even when a visitor chooses to browse more recent betas.
    const stable = releases.filter(r => !r.beta);
    const latest = stable[0] || releases[0];
    const name = latest.name.replace(/^PowerAcorn\s+/, '') || latest.tag_name;
    const when = dateFormat.format(Date.parse(latest.published_at));
    const card = document.querySelector('[data-release-card]');
    if (card) {
      card.querySelector('b').textContent = name;
      card.querySelector('small').textContent = when;
      card.setAttribute('aria-label', `Latest release: ${name}, ${when}. Release notes`);
    }
    document.querySelector('[data-release]')?.replaceChildren('Latest release: ',
      link(name, '#releases'), ' ', element('span', '(' + when + ')'));

    betas.parentElement.hidden = !stable.length || stable.length === releases.length;
    betas.checked = false;
    let visible;
    function more() {
      const offset = versions.childElementCount;
      for (const release of visible.slice(offset, offset + 5)) versions.append(entry(release, latest));
      older.hidden = versions.childElementCount >= visible.length;
      if (offset) versions.children[offset].querySelector('summary').focus();
      else versions.firstElementChild.open = true;
    }
    function filter() {
      visible = betas.checked || !stable.length ? releases : stable;
      versions.replaceChildren();
      more();
    }
    older.onclick = more;
    betas.onchange = filter;
    status.hidden = true;
    filter();

    // Match the version offered for download without hard-coding a build in the HTML.
    const metadata = document.getElementById('project');
    if (metadata) {
      const data = JSON.parse(metadata.textContent);
      const app = data['@graph'].find(item => item['@type'] === 'SoftwareApplication');
      app.softwareVersion = latest.tag_name;
      metadata.textContent = JSON.stringify(data);
    }
  }

  // Keep the GitHub asset metadata out of the tab cache. Apply the same
  // tag and publication checks to cached records as to a fresh response.
  function published(list) {
    if (!Array.isArray(list)) return [];
    return list.filter(r => r && r.draft === false && typeof r.tag_name === 'string'
      && /^v\d+\.\d+\.\d+(-preview\.[1-9]\d*)?$/.test(r.tag_name)
      && typeof r.published_at === 'string' && Number.isFinite(Date.parse(r.published_at)))
      .map(({ id, draft, tag_name, prerelease, published_at, name, body }) => ({
        id, draft, tag_name, prerelease, published_at,
        beta: Boolean(prerelease || tag_name.includes('-')),
        name: typeof name === 'string' ? name : '',
        body: typeof body === 'string' ? body : ''
      }))
      .sort((a, b) => Date.parse(b.published_at) - Date.parse(a.published_at) || b.id - a.id);
  }

  async function load() {
    const key = 'poweracorn.site.releases.v1';
    let cached = [];
    try {
      const saved = JSON.parse(sessionStorage.getItem(key));
      cached = published(saved?.releases);
      if (cached.length && Date.now() - saved.at < 600000) return cached;
    } catch {}
    try {
      const response = await fetch(`https://api.github.com/repos/${repo}/releases?per_page=100`,
        { headers: { Accept: 'application/vnd.github+json' }, signal: AbortSignal.timeout(6000) });
      if (response.ok) {
        const releases = published(await response.json());
        if (releases.length) {
          try { sessionStorage.setItem(key, JSON.stringify({ at: Date.now(), releases })); } catch {}
          return releases;
        }
      }
    } catch {}
    return cached;
  }

  load().then(releases => {
    if (releases.length) show(releases);
    else {
      status.textContent = 'Showing saved release notes. Check GitHub for newer builds.';
      status.hidden = false;
    }
  });
})();

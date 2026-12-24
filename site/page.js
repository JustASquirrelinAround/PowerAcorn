// Theme: a saved choice wins, otherwise the page follows the system setting.
const root = document.documentElement;
const themeButton = document.querySelector('.theme');
const systemDark = matchMedia('(prefers-color-scheme: dark)');
const isDark = () => (root.dataset.theme || (systemDark.matches ? 'dark' : 'light')) === 'dark';
function applyTheme() {
  const dark = isDark();
  themeButton.setAttribute('aria-pressed', dark);
  if (links.length) show(links[current], true);
}
themeButton.hidden = false;
themeButton.onclick = () => {
  root.dataset.theme = isDark() ? 'light' : 'dark';
  try { localStorage.setItem('poweracorn.site.theme', root.dataset.theme) } catch {}
  applyTheme();
};
systemDark.addEventListener('change', () => { if (!root.dataset.theme) applyTheme() });

// Each screenshot has a dark version named with a -dark suffix.
const themed = href => isDark() ? href.replace(/\.png$/, '-dark.png') : href;

const links = [...document.querySelectorAll('.views a')];
const screenLink = document.querySelector('.screen');
const screenImage = screenLink.querySelector('img');
const controls = document.querySelector('.controls');
const viewer = document.querySelector('dialog');
let current = 0;

// Phone and tablet screenshots are split into parts of the page.
// Arrows or a sideways swipe move between them.
const parts = document.querySelector('.parts');
let part = 0;

function partSource(link) {
  const count = +link.dataset.parts || 0;
  return themed(count ? link.href.replace(/\.png$/, `-${part + 1}.png`) : link.href);
}

function show(link, keepPart = false) {
  const group = link.closest('details');
  group.open = true;
  links[current].removeAttribute('aria-current');
  if (!keepPart || links[current] !== link) part = 0;
  current = links.indexOf(link);
  link.setAttribute('aria-current', 'true');
  const count = +link.dataset.parts || 0;
  screenImage.src = partSource(link);
  screenLink.href = screenImage.src;
  screenImage.alt = link.dataset.alt + (count ? `, part ${part + 1} of ${count}` : '');
  screenLink.classList.toggle('portrait', count > 0);
  parts.hidden = !count;
  if (count) {
    parts.querySelector('span').textContent = `Part ${part + 1} of ${count}`;
    parts.querySelector('.part-prev').disabled = part === 0;
    parts.querySelector('.part-next').disabled = part === count - 1;
  }
  controls.querySelector('span').textContent = `${current + 1} of ${links.length}`;
  viewer.querySelector('strong').textContent = link.textContent;
  viewer.querySelector('a').href = themed(link.href);
}

function movePart(step) {
  const link = links[current];
  const count = +link.dataset.parts || 0;
  const next = part + step;
  if (!count || next < 0 || next >= count) return false;
  part = next;
  show(link, true);
  return true;
}
parts.querySelector('.part-prev').onclick = () => movePart(-1);
parts.querySelector('.part-next').onclick = () => movePart(1);

let swipeStart = null, swiped = false;
screenLink.addEventListener('pointerdown', event => { swipeStart = event.clientX; swiped = false });
screenLink.addEventListener('pointerup', event => {
  if (swipeStart === null) return;
  const distance = event.clientX - swipeStart;
  swipeStart = null;
  if (Math.abs(distance) > 40) swiped = movePart(distance < 0 ? 1 : -1) || swiped;
});
screenLink.addEventListener('pointercancel', () => { swipeStart = null });

for (const link of links) {
  link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    show(link);
  });
}
for (const group of document.querySelectorAll('.choices details')) {
  group.addEventListener('toggle', () => {
    if (group.open && !group.contains(links[current])) show(group.querySelector('a'));
  });
}
show(links[0]);
applyTheme();
controls.hidden = false;
controls.querySelector('.prev').onclick = () => show(links[(current + links.length - 1) % links.length]);
controls.querySelector('.next').onclick = () => show(links[(current + 1) % links.length]);

function enlarge() {
  const image = viewer.querySelector('img');
  image.src = screenImage.src;
  image.alt = screenImage.alt;
  viewer.showModal();
  viewer.querySelector('.full').scrollTo(0, 0);
}
screenLink.addEventListener('click', event => {
  if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  if (swiped) { swiped = false; return; }
  enlarge();
});
controls.querySelector('.zoom').onclick = enlarge;
viewer.querySelector('button').onclick = () => viewer.close();
viewer.onclick = event => { if (event.target === viewer) viewer.close(); };

const command = document.querySelector('code');
const copy = document.querySelector('.command button');
const message = document.querySelector('.message');
copy.hidden = false;
copy.onclick = async () => {
  try {
    await navigator.clipboard.writeText(command.textContent);
    message.textContent = 'Command copied.';
  } catch {
    const range = document.createRange();
    range.selectNodeContents(command);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    message.textContent = 'The command is selected. Use your browser’s Copy option.';
  }
};

// The outage example. A sticky block (the whole hero on wide screens, the
// card and log on phones) stays put while the page scrolls past the .track
// spacer after it. How far the spacer has moved sets the point in the outage.
// Without JavaScript the card shows the first reading and the log is complete.
document.documentElement.classList.add('js');
const tracks = [...document.querySelectorAll('.track')];
const ups = document.querySelector('.ups');
const field = name => ups.querySelector(`[data-field="${name}"]`);
const bar = name => ups.querySelector(`[data-bar="${name}"]`);
const ruler = document.querySelector('.ruler');
const marks = [...ruler.querySelectorAll('li')];
const entries = [...document.querySelectorAll('.log li')];
const log = document.querySelector('.log');

// Readings at points in the outage, from 0 (power fails) to 1.
// Charge and runtime fall in between. Load drops as devices shut down.
const curve = [
  { at: 0, charge: 82, runtime: 18 },
  { at: .3, charge: 31, runtime: 5 },
  { at: .58, charge: 12, runtime: 2 },
  { at: .82, charge: 12, runtime: 2 },
  { at: 1, charge: 19, runtime: 4 },
];
function reading(at) {
  let i = 1;
  while (i < curve.length - 1 && at > curve[i].at) i++;
  const a = curve[i - 1], b = curve[i];
  const t = Math.min(1, Math.max(0, (at - a.at) / (b.at - a.at)));
  return { charge: Math.round(a.charge + (b.charge - a.charge) * t), runtime: Math.round(a.runtime + (b.runtime - a.runtime) * t) };
}

let last = '';
function render(at) {
  const { charge, runtime } = reading(at);
  const restored = at >= .82, low = at >= .58 && !restored;
  const load = restored ? 9 : at >= .58 ? 21 : at >= .3 ? 24 : 34;
  const key = [charge, runtime, load, restored, low, entries.filter(e => at >= +e.dataset.at).length].join();
  ruler.style.setProperty('--done', at);
  if (key === last) return;
  last = key;
  field('charge').textContent = charge + '%';
  field('runtime').textContent = runtime + ' min';
  field('load').textContent = load + '%';
  bar('charge').style.setProperty('--value', charge / 100);
  bar('load').style.setProperty('--value', load / 100);
  // Like the app: the bar runs to the estimate from before the outage.
  // Online, that label goes away and the scale is 15 minutes.
  const scale = restored ? 15 : 27;
  bar('runtime').style.setProperty('--value', runtime / scale);
  bar('runtime').firstElementChild.style.setProperty('--at', 5 / scale);
  field('ticks').style.setProperty('--at', 5 / scale);
  field('reference').style.visibility = restored ? 'hidden' : '';
  field('state').textContent = restored ? 'Online' : 'On battery';
  field('note').textContent = restored ? 'Battery is charging on utility power.' : 'Battery is supplying power.';
  ups.style.setProperty('--tone', restored ? 'var(--mint)' : low ? '#f28b82' : '#f0b95e');
  ups.toggleAttribute('data-warning', low);
  field('row-label').textContent = low ? 'Warning' : 'Input voltage';
  field('row-value').textContent = low ? 'Battery charge is low' : restored ? '120.6 V' : '0 V';
  marks.forEach(mark => mark.classList.toggle('reached', at >= parseFloat(mark.style.getPropertyValue('--at'))));
  const shown = entries.filter(entry => at >= +entry.dataset.at);
  const before = entries.find(entry => entry.classList.contains('latest'));
  entries.forEach(entry => {
    entry.classList.toggle('upcoming', !shown.includes(entry));
    entry.classList.toggle('latest', entry === shown.at(-1));
  });
  // Animate only an entry that becomes current while scrolling.
  const now = shown.at(-1);
  if (log.classList.contains('ready') && now !== before) {
    entries.forEach(entry => entry.classList.remove('arrived'));
    void now.offsetWidth;
    now.classList.add('arrived');
  }
}

let queued = false;
function update() {
  queued = false;
  const track = tracks.find(t => t.offsetHeight > 0);
  if (!track) return;
  const pinned = track.previousElementSibling;
  const top = parseFloat(getComputedStyle(pinned).top) || 0;
  const moved = top + pinned.offsetHeight - track.getBoundingClientRect().top;
  render(Math.min(1, Math.max(0, moved / track.offsetHeight)));
}
function queue() {
  if (!queued) { queued = true; requestAnimationFrame(update); }
}
// Reserve the height of the tallest step so the layout never shifts.
function reserve() {
  log.style.minHeight = '0';
  const latest = entries.find(entry => entry.classList.contains('latest'));
  let tallest = 0;
  for (const entry of entries) {
    entries.forEach(e => e.classList.toggle('latest', e === entry));
    tallest = Math.max(tallest, log.offsetHeight);
  }
  entries.forEach(e => e.classList.toggle('latest', e === latest));
  log.style.minHeight = tallest + 'px';
}
addEventListener('scroll', queue, { passive: true });
addEventListener('resize', () => { reserve(); queue(); });
// The header stays at the top, so pinned parts sit below it.
const header = document.querySelector('header');
new ResizeObserver(() => {
  root.style.setProperty('--header', header.offsetHeight + 'px');
  queue();
}).observe(header);

update();
reserve();
document.fonts?.ready.then(reserve);
// Only log entries that appear while scrolling animate in.
requestAnimationFrame(() => requestAnimationFrame(() => log.classList.add('ready')));

// Show the release the installer would choose: drafts skipped, only
// vX.Y.Z or vX.Y.Z-preview.N tags, stable first, then newest published.
const releaseLines = document.querySelectorAll('[data-release]');
const releaseCard = document.querySelector('[data-release-card]');
const releasesPage = 'https://github.com/JustASquirrelinAround/PowerAcorn/releases/';
function pickRelease(list) {
  const valid = list.filter(r => !r.draft && /^v\d+\.\d+\.\d+(-preview\.[1-9]\d*)?$/.test(r.tag_name));
  const stable = valid.filter(r => !r.tag_name.includes('-') && !r.prerelease);
  return (stable.length ? stable : valid)
    .sort((a, b) => b.published_at.localeCompare(a.published_at) || b.id - a.id)[0];
}
function showRelease({ name, url, date }) {
  if (!url.startsWith(releasesPage)) return;
  const when = new Date(date).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
  if (releaseCard) {
    releaseCard.href = url;
    releaseCard.querySelector('b').textContent = name;
    releaseCard.querySelector('small').textContent = when;
    releaseCard.setAttribute('aria-label', `Latest release: ${name}, ${when}. Release notes`);
  }
  releaseLines.forEach(line => {
    const link = document.createElement('a');
    link.href = url;
    link.textContent = name;
    const date = document.createElement('span');
    date.textContent = '(' + when + ')';
    line.replaceChildren('Latest release: ', link, ' ', date);
  });
}
async function loadRelease() {
  const key = 'poweracorn.site.release';
  try {
    const saved = JSON.parse(sessionStorage.getItem(key));
    if (saved && Date.now() - saved.at < 10 * 60 * 1000) return showRelease(saved.release);
  } catch {}
  try {
    const response = await fetch('https://api.github.com/repos/JustASquirrelinAround/PowerAcorn/releases?per_page=100',
      { headers: { Accept: 'application/vnd.github+json' }, signal: AbortSignal.timeout(6000) });
    if (!response.ok) return;
    const latest = pickRelease(await response.json());
    if (!latest) return;
    const release = { name: latest.name ? latest.name.replace(/^PowerAcorn\s+/, '') : latest.tag_name, url: latest.html_url, date: latest.published_at };
    showRelease(release);
    try { sessionStorage.setItem(key, JSON.stringify({ at: Date.now(), release })); } catch {}
  } catch {}
}
if (releaseLines.length || releaseCard) loadRelease();

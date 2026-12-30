// Theme: a saved choice wins, otherwise the page follows the system setting.
const root = document.documentElement;
const themeButton = document.querySelector('.theme');
const systemDark = matchMedia('(prefers-color-scheme: dark)');
const isDark = () => (root.dataset.theme || (systemDark.matches ? 'dark' : 'light')) === 'dark';
const themed = href => isDark() ? href.replace(/\.png$/, '-dark.png') : href;
const guideScreens = [...document.querySelectorAll('.guide-screen')];
for (const link of guideScreens) link.dataset.light = link.href;

function applyTheme() {
  const dark = isDark();
  themeButton.setAttribute('aria-pressed', dark);
  for (const link of guideScreens) {
    link.href = themed(link.dataset.light);
    link.querySelector('img').src = link.href;
  }
  document.dispatchEvent(new Event('themechange'));
}
themeButton.hidden = false;
themeButton.onclick = () => {
  root.dataset.theme = isDark() ? 'light' : 'dark';
  try { localStorage.setItem('poweracorn.site.theme', root.dataset.theme) } catch {}
  applyTheme();
};
systemDark.addEventListener('change', () => { if (!root.dataset.theme) applyTheme() });

applyTheme();

for (const block of document.querySelectorAll('.command')) {
  const command = block.querySelector('code');
  const copy = block.querySelector('button');
  const message = block.parentElement.querySelector('.message');
  // Fade only the edges that still have command text beyond them.
  if (command.hasAttribute('tabindex')) {
    const updateEdges = () => {
      const distance = command.scrollWidth - command.clientWidth;
      command.classList.toggle('overflowing', distance > 1);
      command.classList.toggle('has-start', command.scrollLeft > 1);
      command.classList.toggle('has-end', distance - command.scrollLeft > 1);
    };
    command.addEventListener('scroll', updateEdges, { passive: true });
    new ResizeObserver(updateEdges).observe(command);
  }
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
}

// Both layouts use the same links. On phones the whole list opens at once.
const navigation = document.querySelector('nav[aria-label="Main"]');
const menu = navigation.querySelector('.menu');
const groups = [...navigation.querySelectorAll('.more button')];
const compact = matchMedia('(max-width: 68rem)');
let expanded;

function closeMenu() {
  expanded?.setAttribute('aria-expanded', 'false');
  expanded = null;
}

function setLayout() {
  const focused = document.activeElement;
  closeMenu();
  menu.hidden = !compact.matches;
  for (const button of groups) button.hidden = compact.matches;
  if (navigation.contains(focused) && !focused.getClientRects().length) {
    (compact.matches ? menu : focused.closest('.more')?.querySelector('button') || groups[0]).focus();
  }
}
navigation.classList.add('ready');
setLayout();
compact.addEventListener('change', setLayout);

navigation.addEventListener('click', event => {
  const button = event.target.closest('button');
  if (button) {
    const opening = expanded !== button;
    closeMenu();
    if (opening) {
      expanded = button;
      button.setAttribute('aria-expanded', 'true');
      const panel = document.getElementById(button.getAttribute('aria-controls'));
      panel.scrollTop = 0;
      if (button === menu) {
        // Keep the active link visible on short screens.
        const current = panel.querySelector('[aria-current]');
        if (current && current.offsetTop >= panel.clientHeight) panel.scrollTop = current.offsetTop - 60;
      }
    }
  } else if (event.target.closest('a')) closeMenu();
});
function dismissOutside(event) {
  if (expanded && !expanded.parentElement.contains(event.target)) closeMenu();
}
document.addEventListener('click', dismissOutside);
document.addEventListener('focusin', dismissOutside);
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && expanded) {
    expanded.focus();
    closeMenu();
  }
});

// Keep anchor destinations clear of the sticky navigation.
const header = document.querySelector('header');
new ResizeObserver(() => {
  root.style.setProperty('--header', header.offsetHeight + 'px');
  document.dispatchEvent(new Event('headerresize'));
}).observe(header);

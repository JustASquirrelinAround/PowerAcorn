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

// Keep anchor destinations clear of the sticky navigation.
const header = document.querySelector('header');
new ResizeObserver(() => {
  root.style.setProperty('--header', header.offsetHeight + 'px');
  document.dispatchEvent(new Event('headerresize'));
}).observe(header);

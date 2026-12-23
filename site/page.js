const links = [...document.querySelectorAll('.views a')];
const screenLink = document.querySelector('.screen');
const screenImage = screenLink.querySelector('img');
const controls = document.querySelector('.controls');
const viewer = document.querySelector('dialog');
let current = 0;

function show(link) {
  const group = link.closest('details');
  group.open = true;
  links[current].removeAttribute('aria-current');
  current = links.indexOf(link);
  link.setAttribute('aria-current', 'true');
  screenLink.href = screenImage.src = link.href;
  screenImage.alt = link.dataset.alt;
  screenLink.classList.toggle('portrait', /monitor-(phone|dark)\.png$/.test(link.pathname));
  controls.querySelector('span').textContent = `${current + 1} of ${links.length}`;
  viewer.querySelector('strong').textContent = link.textContent;
  viewer.querySelector('a').href = link.href;
}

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

// This example only switches between readings and descriptions in the page.
const sequence = document.querySelector('.sequence');
const stages = sequence.querySelectorAll('button');
const descriptions = document.querySelectorAll('.events p');

function selectStage(selected) {
  const description = descriptions[selected];
  stages.forEach((stage, i) => {
    stage.setAttribute('aria-pressed', i === selected);
    descriptions[i].setAttribute('aria-hidden', i !== selected);
  });
  document.querySelector('.reading').textContent = description.dataset.reading;
  document.querySelector('.unit').textContent = description.dataset.unit || 'Estimated runtime';
}

stages.forEach((stage, i) => stage.addEventListener('click', () => selectStage(i)));
selectStage(0);
sequence.hidden = false;

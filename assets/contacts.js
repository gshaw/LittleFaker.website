// The Contact menu works as the app's does: every row is the same person, and copying a
// row again brings someone new.
const menu = document.querySelector('.menu');
const people = Object.fromEntries(
  JSON.parse(document.querySelector('#people').textContent).map(({ locale, cards }) => [locale, cards]),
);
const status = document.querySelector('.status');
const rows = [...menu.querySelectorAll('button')];
const copied = new Set();
let locale = document.querySelector('[name="country"]:checked').value;
let person = 0;
let timer;

const show = () => {
  copied.clear();
  for (const row of rows) {
    const sample = row.querySelector('span');
    sample.textContent = people[locale][person][row.dataset.key];
    sample.lang = locale.replace('_', '-');
  }
};

const clear = () => {
  clearTimeout(timer);
  for (const row of rows) delete row.dataset.copied;
  status.textContent = '';
};

document.querySelector('.pills').addEventListener('change', (event) => {
  locale = event.target.value;
  person = 0;
  clear();
  show();
});

menu.addEventListener('click', async (event) => {
  const row = event.target.closest('button');
  if (!row) return;
  if (copied.has(row)) {
    person = (person + 1) % people[locale].length;
    show();
  }
  const text = people[locale][person][row.dataset.key];
  copied.add(row);
  try {
    await navigator.clipboard.writeText(text);
  } catch {
    copied.delete(row);
    return;
  }
  clear();
  row.dataset.copied = menu.dataset.copied;
  status.textContent = `${menu.dataset.copied}: ${text}`;
  timer = setTimeout(clear, 1600);
});

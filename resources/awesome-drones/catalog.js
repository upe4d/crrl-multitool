/* Фильтры хранятся в URL; внешние ресурсы открываются только по действию посетителя. */
'use strict';
const query = document.querySelector('#query');
const section = document.querySelector('#section');
const flag = document.querySelector('#flag');
const size = document.querySelector('#size');
const grid = document.querySelector('#grid');
const status = document.querySelector('#status');
const topics = document.querySelector('#topics');
const colors = ['#cbe991','#a8c9ff','#ffc18c','#d4b8ff','#8edfd3','#f4acbf'];
let data = [], categories = [], category = '', page = 1;

function safeUrl(value) {
  try { const url = new URL(value); return ['https:','http:'].includes(url.protocol) ? url : null; }
  catch { return null; }
}

function readState() {
  const params = new URL(location.href).searchParams;
  query.value = (params.get('q') || '').slice(0,180);
  category = categories.includes(params.get('category')) ? params.get('category') : '';
  const option = params.get('section');
  section.value = [...section.options].some(x => x.value === option) ? option : '';
  flag.value = ['paid','inactive'].includes(params.get('flag')) ? params.get('flag') : '';
  size.value = ['24','48','all'].includes(params.get('size')) ? params.get('size') : '24';
  page = Math.max(1, Math.min(10000, Number.parseInt(params.get('page'),10) || 1));
}

function writeState() {
  const url = new URL(location.href);
  for (const [key,value] of Object.entries({q:query.value.trim(), category, section:section.value, flag:flag.value,
    size:size.value === '24' ? '' : size.value, page:page === 1 ? '' : String(page)})) {
    if (value) url.searchParams.set(key,value); else url.searchParams.delete(key);
  }
  history.replaceState(null,'',url);
}

async function copyLink(item, button) {
  try {
    await navigator.clipboard.writeText(item.url);
    button.textContent = 'Скопировано';
    document.querySelector('#copy-status').textContent = 'Ссылка на ' + item.name + ' скопирована';
    setTimeout(() => { button.textContent = 'Копировать ссылку'; }, 1800);
  } catch {
    document.querySelector('#copy-status').textContent = 'Не удалось скопировать ссылку. Откройте ресурс и скопируйте адрес в браузере.';
    button.textContent = 'Не скопировано';
    setTimeout(() => { button.textContent = 'Копировать ссылку'; }, 1800);
  }
}

function createCard(item) {
  const card = document.createElement('article');
  card.className = 'resource'; card.id = item.id;
  card.style.setProperty('--tone',colors[categories.indexOf(item.category) % colors.length]);
  const meta = document.createElement('div'); meta.className = 'meta'; meta.textContent = item.section;
  const title = document.createElement('h2'); title.textContent = item.name;
  const description = document.createElement('p'); description.textContent = item.description;
  const host = document.createElement('p'); host.className = 'host'; host.textContent = safeUrl(item.url).hostname.replace(/^www\./,'');
  card.append(meta,title,description,host);
  if (item.inactive || item.paid) {
    const note = document.createElement('p'); note.className = 'flag ' + (item.inactive ? 'inactive' : 'paid');
    note.textContent = item.inactive ? 'Неактивен в исходном списке' : 'В исходном списке платный';
    card.append(note);
  }
  const actions = document.createElement('div'); actions.className = 'actions';
  const open = document.createElement('a'); open.className = 'launch'; open.href = item.url;
  open.target = '_blank'; open.rel = 'noopener noreferrer'; open.textContent = 'Открыть ресурс ↗';
  open.setAttribute('aria-label','Открыть ' + item.name + ' в новой вкладке');
  const copy = document.createElement('button'); copy.type = 'button'; copy.className = 'copy-link';
  copy.textContent = 'Копировать ссылку'; copy.setAttribute('aria-label','Копировать ссылку на ' + item.name);
  copy.onclick = () => copyLink(item,copy);
  actions.append(open,copy); card.append(actions); return card;
}

function render() {
  const search = query.value.toLocaleLowerCase('ru').trim();
  const filtered = data.filter(x => (!category || x.category === category) && (!section.value || x.section === section.value)
    && (!flag.value || x[flag.value]) && [x.name,x.description,x.category,x.section,x.url].join(' ').toLocaleLowerCase('ru').includes(search));
  const limit = size.value === 'all' ? Math.max(1,data.length) : Number(size.value);
  const pages = Math.max(1,Math.ceil(filtered.length / limit)); page = Math.min(page,pages);
  const shown = filtered.slice((page-1)*limit,page*limit);
  grid.replaceChildren(...shown.map(createCard));
  document.querySelector('#empty').hidden = filtered.length !== 0;
  status.textContent = 'Найдено: ' + filtered.length + ' из ' + data.length + (filtered.length ? '. На странице: ' + shown.length : '');
  document.querySelector('#pagination').hidden = pages <= 1;
  document.querySelector('#page-number').textContent = page + ' из ' + pages;
  document.querySelector('#previous').disabled = page <= 1;
  document.querySelector('#next').disabled = page >= pages;
  for (const button of topics.querySelectorAll('button')) button.setAttribute('aria-pressed',String(button.dataset.category === category));
  writeState();
}

async function load() {
  grid.setAttribute('aria-busy','true'); document.querySelector('#error').hidden = true;
  status.textContent = 'Загрузка подборки…';
  try {
    const response = await fetch('data.json?v=20261227');
    if (!response.ok) throw new Error('HTTP ' + response.status);
    const rows = await response.json();
    if (!Array.isArray(rows) || !rows.length || rows.some(x => !safeUrl(x.url) || !x.name || !x.category || !x.section)) throw new Error('Некорректный каталог');
    data = rows; categories = [...new Set(data.map(x => x.category))];
    section.replaceChildren(new Option('Все разделы',''),...[...new Set(data.map(x => x.section))].map(x => new Option(x,x)));
    topics.replaceChildren();
    for (const [index,value] of ['',...categories].entries()) {
      const button = document.createElement('button'); button.type = 'button'; button.dataset.category = value;
      button.textContent = value || 'Все'; button.style.setProperty('--tone',colors[Math.max(0,index-1) % colors.length]);
      button.onclick = () => { category = value; section.value = ''; page = 1; render(); };
      topics.append(button);
    }
    readState(); render();
  } catch {
    grid.replaceChildren(); status.textContent = 'Подборка недоступна'; document.querySelector('#error').hidden = false;
    document.querySelector('#pagination').hidden = true;
  } finally { grid.removeAttribute('aria-busy'); }
}

query.addEventListener('input',() => { page = 1; render(); });
for (const select of [section,flag,size]) select.addEventListener('change',() => { page = 1; render(); });
document.querySelector('#previous').onclick = () => { page -= 1; render(); grid.scrollIntoView({block:'start'}); };
document.querySelector('#next').onclick = () => { page += 1; render(); grid.scrollIntoView({block:'start'}); };
document.querySelector('#retry').onclick = load;
window.addEventListener('popstate',() => { readState(); render(); });
load();

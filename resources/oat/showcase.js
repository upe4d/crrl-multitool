/* Каталог, история навигации и экспорт полностью локальных примеров. */
(() => {
  'use strict';
  const components = window.OAT_COMPONENTS;
  const groups = ['Все', 'Ввод', 'Действия', 'Навигация', 'Содержимое', 'Обратная связь'];
  const $ = selector => document.querySelector(selector);
  let state;
  let currentHTML = '';
  let lastComponent = '';
  const escapeHTML = value => String(value).replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));

  // Общие обработчики примера входят и в скачиваемую страницу.
  function demoRuntime() {
    window.report = message => { document.querySelector('#demo-status').textContent = message; };
    document.addEventListener('submit', event => {
      if (event.target.getAttribute('method') === 'dialog') return;
      event.preventDefault();
      window.report('Форма проверена. Данные не отправлялись.');
    });
    document.addEventListener('click', event => {
      const action = event.target.closest('[data-result]');
      if (action) { if (action.tagName === 'A') event.preventDefault(); window.report(action.dataset.result); }
    });
    // Уведомления о закрытии и удалении файлов доступны по-русски.
    const localize = () => document.querySelectorAll('[aria-label="Close"], [aria-label^="Remove"]').forEach(el => el.setAttribute('aria-label', el.getAttribute('aria-label') === 'Close' ? 'Закрыть' : el.getAttribute('aria-label').replace(/^Remove/, 'Удалить')));
    new MutationObserver(localize).observe(document.body, {childList:true, subtree:true});
    localize();
  }

  function standalone(component, theme) {
    const css = `/* Локальная адаптация области примера; стили Oat остаются исходными. */
html{color-scheme:${theme}}body{margin:0;padding:24px;min-width:0}body>main{max-width:760px;margin:auto}h1{font-size:2rem}input,select,textarea{max-width:100%}.demo-fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.demo-fields>*{min-width:0}#demo-status{display:block;margin-top:20px;overflow-wrap:anywhere;min-height:1.5em}pre{white-space:pre-wrap;overflow-wrap:anywhere}dialog{max-width:calc(100vw - 32px)}[hidden]{display:none!important}[data-sidebar-layout]{min-height:300px;--sidebar-width:180px}[data-sidebar-layout]>main{padding:16px;min-width:0}.toast{max-width:calc(100vw - 32px)}:focus-visible{outline:3px solid var(--primary);outline-offset:3px}@media(max-width:420px){body{padding:16px}.demo-fields{grid-template-columns:1fr}}@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}`;
    // Удаление доступно без наведения, в том числе с телефона и клавиатуры.
    const accessibleRemoval = '.badge:has(button){display:inline-flex;max-width:100%;text-wrap:wrap;overflow-wrap:anywhere}.badge button{position:static;opacity:1;pointer-events:auto;padding:0 4px;margin-left:6px;min-width:24px;min-height:24px;display:inline-flex;align-items:center;justify-content:center;flex-shrink:0}';
    return `<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="connect-src 'none'; form-action 'none'">
  <title>${escapeHTML(component.title)} — Oat 1.1.1</title>
  <!-- Oat 1.1.1: Kailash Nadh, MIT. Два файла из локальной папки vendor. -->
  <link rel="stylesheet" href="vendor/oat.min.css">
  <style>${css}\n${accessibleRemoval}</style>
</head>
<body>
<main>
${component.html}
<output id="demo-status" aria-live="polite"></output>
</main>
<script src="vendor/oat.min.js"></script>
<script>
// Демонстрационные действия выполняются только в браузере.
(${demoRuntime.toString()})();
${component.js || ''}
</script>
</body>
</html>`;
  }

  function readState() {
    const query = new URLSearchParams(location.search);
    return {q:query.get('q') || '', group:groups.includes(query.get('group')) ? query.get('group') : 'Все', component:components.some(item => item.id === query.get('component')) ? query.get('component') : '', theme:query.get('theme') === 'dark' ? 'dark' : 'light'};
  }
  function urlFor(next) {
    const url = new URL(location.href);
    url.search = '';
    if (next.q) url.searchParams.set('q', next.q);
    if (next.group !== 'Все') url.searchParams.set('group', next.group);
    if (next.component) url.searchParams.set('component', next.component);
    url.searchParams.set('theme', next.theme);
    url.hash = '';
    return url;
  }
  function navigate(patch, replace = false, focus = false) {
    state = {...state, ...patch};
    history[replace ? 'replaceState' : 'pushState'](null, '', urlFor(state));
    render(focus);
  }
  function render(focus = false) {
    $('#search').value = state.q;
    $('#theme').value = state.theme;
    $('#filters').querySelectorAll('button').forEach(button => button.setAttribute('aria-pressed', String(button.textContent === state.group)));
    const selected = components.find(item => item.id === state.component);
    $('#catalog').hidden = Boolean(selected);
    $('#workspace').hidden = !selected;
    $('#notice').textContent = '';
    if (selected) {
      lastComponent = selected.id;
      $('#component-title').textContent = selected.title;
      $('#component-description').textContent = selected.description;
      $('#preview').title = 'Пример: ' + selected.title;
      currentHTML = standalone(selected, state.theme);
      $('#code').textContent = currentHTML;
      $('#preview').srcdoc = currentHTML;
      document.title = selected.title + ' — Oat 1.1.1';
      if (focus) $('#component-title').focus();
    } else {
      // Удаляем активный документ iframe при уходе из рабочей области.
      $('#preview').removeAttribute('srcdoc');
      document.title = 'Oat 1.1.1 — компоненты HTML';
      const query = state.q.trim().toLocaleLowerCase('ru');
      const matching = components.filter(item => (state.group === 'Все' || item.group === state.group) && `${item.title} ${item.id} ${item.description} ${item.html}`.toLocaleLowerCase('ru').includes(query));
      $('#grid').replaceChildren(...matching.map(item => {
        const link = document.createElement('a');
        link.className = 'component';
        link.href = urlFor({...state,component:item.id}).href;
        link.dataset.component = item.id;
        const title = document.createElement('strong'); title.textContent = item.title;
        const description = document.createElement('span'); description.textContent = item.description;
        const action = document.createElement('small'); action.textContent = 'Открыть пример';
        link.append(title, description, action);
        link.addEventListener('click', event => {
          if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
          event.preventDefault(); navigate({component:item.id}, false, true);
        });
        return link;
      }));
      $('#results').textContent = `Найдено: ${matching.length} из ${components.length}`;
      $('#empty').hidden = matching.length > 0;
      if (focus) ($('#grid').querySelector(`[data-component="${lastComponent}"]`) || $('#search')).focus();
    }
  }
  async function copy(text) {
    const previous = document.activeElement;
    try {
      if (!navigator.clipboard?.writeText) throw new Error('Буфер обмена недоступен');
      await navigator.clipboard.writeText(text);
    } catch {
      // Резервный способ для локального HTTP и открытия через file://.
      const field = document.createElement('textarea');
      field.value = text; field.setAttribute('aria-label','Текст для копирования');
      field.style.cssText = 'position:fixed;left:0;top:0;width:1px;height:1px;opacity:0';
      document.body.append(field); field.select();
      const copied = document.execCommand('copy'); field.remove(); previous?.focus();
      if (!copied) { $('#notice').textContent = 'Буфер недоступен. Выделите код вручную или скачайте HTML.'; return; }
    }
    $('#notice').textContent = 'Скопировано.';
  }
  groups.forEach(group => {
    const button = document.createElement('button'); button.textContent = group;
    button.addEventListener('click', () => navigate({group})); $('#filters').append(button);
  });
  $('#search').addEventListener('input', () => navigate({q:$('#search').value}, true));
  $('#back').addEventListener('click', () => navigate({component:''}, false, true));
  $('#theme').addEventListener('change', () => navigate({theme:$('#theme').value}));
  $('#copy-html').addEventListener('click', () => copy(currentHTML));
  $('#copy-connect').addEventListener('click', () => copy('<link rel="stylesheet" href="https://tools.crrl.ru/resources/oat/vendor/oat.min.css">\n<script src="https://tools.crrl.ru/resources/oat/vendor/oat.min.js" defer></script>'));
  $('#download-html').addEventListener('click', () => {
    const url = URL.createObjectURL(new Blob([currentHTML], {type:'text/html;charset=utf-8'}));
    const link = document.createElement('a'); link.href = url; link.download = `oat-${state.component}.html`;
    document.body.append(link); link.click(); link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    $('#notice').textContent = 'HTML подготовлен к скачиванию.';
  });
  addEventListener('popstate', () => { state = readState(); render(true); });
  state = readState(); render();
})();

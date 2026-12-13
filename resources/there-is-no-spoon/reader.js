/* Стабильные якоря оригинала работают в обеих версиях; устаревшие запросы отменяются. */
'use strict';
const book = document.querySelector('#book');
const language = document.querySelector('#language');
const text = document.querySelector('#text');
const toc = document.querySelector('#toc');
const status = document.querySelector('#status');
const files = {ml: 'ml-primer', circuits: 'circuits-primer'};
const initial = new URL(location.href);
book.value = Object.hasOwn(files, initial.searchParams.get('book')) ? initial.searchParams.get('book') : 'ml';
language.value = initial.searchParams.get('lang') === 'en' ? 'en' : 'ru';
let currentRequest = null;

function slug(value) {
  return value.toLowerCase().replace(/[^\p{L}\p{N}\s-]/gu, '').trim().replace(/\s+/g, '-').replace(/^-+/, '');
}

function goToSection() {
  if (!location.hash) return;
  let id;
  try { id = decodeURIComponent(location.hash.slice(1)).replace(/^-+/, ''); } catch { return; }
  document.getElementById(id)?.scrollIntoView();
}

async function load(resetPosition = false) {
  currentRequest?.abort();
  const request = new AbortController();
  currentRequest = request;
  const selectedBook = book.value;
  const selectedLanguage = language.value;
  const base = files[selectedBook];
  const file = base + (selectedLanguage === 'ru' ? '.ru' : '') + '.md';
  document.querySelector('#markdown').href = file;
  text.setAttribute('aria-busy', 'true');
  status.textContent = 'Загрузка текста…';
  try {
    const names = selectedLanguage === 'ru' ? [file, base + '.md'] : [file];
    const documents = await Promise.all(names.map(async name => {
      const response = await fetch(name, {signal: request.signal});
      if (!response.ok) throw new Error('HTTP ' + response.status);
      return response.text();
    }));
    if (request.signal.aborted) return;
    const original = document.createElement('div');
    original.innerHTML = DOMPurify.sanitize(marked.parse(documents[1] || documents[0]));
    text.innerHTML = DOMPurify.sanitize(marked.parse(documents[0]));
    text.lang = selectedLanguage;
    const sourceHeadings = [...original.querySelectorAll('h1,h2,h3')];
    const headings = [...text.querySelectorAll('h1,h2,h3')];
    if (sourceHeadings.length !== headings.length) throw new Error('Нарушена структура разделов');
    toc.replaceChildren();
    headings.forEach((heading, index) => {
      heading.id = slug(sourceHeadings[index].textContent) || 'section-' + index;
      const link = document.createElement('a');
      link.href = '#' + heading.id;
      link.textContent = heading.textContent;
      link.className = 'toc-level-' + heading.tagName.slice(1);
      toc.append(link);
    });
    // Ссылки между Markdown-книгами остаются внутри читалки на выбранном языке.
    for (const link of text.querySelectorAll('a[href]')) {
      const href = link.getAttribute('href');
      const match = /^(ml-primer|circuits-primer)(?:\.ru)?\.md(?:#(.*))?$/.exec(href);
      if (match) {
        const target = match[1] === 'ml-primer' ? 'ml' : 'circuits';
        link.href = '?book=' + target + '&lang=' + selectedLanguage + (match[2] ? '#' + match[2].replace(/^-+/, '') : '');
      } else if (href.startsWith('#')) {
        link.setAttribute('href', '#' + href.slice(1).replace(/^-+/, ''));
      } else if (href.startsWith('scripts/')) {
        link.href = 'https://github.com/dreddnafious/thereisnospoon/tree/main/' + href;
      }
    }
    // Перевод alt-текста виден под изображением; авторские рисунки не перерисовываются.
    for (const image of text.querySelectorAll('img')) {
      image.loading = 'lazy';
      if (!image.alt) continue;
      const paragraph = image.parentElement;
      if (paragraph.tagName !== 'P' || paragraph.childNodes.length !== 1) continue;
      const figure = document.createElement('figure');
      const caption = document.createElement('figcaption');
      caption.textContent = image.alt;
      paragraph.replaceWith(figure);
      figure.append(image, caption);
    }
    renderMathInElement(text, {
      delimiters: [{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false},
        {left:'\\(',right:'\\)',display:false},{left:'\\[',right:'\\]',display:true}],
      throwOnError: false,
    });
    const url = new URL(location.href);
    url.searchParams.set('book', selectedBook);
    url.searchParams.set('lang', selectedLanguage);
    if (resetPosition) url.hash = '';
    history.replaceState(null, '', url);
    status.textContent = (selectedLanguage === 'ru' ? 'Русский перевод' : 'Английский оригинал') + ' · разделов: ' + headings.length;
    if (resetPosition) text.scrollIntoView({block: 'start'});
    else goToSection();
  } catch (error) {
    if (error.name === 'AbortError') return;
    status.textContent = 'Не удалось открыть текст. Повторите загрузку или скачайте файл .md.';
    text.replaceChildren();
    toc.replaceChildren();
    const retry = document.createElement('button');
    retry.type = 'button';
    retry.textContent = 'Повторить';
    retry.onclick = () => load();
    text.append(retry);
  } finally {
    if (currentRequest === request) text.removeAttribute('aria-busy');
  }
}

book.addEventListener('change', () => load(true));
language.addEventListener('change', () => load());
window.addEventListener('hashchange', goToSection);
load();

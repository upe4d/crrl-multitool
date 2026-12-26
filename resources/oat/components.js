/* Русские примеры по фиксированной документации Oat 1.1.1. */
window.OAT_COMPONENTS = [
  {id:'button',title:'Кнопки',group:'Действия',description:'Основная, контурная, опасная и отключённая кнопки.',html:`<div class="hstack">
  <button data-result="Основная кнопка нажата">Сохранить</button>
  <button class="outline" data-result="Контурная кнопка нажата">Предпросмотр</button>
  <button data-variant="secondary" data-result="Вторичная кнопка нажата">Отложить</button>
  <button data-variant="danger" data-result="Демонстрация удаления">Удалить</button>
  <button class="ghost small" data-result="Малая кнопка нажата">Подробнее</button>
  <button disabled>Недоступно</button>
</div>`},
  {id:'form',title:'Формы',group:'Ввод',description:'Поля, выбор, дата, проверка и сброс без отправки.',html:`<form id="demo-form">
  <div class="demo-fields">
    <label data-field>Имя<input name="name" required autocomplete="given-name" placeholder="Анна"></label>
    <label data-field>Почта<input name="email" type="email" required placeholder="name@example.ru"></label>
    <label data-field>Раздел<select name="section"><option>Дизайн</option><option>Разработка</option></select></label>
    <label data-field>Дата<input name="date" type="date"></label>
  </div>
  <label data-field>Комментарий<textarea name="message" rows="2"></textarea></label>
  <div class="hstack"><button type="submit">Проверить форму</button><button type="reset" class="outline">Сбросить</button></div>
</form>`,js:`document.querySelector('form').addEventListener('reset',()=>report('Поля сброшены'));`},
  {id:'checkbox-radio',title:'Флажки и радиокнопки',group:'Ввод',description:'Независимые флажки и выбор одного варианта.',html:`<fieldset><legend>Параметры</legend>
  <label><input type="checkbox" checked> Получать новости</label>
  <label><input type="checkbox"> Получать обновления</label>
</fieldset>
<fieldset><legend>Формат письма</legend><div class="hstack">
  <label><input type="radio" name="format" value="HTML" checked> HTML</label>
  <label><input type="radio" name="format" value="Текст"> Текст</label>
</div></fieldset>`,js:`document.addEventListener('change',e=>report(e.target.type==='radio'?'Формат: '+e.target.value:(e.target.checked?'Флажок включён':'Флажок выключен')));`},
  {id:'switch',title:'Переключатели',group:'Ввод',description:'Нативный checkbox с ролью switch.',html:`<div class="vstack">
  <label><input type="checkbox" role="switch" checked> Уведомления</label>
  <label><input type="checkbox" role="switch"> Звуки</label>
  <label><input type="checkbox" role="switch" disabled> Недоступная настройка</label>
</div>`,js:`document.addEventListener('change',e=>report(e.target.checked?'Включено':'Выключено'));`},
  {id:'tabs',title:'Вкладки',group:'Навигация',description:'Переключение панелей мышью и стрелками клавиатуры.',html:`<ot-tabs>
  <div role="tablist" aria-label="Настройки">
    <button role="tab">Профиль</button><button role="tab">Письма</button><button role="tab">Доступ</button>
  </div>
  <div role="tabpanel"><h3>Профиль</h3><p>Имя и сведения об участнике.</p></div>
  <div role="tabpanel"><h3>Письма</h3><label><input type="checkbox" role="switch"> Получать дайджест</label></div>
  <div role="tabpanel"><h3>Доступ</h3><p>Просмотр доступен всем участникам.</p></div>
</ot-tabs>`},
  {id:'dropdown',title:'Выпадающее меню',group:'Навигация',description:'Меню на Popover API с выбором действия.',html:`<ot-dropdown>
  <button popovertarget="demo-menu" aria-haspopup="menu">Действия</button>
  <menu popover id="demo-menu">
    <button role="menuitem" class="ghost" data-result="Выбран профиль" popovertarget="demo-menu" popovertargetaction="hide">Профиль</button>
    <button role="menuitem" class="ghost" data-result="Выбраны настройки" popovertarget="demo-menu" popovertargetaction="hide">Настройки</button>
    <button role="menuitem" class="ghost" popovertarget="demo-menu" popovertargetaction="hide">Закрыть меню</button>
  </menu>
</ot-dropdown>`},
  {id:'dialog',title:'Диалог',group:'Действия',description:'Нативное окно с подтверждением, отменой и Escape.',html:`<button commandfor="demo-dialog" command="show-modal">Открыть диалог</button>
<dialog id="demo-dialog" closedby="any" aria-labelledby="dialog-title">
  <form method="dialog">
    <header><h3 id="dialog-title">Сохранить настройки?</h3></header>
    <p>Это локальный пример подтверждения.</p>
    <footer><button type="button" class="outline" commandfor="demo-dialog" command="close">Отмена</button><button value="confirm">Подтвердить</button></footer>
  </form>
</dialog>`,js:`const dialog=document.querySelector('dialog');
dialog.addEventListener('close',()=>{report(dialog.returnValue==='confirm'?'Подтверждено':'Диалог закрыт');dialog.returnValue='';});`},
  {id:'toast',title:'Уведомления',group:'Обратная связь',description:'Всплывающее сообщение об успехе или ошибке.',html:`<div class="hstack"><button id="success">Показать успех</button><button id="danger" class="outline">Показать ошибку</button><button id="clear" class="ghost">Убрать все</button></div>`,js:`document.querySelector('#success').onclick=()=>ot.toast('Настройки сохранены в примере','Готово',{variant:'success'});
document.querySelector('#danger').onclick=()=>ot.toast('Пример сообщения об ошибке','Не удалось',{variant:'danger'});
document.querySelector('#clear').onclick=()=>ot.toast.clear();`},
  {id:'tooltip',title:'Подсказки',group:'Обратная связь',description:'Подсказки при наведении и фокусе на кнопке.',html:`<div class="hstack"><button title="Сохранить изменения локального примера" data-result="Изменения сохранены">Сохранить</button><button class="outline" title="Подсказка под кнопкой" data-tooltip-placement="bottom" data-result="Нижняя подсказка">Подсказка снизу</button></div>`},
  {id:'accordion',title:'Аккордеон',group:'Содержимое',description:'Раскрывающиеся секции на details и summary.',html:`<details name="help"><summary>Как подключить Oat?</summary><p class="p-4">Добавьте CSS и JS из папки vendor.</p></details>
<details name="help"><summary>Нужен ли сборщик?</summary><p class="p-4">Нет. Откройте самостоятельную HTML-страницу в браузере.</p></details>`},
  {id:'table',title:'Таблица',group:'Содержимое',description:'Заголовки, строки и прокрутка внутри таблицы.',html:`<div class="table"><table>
  <caption>Пример списка файлов</caption>
  <thead><tr><th scope="col">Файл</th><th scope="col">Тип</th><th scope="col">Назначение</th></tr></thead>
  <tbody><tr><th scope="row">oat.min.css</th><td>CSS</td><td>Оформление</td></tr><tr><th scope="row">oat.min.js</th><td>JavaScript</td><td>Поведение</td></tr></tbody>
</table></div>`},
  {id:'card',title:'Карточка',group:'Содержимое',description:'Заголовок, содержимое и действия в article.',html:`<article class="card"><header><h3>Черновик заметки</h3><p>Карточка документа</p></header><p>Проверьте текст перед сохранением.</p><footer class="hstack"><button class="outline" data-result="Черновик отложен">Отложить</button><button data-result="Черновик сохранён">Сохранить</button></footer></article>`},
  {id:'pagination',title:'Пагинация',group:'Навигация',description:'Переключение страниц с текущим aria-current.',html:`<nav aria-label="Страницы"><menu class="buttons">
  <li><button data-page="1" aria-current="page">1</button></li><li><button data-page="2" class="outline">2</button></li><li><button data-page="3" class="outline">3</button></li>
</menu></nav><p id="page-content">Страница 1: кнопки и формы.</p>`,js:`document.querySelectorAll('[data-page]').forEach(button=>button.onclick=()=>{
  document.querySelectorAll('[data-page]').forEach(item=>{item.removeAttribute('aria-current');item.classList.add('outline');});
  button.setAttribute('aria-current','page');button.classList.remove('outline');
  document.querySelector('#page-content').textContent=['Страница 1: кнопки и формы.','Страница 2: меню и вкладки.','Страница 3: таблицы и карточки.'][Number(button.dataset.page)-1];
});`},
  {id:'progress',title:'Прогресс',group:'Обратная связь',description:'Изменяемая полоса выполнения на progress.',html:`<label for="amount">Выполнено</label><input id="amount" type="range" min="0" max="100" value="60"><progress id="progress" value="60" max="100" aria-label="Выполнение"></progress><output id="percent" for="amount">60%</output>`,js:`document.querySelector('#amount').oninput=e=>{document.querySelector('#progress').value=e.target.value;document.querySelector('#percent').textContent=e.target.value+'%';};`},
  {id:'meter',title:'Измеритель',group:'Обратная связь',description:'Значение в диапазоне с порогами low и high.',html:`<label for="level">Уровень</label><input id="level" type="range" min="0" max="100" value="80"><meter id="meter" value="80" min="0" max="100" low="30" high="70" optimum="100" aria-label="Уровень"></meter><output id="reading" for="level">80 из 100</output>`,js:`document.querySelector('#level').oninput=e=>{document.querySelector('#meter').value=e.target.value;document.querySelector('#reading').textContent=e.target.value+' из 100';};`},
  {id:'upload',title:'Выбор файлов',group:'Ввод',description:'Выбор и перетаскивание файлов без загрузки в сеть.',html:`<ot-upload><div data-field class="vstack">
  <input type="file" name="attachments" multiple hidden aria-label="Файлы">
  <strong>Вложения</strong><button type="button" class="outline">Выбрать файлы</button>
  <div data-files><small data-hint>Перетащите файлы сюда</small></div>
</div></ot-upload>`,js:`document.querySelector('ot-upload').addEventListener('change',()=>{const files=document.querySelector('input[type=file]').files;report(files.length?Array.from(files,file=>file.name).join(', '):'Файлы не выбраны');});`},
  {id:'taginput',title:'Ввод тегов',group:'Ввод',description:'Добавление через Enter или запятую, удаление тегов.',html:`<label for="tag-entry">Темы</label><ot-taginput id="tags" value="HTML, Oat"><input id="tag-entry" placeholder="Введите тег и нажмите Enter" maxlength="30"></ot-taginput>`,js:`document.querySelector('#tags').addEventListener('input',e=>report('Теги: '+e.currentTarget.value.join(', ')));`},
  {id:'alert',title:'Сообщения',group:'Обратная связь',description:'Сообщения об успехе, предупреждении и ошибке.',html:`<div class="vstack"><div role="alert" data-variant="success"><strong>Готово.</strong> Пример сохранён.</div><div role="alert" data-variant="warning"><strong>Проверьте данные.</strong> Есть незаполненные поля.</div><div role="alert" data-variant="error"><strong>Ошибка.</strong> Укажите корректную почту.</div></div>`},
  {id:'avatar',title:'Аватары',group:'Содержимое',description:'Инициалы в трёх размерах, без внешних изображений.',html:`<div class="hstack"><figure data-variant="avatar" class="small" aria-label="Анна Смирнова"><abbr title="Анна Смирнова">АС</abbr></figure><figure data-variant="avatar" aria-label="Иван Петров"><abbr title="Иван Петров">ИП</abbr></figure><figure data-variant="avatar" class="large" aria-label="Мария Орлова"><abbr title="Мария Орлова">МО</abbr></figure></div>`},
  {id:'badge',title:'Метки',group:'Содержимое',description:'Компактные статусы и цветовые варианты badge.',html:`<div class="hstack"><span class="badge">Черновик</span><span class="badge outline">На проверке</span><span class="badge" data-variant="success">Готово</span><span class="badge" data-variant="warning">Требует внимания</span><span class="badge" data-variant="danger">Ошибка</span></div>`},
  {id:'breadcrumb',title:'Хлебные крошки',group:'Навигация',description:'Иерархия разделов и текущая страница.',html:`<nav aria-label="Путь к странице"><ol class="unstyled hstack"><li><a href="#home" data-result="Выбран раздел: Главная">Главная</a></li><li aria-hidden="true">/</li><li><a href="#resources" data-result="Выбран раздел: Ресурсы">Ресурсы</a></li><li aria-hidden="true">/</li><li aria-current="page">Oat</li></ol></nav>`},
  {id:'grid',title:'Сетка',group:'Содержимое',description:'Двенадцать колонок и адаптивные контейнеры.',html:`<div class="container"><div class="row"><div class="col-4"><article class="card">Первая треть</article></div><div class="col-4"><article class="card">Вторая треть</article></div><div class="col-4"><article class="card">Третья треть</article></div></div><div class="row"><div class="col-6"><p>Половина строки</p></div><div class="col-6"><p>Половина строки</p></div></div></div>`},
  {id:'sidebar',title:'Боковая панель',group:'Навигация',description:'Сворачиваемая навигация и выбор раздела.',html:`<div data-sidebar-layout="always">
  <header data-topnav><button data-sidebar-toggle aria-controls="side-nav" aria-expanded="false" class="outline">Разделы</button></header>
  <aside data-sidebar id="side-nav"><nav><ul><li><a href="#overview" data-section="Обзор" aria-current="page">Обзор</a></li><li><a href="#documents" data-section="Документы">Документы</a></li></ul></nav></aside>
  <main><h3 id="section-title">Обзор</h3><p>Выберите раздел в боковой панели.</p></main>
</div>`,js:`const layout=document.querySelector('[data-sidebar-layout]');
new MutationObserver(()=>document.querySelector('[data-sidebar-toggle]').setAttribute('aria-expanded',layout.hasAttribute('data-sidebar-open'))).observe(layout,{attributes:true,attributeFilter:['data-sidebar-open']});
document.querySelectorAll('[data-section]').forEach(link=>link.onclick=e=>{e.preventDefault();document.querySelectorAll('[data-section]').forEach(a=>a.removeAttribute('aria-current'));link.setAttribute('aria-current','page');document.querySelector('#section-title').textContent=link.dataset.section;layout.removeAttribute('data-sidebar-open');});`},
  {id:'skeleton',title:'Каркас загрузки',group:'Обратная связь',description:'Заглушки строк и блока до появления содержимого.',html:`<button id="load" class="outline">Показать содержимое</button><div id="placeholder" class="vstack mt-4" role="status" aria-label="Пример загрузки"><div class="skeleton line"></div><div class="skeleton box"></div></div><p id="loaded" hidden>Содержимое готово к просмотру.</p>`,js:`document.querySelector('#load').onclick=()=>{const hidden=document.querySelector('#placeholder').hidden;document.querySelector('#placeholder').hidden=!hidden;document.querySelector('#loaded').hidden=hidden;document.querySelector('#load').textContent=hidden?'Показать содержимое':'Показать каркас';};`},
  {id:'spinner',title:'Индикатор ожидания',group:'Обратная связь',description:'Состояние aria-busy и завершение ожидания.',html:`<div class="hstack"><button id="busy" aria-busy="true" data-spinner="small" disabled>Обработка</button><button id="stop" class="outline">Завершить</button></div>`,js:`document.querySelector('#stop').onclick=()=>{const busy=document.querySelector('#busy');const running=busy.getAttribute('aria-busy')==='true';busy.setAttribute('aria-busy',String(!running));busy.textContent=running?'Готово':'Обработка';document.querySelector('#stop').textContent=running?'Повторить':'Завершить';};`},
  {id:'typography',title:'Типографика',group:'Содержимое',description:'Заголовки, абзацы, списки, цитата и код.',html:`<h1>Заголовок первого уровня</h1><h2>Раздел документа</h2><h3>Подраздел</h3><p>Обычный текст с <strong>выделением</strong> и <em>курсивом</em>.</p><blockquote>Семантическая разметка задаёт структуру документа.</blockquote><ul><li>Первый пункт</li><li>Второй пункт</li></ul><pre><code>&lt;button&gt;Сохранить&lt;/button&gt;</code></pre>`},
  {id:'utilities',title:'Вспомогательные классы',group:'Содержимое',description:'Отступы, выравнивание и расположение элементов.',html:`<div class="vstack gap-4"><div class="hstack justify-between"><strong>Слева</strong><span class="text-light">Справа</span></div><p class="align-center p-4">Текст по центру с внутренним отступом</p><div class="hstack gap-2"><button class="small" data-result="Выбрано первое действие">Первое</button><button class="small outline" data-result="Выбрано второе действие">Второе</button></div></div>`}
];

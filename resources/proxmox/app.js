// Команды формируются для копирования. Сайт их не выполняет.
const el=id=>document.getElementById(id), search=el('search'), type=el('type'), more=el('more');
let rows=[],limit=24;
function node(tag,text,cls=''){
 const e=document.createElement(tag);e.className=cls;e.textContent=text;return e;
}
function card([kind,file,title,tags,cpu,ram,disk]){
 const path='community-scripts/ProxmoxVE/main/'+kind+'/'+file;
 const cmd='bash -c "$(curl -fsSL https://raw.githubusercontent.com/'+path+')"';
 const box=node('article','','resource'), vm=kind==='vm';
 box.style.setProperty('--tone',vm?'#a8c9ff':'#cbe991');
 const values=[cpu&&cpu+' CPU',ram&&ram+' МБ RAM',disk&&disk+' ГБ'].filter(Boolean);
 box.append(node('span',vm?'Виртуальная машина':'Контейнер LXC','meta'),node('h2',title),node('p',values.join(' · ')||file));
 const details=node('details','');
 details.append(node('summary','Команда'),node('code',cmd));
 const actions=node('div','','actions'),copy=node('button','Копировать','launch'),link=node('a','Исходник ↗','source');
 link.href='https://github.com/community-scripts/ProxmoxVE/blob/main/'+kind+'/'+file;
 copy.onclick=async()=>{try{await navigator.clipboard.writeText(cmd);copy.textContent='Скопировано'}catch{details.open=true;copy.textContent='Выделите команду'}};
 actions.append(copy,link);box.append(details,actions);return box;
}
function render(){
 const q=search.value.trim().toLowerCase();
 const found=rows.filter(r=>(!type.value||r[0]===type.value)&&r.slice(1,4).join(' ').toLowerCase().includes(q));
 el('grid').replaceChildren(...found.slice(0,limit).map(card));
 el('count').textContent='Показано '+Math.min(limit,found.length)+' из '+found.length;
 more.hidden=limit>=found.length;
}
search.oninput=type.onchange=()=>{limit=24;render()};
more.onclick=()=>{limit+=24;render()};
fetch('scripts.json').then(r=>r.json()).then(data=>{rows=data;render()}).catch(()=>el('count').textContent='Не удалось загрузить список. Обновите страницу.');
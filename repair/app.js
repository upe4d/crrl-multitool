const el=id=>document.getElementById(id),run=el('run'),save=el('save'),ref=el('ref'),pick=el('file'),status=el('status');
let file,worker,url;
const size=n=>n.toLocaleString('ru-RU')+' байт';
const video=()=>/\.(mp4|mov|m4a|m4b)$/i.test(file?.name);
function reset(){
 worker?.terminate();worker=null;
 if(url)URL.revokeObjectURL(url);
 save.hidden=true;save.removeAttribute('href');status.parentElement.hidden=true;
 run.textContent='Проверить и восстановить';run.disabled=!file;
 el('clear').hidden=!ref.files.length;
}
function show(message){status.textContent=message;status.parentElement.hidden=false}
function choose(f){
 if(!f)return;
 file=f;ref.value='';reset();el('name').textContent=f.name;el('hint').textContent=size(f.size);
 el('video').open=video();ref.disabled=!video();
}
pick.onchange=()=>choose(pick.files[0]);
const drop=el('drop');
drop.ondragover=e=>{e.preventDefault();drop.classList.add('over')};
drop.ondragleave=()=>drop.classList.remove('over');
drop.ondrop=e=>{e.preventDefault();drop.classList.remove('over');choose(e.dataTransfer.files[0])};
ref.onchange=reset;el('clear').onclick=()=>{ref.value='';reset()};
run.onclick=()=>{
 if(worker){reset();return}
 reset();const sample=video()?ref.files[0]:null;
 if(!file.size||sample?.size===0)return show('Файл пуст. Выберите другой.');
 if(file.size+(sample?.size||0)>256*1024**2)return show('Для этой версии выберите файлы общим размером до 256 МБ.');
 const fail=()=>{reset();show(sample?'Не удалось восстановить запись. Проверьте настройки образца.':'Не удалось прочитать файл. Проверьте формат или выберите другую копию.')};
 try{
 worker=new Worker('./worker.js',{type:'module'});
 run.textContent='Отменить';show('Проверяем структуру файла…');
 worker.onerror=fail;
 worker.onmessage=({data:{report:r,blob}})=>{
 if(!r)return fail();
 reset();
 const text={healthy:'Повреждений структуры не обнаружено.',repaired:'Копия готова. Проверьте её перед заменой оригинала.',partially_repaired:'Удалось восстановить только часть данных.',unrecoverable:'Восстановить файл не удалось.'};
 show((text[r.status]||'Проверка завершена.')+'\n'+String(r.detectedFormat).toUpperCase()+' · '+size(file.size)+(blob?' → '+size(blob.size):'')+(video()&&!sample&&r.status==='partially_repaired'?'\nДобавьте исправный ролик и повторите проверку.':''));
 if(blob){url=URL.createObjectURL(blob);save.href=url;save.download='recovered-'+file.name;save.hidden=false}
 };
 worker.postMessage({file,ref:sample});
 }catch{fail()}
};

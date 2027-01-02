import init,{repair_file,repair_video_with_reference} from './repair_wasm.js';
const ready=init();
onmessage=async({data:{file,ref}})=>{
 let result;
 try{
  await ready;
  const bytes=new Uint8Array(await file.arrayBuffer());
  result=ref?repair_video_with_reference(bytes,new Uint8Array(await ref.arrayBuffer()),file.name):repair_file(bytes,file.name);
  const report=JSON.parse(result.reportJson);
  const blob=['repaired','partially_repaired'].includes(report.status)&&result.bytesView().length?new Blob([result.bytesView()],{type:'application/octet-stream'}):null;
  postMessage({report,blob});
 }catch{postMessage({error:true})}finally{result?.free()}
};

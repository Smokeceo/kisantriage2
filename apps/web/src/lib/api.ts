export const MOCK = import.meta.env.VITE_MOCK !== 'false';
export const API_BASE = ((import.meta.env.VITE_API_URL as string | undefined) || '').replace(/\/$/, '');
export type Log = {time:string; message:string};
export type Result = {status:'shortlist_ready'|'uncertain'|'unknown_photo'|'poor_quality'|'unsupported_crop'|'error'|'timeout'; candidates?:string[]};
export function logger(add:(m:string)=>void, message:string){console.info('[KisanTriage]',message); add(message)}
export async function compressPhoto(file:File,log:(m:string)=>void):Promise<Blob>{
 const start=performance.now();log(`compress start · ${(file.size/1024/1024).toFixed(2)} MB`);
 const bitmap=await createImageBitmap(file);const scale=Math.min(1,1024/Math.max(bitmap.width,bitmap.height));const canvas=document.createElement('canvas');canvas.width=Math.round(bitmap.width*scale);canvas.height=Math.round(bitmap.height*scale);const ctx=canvas.getContext('2d');if(!ctx)throw new Error('Canvas unavailable');ctx.drawImage(bitmap,0,0,canvas.width,canvas.height);bitmap.close();const blob=await new Promise<Blob>((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(new Error('JPEG encoding failed')),'image/jpeg',.85));log(`compress end · ${canvas.width}×${canvas.height} · ${(blob.size/1024).toFixed(0)} KB · ${Math.round(performance.now()-start)} ms`);return blob;
}
export async function uploadPhoto(blob:Blob, session:string, slow:boolean, log:(m:string)=>void, total=25000):Promise<Result>{
 const started=performance.now();
 for(let attempt=1;attempt<=2;attempt++){
  const remaining=total-(performance.now()-started);if(remaining<=0)break;
  const controller=new AbortController();const budget=attempt===1?Math.min(11000,remaining):remaining;const timer=setTimeout(()=>controller.abort(),budget);log(`upload start · attempt ${attempt} · ${MOCK?'mock':'POST /api/sessions/'+session+'/photos'}`);
  try{
   if(MOCK){await new Promise<void>((resolve,reject)=>{const t=setTimeout(resolve,slow?30000:950);controller.signal.addEventListener('abort',()=>{clearTimeout(t);reject(new DOMException('Timed out','AbortError'))},{once:true})});log(`response status · mock 200 · ${Math.round(performance.now()-started)} ms elapsed`);clearTimeout(timer);return {status:'uncertain'}}
   const fd=new FormData();fd.append('image',blob,'capture.jpg');fd.append('expected_part','leaf');const response=await fetch(`${API_BASE}/api/sessions/${encodeURIComponent(session)}/photos`,{method:'POST',body:fd,signal:controller.signal});log(`response status · ${response.status} · ${Math.round(performance.now()-started)} ms elapsed`);if(!response.ok)throw new Error(`HTTP ${response.status}`);const data=await response.json();clearTimeout(timer);return data;
  }catch(e){clearTimeout(timer);log(`upload ${e instanceof DOMException&&e.name==='AbortError'?'timeout':'failed'} · ${String(e)} · ${Math.round(performance.now()-started)} ms elapsed`);if(attempt===2){return {status:e instanceof DOMException&&e.name==='AbortError'?'timeout':'error'}};await new Promise(r=>setTimeout(r,500));}
 }
 return {status:'timeout'};
}
export async function transcribeVoice(blob:Blob, log:(m:string)=>void):Promise<string>{
 const base64=await new Promise<string>((resolve,reject)=>{
  const reader=new FileReader();
  reader.onload=()=>{const res=String(reader.result||'');const idx=res.indexOf(',');resolve(idx>=0?res.slice(idx+1):res);};
  reader.onerror=()=>reject(new Error('Audio encoding failed'));
  reader.readAsDataURL(blob);
 });
 const endpoint=`${API_BASE}/api/voice`;
 log(`voice upload start · POST ${endpoint}`);
 const response=await fetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},signal:AbortSignal.timeout(25000),body:JSON.stringify({audio_base64:base64,mime_type:blob.type||'audio/webm'})});
 const data=await response.json().catch(()=>({}));
 log(`voice response · ${response.status}`);
 if(!response.ok)throw new Error(data.error||`HTTP ${response.status}`);
 return String(data.text||'').trim();
}

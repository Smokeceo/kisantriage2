export const SUPABASE_URL='https://ltlrxfoxdmtsawqpklwi.supabase.co';
export const SUPABASE_KEY='sb_publishable_Jr2Jr6jkIONGuaVlPkF7Iw_Atwvs2L-';
let session:{token:string;uid:string}|null=null;
export const getSession=()=>session;
export function setSession(value:typeof session){session=value;window.dispatchEvent(new Event('kt-session'));}
export async function saveScan(crop:string,growth:string,observations:Record<string,string>,text:string,language:string){const s=getSession();if(!s)return;const r=await fetch(SUPABASE_URL+'/rest/v1/crop_scans',{method:'POST',headers:{apikey:SUPABASE_KEY,Authorization:'Bearer '+s.token,'Content-Type':'application/json'},body:JSON.stringify({user_id:s.uid,crop,growth_stage:growth,observations,assessment:{text},language})});if(!r.ok)throw Error('Assessment could not be saved');}

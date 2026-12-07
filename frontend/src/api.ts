import type {CapabilityCatalog,Data,Review,Scenario} from './types';
async function request<T>(path:string,init?:RequestInit):Promise<T>{
  const res=await fetch(path,init);
  if(!res.ok){const body=await res.json().catch(()=>null);throw new Error(typeof body?.detail==='string'?body.detail:`Request failed (${res.status})`);}
  return res.json() as Promise<T>;
}
export const bootstrap=()=>request<Data>('/api/bootstrap');
export const capabilityCatalog=()=>request<CapabilityCatalog>('/api/microsoft-capabilities');
export async function optionalCapabilityCatalog():Promise<CapabilityCatalog|null>{
  try{return await capabilityCatalog();}
  catch(error){console.warn('Optional Microsoft capability context unavailable:',error);return null;}
}
export const simulate=(scenario:Scenario)=>request<{reviews:Review[]}>('/api/scenario',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(scenario)});

import type {CapabilityCatalog,Data,Portfolio,Review,Scenario} from './types';
async function request<T>(path:string,init?:RequestInit):Promise<T>{
  const res=await fetch(path,init);
  if(!res.ok){const body=await res.json().catch(()=>null);throw new Error(typeof body?.detail==='string'?body.detail:`Request failed (${res.status})`);}
  return res.json() as Promise<T>;
}
const scoped=(path:string,portfolio?:string)=>portfolio?`${path}?${new URLSearchParams({portfolio})}`:path;
export const portfolios=()=>request<{portfolios:Portfolio[]}>('/api/portfolios');
export const bootstrap=(portfolio?:string)=>request<Data>(scoped('/api/bootstrap',portfolio));
export const capabilityCatalog=(portfolio?:string)=>request<CapabilityCatalog>(scoped('/api/microsoft-capabilities',portfolio));
export async function optionalCapabilityCatalog(portfolio?:string):Promise<CapabilityCatalog|null>{
  try{return await capabilityCatalog(portfolio);}
  catch(error){console.warn('Optional Microsoft capability context unavailable:',error);return null;}
}
export const simulate=(scenario:Scenario,portfolio?:string)=>request<{reviews:Review[]}>(scoped('/api/scenario',portfolio),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(scenario)});

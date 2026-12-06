export const money=(n:number|null|undefined)=>n==null?'—':n.toLocaleString('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0});
export const compact=(n:number|null|undefined)=>n==null?'—':n.toLocaleString('en-US',{style:'currency',currency:'USD',notation:'compact',maximumFractionDigits:1});
export const num=(n:unknown)=>typeof n==='number'?n.toLocaleString('en-US',{maximumFractionDigits:2}):'—';
export const ratio=(n:number|null|undefined)=>n==null?'—':`${n.toFixed(2)}×`;
export const pct=(n:number|null|undefined)=>n==null?'—':`${(n*100).toFixed(1).replace(/\.0$/,'')}%`;
export const val=(n:unknown,unit:unknown)=>typeof n!=='number'?String(n??'—'):unit==='fraction'?pct(n):String(unit).startsWith('USD')?money(n):`${num(n)}${unit&&unit!=='count'?' '+unit:''}`;
export const short=(id:string)=>(({support:'Support',coding:'Developer',sales:'Sales',operations:'Operations',knowledge:'Knowledge'} as Record<string,string>)[id]??id);
export const human=(s:string)=>s.replaceAll('_',' ').replace(/^./,v=>v.toUpperCase());

import type {ReactNode} from 'react';
import type {Review,Rating} from './types';
import {compact,ratio,short} from './format';
export function Metric({label,value,sub}:{label:string;value:ReactNode;sub?:ReactNode}){return <div className="metric"><div className="eyebrow">{label}</div><div className="metric-value">{value}</div>{sub&&<div className="muted small">{sub}</div>}</div>}
export function RatingLabel({rating}:{rating:Rating|string}){return <span className={`rating ${rating.toLowerCase()}`}><span className="dot"/>{rating}</span>}
export function Button({children,onClick,primary=false,disabled=false}:{children:ReactNode;onClick:()=>void;primary?:boolean;disabled?:boolean}){return <button type="button" className={primary?'button primary':'button'} onClick={onClick} disabled={disabled}>{children}</button>}
export function Metrics({review}:{review:Review}){const e=review.economics,p=review.projection;return <div className="metrics four"><Metric label={p.active?"Projected monthly cost":"Monthly cost"} value={compact(p.cost)} sub={p.active?`Recorded ${compact(e.recurring_cost)}`:undefined}/><Metric label={p.active?"Projected monthly value":"Recorded monthly value"} value={compact(p.benefit)} sub={p.active?`Recorded ${compact(e.estimated_benefit)}`:undefined}/><Metric label={p.active?"Projected value / cost":"Value / cost"} value={ratio(p.ratio)}/><Metric label="Recorded evidence" value={<RatingLabel rating={e.evidence_rating}/>}/></div>}
export function Quadrant({reviews,hurdle,selected,onSelect}:{reviews:Review[];hurdle:number;selected:string;onSelect:(id:string)=>void}){
  const W=760,H=375,L=64,R=25,T=25,B=47, cw=W-L-R,ch=H-T-B;
  const max=Math.max(3,hurdle*1.5,...reviews.flatMap(r=>[r.projection.ratio??0,r.economics.benefit_to_cost??0]).map(v=>v*1.15));
  const min=Math.min(0,...reviews.flatMap(r=>[r.projection.ratio??0,r.economics.benefit_to_cost??0]).map(v=>v*1.15));
  const x=(n:number)=>L+(n+.5)*cw/4,y=(n:number)=>T+(max-n)/(max-min)*ch;
  const div=x(2.5),cut=y(hurdle),right=W-R,bottom=H-B;
  const quadrants=[{x:L,y:T,w:div-L,h:cut-T,label:'INVESTIGATE',color:'#9b7322'},{x:div,y:T,w:right-div,h:cut-T,label:'SCALE',color:'#27775b'},{x:L,y:cut,w:div-L,h:bottom-cut,label:'RECONSIDER',color:'#a55757'},{x:div,y:cut,w:right-div,h:bottom-cut,label:'OPTIMIZE',color:'#376eb1'}];
  const visible=reviews.filter(r=>r.projection.ratio!=null&&r.rating_position>0);
  const labelY=new Map<string,number>();
  for(const rating of [1,2,3]){const group=visible.filter(r=>r.rating_position===rating).sort((a,b)=>y(a.projection.ratio!)-y(b.projection.ratio!));let previous=T+18;for(const r of group){const place=Math.max(previous+18,y(r.projection.ratio!)-14);labelY.set(r.review_id,place);previous=place;}if(previous>bottom-6){const shift=previous-(bottom-6);for(const r of group)labelY.set(r.review_id,labelY.get(r.review_id)!-shift);}}
  return <svg className="quadrant" viewBox={`0 0 ${W} ${H}`} role="group" aria-label="Investment decision matrix, select workload bubbles">
    {quadrants.map(q=><g key={q.label}><rect x={q.x} y={q.y} width={q.w} height={q.h} fill={q.color} opacity=".075"/><text x={q.x+12} y={q.y+19} fill={q.color} fontSize="11" fontWeight="700" letterSpacing="1">{q.label}</text></g>)}
    {Array.from(new Set([min,0,hurdle,max])).sort((a,b)=>a-b).map(v=><g key={v}><line x1={L} x2={right} y1={y(v)} y2={y(v)} stroke="#d5dce4" strokeDasharray={v===hurdle?'5 4':'0'}/><text x={L-9} y={y(v)+4} textAnchor="end" className="svg-axis">{Number(v.toFixed(2))}×</text></g>)}
    <line x1={div} x2={div} y1={T} y2={bottom} stroke="#a7b6c5" strokeDasharray="5 4"/>
    {['Unknown','Weak','Partial','Strong'].map((s,i)=><text key={s} x={x(i)} y={bottom+20} textAnchor="middle" className="svg-axis">{s}</text>)}
    <text x={(L+right)/2} y={H-5} className="svg-axis" textAnchor="middle">Recorded evidence strength</text><text transform={`translate(14 ${(T+bottom)/2}) rotate(-90)`} textAnchor="middle" className="svg-axis">Value / cost</text>
    {visible.map(r=>{const px=x(r.rating_position),py=y(r.projection.ratio!),rad=7+Math.sqrt(r.projection.cost/80000)*7,active=r.review_id===selected;const color=({Scale:'#27775b',Optimize:'#376eb1',Investigate:'#9b7322',Reconsider:'#a55757'} as Record<string,string>)[r.projected_assessment.quadrant]??'#718096';const ly=labelY.get(r.review_id)??py-14;return <g key={r.review_id} role="button" tabIndex={0} aria-label={`${r.name}, ${ratio(r.projection.ratio)}, ${r.projected_assessment.quadrant}`} onClick={()=>onSelect(r.review_id)} onKeyDown={e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();onSelect(r.review_id)}}} className="bubble">
      {r.projection.active&&r.economics.benefit_to_cost!=null&&<><circle cx={px} cy={y(r.economics.benefit_to_cost)} r={rad} stroke={color} strokeDasharray="3 3" fill="none"/><line x1={px} x2={px} y1={y(r.economics.benefit_to_cost)} y2={py} stroke={color} strokeDasharray="3 3"/></>}
      {active&&<circle cx={px} cy={py} r={rad+5} fill="none" stroke="#172a44" strokeWidth="1.5"/>}<circle cx={px} cy={py} r={rad} fill={color} fillOpacity={active?.92:.68} stroke="white" strokeWidth="1.5"/><line x1={px-16} y1={py} x2={px-26} y2={ly-3} stroke={color} strokeOpacity=".55"/><text x={px-28} y={ly} textAnchor="end" className="bubble-label">{short(r.workload_id)} · {ratio(r.projection.ratio)}</text><title>{r.name}: {r.projection.active?'projected':'recorded'} {compact(r.projection.benefit)} value, {compact(r.projection.cost)} cost</title></g>})}
  </svg>
}

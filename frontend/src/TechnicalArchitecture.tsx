import {useRef,useState} from 'react';
import type {KeyboardEvent,PointerEvent} from 'react';
import type {CapabilityCatalog} from './types';
import {workloadMapping} from './capabilities';
import {ProductDetail} from './ProductDetail';
import {technicalNodes as agentNodes,technicalEdges as agentEdges,coworkTechnicalNodes,coworkTechnicalEdges,technicalApplicability} from './architectureTopology';
import {technicalLayout as agentLayout,technicalRoutes as agentRoutes,coworkTechnicalLayout,coworkTechnicalRoutes} from './technicalLayout';

const initial={x:0,y:0,scale:1};

function NeutralIcon({x,y,id}:{x:number;y:number;id:string}){
  const data=['enterprise','dataverse','storage','contract','exports','noncloud'].includes(id);
  const shield=['entra','defender','purview'].includes(id);
  const chart=['powerbi','evaluations'].includes(id);
  return <g className="technical-neutral-icon" transform={`translate(${x} ${y})`} aria-hidden="true">
    {data?<><ellipse cx="10" cy="5" rx="7" ry="3"/><path d="M3 5v10c0 4 14 4 14 0V5M3 10c0 4 14 4 14 0"/></>:
      shield?<path d="M10 1 17 4v5c0 5-3 8-7 10C6 17 3 14 3 9V4z M7 10l2 2 4-5"/>:
      chart?<><path d="M3 17h15M5 14V9m5 5V5m5 9V2"/></>:
      id==='finops'?<><circle cx="10" cy="10" r="8"/><path d="M12.5 6.5c-1-1-4-1-4 1 0 2 4 1 4 3s-3 3-5 1.5M10 4v11"/></>:
      id==='dynamics'?<><rect x="3" y="3" width="14" height="14" rx="2"/><path d="M3 8h14M8 3v14"/></>:
      id==='fabric'?<><rect x="2" y="3" width="5" height="5" rx="1"/><rect x="13" y="3" width="5" height="5" rx="1"/><rect x="8" y="13" width="5" height="5" rx="1"/><path d="M7 5.5h6M10.5 8v5"/></>:
      id==='action'?<><rect x="3" y="3" width="14" height="14" rx="2"/><path d="m6 10 3 3 5-6"/></>:
      <><rect x="2" y="3" width="16" height="14" rx="2"/><path d="m6 7 3 3-3 3m5 0h4"/></>}
  </g>;
}

export function TechnicalArchitecture({catalog,scope,cowork=false}:{catalog:CapabilityCatalog|null;scope:string;cowork?:boolean}){
  const technicalNodes=cowork?coworkTechnicalNodes:agentNodes,technicalEdges=cowork?coworkTechnicalEdges:agentEdges;
  const technicalLayout=cowork?coworkTechnicalLayout:agentLayout,technicalRoutes=cowork?coworkTechnicalRoutes:agentRoutes;
  const secondary=technicalNodes.filter(node=>!technicalLayout.some(place=>place.id===node.id));
  const [selection,setSelection]=useState<{type:'node'|'edge';id:string}>({type:'node',id:'fabric'});
  const [detailsOpen,setDetailsOpen]=useState(false);
  const [viewport,setViewport]=useState(initial);
  const drag=useRef<{x:number;y:number;originX:number;originY:number}|null>(null);
  const svg=useRef<SVGSVGElement>(null);
  const applicable=technicalApplicability(catalog,scope,technicalNodes);
  const selectedNode=selection.type==='node'?technicalNodes.find(node=>node.id===selection.id):undefined;
  const selectedEdge=selection.type==='edge'?technicalEdges.find(edge=>edge.id===selection.id):undefined;
  const product=catalog?.capabilities.find(item=>item.id===selectedNode?.capability);
  const mapping=workloadMapping(catalog,scope);
  function choose(type:'node'|'edge',id:string){setSelection({type,id});setDetailsOpen(true)}
  function zoom(factor:number){setViewport(v=>({...v,scale:Math.max(.65,Math.min(4,v.scale*factor))}))}
  function startPan(event:PointerEvent<SVGSVGElement>){
    if(event.target!==event.currentTarget)return;
    drag.current={x:event.clientX,y:event.clientY,originX:viewport.x,originY:viewport.y};
    event.currentTarget.setPointerCapture(event.pointerId);
  }
  function movePan(event:PointerEvent<SVGSVGElement>){
    const matrix=svg.current?.getScreenCTM();
    if(!drag.current||!matrix)return;
    setViewport(v=>({...v,x:drag.current!.originX+(event.clientX-drag.current!.x)/matrix.a,y:drag.current!.originY+(event.clientY-drag.current!.y)/matrix.d}));
  }
  function activate(event:KeyboardEvent<SVGGElement>,type:'node'|'edge',id:string){
    if(event.key==='Enter'||event.key===' '){event.preventDefault();choose(type,id)}
  }
  function panWithKeyboard(event:KeyboardEvent<SVGSVGElement>){
    if(event.target!==event.currentTarget)return;
    const offsets:Record<string,[number,number]>={ArrowLeft:[30,0],ArrowRight:[-30,0],ArrowUp:[0,30],ArrowDown:[0,-30]};
    const offset=offsets[event.key];
    if(offset){event.preventDefault();setViewport(v=>({...v,x:v.x+offset[0],y:v.y+offset[1]}))}
  }
  return <div className="technical-workspace">
    <section className="panel technical-diagram" aria-label="Interactive technical architecture">
      <div className="technical-toolbar"><span className="small muted">Illustrative pathways · drag background or use arrow keys to pan</span><div className="actions">
        <button type="button" onClick={()=>zoom(1.2)} aria-label="Zoom in">+</button>
        <button type="button" onClick={()=>zoom(1/1.2)} aria-label="Zoom out">−</button>
        <button type="button" onClick={()=>setViewport(initial)}>Fit to view</button>
        <button type="button" onClick={()=>{setViewport(initial);setSelection({type:'node',id:'fabric'});setDetailsOpen(false)}}>Reset</button>
        <button type="button" aria-expanded={detailsOpen} aria-controls={detailsOpen?'technical-details':undefined} onClick={()=>setDetailsOpen(open=>!open)}>{detailsOpen?'Hide details':'Show details'}</button>
      </div></div>
      <svg ref={svg} className="technical-svg" viewBox="0 0 1400 490" role="group" tabIndex={0} aria-label="Technical architecture diagram, use arrow keys to pan" onKeyDown={panWithKeyboard} onPointerDown={startPan} onPointerMove={movePan} onPointerUp={()=>{drag.current=null}} onPointerCancel={()=>{drag.current=null}}>
        <defs><marker id="technical-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z"/></marker></defs>
        <g transform={`translate(${viewport.x} ${viewport.y}) scale(${viewport.scale})`}>
          <g className="technical-boundaries" aria-hidden="true">
            <rect className="technical-governance-band" x="12" y="6" width="1376" height="64" rx="8"/>
            <rect x="12" y="80" width="480" height="365" rx="8"/>
            <rect className="technical-platform-boundary" x="530" y="80" width="230" height="365" rx="8"/>
            <rect className="technical-custom-boundary" x="780" y="80" width="250" height="365" rx="8"/>
            <rect x="1050" y="80" width="338" height="365" rx="8"/>
            <text x="28" y="102">{cowork?'01 · COWORK AND EVIDENCE SOURCES':'01 · AGENTS AND EVIDENCE SOURCES'}</text>
            <text x="547" y="102">02 · DATA PLATFORM</text>
            <text x="797" y="102">03 · VALUE ENGINE</text>
            <text x="1067" y="102">04 · EXPERIENCE AND ACTION</text>
            <text x="28" y="250" className="technical-group-label">{cowork?'CREDIT USAGE AND BILLED COSTS':'CLOUD AND NON-CLOUD COSTS'}</text>
            <text x="28" y="351" className="technical-group-label">AUTHORITATIVE BUSINESS AND FINANCE</text>
            <text x="552" y="128" className="technical-boundary-label">Microsoft Fabric · optional</text>
            <text x="552" y="367" className="technical-group-label">Integration preserves source provenance</text>
            <text x="802" y="128" className="technical-boundary-label">AI Value Loop · custom</text>
            <text x="802" y="367" className="technical-group-label">Reference application, not a Microsoft product</text>
            <text x="450" y="477" className="technical-feedback-label">AUTHORIZED CHANGE → UPDATED EVIDENCE → REASSESSMENT</text>
          </g>
          {technicalRoutes.map(route=>{
            const edge=technicalEdges.find(item=>item.id===route.id)!;
            const a=technicalNodes.find(node=>node.id===edge.source)!,b=technicalNodes.find(node=>node.id===edge.target)!;
            const active=selectedEdge?.id===edge.id||Boolean(selectedNode&&(edge.source===selectedNode.id||edge.target===selectedNode.id));
            const mapped=scope&&catalog&&applicable.has(edge.source)&&applicable.has(edge.target);
            return <g key={edge.id} role="button" tabIndex={0} aria-label={`Connection ${a.label} to ${b.label}: ${edge.kind}`} onClick={()=>choose('edge',edge.id)} onKeyDown={event=>activate(event,'edge',edge.id)} className={`technical-edge ${edge.kind} ${active&&detailsOpen?'active':''} ${mapped?'mapped':''}`}>
              <path d={route.path} className="technical-edge-hit"/><path d={route.path} className="technical-edge-line" markerEnd="url(#technical-arrow)"/>
            </g>;
          })}
          {technicalLayout.map(place=>{
            const node=technicalNodes.find(item=>item.id===place.id)!;
            const related=selectedEdge&&(selectedEdge.source===node.id||selectedEdge.target===node.id);
            return <g key={node.id} role="button" tabIndex={0} aria-label={`${place.label??node.label}${scope&&applicable.has(node.id)?', workload pathway':''}`} aria-pressed={detailsOpen&&selectedNode?.id===node.id} onClick={()=>choose('node',node.id)} onKeyDown={event=>activate(event,'node',node.id)} className={`technical-node ${detailsOpen&&(selectedNode?.id===node.id||related)?'active':''} ${scope&&applicable.has(node.id)?'mapped':''}`}>
              <rect x={place.x} y={place.y} width={place.width} height={place.height} rx="6"/>
              {node.icon?<image href={`./architecture-icons/${node.icon}`} x={place.x+8} y={place.y+(place.height-25)/2} width="25" height="25" preserveAspectRatio="xMidYMid meet"/>:<NeutralIcon x={place.x+10} y={place.y+(place.height-20)/2} id={node.id}/>}
              <text x={place.x+40} y={place.y+(place.subtitle?place.height/2-(place.subtitle2?11:4):place.height/2+4)}>{place.label??node.label}</text>
              {place.subtitle&&<text className="technical-node-subtitle" x={place.x+40} y={place.y+place.height/2+(place.subtitle2?5:12)}>{place.subtitle}</text>}
              {place.subtitle2&&<text className="technical-node-subtitle" x={place.x+40} y={place.y+place.height/2+21}>{place.subtitle2}</text>}
            </g>;
          })}
        </g>
      </svg>
      <div className="technical-legend"><span><i className="technical-key documented"/> Documented</span><span><i className="technical-key configurable"/> Configurable</span><span><i className="technical-key custom"/> Partner-built</span><span>Green: workload pathway</span><span>Fabric is optional · AI Value Loop is custom</span></div>
      {secondary.length>0&&<details className="technical-secondary"><summary>More products</summary><div className="technical-secondary-buttons">{secondary.map(node=><button type="button" key={node.id} onClick={()=>choose('node',node.id)} className={scope&&applicable.has(node.id)?'mapped':''}>{node.label}</button>)}</div></details>}
    </section>
    {detailsOpen&&<aside id="technical-details" className="panel architecture-detail technical-details" aria-label="Technical architecture details">
      <div className="between"><div className="eyebrow">{selectedEdge?`${selectedEdge.kind} connection`:'Selected component'}</div><button type="button" className="technical-close" onClick={()=>setDetailsOpen(false)} aria-label="Close details">×</button></div>
      {selectedNode&&<><h2>{selectedNode.label}</h2>
        {selectedNode.detail&&<p className="small">{selectedNode.detail}</p>}
        {product?<ProductDetail product={product}/>:selectedNode.capability&&<p className="small muted">Catalog details unavailable.</p>}
        {technicalEdges.some(edge=>edge.source===selectedNode.id||edge.target===selectedNode.id)&&<details>
          <summary>Incoming and outgoing connections</summary>
          <div className="architecture-product-picker">{technicalEdges.filter(edge=>edge.source===selectedNode.id||edge.target===selectedNode.id).map(edge=><button type="button" key={edge.id} onClick={()=>choose('edge',edge.id)}>{technicalNodes.find(node=>node.id===edge.source)?.label} → {technicalNodes.find(node=>node.id===edge.target)?.label}<span>{edge.kind}</span></button>)}</div>
        </details>}
      </>}
      {selectedEdge&&<><h2>{technicalNodes.find(n=>n.id===selectedEdge.source)?.label} → {technicalNodes.find(n=>n.id===selectedEdge.target)?.label}</h2>
        <div className="detail"><div className="eyebrow">Integration mechanism</div>{selectedEdge.mechanism}</div>
        <div className="detail"><div className="eyebrow">Prerequisites and limitations</div>{selectedEdge.limitation}</div>
        {selectedEdge.url&&<details><summary>Official documentation</summary><a href={selectedEdge.url} target="_blank" rel="noopener noreferrer">Microsoft Learn ↗</a></details>}
      </>}
      {mapping&&<details className="architecture-workload-note"><summary>Workload implementation opportunity</summary><p className="small">{mapping.deployment.rationale}</p><p className="small">{mapping.interventions.map(item=>item.note).join(' ')}</p></details>}
      <div className="architecture-legend">Highlighted pathways are catalog-based possibilities, not deployed integrations or evidence provenance.</div>
    </aside>}
  </div>;
}

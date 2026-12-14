import type {CapabilityCatalog,Node} from './types';
import {evidenceCapabilities,mapped,resolve,roleLabels,workloadMapping} from './capabilities';
import type {PathwayItem} from './capabilities';

export function TechnologyIndicator({product,context}:{product:string;context?:string}){
  return <span className="technology-indicator" title={context} aria-label={context?`${product}: ${context}`:undefined}>{product}</span>;
}

export function CapabilityPathway({items,title='Microsoft implementation pathway',note}:{items:PathwayItem[];title?:string;note?:string}){
  if(!items.length)return null;
  return <section className="technology-pathway" aria-label={title}>
    <div className="technology-heading"><span className="eyebrow">{title}</span><span className="technology-context">Illustrative · not connected</span></div>
    <div className="technology-indicators">{items.map(({capability,role})=><TechnologyIndicator key={capability.id} product={capability.product} context={role?roleLabels[role]:undefined}/>)}</div>
    <details className="technology-details"><summary>Explore pathway details</summary>
      {note&&<p>{note}</p>}
      {items.map(({capability,note:itemNote,kind,role})=><div className="technology-detail" key={capability.id}>
        <strong>{capability.product}</strong><span className="technology-kind">{kind??capability.capability_kind} pathway</span>
        {role&&<div className="eyebrow">{roleLabels[role]}</div>}
        {itemNote&&<p>{itemNote}</p>}
        <p><b>Contribution:</b> {capability.contribution}</p>
        <p><b>Partner opportunity:</b> {capability.partner_opportunity}</p>
        <p><b>Limitations:</b> {capability.limitations}</p>
        <div className="technology-links">{capability.documentation.map((url,i)=><a key={url} href={url} target="_blank" rel="noopener noreferrer">Microsoft Learn{capability.documentation.length>1?` ${i+1}`:''} ↗</a>)}</div>
      </div>)}
    </details>
  </section>;
}

export function WorkloadTechnologyContext({catalog,workloadId,cowork=false}:{catalog:CapabilityCatalog|null;workloadId:string;cowork?:boolean}){
  if(!catalog)return null;
  const workload=workloadMapping(catalog,workloadId);
  if(!workload)return null;
  const deployment=resolve(catalog,[workload.deployment.capability_id]);
  const governance=resolve(catalog,workload.governance.capability_ids);
  if(!deployment.length&&!governance.length)return null;
  return <div className="workload-technology">
    <div className="technology-heading"><span className="eyebrow">Possible Microsoft pathway</span><span className="technology-context">Illustrative</span></div>
    {deployment.length>0&&<div className="technology-row"><span>{cowork?'Knowledge work':'Agent development'}</span><TechnologyIndicator product={deployment[0].capability.product}/></div>}
    {governance.length>0&&<div className="technology-row"><span>Potential governance</span><TechnologyIndicator product={governance[0].capability.product}/></div>}
    <details className="technology-details"><summary>Platform and governance details</summary><p>{workload.deployment.rationale}</p><p>{workload.governance.note}</p><p>Not deployed or registered by this demo.</p><div className="technology-indicators">{governance.map(({capability})=><TechnologyIndicator key={capability.id} product={capability.product}/>)}</div></details>
  </div>;
}

export function EvidenceTechnology({catalog,workloadId,node}:{catalog:CapabilityCatalog|null;workloadId:string;node:Node}){
  if(!catalog)return null;
  return <CapabilityPathway items={evidenceCapabilities(catalog,workloadId,node)} key={node.id}/>;
}

export function InterventionTechnology({catalog,workloadId,reviewId,proposalId}:{catalog:CapabilityCatalog|null;workloadId:string;reviewId:string;proposalId:string}){
  if(!catalog)return null;
  const intervention=workloadMapping(catalog,workloadId)?.interventions.find(item=>item.review_id===reviewId&&item.proposal_id===proposalId);
  if(!intervention)return null;
  return <CapabilityPathway title="Potential intervention pathway" items={resolve(catalog,intervention.capability_ids)} note={intervention.note}/>;
}

export function ReassessmentTechnology({catalog,workloadId}:{catalog:CapabilityCatalog|null;workloadId:string}){
  if(!catalog)return null;
  const workload=workloadMapping(catalog,workloadId);
  if(!workload)return null;
  const mappings=workload.evidence_mappings.filter(mapping=>mapping.evidence_types.some(stage=>['Authorized decision','Action','Reassessment'].includes(stage))||
    (mapping.evidence_types.includes('Source evidence')&&catalog.capabilities.find(capability=>capability.id===mapping.capability_id)?.category==='Data integration'));
  return <CapabilityPathway title="Potential approval, monitoring and review" items={mapped(catalog,mappings)}/>;
}

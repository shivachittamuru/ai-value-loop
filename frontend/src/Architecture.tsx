import {useState} from 'react';
import type {Capability,CapabilityCatalog,Review} from './types';
import {Button} from './components';
import {TechnologyIndicator} from './Technology';
import {applicableIds,workloadMapping} from './capabilities';
import {ProductDetail} from './ProductDetail';
import {TechnicalArchitecture} from './TechnicalArchitecture';

type SectionId = 'build'|'governance'|'context'|'execution'|'cost'|'quality'|'business'|'integration'|'value'|'feedback';
type ArchitectureSection = {id:SectionId;title:string;categories:string[];contribution:string;opportunity:string;limitation:string};
const sections:ArchitectureSection[]=[
  {id:'build',title:'Build and run',categories:['Agent development'],contribution:'Agents perform work through tools and enterprise workflows. Custom and third-party agents can participate through partner-built adapters.',opportunity:'Choose an agent platform and instrument its workload boundary.',limitation:'Third-party agent support and integration must be assessed separately; no registration is assumed.'},
  {id:'governance',title:'Cross-cutting agent governance',categories:['Agent governance'],contribution:'Identity, access, security and data protection span the agent and evidence lifecycle.',opportunity:'Agree ownership, least-privilege access and supported governance coverage.',limitation:'Governance is not a mandatory telemetry routing layer. Supported agent types, licenses and tenant configuration determine coverage.'},
  {id:'context',title:'Microsoft IQ enterprise context',categories:['Enterprise context'],contribution:'Work IQ, Fabric IQ, Foundry IQ and Web IQ provide distinct kinds of work, business, knowledge and web context for supported agents.',opportunity:'Select relevant context capabilities and assess supported agent surfaces, source permissions and tenant prerequisites.',limitation:'Optional context is not an evidence, telemetry or storage hop. Availability and integration vary; it does not validate evidence or attribute financial outcomes.'},
  {id:'execution',title:'Tokenomics and execution',categories:['Tokenomics and observability'],contribution:'Correlate available traces, calls, usage and retries with the workload and observation period.',opportunity:'Map instrumented signals to execution evidence without inferring accepted work.',limitation:'Available telemetry differs by platform and instrumentation.'},
  {id:'cost',title:'FinOps and cost attribution',categories:['FinOps'],contribution:'Allocate eligible cloud charges and reconcile them with the full delivery cost boundary.',opportunity:'Join cost exports and allocations with finance and labor records.',limitation:'Cloud charges and FOCUS-compatible data are not total workload costs.'},
  {id:'quality',title:'Operations and quality',categories:['Quality and operations'],contribution:'Assess technical quality, service health, operational controls and fallback readiness.',opportunity:'Configure representative evaluations and operational review triggers.',limitation:'Technical evaluation is not business acceptance; continuity still requires organizational testing.'},
  {id:'business',title:'Business outcomes and finance',categories:['Business evidence'],contribution:'Enterprise systems remain authoritative for business work, transactions, workforce and financial records.',opportunity:'Define acceptance, comparison populations and finance-substantiated value.',limitation:'Outcome attribution, financial valuation and realization remain organizational responsibilities.'},
  {id:'integration',title:'Evidence integration',categories:['Data integration'],contribution:'Stable workload identity → evidence correlation → normalization → validation. Microsoft Fabric is a potential integration and analytical data layer.',opportunity:'Build governed source adapters and preserve record provenance and review periods.',limitation:'Fabric is optional. Customer-owned systems remain authoritative; integration does not establish evidence quality.'},
  {id:'value',title:'Value-to-Action',categories:['Analytics'],contribution:'Common evidence contract → AI Value Loop → evidence, economic value and decision support. Optional analytics can reuse reviewed outputs.',opportunity:'Implement the platform-independent evidence contract and connect reviewed records to decisions.',limitation:'AI Value Loop is a reference application, not an official Microsoft product. Investment authorization belongs to the organization.'},
  {id:'feedback',title:'Operational feedback loop',categories:['Action and reassessment','Quality and operations'],contribution:'Authorized interventions → monitoring and reassessment triggers → updated evidence → subsequent decisions.',opportunity:'Connect accountable owners, human approval and delivery workflows to the next evidence review.',limitation:'Recommendations are not authorization. Monitoring and workflow tools are not connected by this demo.'},
];

function sectionCapabilities(catalog:CapabilityCatalog|null, section:ArchitectureSection):Capability[]{
  return catalog?.capabilities.filter(item=>section.categories.includes(item.category)&&
    (section.id!=='feedback'||item.category==='Action and reassessment'||item.evidence_types.includes('Reassessment')))??[];
}

export function Architecture({catalog,reviews,scope,onScope,onEvidence}:{catalog:CapabilityCatalog|null;reviews:Review[];scope:string;onScope:(id:string)=>void;onEvidence:()=>void}){
  const [selected,setSelected]=useState<SectionId>('integration');
  const [productId,setProductId]=useState<string|null>(null);
  const [view,setView]=useState<'flow'|'technical'>('flow');
  const section=sections.find(item=>item.id===selected)!;
  const mapping=workloadMapping(catalog,scope);
  const applicable=applicableIds(catalog,scope);
  const allProducts=sectionCapabilities(catalog,section);
  const products=scope&&section.id!=='context'?allProducts.filter(item=>applicable.has(item.id)):allProducts;
  const product=products.find(item=>item.id===productId);
  const workloads=reviews.filter((item,index)=>reviews.findIndex(other=>other.workload_id===item.workload_id)===index);
  const contextNotes=mapping?.evidence_mappings.filter(item=>products.some(product=>product.id===item.capability_id))??[];
  function choose(id:SectionId){setSelected(id);setProductId(null)}
  function tile(id:SectionId){
    const item=sections.find(section=>section.id===id)!;
    const capabilities=sectionCapabilities(catalog,item);
    const active=scope?capabilities.filter(capability=>applicable.has(capability.id)):capabilities;
    const highlighted=Boolean(scope&&(active.length||id==='value'||id==='integration'||id==='feedback'));
    return <button type="button" className={`architecture-tile ${id==='context'?'architecture-context-tile':''} ${selected===id?'selected':''} ${highlighted?'applicable':''}`} aria-pressed={selected===id} onClick={()=>choose(id)}>
      <span className="architecture-tile-heading"><strong>{item.title}</strong>{scope&&<span className="architecture-match">{highlighted?'Pathway':'No catalog mapping'}</span>}</span>
      {id==='build'&&<span className="small muted">Custom and third-party agents · partner-built adapters</span>}
      {id==='context'&&<span className="small muted">Work IQ · Fabric IQ · Foundry IQ · Web IQ · optional, not workload-mapped</span>}
      {id==='value'&&<span className="architecture-contract">Common evidence contract · AI Value Loop</span>}
      {id==='integration'&&<span className="small muted">Identity · correlation · normalization · validation</span>}
      {id==='feedback'&&<span className="small muted">Authorize · intervene · monitor · reassess</span>}
      {id!=='context'&&<span className="technology-indicators">{active.slice(0,2).map(capability=><TechnologyIndicator key={capability.id} product={capability.product}/>)}{active.length>2&&<span className="technology-more">+{active.length-2}</span>}</span>}
    </button>;
  }
  return <div className="page architecture-page">
    <div className="page-heading"><div><div className="eyebrow">Partner implementation blueprint · Illustrative, not connected</div><h1>Reference Architecture</h1></div>
      <div className="actions"><select aria-label="Architecture workload" value={scope} onChange={event=>{onScope(event.target.value);setProductId(null)}}><option value="">Entire ecosystem</option>{workloads.map(workload=><option value={workload.workload_id} key={workload.workload_id}>{workload.name}</option>)}</select>{scope&&<Button onClick={onEvidence}>Explore workload evidence →</Button>}</div>
    </div>
    {!catalog&&<div className="small muted" role="status">Capability catalog unavailable or loading. The blueprint remains available; product pathways are hidden.</div>}
    <div className="architecture-tabs" role="group" aria-label="Architecture view">
      <button type="button" aria-pressed={view==='flow'} onClick={()=>setView('flow')}>Evidence Flow</button>
      <button type="button" aria-pressed={view==='technical'} onClick={()=>setView('technical')}>Technical Architecture</button>
    </div>
    {view==='technical'?<TechnicalArchitecture catalog={catalog} scope={scope}/>:<>
    <div className="architecture-workspace">
      <section className="panel architecture-diagram" aria-label="Interactive reference architecture">
        <div className="architecture-governance">{tile('governance')}<span className="small muted">Cross-cutting coverage, not a telemetry hop</span></div>
        <div className="architecture-context-band">{tile('context')}<span className="small muted">Shared context capability; it does not route or validate evidence</span></div>
        {tile('build')}
        <div className="architecture-connector" aria-label="Agents and enterprise systems provide evidence">↓ <span>Agent signals + authoritative enterprise records</span></div>
        <div className="architecture-cycle">
        <div className="architecture-feedback-rail" aria-hidden="true">→</div>
        <div className="architecture-flow">
        <div className="architecture-inputs">{(['execution','cost','quality','business'] as const).map(id=><div key={id}>{tile(id)}</div>)}</div>
        <div className="architecture-connector">↓ <span>Source adapters · preserve provenance</span></div>
        {tile('integration')}
        <div className="architecture-connector">↓ <span>Validated evidence · platform-independent contract</span></div>
        {tile('value')}
        <div className="architecture-connector">↓ <span>Organizational authorization</span></div>
        {tile('feedback')}
        <div className="architecture-return" aria-label="Updated evidence returns to evidence inputs">↶ Updated evidence returns to the four inputs and informs subsequent decisions</div>
        </div></div>
      </section>
      <aside className="panel architecture-detail" aria-label="Architecture component details" key={`${selected}:${scope}`}>
        <div className="eyebrow">Selected component</div><h2>{section.title}</h2><p className="small">{section.contribution}</p>
        <div className="detail"><div className="eyebrow">Partner implementation opportunity</div>{section.opportunity}</div>
        {mapping&&<details className="architecture-workload-note"><summary>Workload pathway</summary><p className="small">{selected==='build'?mapping.deployment.rationale:selected==='governance'?mapping.governance.note:contextNotes.length?contextNotes.map(item=>item.note).join(' '):'Partner implementation of this shared layer requires source-specific design; no direct product mapping is recorded.'}</p></details>}
        <div className="detail"><div className="eyebrow">Material limitations</div>{section.limitation}</div>
        {products.length>0&&<><div className="eyebrow">Select a relevant capability</div><div className="architecture-product-picker">{products.map(item=><button type="button" key={item.id} aria-pressed={product?.id===item.id} onClick={()=>setProductId(item.id)}>{item.product}<span>{item.capability_kind}</span></button>)}</div></>}
        {product&&<ProductDetail product={product}/>}
        <div className="architecture-legend">Native capability · Configurable pathway · Custom partner implementation</div>
      </aside>
    </div>
    </>}
  </div>;
}

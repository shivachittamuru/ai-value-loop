import {useState} from 'react';
import type {CapabilityCatalog,CoworkAssumptions,CoworkReview,Review,Scenario} from './types';
import {Button,Metric,Quadrant,RatingLabel} from './components';
import {InterventionTechnology,ReassessmentTechnology,WorkloadTechnologyContext} from './Technology';
import {displayText,money,num,pct,ratio} from './format';

export const isCowork=(review:Review):review is CoworkReview=>review.profile==='cowork';
export const realization=(value:number|null)=>value===null?'Not established':money(value);
const hours=(value:number|null)=>value===null?'Not established':`${num(value)} h`;
const cashPerUnit=(value:number|null)=>value===null?'Not established':value.toLocaleString('en-US',{style:'currency',currency:'USD'});
type Open=(id:string)=>void;

export function CoworkPortfolio({reviews,selected,latest,snapshot,hurdle,catalog,select,open}:{reviews:CoworkReview[];selected:CoworkReview;latest:boolean;snapshot:(latest:boolean)=>void;hurdle:number;catalog:CapabilityCatalog|null;select:Open;open:Open}){
  const verified=reviews.filter(r=>r.economics.evidence_backed_benefit!==null);
  const modeled=reviews.filter(r=>!verified.includes(r));
  const e=selected.economics;
  const mixed=new Set(reviews.map(r=>r.period)).size>1;
  return <div className="page cowork">
    <div className="page-heading"><div><div className="eyebrow">Portfolio decision / Synthetic cohort evidence</div><h1>Copilot Cowork portfolio</h1></div>
      <select aria-label="Review snapshot" value={latest?'latest':'initial'} onChange={event=>snapshot(event.target.value==='latest')}>
        <option value="initial">Initial reviews</option><option value="latest">Latest available</option>
      </select>
    </div>
    {mixed&&<p className="small muted">Mixed periods: each row shows the latest available review for its use case, not a single-month total.</p>}
    <section className="panel table-panel"><h2>Knowledge-work use cases</h2><table>
      <thead><tr><th>Use case</th><th>Period</th><th>Allocated credits</th><th>Incremental spend</th><th>Acceptance</th><th>Net hours returned</th><th>Potential capacity</th><th>Realized financial value</th><th>Recommendation</th></tr></thead>
      <tbody>{reviews.map(r=><tr key={r.review_id} className={r.review_id===selected.review_id?'row-selected':''}>
        <td><button className="text-button" aria-pressed={r.review_id===selected.review_id} onClick={()=>select(r.review_id)}>{r.name}</button></td><td>{r.period}</td>
        <td>{num(r.economics.allocated_credits)}{r.economics.unallocated_credits>0&&<small className="cowork-cell-note">{num(r.economics.unallocated_credits)} unallocated</small>}</td>
        <td>{money(r.economics.recurring_cost)}</td><td>{pct(r.economics.acceptance_rate)}</td><td>{hours(r.economics.net_hours_returned)}</td>
        <td>{money(r.economics.potential_capacity_value)}</td><td>{realization(r.economics.realized_financial_value)}</td><td>{r.assessment.recommended_action}</td>
      </tr>)}</tbody>
    </table></section>
    <div className="portfolio-grid">
      <div className="cowork-stack">
        <section className="panel chart-panel"><div className="between"><h2>Realized-value decision matrix</h2><span className="muted small">Hurdle {ratio(hurdle)}</span></div>
          <p className="small muted">Includes only reviews with substantiated financial value in the decision numerator. Capacity-only cases are not plotted.</p>
          {verified.length>0?<Quadrant reviews={verified} hurdle={hurdle} selected={selected.review_id} onSelect={select}/>:<p className="small">No substantiated financial cases in this snapshot.</p>}
        </section>
        {modeled.length>0&&<section className="panel cowork-stack"><h2>Modeled assessments · financial realization unverified</h2>
          {modeled.map(r=><div className="between" key={r.review_id}><button className="text-button" onClick={()=>select(r.review_id)}>{r.name}</button>
            <span className="small">{ratio(r.economics.benefit_to_cost)} modeled value / spend · <b>{r.assessment.recommended_action}</b></span></div>)}
        </section>}
      </div>
      <section className="panel selection"><div className="between"><span className="eyebrow">Selected use case</span><span className="tag">{selected.period}</span></div>
        <h2>{selected.name}</h2><div className="decision-box"><span className="eyebrow">Recorded recommendation</span><strong>{selected.assessment.recommended_action}</strong><span className="small muted">Funding evidence: <RatingLabel rating={e.evidence_rating}/></span></div>
        <div className="metrics two"><Metric label="Included decision value" value={money(e.estimated_benefit)} sub={e.evidence_backed_benefit===null?'Modeled capacity, not cash':'Realized financial value'}/><Metric label="Incremental spend / accepted" value={cashPerUnit(e.incremental_spend_per_accepted_deliverable)}/><Metric label="Credits / accepted deliverable" value={num(e.credits_per_accepted_deliverable)}/><Metric label="Billed credit expenditure" value={money(e.billed_credit_expenditure)}/></div>
        <p className="small muted">{selected.cost_boundary_description}</p>
        <WorkloadTechnologyContext catalog={catalog} workloadId={selected.workload_id} cowork/>
        <Button primary onClick={()=>open(selected.review_id+':assessment')}>Explore evidence</Button>
        <details><summary>Decision rationale</summary>{selected.assessment.reasons.map(reason=><p key={reason}>{displayText(reason)}</p>)}</details>
      </section>
    </div>
  </div>;
}

const controls:{key:keyof CoworkAssumptions;label:string;unit:string;step:string}[]=[
  {key:'credits_per_attempt',label:'Credits per attempt',unit:'credits',step:'any'},
  {key:'accepted_deliverables',label:'Accepted deliverables',unit:'outputs',step:'1'},
  {key:'human_effort_hours',label:'Total human effort',unit:'hours',step:'any'},
  {key:'productive_redeployment',label:'Assumed productive redeployment',unit:'%',step:'any'},
];

export function CoworkLab({review:r,reviews,catalog,select,open,scenario,apply,busy}:{review:CoworkReview;reviews:CoworkReview[];catalog:CapabilityCatalog|null;select:Open;open:Open;scenario:Scenario;apply:(s:Scenario)=>Promise<boolean>;busy:boolean}){
  const [draft,setDraft]=useState(scenario.cowork_assumptions?.[r.review_id]??r.cowork_assumptions);
  const p=r.cowork_projection,e=r.economics,o=r.opportunity;
  return <div className="page cowork">
    <div className="page-heading"><div><div className="eyebrow">Investment lab / {r.period}</div><h1>{r.name}</h1></div>
      <select aria-label="Select workload review" value={r.review_id} onChange={event=>select(event.target.value)}>{reviews.map(x=><option key={x.review_id} value={x.review_id}>{x.name} · {x.period}</option>)}</select>
    </div>
    <div className="metrics three"><Metric label="Recorded incremental spend" value={money(e.recurring_cost)}/><Metric label="Recorded potential capacity" value={money(e.potential_capacity_value)} sub="Not financial realization"/><Metric label="Recorded realized financial value" value={realization(e.realized_financial_value)}/></div>
    <div className="lab-grid"><section className="panel"><div className="eyebrow">Proposed intervention</div><h2>{o.title}</h2><p>{o.success_criteria}</p>
      <div className="decision-box"><span className="eyebrow">Recorded recommendation · not authorization</span><strong>{r.assessment.recommended_action}</strong><RatingLabel rating={e.evidence_rating}/></div>
      <p className="small">{r.decision?.status==='Authorized'?`Recorded authorization: ${money(r.decision.authorized_funding)} for this intervention.`:'No recorded authorization.'}</p>
      <InterventionTechnology catalog={catalog} workloadId={r.workload_id} reviewId={r.review_id} proposalId={o.id}/>
      <Button onClick={()=>open(o.id)}>Trace proposal evidence</Button>
    </section><section className="panel">
      <div className="between"><h2>Model a workflow change</h2><span className="tag">Hypothesis only</span></div>
      {draft?<form onSubmit={event=>{event.preventDefault();void apply({...scenario,cowork_assumptions:{...scenario.cowork_assumptions,[r.review_id]:draft}})}}>
        {controls.map(({key,label,unit,step})=><label className="assumption-row" key={key}><span>{label}</span><span className="number-field">
          <input required type="number" aria-label={label} min={0} max={key==='productive_redeployment'?100:key==='accepted_deliverables'?e.attempted:1_000_000_000} step={step} value={key==='productive_redeployment'?Number((draft[key]*100).toPrecision(12)):draft[key]} onChange={event=>{const value=event.target.valueAsNumber;if(Number.isFinite(value))setDraft({...draft,[key]:key==='productive_redeployment'?value/100:value});}}/>{unit}</span></label>)}
        <div className="actions"><button type="submit" className="button primary" disabled={busy}>Preview hypothesis</button>
          <Button disabled={busy} onClick={()=>{const overrides={...scenario.cowork_assumptions};delete overrides[r.review_id];void apply({...scenario,cowork_assumptions:overrides}).then(ok=>{if(ok)setDraft(r.cowork_assumptions);});}}>Reset workload</Button></div>
      </form>:<p>Hypotheses require covered acceptance, effort, and incremental credit cost evidence.</p>}
      {p&&<div className="metrics three" aria-label="Cowork scenario results">
        <Metric label="Projected credit cost" value={money(p.credit_cost)} sub={`${num(p.projected_credits)} credits`}/>
        <Metric label="Projected incremental spend" value={money(p.incremental_spend)}/><Metric label="Spend / accepted deliverable" value={cashPerUnit(p.spend_per_accepted)}/>
        <Metric label="Projected net hours returned" value={hours(p.net_hours_returned)}/><Metric label="Projected potential capacity" value={money(p.potential_capacity_value)}/><Metric label="Modeled redeployed capacity" value={money(p.modeled_redeployed_value)} sub="Not cash or observed redeployment"/>
      </div>}
      <p className="small muted">Attempts and other incremental spend are held constant. Manual effort scales with accepted deliverables. The estimate does not change recorded evidence, financial realization, or funding readiness.</p>
    </section></div>
  </div>;
}

export function CoworkReassessment({reviews,current,catalog,open,showLatest}:{reviews:CoworkReview[];current:CoworkReview;catalog:CapabilityCatalog|null;open:Open;showLatest:Open}){
  const next=reviews.find(r=>r.workload_id===current.workload_id&&r.reassessment)??reviews.find(r=>r.reassessment);
  const link=next?.reassessment;
  const old=reviews.find(r=>r.review_id===link?.previous_review_id);
  if(!next||!old||!link)return <div className="page"><h1>Reassessment</h1><p>No linked Cowork reassessment recorded.</p></div>;
  return <div className="page cowork"><div className="page-heading"><div><div className="eyebrow">Recorded decision history</div><h1>{next.name} reassessment</h1></div>
    <Button primary onClick={()=>showLatest(next.review_id)}>Show latest portfolio evidence</Button></div>
    <section className="panel"><h2>Before and after workflow improvement</h2><div className="review-grid">
      {[old,next].map(r=><div className="review-card" key={r.review_id}><div className="between"><span className="eyebrow">{r.period}</span><RatingLabel rating={r.economics.evidence_rating}/></div>
        <strong>{r.assessment.recommended_action}</strong>
        <div className="metrics three"><Metric label="Acceptance" value={pct(r.economics.acceptance_rate)}/><Metric label="Credits / accepted deliverable" value={num(r.economics.credits_per_accepted_deliverable)}/><Metric label="Incremental spend" value={money(r.economics.recurring_cost)}/>
          <Metric label="Validated hours returned" value={hours(r.economics.net_hours_returned)}/><Metric label="Potential capacity" value={money(r.economics.potential_capacity_value)}/><Metric label="Realized financial value" value={realization(r.economics.realized_financial_value)}/></div>
        <Button onClick={()=>open(r.review_id+':assessment')}>Inspect {r.period} evidence</Button>
      </div>)}
    </div><div className="metrics three"><Metric label="Workflow authorization" value={money(old.decision?.authorized_funding)}/><Metric label="One-time expenditure" value={money(link.actual_one_time_cost)} sub="Separate from recurring spend"/><Metric label="Recorded result" value={<span className="small">{link.criteria_result}</span>}/></div>
    <p className="small muted">The recorded authorization is for workflow improvement, not portfolio expansion.</p>
    <div className="actions"><Button onClick={()=>open(link.id)}>Trace reassessment</Button><Button onClick={()=>open(link.action_id)}>Trace prior action</Button></div></section>
    <ReassessmentTechnology catalog={catalog} workloadId={next.workload_id}/>
  </div>;
}

import type {Capability,CapabilityCatalog,CapabilityRole,EvidenceMapping,Node,WorkloadMapping} from './types';

export type PathwayItem = {capability:Capability;note?:string;kind?:string;role?:CapabilityRole};
export const roleLabels:Record<CapabilityRole,string>={
  primary:'Potential evidence source',platform:'Agent platform',telemetry:'Complementary telemetry',
  evaluation:'Complementary evaluation',integration:'Data integration',analytics:'Analytics',
  governance:'Governance',workflow:'Approval / action workflow',
};
const roles=Object.keys(roleLabels) as CapabilityRole[];

export function resolve(catalog:CapabilityCatalog,ids:string[]):PathwayItem[]{
  const capabilities=new Map(catalog.capabilities.map(capability=>[capability.id,capability]));
  return [...new Set(ids)].flatMap(id=>{const capability=capabilities.get(id);return capability?[{capability}]:[]});
}

export function mapped(catalog:CapabilityCatalog,mappings:EvidenceMapping[]):PathwayItem[]{
  const capabilities=new Map(catalog.capabilities.map(capability=>[capability.id,capability]));
  const seen=new Set<string>();
  return [...mappings].sort((a,b)=>roles.indexOf(a.role)-roles.indexOf(b.role)).flatMap(mapping=>{
    const capability=capabilities.get(mapping.capability_id);
    if(!capability||seen.has(capability.id))return [];
    seen.add(capability.id);
    return [{capability,note:mapping.note,kind:mapping.integration_kind,role:mapping.role}];
  });
}

export function workloadMapping(catalog:CapabilityCatalog|null,workloadId:string):WorkloadMapping|undefined{
  return catalog?.workloads.find(workload=>workload.workload_id===workloadId);
}

export function evidenceCapabilities(catalog:CapabilityCatalog|null,workloadId:string,node:Pick<Node,'stage'|'detail'>):PathwayItem[]{
  const workload=workloadMapping(catalog,workloadId);
  if(!catalog||!workload)return [];
  return mapped(catalog,workload.evidence_mappings.filter(mapping=>{
    if(!mapping.evidence_types.includes(node.stage))return false;
    if(node.stage==='Source evidence')return typeof node.detail.kind==='string'&&mapping.source_kinds.includes(node.detail.kind);
    if(node.stage==='Cost'&&mapping.cost_categories.length)return typeof node.detail.category==='string'&&mapping.cost_categories.includes(node.detail.category);
    return true;
  }));
}

export function applicableIds(catalog:CapabilityCatalog|null,workloadId:string):Set<string>{
  const mapping=workloadMapping(catalog,workloadId);
  if(!catalog||!mapping)return new Set();
  return new Set([...resolve(catalog,[mapping.deployment.capability_id,...mapping.governance.capability_ids,
    ...mapping.interventions.flatMap(item=>item.capability_ids)]),...mapped(catalog,mapping.evidence_mappings)].map(item=>item.capability.id));
}

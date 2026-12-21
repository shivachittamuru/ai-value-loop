import {applicableIds} from './capabilities';
import type {CapabilityCatalog} from './types';

export type TechnicalNode = {id:string;label:string;x:number;y:number;capability?:string;icon?:string;detail?:string};
export type TechnicalEdge = {id:string;source:string;target:string;kind:'documented'|'configurable'|'custom';mechanism:string;limitation:string;url?:string};

export const technicalNodes:TechnicalNode[]=[
  {id:'copilot',label:'Copilot Studio',x:20,y:90,capability:'copilot-studio',icon:'copilot-studio.svg'},
  {id:'foundry',label:'Microsoft Foundry',x:20,y:165,capability:'foundry-agents',icon:'foundry.svg'},
  {id:'custom',label:'Custom agents',x:20,y:240,capability:'azure-container-apps'},
  {id:'github',label:'GitHub Copilot',x:20,y:315,capability:'github-copilot'},
  {id:'governance',label:'Agent 365',x:20,y:15,capability:'agent-365',icon:'agent-365.svg'},
  {id:'entra',label:'Entra',x:190,y:15,capability:'entra-agent-id'},
  {id:'defender',label:'Defender',x:360,y:15,capability:'defender'},
  {id:'purview',label:'Purview',x:530,y:15,capability:'purview'},
  {id:'insights',label:'Application Insights',x:190,y:90,capability:'application-insights',icon:'application-insights.svg'},
  {id:'evaluations',label:'Foundry Evaluations',x:190,y:165,capability:'foundry-evaluations'},
  {id:'monitor',label:'Azure Monitor',x:190,y:240,capability:'azure-monitor',icon:'azure-monitor.svg'},
  {id:'boards',label:'Azure Boards',x:190,y:315,capability:'azure-boards'},
  {id:'cost',label:'Cost Management',x:360,y:90,capability:'cost-management',icon:'cost-management.svg'},
  {id:'exports',label:'Cost exports · FOCUS',x:360,y:155,detail:'Cost Management exports can include actual, amortized and FOCUS-format data; export configuration and storage are required.'},
  {id:'finops',label:'FinOps Toolkit',x:360,y:220,capability:'finops-toolkit'},
  {id:'noncloud',label:'Non-cloud costs',x:360,y:285,detail:'Partner-provided labor, licensing and other operating costs complete the workload cost boundary.'},
  {id:'dynamics',label:'Dynamics 365',x:530,y:90,capability:'dynamics-365'},
  {id:'dataverse',label:'Dataverse',x:530,y:165,capability:'dataverse',icon:'dataverse.svg'},
  {id:'enterprise',label:'ERP / CRM / finance',x:530,y:240,capability:'enterprise-systems'},
  {id:'fabric',label:'Fabric Data Factory',x:700,y:90,capability:'fabric-data-factory'},
  {id:'storage',label:'Storage + correlation',x:700,y:165,detail:'Optional storage and partner-built identity, normalization, correlation and validation preserve source provenance.'},
  {id:'powerbi',label:'Power BI · optional',x:700,y:240,capability:'power-bi'},
  {id:'contract',label:'Evidence contract',x:870,y:90,detail:'Partner adapters populate the platform-independent evidence contract; integration does not make source evidence authoritative.'},
  {id:'engine',label:'Python + FastAPI',x:870,y:165,detail:'AI Value Loop is a custom reference application. Its Python domain engine and FastAPI expose evidence and decision support.'},
  {id:'react',label:'React experience',x:870,y:240,detail:'The custom AI Value Loop experience presents evidence, economic value, decisions and reassessment.'},
  {id:'automate',label:'Power Automate',x:700,y:315,capability:'power-automate',icon:'power-automate.svg'},
  {id:'action',label:'Authorized action',x:530,y:315,detail:'People authorize interventions; monitoring and updated evidence inform subsequent reassessment.'},
  {id:'microsoft-iq',label:'Microsoft IQ',x:0,y:0,capability:'microsoft-iq',detail:'Shared enterprise context management across Work IQ, Fabric IQ, Foundry IQ and Web IQ. Optional associations with supported agents and data sources are configured separately; IQ is not a mandatory dependency, data-routing layer, evidence validator or financial attribution service.'},
];

export const technicalEdges:TechnicalEdge[]=[
  {id:'copilot-insights',source:'copilot',target:'insights',kind:'configurable',mechanism:'Configure agent telemetry in Application Insights.',limitation:'Telemetry requires configuration; environment-level telemetry may be preview.',url:'https://learn.microsoft.com/en-us/microsoft-copilot-studio/telemetry-overview'},
  {id:'foundry-insights',source:'foundry',target:'insights',kind:'configurable',mechanism:'Connect Application Insights for agent tracing.',limitation:'Tracing and instrumentation depend on agent type and configuration.',url:'https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-agent-setup'},
  {id:'custom-insights',source:'custom',target:'insights',kind:'custom',mechanism:'Instrument supported custom agents and map their telemetry to Application Insights.',limitation:'Instrumentation, agent support and workload correlation are partner responsibilities.'},
  {id:'foundry-evaluation',source:'foundry',target:'evaluations',kind:'configurable',mechanism:'Evaluate agent responses or traces using selected evaluators.',limitation:'Evaluation does not establish business acceptance.',url:'https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-overview'},
  {id:'insights-monitor',source:'insights',target:'monitor',kind:'documented',mechanism:'Application Insights is an Azure Monitor application performance monitoring feature.',limitation:'Instrumentation and supported signals vary.',url:'https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-insights-overview'},
  {id:'cost-exports',source:'cost',target:'exports',kind:'configurable',mechanism:'Configure actual, amortized or FOCUS-format cost exports to storage.',limitation:'Export scope, storage and permissions require configuration.',url:'https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-improved-exports'},
  {id:'exports-finops',source:'exports',target:'finops',kind:'configurable',mechanism:'Ingest cost exports for FOCUS-aligned normalization.',limitation:'FinOps hub deployment, ingestion and scopes require configuration.',url:'https://learn.microsoft.com/en-us/cloud-computing/finops/toolkit/hubs/data-model'},
  {id:'dynamics-dataverse',source:'dynamics',target:'dataverse',kind:'documented',mechanism:'Supported Dynamics 365 applications use Dataverse for business data.',limitation:'Availability depends on the application and tenant.',url:'https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-platform-intro'},
  {id:'dataverse-fabric',source:'dataverse',target:'fabric',kind:'configurable',mechanism:'Configure the Dataverse connector in Fabric Data Factory.',limitation:'Supported activities, permissions and workspace setup vary.',url:'https://learn.microsoft.com/en-us/fabric/data-factory/connector-dataverse-overview'},
  {id:'finops-storage',source:'finops',target:'storage',kind:'custom',mechanism:'Partner maps cost exports and allocations into correlated evidence.',limitation:'Cloud costs alone are not total operating costs.'},
  {id:'noncloud-storage',source:'noncloud',target:'storage',kind:'custom',mechanism:'Partner reconciles non-cloud operating costs with workload identity.',limitation:'Finance and labor records remain authoritative.'},
  {id:'enterprise-storage',source:'enterprise',target:'storage',kind:'custom',mechanism:'Partner integrates authorized enterprise business and finance evidence.',limitation:'Source-specific access, attribution and validation are organizational responsibilities.'},
  {id:'fabric-storage',source:'fabric',target:'storage',kind:'configurable',mechanism:'Use configured pipelines and storage to integrate and normalize evidence.',limitation:'Fabric is optional; source systems remain authoritative.',url:'https://learn.microsoft.com/en-us/fabric/data-factory/connector-overview'},
  {id:'storage-powerbi',source:'storage',target:'powerbi',kind:'custom',mechanism:'Partner publishes reviewed evidence or application outputs for optional analytics.',limitation:'Data access, semantic models and permissions require design and configuration.'},
  {id:'insights-storage',source:'insights',target:'storage',kind:'custom',mechanism:'Partner maps available telemetry into the evidence model.',limitation:'Instrumentation and stable workload correlation are required.'},
  {id:'evaluation-storage',source:'evaluations',target:'storage',kind:'custom',mechanism:'Partner maps evaluation results to reviewed evidence.',limitation:'Results do not substitute for business acceptance.'},
  {id:'storage-contract',source:'storage',target:'contract',kind:'custom',mechanism:'Partner validates and transforms correlated records into the common evidence contract.',limitation:'Schema mapping, provenance and quality checks are required.'},
  {id:'contract-engine',source:'contract',target:'engine',kind:'custom',mechanism:'The reference engine consumes contract-compliant records.',limitation:'This is an illustrative custom implementation, not a deployed Microsoft integration.'},
  {id:'engine-react',source:'engine',target:'react',kind:'custom',mechanism:'FastAPI exposes reference application data to the React experience.',limitation:'No production integration or authorization is implied.'},
  {id:'react-automate',source:'react',target:'automate',kind:'custom',mechanism:'A partner may connect decision support to an approval workflow.',limitation:'Recommendations do not authorize actions; this connection is not deployed.'},
  {id:'automate-action',source:'automate',target:'action',kind:'configurable',mechanism:'Configure approval workflows for accountable people.',limitation:'Approvals require appropriate licensing and configuration.',url:'https://learn.microsoft.com/en-us/power-automate/get-started-approvals'},
  {id:'boards-action',source:'boards',target:'action',kind:'custom',mechanism:'Partner associates delivery work items with an authorized intervention.',limitation:'Work item status does not establish authorization or realized value.'},
  {id:'action-monitor',source:'action',target:'monitor',kind:'custom',mechanism:'Partner connects authorized interventions to monitoring and reassessment triggers.',limitation:'Monitoring coverage and reassessment ownership must be agreed.'},
  {id:'action-enterprise',source:'action',target:'enterprise',kind:'custom',mechanism:'Authorized interventions can generate new operational and business evidence for a subsequent review.',limitation:'Source records remain authoritative; action execution, attribution and reassessment require organizational ownership.'},
];

export function technicalApplicability(catalog:CapabilityCatalog|null,scope:string):Set<string>{
  if(!catalog||!scope)return new Set();
  const ids=applicableIds(catalog,scope);
  return new Set(technicalNodes.filter(node=>!node.capability||ids.has(node.capability)).map(node=>node.id));
}

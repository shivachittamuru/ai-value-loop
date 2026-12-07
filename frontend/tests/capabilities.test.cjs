const {test,after}=require('node:test');
const assert=require('node:assert/strict');
const {mkdtempSync,rmSync,readFileSync}=require('node:fs');
const {tmpdir}=require('node:os');
const {resolve: pathResolve,join}=require('node:path');
const {execFileSync}=require('node:child_process');

const root=pathResolve(__dirname,'..');
const output=mkdtempSync(join(tmpdir(),'ai-value-loop-capabilities-'));
after(()=>rmSync(output,{recursive:true,force:true}));
execFileSync(process.execPath,[join(root,'node_modules','typescript','bin','tsc'),
  join(root,'src','capabilities.ts'),join(root,'src','api.ts'),'--outDir',output,
  '--module','commonjs','--target','ES2022','--strict','--skipLibCheck']);
const {evidenceCapabilities,mapped,applicableIds}=require(join(output,'capabilities.js'));
const {optionalCapabilityCatalog}=require(join(output,'api.js'));
const raw=JSON.parse(readFileSync(join(root,'..','data','integrations','microsoft-capabilities.json'),'utf8'));
const catalog={...raw,workloads:raw.workloads.map(workload=>({...workload,evidence_mappings:workload.evidence_mappings.map(mapping=>({source_kinds:[],cost_categories:[],...mapping}))}))};
const at=(workload,stage,detail={})=>evidenceCapabilities(catalog,workload,{stage,detail});
const ids=items=>items.map(item=>item.capability.id);

test('Support acceptance distinguishes business sources from complementary assessment',()=>{
  const items=at('support','Accepted work');
  assert.deepEqual(ids(items),['dynamics-365','application-insights','foundry-evaluations','fabric-data-factory']);
  assert.deepEqual(items.map(item=>item.role),['primary','telemetry','evaluation','integration']);
  assert.match(items.find(item=>item.role==='evaluation').note,/business acceptance audit/);
  assert.match(items.find(item=>item.role==='telemetry').note,/does not determine accepted cases/);
});

test('Support outcome joins business records without inferring provenance or attribution',()=>{
  const items=at('support','Outcome');
  assert.deepEqual(ids(items),['dynamics-365','dataverse','enterprise-systems','fabric-data-factory']);
  assert.equal(items.at(-1).role,'integration');
  assert.match(items.at(-1).note,/source systems remain authoritative/);
});

test('workload filtering preserves distinct platforms and business sources',()=>{
  const expected={support:'copilot-studio',sales:'copilot-studio',coding:'azure-container-apps',operations:'foundry-agents',knowledge:'foundry-agents'};
  for(const [workload,platform] of Object.entries(expected)){
    assert.ok(ids(at(workload,'Execution')).includes(platform));
    assert.ok(ids(at(workload,'Execution')).includes('application-insights'));
    assert.ok(ids(at(workload,'Execution')).includes('agent-365'));
    assert.ok(ids(at(workload,'Accepted work')).includes('foundry-evaluations'));
  }
  assert.ok(!ids(at('coding','Accepted work')).includes('dynamics-365'));
  assert.ok(!ids(at('support','Execution')).includes('foundry-agents'));
  assert.ok(!ids(at('coding','Execution')).includes('github-copilot'));
});

test('deduplication is stable and roles order before complementary capabilities',()=>{
  const mappings=catalog.workloads[0].evidence_mappings;
  const duplicate=[mappings[2],mappings[4],mappings[2],mappings[4]];
  const items=mapped(catalog,duplicate);
  assert.deepEqual(ids(items),['dynamics-365','application-insights']);
  assert.deepEqual(mapped(catalog,duplicate),items);
});

test('sources and cost categories retain semantic guards',()=>{
  assert.ok(ids(at('support','Source evidence',{kind:'Accepted work'})).includes('foundry-evaluations'));
  assert.ok(ids(at('support','Source evidence',{kind:'Outcome measurement'})).includes('dataverse'));
  assert.ok(ids(at('support','Cost',{category:'model'})).includes('cost-management'));
  assert.ok(ids(at('support','Cost',{category:'model'})).includes('finops-toolkit'));
  assert.ok(!ids(at('support','Cost',{category:'human_review'})).includes('cost-management'));
  assert.ok(!ids(at('support','Cost',{category:'human_review'})).includes('finops-toolkit'));
  assert.deepEqual(at('support','Source evidence',{kind:'Attribution'}),[]);
  assert.deepEqual(at('support','Source evidence',{}),[]);
  assert.deepEqual(at('missing','Accepted work'),[]);
  assert.deepEqual(at('support','Unmapped'),[]);
  assert.deepEqual(evidenceCapabilities(null,'support',{stage:'Accepted work',detail:{}}),[]);
});

test('architecture shares the workload capability set and ignores missing catalog',()=>{
  for(const workload of catalog.workloads){
    const all=applicableIds(catalog,workload.workload_id);
    for(const stage of ['Execution','Accepted work','Outcome','Value']){
      for(const item of at(workload.workload_id,stage))assert.ok(all.has(item.capability.id));
    }
  }
  assert.equal(applicableIds(null,'support').size,0);
});

test('optional API failure logs and returns no context; successful loading is retained',async()=>{
  const fetch=global.fetch,warn=console.warn,warnings=[];
  console.warn=(...args)=>warnings.push(args);
  try{
    global.fetch=async()=>({ok:false,status:503,json:async()=>({detail:'Unavailable'})});
    assert.equal(await optionalCapabilityCatalog(),null);
    assert.match(warnings[0][0],/Optional Microsoft capability context unavailable/);
    global.fetch=async()=>{throw new Error('Network unavailable');};
    assert.equal(await optionalCapabilityCatalog(),null);
    assert.equal(warnings.length,2);
    global.fetch=async()=>({ok:true,json:async()=>catalog});
    assert.deepEqual(await optionalCapabilityCatalog(),catalog);
  }finally{global.fetch=fetch;console.warn=warn;}
});

"use client";

import { useCallback,useEffect,useMemo,useState,type FormEvent,type ReactNode } from "react";
import {
  AlertCircle,ArrowUpRight,BookOpen,Check,CheckCircle2,ChevronRight,Clock3,Command,
  FileCheck2,FileSearch,FileText,FlaskConical,History,Library,Menu,Network,RefreshCw,
  Search,ShieldCheck,Sparkles,Workflow,X
} from "lucide-react";
import { apiRequest } from "@/lib/api";

type Page="Research Desk"|"New Research"|"Run History"|"Source Library"|"Evidence Review"|"Citation Audit";
type Data=Record<string,any>;
type Mode="checking"|"connected"|"offline";
type Report=Data;
const nav=[
 {label:"Research Desk" as Page,icon:Command,group:"WORKSPACE"},
 {label:"New Research" as Page,icon:Sparkles,group:"WORKSPACE"},
 {label:"Run History" as Page,icon:History,group:"WORKSPACE"},
 {label:"Source Library" as Page,icon:Library,group:"EVIDENCE"},
 {label:"Evidence Review" as Page,icon:FileSearch,group:"EVIDENCE"},
 {label:"Citation Audit" as Page,icon:ShieldCheck,group:"QUALITY"}
];

function Heading({kicker,title,copy,action}:{kicker:string;title:string;copy:string;action?:ReactNode}){
 return <div className="head"><div><div className="kicker">{kicker}</div><div className="title">{title}</div><div className="copy">{copy}</div></div>{action}</div>;
}
function Panel({title,sub,tag,children}:{title:string;sub:string;tag?:string;children:ReactNode}){
 return <section className="panel"><div className="panel-head"><div><div className="panel-title">{title}</div><div className="panel-sub">{sub}</div></div>{tag&&<span className="tag">{tag}</span>}</div>{children}</section>;
}
function Metric({label,value,note,icon:Icon}:{label:string;value:string;note:string;icon:any}){
 return <div className="metric"><div className="metric-label"><Icon size={13} color="#7563d8"/>{label}</div><div className="metric-value">{value}</div><div className="metric-note">{note}</div></div>;
}
function Badge({children,tone="good"}:{children:ReactNode;tone?:string}){
 return <span className={"status "+tone}>{children}</span>;
}

export default function ResearchWorkspace(){
 const [page,setPage]=useState<Page>("Research Desk");
 const [mobile,setMobile]=useState(false);
 const [mode,setMode]=useState<Mode>("checking");
 const [runs,setRuns]=useState<Data[]>([]);
 const [report,setReport]=useState<Report|null>(null);
 const [runSearch,setRunSearch]=useState("");
 const [runModeFilter,setRunModeFilter]=useState("all");
 const [runStatusFilter,setRunStatusFilter]=useState("all");
 const [compareA,setCompareA]=useState("");
 const [compareB,setCompareB]=useState("");
 const [comparisonReports,setComparisonReports]=useState<Report[]>([]);
 const [comparisonBusy,setComparisonBusy]=useState(false);
 const [sourceSearch,setSourceSearch]=useState("");
 const [sourceTypeFilter,setSourceTypeFilter]=useState("all");
 const [question,setQuestion]=useState("How do digital financial services influence smallholder farmers’ access to agricultural markets and resilience?");
 const [researchMode,setResearchMode]=useState<"demo"|"live">("demo");
 const [maxSources,setMaxSources]=useState(8);
 const [includeReview,setIncludeReview]=useState(true);
 const [notes,setNotes]=useState("");
 const [busy,setBusy]=useState(false);
 const [notice,setNotice]=useState("");
 const [error,setError]=useState("");

 const loadRuns=useCallback(async()=>{
  try{
   const result=await apiRequest<Data[]>("runs?limit=100");
   setRuns(result);
   setCompareA(current=>current||result[0]?.run_id||"");
   setCompareB(current=>current||result[1]?.run_id||"");
  }catch{setRuns([]);}
 },[]);
 const checkService=useCallback(async()=>{
  try{const health=await apiRequest<Data>("health");if(health.status==="ok"){setMode("connected");await loadRuns();}}
  catch{setMode("offline");}
 },[loadRuns]);
 useEffect(()=>{void checkService();},[checkService]);

 async function submitResearch(event?:FormEvent){
  event?.preventDefault();
  if(question.trim().length<12){setError("Please enter a research question of at least 12 characters.");return;}
  setBusy(true);setError("");setNotice("");
  const payload={
   question:question.trim(),
   mode:researchMode,
   max_sources:maxSources,
   include_review:includeReview,
   documents:notes.trim()? [{name:"Researcher notes",content:notes.trim()}]:[]
  };
  try{
   const result=await apiRequest<Report>("research",{method:"POST",body:JSON.stringify(payload)});
   setReport(result);setPage("Research Desk");setNotice("Research workflow completed. The report and agent events have been saved.");await loadRuns();
  }catch(e){setError(e instanceof Error?e.message:"Research workflow failed.");}
  finally{setBusy(false);}
 }
 async function openRun(runId:string){
  setBusy(true);setError("");setNotice("");
  try{const result=await apiRequest<Report>("runs/"+encodeURIComponent(runId));setReport(result);setPage("Research Desk");setNotice("Saved research report loaded.");}
  catch(e){setError(e instanceof Error?e.message:"Unable to load this report.");}
  finally{setBusy(false);}
 }
 async function refresh(){
  setError("");setNotice("");await checkService();await loadRuns();setNotice("Research workspace refreshed.");
 }

 async function compareResearchRuns(){
  if(!compareA||!compareB||compareA===compareB){
   setError("Choose two different saved research runs to compare.");
   return;
  }
  setComparisonBusy(true);setError("");setNotice("");
  try{
   const [left,right]=await Promise.all([
    apiRequest<Report>("runs/"+encodeURIComponent(compareA)),
    apiRequest<Report>("runs/"+encodeURIComponent(compareB))
   ]);
   setComparisonReports([left,right]);
   setNotice("Research reports loaded for side-by-side comparison.");
  }catch(e){setError(e instanceof Error?e.message:"Unable to compare research runs.");}
  finally{setComparisonBusy(false);}
 }

 function exportReport(format:"html"|"json"){
  if(!report)return;
  const filename="research-report-"+String(report.run_id||"latest");
  if(format==="json"){
   const blob=new Blob([JSON.stringify(report,null,2)],{type:"application/json;charset=utf-8"});
   const url=URL.createObjectURL(blob);
   const anchor=document.createElement("a");anchor.href=url;anchor.download=filename+".json";anchor.click();URL.revokeObjectURL(url);
   setNotice("Complete research report exported as JSON.");
   return;
  }
  const esc=(value:unknown)=>String(value??"").replace(/[&<>"']/g,char=>{
   if(char==="&")return "&amp;";
   if(char==="<")return "&lt;";
   if(char===">")return "&gt;";
   if(char==='"')return "&quot;";
   return "&#39;";
  });
  const safeUrl=(value:unknown)=>{
   try{const parsed=new URL(String(value));return parsed.protocol==="https:"||parsed.protocol==="http:"?parsed.href:"";}
   catch{return "";}
  };
  const sourceRows=(report.sources||[]).map((source:Data)=>"<tr><td>"+esc(source.title)+"</td><td>"+esc((source.authors||[]).join(", "))+"</td><td>"+esc(source.year)+"</td><td>"+esc(source.source_type)+"</td><td>"+(safeUrl(source.url)?"<a href=\\""+esc(safeUrl(source.url))+"\\">Open source</a>":"—")+"</td></tr>").join("");
  const findings=(report.key_findings||[]).map((item:string)=>"<li>"+esc(item)+"</li>").join("");
  const evidenceRows=(report.evidence||[]).map((item:Data)=>"<article><h3>"+esc(item.evidence_id)+" · "+esc(item.source_id)+"</h3><p>"+esc(item.excerpt)+"</p><small>Relevance "+esc((Number(item.relevance_score)*100).toFixed(0))+"% · "+esc(item.source_locator||"Source locator unavailable")+"</small></article>").join("");
  const claimRows=(report.claims||[]).map((item:Data)=>"<article><h3>"+esc(item.claim_id)+" · "+esc(item.traceability_status)+"</h3><p>"+esc(item.text)+"</p><small>Evidence: "+esc((item.evidence_ids||[]).join(", ")||"None linked")+"</small><p>"+esc(item.reviewer_note||"")+"</p></article>").join("");
  const limitations=(report.limitations||[]).map((item:string)=>"<li>"+esc(item)+"</li>").join("");
  const html="<!doctype html><html lang=\\"en\\"><head><meta charset=\\"utf-8\\"><meta name=\\"viewport\\" content=\\"width=device-width,initial-scale=1\\"><title>"+esc(report.question)+"</title><style>body{font-family:Inter,Arial,sans-serif;max-width:1000px;margin:40px auto;padding:0 24px;color:#24213a;line-height:1.65}header{padding:28px;border-radius:18px;background:#292449;color:white}header p{color:#e0dcf4}h1{font-size:30px;line-height:1.2}h2{margin-top:34px;border-bottom:1px solid #e6e2eb;padding-bottom:8px}h3{font-size:15px;margin-bottom:5px}table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:left;padding:10px;border-bottom:1px solid #ece9f0;vertical-align:top}article{padding:14px;margin:10px 0;border:1px solid #e6e2eb;border-radius:12px;background:#fff}small{color:#77738a}a{color:#6755bf}.meta{display:flex;gap:18px;flex-wrap:wrap;font-size:12px;color:#e0dcf4}.summary{white-space:pre-wrap}</style></head><body><header><div> AUTONOMOUS RESEARCH LAB · EVIDENCE INTELLIGENCE</div><h1>"+esc(report.question)+"</h1><div class=\\"meta\\"><span>Mode: "+esc(report.mode)+"</span><span>Status: "+esc(report.status)+"</span><span>Workflow score: "+esc(report.quality_score)+"/100</span><span>Generated: "+esc(report.generated_at)+"</span></div></header><h2>Executive summary</h2><p class=\\"summary\\">"+esc(report.executive_summary)+"</p><h2>Key findings</h2><ol>"+findings+"</ol><h2>Source register</h2><table><thead><tr><th>Source</th><th>Authors</th><th>Year</th><th>Type</th><th>Record</th></tr></thead><tbody>"+sourceRows+"</tbody></table><h2>Evidence passages</h2>"+evidenceRows+"<h2>Reviewed claims</h2>"+claimRows+"<h2>Limitations</h2><ul>"+limitations+"</ul><h2>Citation audit</h2><pre>"+esc(JSON.stringify(report.citation_audit||{},null,2))+"</pre><footer>Automated traceability is not independent source verification. Human appraisal and source checking remain essential.</footer></body></html>";
  const blob=new Blob([html],{type:"text/html;charset=utf-8"});
  const url=URL.createObjectURL(blob);
  const anchor=document.createElement("a");anchor.href=url;anchor.download=filename+".html";anchor.click();URL.revokeObjectURL(url);
  setNotice("Print-ready research report exported as HTML.");
 }

 const sources=report?.sources||[];
 const evidence=report?.evidence||[];
 const claims=report?.claims||[];
 const events=report?.agent_events||[];
 const audit=report?.citation_audit||{};
 const lastRun=runs[0];
 const filteredRuns=useMemo(()=>runs.filter(run=>{
  const term=runSearch.trim().toLowerCase();
  const matchesSearch=!term||String(run.question||"").toLowerCase().includes(term)||String(run.run_id||"").toLowerCase().includes(term);
  const matchesMode=runModeFilter==="all"||run.mode===runModeFilter;
  const matchesStatus=runStatusFilter==="all"||run.status===runStatusFilter;
  return matchesSearch&&matchesMode&&matchesStatus;
 }),[runs,runSearch,runModeFilter,runStatusFilter]);
 const filteredSources=useMemo(()=>sources.filter((source:Data)=>{
  const term=sourceSearch.trim().toLowerCase();
  const matchesSearch=!term||[source.title,source.provider,source.doi,(source.authors||[]).join(" ")].some(value=>String(value||"").toLowerCase().includes(term));
  return matchesSearch&&(sourceTypeFilter==="all"||source.source_type===sourceTypeFilter);
 }),[sources,sourceSearch,sourceTypeFilter]);
 const comparisonStats=useMemo(()=>comparisonReports.map(item=>{
  const sourceRows=item.sources||[];
  const claimRows=item.claims||[];
  const traceable=claimRows.filter((claim:Data)=>claim.traceability_status==="traceable").length;
  return {
   run_id:item.run_id,
   question:item.question,
   quality:Number(item.quality_score||0),
   sources:sourceRows.length,
   scholarly:sourceRows.filter((source:Data)=>source.source_type==="scholarly").length,
   demo:sourceRows.filter((source:Data)=>source.source_type==="demo"||source.is_demo).length,
   evidence:(item.evidence||[]).length,
   claims:claimRows.length,
   traceable,
   traceabilityRate:claimRows.length?100*traceable/claimRows.length:0,
   invalidMarkers:(item.citation_audit?.invalid_source_markers||[]).length
  };
 }),[comparisonReports]);
 const navGroups=["WORKSPACE","EVIDENCE","QUALITY"];

 return <div className="shell">
  <aside className={"sidebar "+(mobile?"open":"")}>
   <div className="brand"><div className="brand-mark">⌘</div><div><div className="brand-name">RESEARCH LAB</div><div className="brand-sub">EVIDENCE INTELLIGENCE</div></div></div>
   {navGroups.map(group=><div key={group}><div className="nav-label">{group}</div><div className="nav-list">{nav.filter(item=>item.group===group).map(item=>{const Icon=item.icon;return <button key={item.label} className={"nav-item "+(page===item.label?"active":"")} onClick={()=>{setPage(item.label);setMobile(false);setError("");setNotice("");if(item.label==="Run History")void loadRuns();}}><Icon size={15}/>{item.label}</button>;})}</div></div>)}
   <div className="sidebar-bottom"><div className="status-card"><div className="status-title">RESEARCH ENGINE</div><div className="status-value"><span className="dot" style={{background:mode==="connected"?"#69d6b2":"#d4a65b"}}/>{mode==="connected"?"API service available":"API not connected"}</div></div><div className="sidebar-foot">LANGGRAPH ORCHESTRATION<br/>OPENALEX · RAG · TRACEABILITY<br/>Human research judgement remains essential</div></div>
  </aside>
  <main className="main">
   <header className="topbar">
    <div style={{display:"flex",alignItems:"center",gap:11}}><button className="ghost mobile-menu" onClick={()=>setMobile(!mobile)} aria-label="Toggle navigation">{mobile?<X size={14}/>:<Menu size={14}/>}</button><div className="crumb">Research workspace <span style={{color:"#c4bfd0",margin:"0 7px"}}>/</span><strong>{page}</strong></div></div>
    <div className="top-actions"><span className="connection"><span className="dot" style={{background:mode==="connected"?"#49a990":"#d4a65b"}}/>{mode==="connected"?"API CONNECTED":mode==="checking"?"CHECKING SERVICE":"PREVIEW · OFFLINE"}</span><button className="ghost" onClick={refresh} disabled={busy}><RefreshCw size={12}/>Refresh</button><div className="avatar">RL</div></div>
   </header>
   <div className="content">
    <section className="hero"><div className="hero-ring"/><div className="hero-inner"><div className="eyebrow">MULTI-AGENT ORCHESTRATION · SCHOLARLY DISCOVERY · EVIDENCE TRACEABILITY</div><h1>Research with a visible chain of evidence.</h1><p>Coordinate discovery, retrieval, critical review, synthesis and citation auditing in one research environment. Every source, excerpt and agent event remains inspectable.</p><div className="chips"><span className="chip">LangGraph workflow</span><span className="chip">OpenAlex discovery</span><span className="chip">Evidence retrieval</span><span className="chip">Citation audit</span></div></div></section>
    {error&&<div className="notice error" style={{marginBottom:11}}>{error}</div>}{notice&&<div className="notice" style={{marginBottom:11}}>{notice}</div>}

    {page==="Research Desk"&&<>
     <Heading kicker="01 / RESEARCH OPERATIONS" title="Research desk" copy="A clear view of your latest research run, agent workflow and evidence register." action={<div className="research-actions">{report&&<><button className="ghost" onClick={()=>exportReport("html")}><FileText size={12}/>Export HTML</button><button className="ghost" onClick={()=>exportReport("json")}><FileCheck2 size={12}/>Export JSON</button></>}<button className="button" onClick={()=>setPage("New Research")}><Sparkles size={13}/>Start research</button></div>}/>
     <div className="metrics">
      <Metric label="Saved research runs" value={mode==="connected"?String(runs.length):"—"} note="Persistent SQLite archive" icon={History}/>
      <Metric label="Sources in current report" value={report?String(sources.length):"—"} note="Scholarly, document or demo records" icon={BookOpen}/>
      <Metric label="Evidence passages" value={report?String(evidence.length):"—"} note="Retrieved and source-linked" icon={FileSearch}/>
      <Metric label="Workflow score" value={report?Number(report.quality_score).toFixed(1)+"/100":"—"} note="Completeness indicator, not truth score" icon={ShieldCheck}/>
     </div>
     {report? <div className="report-grid" style={{marginTop:13}}>
      <Panel title="Latest research report" sub={new Date(report.generated_at||Date.now()).toLocaleString()} tag={report.mode==="live"?"LIVE DISCOVERY":"DEMO MODE"}>
       <div className="report-title">{report.question}</div><div style={{marginTop:12}}><Badge tone={report.status==="completed"?"good":"warning"}>{report.status}</Badge></div>
       <div className="kicker" style={{marginTop:17}}>EXECUTIVE SUMMARY</div><div className="report-text" style={{marginTop:7}}>{report.executive_summary}</div>
       <div className="kicker" style={{marginTop:17}}>KEY FINDINGS</div>
       {(report.key_findings||[]).map((finding:string,index:number)=><div className="finding" key={index}><span className="finding-num">{String(index+1).padStart(2,"0")}</span><span>{finding}</span></div>)}
      </Panel>
      <Panel title="Agent execution" sub="Observable workflow events" tag={events.length+" STAGES"}>
       <div className="timeline">{events.map((event:Data,index:number)=><div className="timeline-item" key={index}><span className={"timeline-dot "+(event.status==="warning"?"warning":"")}/><div><div className="timeline-name">{event.agent}<span style={{float:"right"}}><Badge tone={event.status==="completed"?"good":"warning"}>{event.status}</Badge></span></div><div className="timeline-copy">{event.summary}</div><div className="source-meta">{event.duration_ms} ms · {new Date(event.occurred_at).toLocaleTimeString()}</div></div></div>)}</div>
      </Panel>
     </div> : <div className="grid2" style={{marginTop:13}}>
      <Panel title="Start with a research question" sub="Create an auditable research run"><div className="report-title">From question to evidence-backed synthesis.</div><div className="copy" style={{marginTop:9}}>The research graph coordinates specialist agents, retrieves source-linked passages, records review limitations and audits citation markers.</div><button className="button" style={{marginTop:17}} onClick={()=>setPage("New Research")}><Sparkles size={13}/>Create research run</button></Panel>
      <Panel title="Research integrity" sub="Important interpretation boundaries"><div className="finding"><span className="finding-num"><Check size={12}/></span><span>Demo records are synthetic and must not be cited as real publications.</span></div><div className="finding"><span className="finding-num"><Check size={12}/></span><span>Citation-marker checks do not prove that a source supports a claim.</span></div><div className="finding"><span className="finding-num"><Check size={12}/></span><span>The workflow score reflects completeness and traceability, not scientific accuracy.</span></div></Panel>
     </div>}
     <Heading kicker="RECENT ACTIVITY" title="Saved research runs" copy="Reopen a completed report from the persistent research archive." action={<button className="ghost" onClick={()=>{setPage("Run History");void loadRuns();}}>View history <ChevronRight size={12}/></button>}/>
     <div className="panel"><div className="table-wrap"><table className="table"><thead><tr><th>QUESTION</th><th>MODE</th><th>STATUS</th><th>QUALITY</th><th>CREATED</th><th></th></tr></thead><tbody>{runs.slice(0,5).map(run=><tr key={run.run_id}><td style={{maxWidth:370,whiteSpace:"normal"}}>{run.question}</td><td>{run.mode}</td><td><Badge tone={run.status==="completed"?"good":"warning"}>{run.status}</Badge></td><td>{Number(run.quality_score).toFixed(1)}</td><td>{new Date(run.created_at).toLocaleDateString()}</td><td><button className="ghost" onClick={()=>void openRun(run.run_id)}>Open</button></td></tr>)}</tbody></table></div>{!runs.length&&<div className="empty">No saved research runs yet. Create your first report to populate the archive.</div>}</div>
    </>}

    {page==="New Research"&&<>
     <Heading kicker="02 / RESEARCH WORKFLOW" title="Create a research run" copy="Submit a question and let the research graph coordinate planning, discovery, evidence retrieval, review, synthesis and citation auditing."/>
     <div className="grid2">
      <Panel title="Research brief" sub="Define the question and evidence scope">
       <form onSubmit={submitResearch}>
        <label className="label">RESEARCH QUESTION · MINIMUM 12 CHARACTERS</label>
        <textarea className="textarea" style={{minHeight:116}} value={question} onChange={e=>setQuestion(e.target.value)} placeholder="Enter a focused research question..."/>
        <div className="formgrid" style={{marginTop:13}}>
         <div><label className="label">DISCOVERY MODE</label><select className="field" value={researchMode} onChange={e=>setResearchMode(e.target.value as "demo"|"live")}><option value="demo">Demo · synthetic records</option><option value="live">Live · OpenAlex discovery</option></select></div>
         <div><label className="label">MAXIMUM SOURCES</label><select className="field" value={maxSources} onChange={e=>setMaxSources(Number(e.target.value))}>{[3,5,8,10,12,15].map(n=><option key={n} value={n}>{n} sources</option>)}</select></div>
        </div>
        <label style={{display:"flex",alignItems:"center",gap:8,marginTop:14,color:"#6c667d",fontSize:9}}><input type="checkbox" checked={includeReview} onChange={e=>setIncludeReview(e.target.checked)}/> Include critical evidence review</label>
        <label className="label" style={{marginTop:15}}>OPTIONAL RESEARCH NOTES / LOCAL DOCUMENT TEXT</label>
        <textarea className="textarea" value={notes} onChange={e=>setNotes(e.target.value)} placeholder="Paste relevant notes or excerpts to include as a local document. Keep within 150,000 characters."/>
        <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",gap:10,marginTop:15}}><span className="copy">The default local synthesis provider does not require a paid model API key.</span><button className="button" type="submit" disabled={busy||mode!=="connected"||question.trim().length<12}><Sparkles size={13}/>{busy?"Running agents...":"Launch research workflow"}</button></div>
       </form>
      </Panel>
      <Panel title="Workflow map" sub="Sequential, observable LangGraph orchestration" tag="7 STAGES">
       <div className="timeline">
        {[
         ["Research Planner","Build a structured plan from the question."],
         ["Discovery Agent","Retrieve scholarly, local-document or demo records."],
         ["Evidence Retrieval","Rank relevant passages against the question."],
         ["Critical Reviewer","Record claims, evidence gaps and limitations."],
         ["Synthesis Agent","Prepare an evidence-grounded summary and findings."],
         ["Citation Auditor","Check source markers against the source register."],
         ["Research Archive","Persist the report and agent event history."]
        ].map((item,index)=><div className="timeline-item" key={item[0]}><span className="timeline-dot"/><div><div className="timeline-name">{item[0]} <span style={{float:"right",color:"#a09aad",fontWeight:500}}>0{index+1}</span></div><div className="timeline-copy">{item[1]}</div></div></div>)}
       </div>
       {mode!=="connected"&&<div className="notice" style={{marginTop:9}}>The API is not connected. Start the FastAPI service and configure RESEARCH_API_URL before launching a run.</div>}
      </Panel>
     </div>
    </>}

    {page==="Run History"&&<>
     <Heading kicker="03 / RESEARCH ARCHIVE" title="Run history" copy="Search, filter and reopen saved reports. Compare two completed runs to inspect changes in source coverage, evidence volume and traceability." action={<button className="ghost" onClick={()=>void loadRuns()}><RefreshCw size={12}/>Refresh history</button>}/>
     <div className="panel">
      <div className="panel-head"><div><div className="panel-title">Persistent research archive</div><div className="panel-sub">SQLite-backed reports and workflow metadata</div></div><span className="tag">{filteredRuns.length} / {runs.length} RUNS</span></div>
      <div className="formgrid research-filters">
       <div><label className="label">SEARCH REPORTS</label><input className="field" value={runSearch} onChange={e=>setRunSearch(e.target.value)} placeholder="Search question or run ID"/></div>
       <div><label className="label">DISCOVERY MODE</label><select className="field" value={runModeFilter} onChange={e=>setRunModeFilter(e.target.value)}><option value="all">All modes</option><option value="demo">Demo</option><option value="live">Live</option></select></div>
       <div><label className="label">STATUS</label><select className="field" value={runStatusFilter} onChange={e=>setRunStatusFilter(e.target.value)}><option value="all">All statuses</option><option value="completed">Completed</option><option value="failed">Failed</option></select></div>
      </div>
      <div className="table-wrap"><table className="table"><thead><tr><th>RESEARCH QUESTION</th><th>MODE</th><th>STATUS</th><th>QUALITY</th><th>CREATED</th><th></th></tr></thead><tbody>{filteredRuns.map(run=><tr key={run.run_id}><td style={{maxWidth:440,whiteSpace:"normal"}}>{run.question}</td><td>{run.mode}</td><td><Badge tone={run.status==="completed"?"good":"warning"}>{run.status}</Badge></td><td>{Number(run.quality_score).toFixed(1)}/100</td><td>{new Date(run.created_at).toLocaleString()}</td><td><button className="ghost" onClick={()=>void openRun(run.run_id)}>Open report</button></td></tr>)}</tbody></table></div>
      {!filteredRuns.length&&<div className="empty">{runs.length?"No saved reports match these filters.":"No saved reports. Start a research run to build your archive."}</div>}
     </div>
     <section className="panel" style={{marginTop:13}}>
      <div className="panel-head"><div><div className="panel-title">Compare research runs</div><div className="panel-sub">Compare source coverage, evidence volume, claim traceability and audit outcomes side by side.</div></div><span className="tag">TWO-RUN ANALYSIS</span></div>
      <div className="formgrid research-compare-form">
       <div><label className="label">FIRST REPORT</label><select className="field" value={compareA} onChange={e=>setCompareA(e.target.value)}><option value="">Select report</option>{runs.map(run=><option key={run.run_id} value={run.run_id}>{run.question.slice(0,95)} · {run.mode}</option>)}</select></div>
       <div><label className="label">SECOND REPORT</label><select className="field" value={compareB} onChange={e=>setCompareB(e.target.value)}><option value="">Select report</option>{runs.map(run=><option key={run.run_id} value={run.run_id}>{run.question.slice(0,95)} · {run.mode}</option>)}</select></div>
       <div className="research-compare-action"><button className="button" onClick={()=>void compareResearchRuns()} disabled={comparisonBusy||!compareA||!compareB||compareA===compareB}>{comparisonBusy?"Loading reports…":"Compare selected runs"}</button></div>
      </div>
      {comparisonStats.length===2&&<div className="research-comparison">
       <div className="grid2">{comparisonStats.map((item,index)=><div className="comparison-card" key={item.run_id}><div className="panel-head"><Badge>{index===0?"REPORT A":"REPORT B"}</Badge><span className="source-meta">{item.run_id}</span></div><div className="comparison-question">{item.question}</div><div className="comparison-metrics"><div><span>QUALITY SCORE</span><strong>{item.quality.toFixed(1)}/100</strong></div><div><span>SOURCES</span><strong>{item.sources}</strong></div><div><span>EVIDENCE</span><strong>{item.evidence}</strong></div><div><span>TRACEABLE CLAIMS</span><strong>{item.traceable}/{item.claims}</strong></div></div></div>)}</div>
       <div className="table-wrap" style={{marginTop:12}}><table className="table"><thead><tr><th>COMPARISON DIMENSION</th><th>REPORT A</th><th>REPORT B</th><th>DIFFERENCE (B − A)</th></tr></thead><tbody>
        {[
         ["Workflow score",comparisonStats[0].quality,comparisonStats[1].quality],
         ["Total sources",comparisonStats[0].sources,comparisonStats[1].sources],
         ["Scholarly sources",comparisonStats[0].scholarly,comparisonStats[1].scholarly],
         ["Demo sources",comparisonStats[0].demo,comparisonStats[1].demo],
         ["Evidence passages",comparisonStats[0].evidence,comparisonStats[1].evidence],
         ["Claims reviewed",comparisonStats[0].claims,comparisonStats[1].claims],
         ["Traceability rate (%)",comparisonStats[0].traceabilityRate,comparisonStats[1].traceabilityRate],
         ["Invalid citation markers",comparisonStats[0].invalidMarkers,comparisonStats[1].invalidMarkers]
        ].map((row,index)=><tr key={index}><td>{row[0]}</td><td>{Number(row[1]).toFixed(index===0||index===6?1:0)}</td><td>{Number(row[2]).toFixed(index===0||index===6?1:0)}</td><td>{(Number(row[2])-Number(row[1])>0?"+":"")+(Number(row[2])-Number(row[1])).toFixed(index===0||index===6?1:0)}</td></tr>)}
       </tbody></table></div>
       <div className="notice" style={{marginTop:10}}>A higher workflow score or greater evidence count does not establish stronger scientific validity. Review source quality, methodological fit and the actual support each passage provides for its linked claims.</div>
      </div>}
     </section>
    </>}

    {page==="Source Library"&&<>
     <Heading kicker="04 / SOURCE REGISTER" title="Source library" copy="Inspect the source metadata associated with the current report. Source records retain provider and provenance information."/>
     {report?<><div className="metrics"><Metric label="Registered sources" value={String(sources.length)} note="Current research report" icon={BookOpen}/><Metric label="Scholarly records" value={String(sources.filter((s:Data)=>s.source_type==="scholarly").length)} note="External scholarly metadata" icon={Library}/><Metric label="Local documents" value={String(sources.filter((s:Data)=>s.source_type==="local_document").length)} note="Researcher-provided material" icon={FileText}/><Metric label="Demo records" value={String(sources.filter((s:Data)=>s.source_type==="demo").length)} note="Synthetic demonstration entries" icon={FlaskConical}/></div><div className="panel" style={{marginTop:13}}><div className="formgrid source-filters"><div><label className="label">SEARCH SOURCES</label><input className="field" value={sourceSearch} onChange={e=>setSourceSearch(e.target.value)} placeholder="Title, author, DOI or provider"/></div><div><label className="label">SOURCE TYPE</label><select className="field" value={sourceTypeFilter} onChange={e=>setSourceTypeFilter(e.target.value)}><option value="all">All source types</option><option value="scholarly">Scholarly</option><option value="local_document">Local document</option><option value="demo">Demo</option></select></div></div><div className="panel-sub">{filteredSources.length} of {sources.length} source records shown</div></div><div className="grid2" style={{marginTop:13}}>{filteredSources.map((source:Data)=><div className="source-card" key={source.source_id}><div className="panel-head"><Badge tone={source.is_demo?"warning":"good"}>{source.source_type}</Badge><span className="source-meta">{source.year||"Year unavailable"}</span></div><div className="source-title">{source.title}</div><div className="source-meta">{(source.authors||[]).join(", ")||"Author metadata unavailable"} · {source.provider}</div>{source.doi&&<div className="source-meta">DOI: {source.doi}</div>}{source.url&&<a className="source-link" href={source.url} target="_blank" rel="noreferrer">Open source record ↗</a>}</div>)}</div></>:<div className="empty">Load or create a research report to inspect its source register.</div>}
    </>}

    {page==="Evidence Review"&&<>
     <Heading kicker="05 / TRACEABILITY REVIEW" title="Evidence review" copy="Inspect retrieved passages and the claims linked to their evidence identifiers. Automated traceability does not replace human appraisal."/>
     {report?<div className="report-grid"><Panel title="Retrieved evidence" sub="Passages linked to the report's source register" tag={evidence.length+" PASSAGES"}>{evidence.map((item:Data)=><div className="source-card" key={item.evidence_id} style={{marginBottom:9}}><div className="panel-head"><Badge>{item.evidence_id}</Badge><span className="source-meta">Relevance {(Number(item.relevance_score)*100).toFixed(0)}%</span></div><div className="report-text">{item.excerpt}</div><div className="source-meta">Source ID: {item.source_id} {item.source_locator?"· "+item.source_locator:""}</div></div>)}{!evidence.length&&<div className="empty">No evidence passages were retrieved for this run.</div>}</Panel><Panel title="Review claims" sub="Source-linked statements and review notes" tag={claims.length+" CLAIMS"}>{claims.map((claim:Data)=><div className="source-card" key={claim.claim_id} style={{marginBottom:9}}><div className="panel-head"><Badge tone={claim.traceability_status==="traceable"?"good":"warning"}>{claim.traceability_status}</Badge><span className="source-meta">{claim.claim_id}</span></div><div className="report-text">{claim.text}</div><div className="source-meta">Evidence IDs: {(claim.evidence_ids||[]).join(", ")||"None linked"}</div><div className="source-meta">{claim.reviewer_note}</div></div>)}{!claims.length&&<div className="empty">No review claims were produced for this report.</div>}</Panel></div>:<div className="empty">Load or create a report to inspect its evidence and claims.</div>}
    </>}

    {page==="Citation Audit"&&<>
     <Heading kicker="06 / RESEARCH QUALITY" title="Citation audit" copy="Review source-marker integrity, report claims and stated limitations. Marker validation is not independent source verification."/>
     {report?<><div className="metrics"><Metric label="Markers found" value={String(audit.source_markers_found??"—")} note="In summary and findings" icon={FileCheck2}/><Metric label="Scholarly records" value={String(audit.scholarly_records??"—")} note="Retrieved scholarly metadata" icon={BookOpen}/><Metric label="Invalid markers" value={String((audit.invalid_source_markers||[]).length)} note="Markers absent from source register" icon={AlertCircle}/><Metric label="Workflow score" value={Number(report.quality_score).toFixed(1)+"/100"} note="Completeness / traceability indicator" icon={ShieldCheck}/></div><div className="grid2" style={{marginTop:13}}><Panel title="Audit payload" sub="Detailed citation-audit fields"><pre style={{margin:0,whiteSpace:"pre-wrap",wordBreak:"break-word",fontSize:9,lineHeight:1.7,color:"#645e74"}}>{JSON.stringify(audit,null,2)}</pre></Panel><Panel title="Limitations and interpretation" sub="Conditions recorded by the workflow">{(report.limitations||[]).map((item:string,index:number)=><div className="finding" key={index}><span className="finding-num"><AlertCircle size={11}/></span><span>{item}</span></div>)}<div className="notice" style={{marginTop:13}}>The workflow quality indicator measures operational completeness and traceability. It is not a measure of scientific truth, source quality or systematic-review completeness.</div></Panel></div></>:<div className="empty">Load or create a research report to inspect its citation audit.</div>}
    </>}
    <div className="foot"><span>AUTONOMOUS RESEARCH LAB · EVIDENCE INTELLIGENCE</span><span>Provenance visible · Synthetic mode labelled · Human review required</span></div>
   </div>
  </main>
 </div>;
}

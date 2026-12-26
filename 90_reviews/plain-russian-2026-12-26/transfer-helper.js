(async function processBatch({ids=[],sections=false,label}){
const repo="Herurg123/Basic-AI-Course",base="6b3213323e1e05efd9ade4659381d3704ad3abd6",branch="edit/plain-russian-course-2026-12-26",recordHead="462fb8915b05ee87d86b6655c7c1f4aee109ece2",root="90_reviews/plain-russian-2026-12-26";
const rec=JSON.parse((await tools.mcp__GitHub__fetch_file({repository_full_name:repo,path:`${root}/transfer-records.json`,ref:recordHead})).result.content).records.filter(q=>sections?q.type===1:ids.includes(q.lesson));
const bh=JSON.parse((await tools.mcp__GitHub__fetch({url:`https://api.github.com/repos/${repo}/branches/${branch}`})).result.content);
const head=bh.commit.sha,treeSha=bh.commit.commit.tree.sha;
const norm=s=>s.replace(/\s+/g,"").normalize("NFC");
const strip=s=>s.replace(/\[([^\]]+)\]\(([^)]+)\)/g,"$1").replace(/\*\*|`/g,"").replace(/\*([^*]+)\*/g,"$1").replace(/\\([\\*_[\]])/g,"$1").replace(/&amp;/g,"&").replace(/&lt;/g,"<").replace(/&gt;/g,">").trim();
function parse(raw){
 let pre=raw.match(/^(\s*(?:>\s*)*(?:(?:#{1,6}|[-+*]|\d+\.)[ \t]+)?)/)?.[0]||"";
 let body=raw.slice(pre.length),tail=body.match(/[ \t]+$/)?.[0]||"";body=body.trimEnd();
 let links=[...body.matchAll(/\[([^\]]+)\]\(([^)]+)\)/g)].map(m=>({label:strip(m[1]),target:m[2],start:norm(strip(body.slice(0,m.index))).length,end:norm(strip(body.slice(0,m.index)+m[1])).length}));
 return {pre,body,tail,visible:strip(body),links,raw}
}
function lessonPath(id){return `04_course/${id.slice(0,3)}/${id}/lesson.md`}
function resolve(path,rel){if(/^(?:https?:|#|mailto:)/.test(rel))return null;let parts=path.split("/").slice(0,-1);for(let p of rel.split("#")[0].split("/")){if(p==="..")parts.pop();else if(p&&p!==".")parts.push(p)}return parts.join("/")}
let src={};
async function getFiles(paths){const rr=await Promise.allSettled(paths.filter(p=>!src[p]).map(async path=>({path,result:(await tools.mcp__GitHub__fetch_file({repository_full_name:repo,path,ref:base})).result})));for(let x of rr)if(x.status==="fulfilled"){let p=x.value.path,v=x.value.result;src[p]={text:v.content,sha:v.sha,lines:v.content.split("\n")}}else throw Error("Source fetch failed: "+x.reason)}
await getFiles(sections?["04_course/README.md"]:ids.map(lessonPath));
let scope={},aps=[];
for(let id of ids){let p=lessonPath(id),lines=src[p].lines,heads=lines.map((l,i)=>/^## /.test(l)?i:-1).filter(i=>i>=0);scope[id]=[ {start:0,end:heads[0],assets:[]} ,...heads.map((s,i)=>{let end=heads[i+1]??lines.length;let links=[...lines.slice(s,end).join("\n").matchAll(/\[[^\]]+\]\(([^)]+)\)/g)].map(m=>resolve(p,m[1])).filter(x=>x&&x.endsWith(".md")&&/^(05_assets\/|04_course\/stepik\/how-to-save-practice\.md$)/.test(x));return {start:s,end,assets:[...new Set(links)]}})];aps.push(...scope[id].flatMap(s=>s.assets))}
await getFiles([...new Set(aps)]);
function findIn(p,start,end,needle){let a=[];for(let i=start;i<end;i++){let parsed=parse(src[p].lines[i]);if(norm(parsed.visible)===norm(needle)&&needle.trim())a.push({p,i,...parsed})}return a}
function orient(q){if(q.type===1){let re=/^Раздел \d+\.\s*/;return {old:q.old.replace(re,""),nw:q.new.replace(re,""),offset:norm(q.new.match(re)?.[0]||"").length}}if(q.type===2){let re=/^Урок \d+\.\d+\.\s*/;return {old:q.old.replace(re,""),nw:q.new.replace(re,""),offset:norm(q.new.match(re)?.[0]||"").length}}if(q.type===3){let re=/^Шаг \d+ из \d+\.\s*/;return {old:q.old.replace(re,""),nw:q.new.replace(re,""),offset:norm(q.new.match(re)?.[0]||"").length}}if(q.old.startsWith("Материал: ")&&q.new.startsWith("Материал: "))return {old:q.old.slice(10),nw:q.new.slice(10),offset:norm("Материал: ").length,card:true};return {old:q.old,nw:q.new,offset:0}}
let applied=[],unresolved=[],used=new Set();
function fail(q,reason,details={}){unresolved.push({id:q.id,lesson:q.lesson,step:q.step,reason,old:q.old,new:q.new,...details})}
function markup(q,c,o){
 if(!o.nw)return "";
 if(q.type||o.card)return c.pre+o.nw+c.tail;
 let txt=o.nw,ns=norm(txt),pos=[];for(let j=0;j<txt.length;j++)if(!/\s/.test(txt[j]))pos.push(j);
 if(pos.length!==ns.length)throw Error("unicode length");
 let wordLinks=q.spans.filter(s=>s[2]===4).map(s=>({s:s[0]-o.offset,e:s[1]-o.offset,used:false}));
 let links=[];
 for(let l of c.links){
   let ln=norm(l.label), occ=[];if(ln){let x=-1;while((x=ns.indexOf(ln,x+1))>=0)occ.push(x)}
   let m=wordLinks.find(w=>!w.used&&ns.slice(w.s,w.e)===ln);
   if(m){m.used=true;links.push({s:m.s,e:m.e,t:4,target:l.target});continue}
   if(occ.length===1){let s=occ[0];let w=wordLinks.find(w=>!w.used&&w.s===s&&w.e===s+ln.length);if(w)w.used=true;links.push({s,e:s+ln.length,t:4,target:l.target});continue}
   let isInline=/\.md(?:#|$)/.test(l.target)&&!/^https?:/.test(l.target);
   if(!isInline){
     let w=wordLinks.find(w=>!w.used);
     if(w&&wordLinks.length===c.links.filter(k=>!/\.md(?:#|$)/.test(k.target)||/^https?:/.test(k.target)).length){w.used=true;links.push({s:w.s,e:w.e,t:4,target:l.target});continue}
   }
   throw Error("link anchor changed or ambiguous: "+l.label+" -> "+l.target)
 }
 if(wordLinks.some(w=>!w.used))throw Error("revised Word hyperlink has no mapped canonical link");
 let spans=[...links,...q.spans.filter(s=>s[2]!==4).map(([s,e,t])=>({s:s-o.offset,e:e-o.offset,t})).filter(s=>s.s>=0&&s.e<=ns.length&&s.e>s.s)];
 for(let s of spans){if(s.s<0||s.e>ns.length||s.e<=s.s)throw Error("invalid span")}
 for(let s of spans)for(let t of spans)if(s.s<t.s&&t.s<s.e&&s.e<t.e)throw Error("crossing formatting spans");
 let open={},close={};let priority=s=>s.t===4?0:s.t;
 for(let s of spans){let start=pos[s.s],end=pos[s.e-1]+1; (open[start]??=[]).push(s);(close[end]??=[]).push(s)}
 const marker=s=>s.t===1?"**":s.t===2?"*":s.t===3?"`":"[", ending=s=>s.t===4?`](${s.target})`:marker(s);
 let out="";for(let i=0;i<=txt.length;i++){if(close[i])out+=close[i].sort((a,b)=>b.s-a.s||priority(b)-priority(a)).map(ending).join("");if(open[i])out+=open[i].sort((a,b)=>b.e-a.e||priority(a)-priority(b)).map(marker).join("");if(i<txt.length)out+=txt[i]}
 if(norm(strip(out))!==ns)throw Error("formatted text not equivalent");
 return c.pre+out+c.tail
}
for(let q of rec){
 let o=orient(q),cand=[];
 if(q.type===1){
  let p="04_course/README.md",mod="M"+String(q.section-1).padStart(2,"0"),i=src[p].lines.findIndex(l=>l===`### ${mod}. ${o.old}`);
  if(i>=0)cand=[{p,i,pre:`### ${mod}. `,body:o.old,tail:"",visible:o.old,links:[],raw:src[p].lines[i]}];
 }else{
  let p=lessonPath(q.lesson),s=scope[q.lesson]?.[q.step];
  if(!s){fail(q,"scope not found");continue}
  if(!o.card)cand=findIn(p,s.start,s.end,o.old);
  if(q.type===2)cand=cand.filter(c=>/^# /.test(c.raw));
  if(q.type===3)cand=cand.filter(c=>/^## /.test(c.raw));
  if(!cand.length&&q.type===0){for(let ap of s.assets)cand.push(...findIn(ap,0,src[ap].lines.length,o.old).filter(c=>!o.card||/^# /.test(c.raw)))}
  if(!cand.length&&q.type===0){for(let ap of Object.keys(src).filter(ap=>ap.startsWith(`05_assets/${q.lesson.slice(0,3)}/${q.lesson}/`)))cand.push(...findIn(ap,0,src[ap].lines.length,o.old).filter(c=>!o.card||/^# /.test(c.raw)))}
 }
 cand=cand.filter(c=>!used.has(c.p+":"+c.i));
 if(cand.length!==1){fail(q,cand.length?"ambiguous match":"no exact canonical paragraph",{candidates:cand.map(c=>({path:c.p,line:c.i+1,raw:c.raw})),assets:q.lesson?scope[q.lesson]?.[q.step]?.assets:[]});continue}
 let c=cand[0];
 try{let nw=markup(q,c,o);used.add(c.p+":"+c.i);applied.push({id:q.id,lesson:q.lesson,step:q.step,path:c.p,line:c.i+1,old:c.raw,new:nw})}catch(e){fail(q,String(e),{path:c.p,line:c.i+1,raw:c.raw})}
}
const report={base,head,records:rec.length,applied,unresolved,scopeCounts:Object.fromEntries(Object.entries(scope).map(([k,v])=>[k,v.length-1]))};
let changed={};for(let c of applied){(changed[c.path]??=[]).push(c)}
let treeElements=[];for(let [p,changes] of Object.entries(changed)){let ls=src[p].lines.slice();for(let c of changes.sort((a,b)=>b.line-a.line)){if(ls[c.line-1]!==c.old)throw Error("source drift");if(c.new)ls[c.line-1]=c.new;else ls.splice(c.line-1,1)}treeElements.push({path:p,mode:"100644",type:"blob",content:ls.join("\n")})}
treeElements.push({path:`${root}/map-${label}.json`,mode:"100644",type:"blob",content:JSON.stringify(report,null,1)+"\n"});
const tr=await tools.mcp__GitHub__create_tree({repository_full_name:repo,base_tree_sha:treeSha,tree_elements:treeElements});
const co=await tools.mcp__GitHub__create_commit({repository_full_name:repo,message:`Перенос редакторских формулировок: ${label}`,tree_sha:tr.result.sha,parent_sha:head});
const up=await tools.mcp__GitHub__update_ref({repository_full_name:repo,branch_name:branch,sha:co.result.sha,expected_sha:head});
text({head:co.result.sha,update:up.result,files:treeElements.length-1,applied:applied.length,unresolved:unresolved.length,scopeCounts:report.scopeCounts,unresolvedRows:unresolved.map(q=>({id:q.id,lesson:q.lesson,step:q.step,reason:q.reason,old:q.old,new:q.new,path:q.path,line:q.line,raw:q.raw,candidates:q.candidates,assets:q.assets}))});
})
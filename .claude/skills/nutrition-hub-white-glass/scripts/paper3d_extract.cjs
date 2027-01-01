// Depth Paper, step 1 (owner, 2027-01-01: "Little feel of 3d", "Not the whole 3d model"):
// node paper3d_extract.cjs page.html t1,t2 outdir [group]: every paper piece of the character layer as outlines, in draw order.
// The page needs draw(t) and ROOT (the svg); group = which top-level g holds the characters (default 2).
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const [,,page,ts,dir,grp]=process.argv;fs.mkdirSync(dir,{recursive:true});const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+process.cwd()+'/'+page);await p.evaluate(()=>document.fonts.ready);
for(const t of ts.split(',')){const r=await p.evaluate(([t,G])=>{draw(t);const root=[...ROOT.children].filter(e=>e.tagName=='g')[G],out=[],txt=[];const NS="http://www.w3.org/2000/svg";
 const val=(c)=>{if(!c||c=="none")return null;const m=/url\(["']?#([^"')]+)/.exec(c);if(m){const e=document.getElementById(m[1]);const s=e&&e.querySelectorAll("stop");return s&&s.length?getComputedStyle(s[s.length>>1]).stopColor:null}return c};
 const outline=(e)=>{const M=e.getCTM(),tr=(x,y)=>[M.a*x+M.c*y+M.e,M.b*x+M.d*y+M.f];let ds=[];const n=e.tagName,f=k=>parseFloat(e.getAttribute(k)||0);
  if(n=="path")ds=(e.getAttribute("d").match(/M[^M]*/g)||[]);
  else if(n=="ellipse"||n=="circle"){const rx=n=="circle"?f("r"):f("rx"),ry=n=="circle"?f("r"):f("ry"),x=f("cx"),y=f("cy");ds=[`M ${x-rx} ${y} A ${rx} ${ry} 0 1 1 ${x+rx} ${y} A ${rx} ${ry} 0 1 1 ${x-rx} ${y} Z`]}
  else if(n=="rect"){const x=f("x"),y=f("y"),w=f("width"),h=f("height"),r=Math.min(f("rx")||f("ry"),w/2,h/2);ds=[r?`M ${x+r} ${y} H ${x+w-r} A ${r} ${r} 0 0 1 ${x+w} ${y+r} V ${y+h-r} A ${r} ${r} 0 0 1 ${x+w-r} ${y+h} H ${x+r} A ${r} ${r} 0 0 1 ${x} ${y+h-r} V ${y+r} A ${r} ${r} 0 0 1 ${x+r} ${y} Z`:`M ${x} ${y} h ${w} v ${h} h ${-w} Z`]}
  else if(n=="line")ds=[`M ${f("x1")} ${f("y1")} L ${f("x2")} ${f("y2")}`];else return null;
  return ds.map(d=>{const q=document.createElementNS(NS,"path");q.setAttribute("d",d);const L=q.getTotalLength(),sc=Math.hypot(M.a,M.b),k=Math.max(6,Math.min(400,Math.ceil(L*sc/4)));const z=/z\s*$/i.test(d.trim());const a=[];for(let i=0;i<=k;i++){const P=q.getPointAtLength(L*i/k);a.push(tr(P.x,P.y))}return{z,p:a}})};
 const clips=[];const walk=(e,op)=>{const cs=getComputedStyle(e);op*=parseFloat(cs.opacity||1);const cp=/#([^"')]+)/.exec(e.getAttribute("clip-path")||"");let n=0;
  if(cp){const c=document.getElementById(cp[1]);if(c&&c.firstElementChild){const g=c.firstElementChild,h=g.cloneNode();e.appendChild(h);clips.push(outline(h));h.remove();n=1}}
  if(e.tagName=="g")[...e.children].forEach(c=>walk(c,op));else if(e.tagName=="text")txt.push(1);else if(!["clipPath","defs","image","filter"].includes(e.tagName)){const o=outline(e);if(o){const M=e.getCTM();out.push({o,f:val(cs.fill),s:val(cs.stroke),w:parseFloat(cs.strokeWidth)*Math.hypot(M.a,M.b),cap:cs.strokeLinecap,op,c:clips.map(x=>x)})}}
  if(n)clips.pop()};[...root.children].forEach(c=>walk(c,1));return out},[+t,+(grp||2)]);
 fs.writeFileSync(`${dir}/p${t}.json`,JSON.stringify(r));console.log(t,r.length,'pieces')}await b.close()})()

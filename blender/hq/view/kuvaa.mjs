// node kuvaa.mjs MACHINE OUTPREFIX view[,view]|kaikki [near|far|auki|kiinni]
// Photographs <cwd>/ulos/MACHINE.*.glb from the views in blender/hq/machines/MACHINE/spec.json. cwd holds node_modules.
import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import {openTab,showPicture} from './chrome.mjs';
const here=import.meta.dirname,repo=path.resolve(here,'../../..');
const [,,id,out,want,ver='near']=process.argv;const N=JSON.parse(fs.readFileSync(`${here}/../machines/${id}/spec.json`));
if(process.env.HQ_VIEWS)Object.assign(N.views,JSON.parse(fs.readFileSync(process.env.HQ_VIEWS))); // more views, from a file of its own
const file=ver==='auki'||ver==='kiinni'?'case':ver;
// models that stand on this one ("with" in its json) come from ulos/ or, for another branch's, HQ_WITH
const seat=(m)=>[`${process.cwd()}/ulos`,...(process.env.HQ_WITH||'').split(':').filter(Boolean)].map(d=>[`${m}.${ver==='far'?'far':'near'}.glb`,d]).find(([f,d])=>fs.existsSync(`${d}/${f}`));
const dirs=(process.env.HQ_WITH||'').split(':').filter(Boolean);
const mime={'.html':'text/html','.js':'text/javascript','.glb':'model/gltf-binary','.webp':'image/webp','.png':'image/png'};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u==='/'?(process.env.HQ_PAGE||here+'/kuvaa.html'):u.startsWith('/repo/')?repo+u.slice(5):/^\/with\d\//.test(u)?dirs[u[5]]+u.slice(6):process.cwd()+u;
 if(u.includes('..')||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));
const {browser,page:p,done}=await openTab();
try{p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()==='error'&&console.log(m.text()));
await p.goto(`http://127.0.0.1:${srv.address().port}/`);await p.waitForFunction('window.ok');
await p.evaluate((u,k)=>lataa(u,k),`/ulos/${id}.${file}.glb`,N.screen&&'/repo/'+N.screen);
for(const w of N.with||[]){const hit=seat(w.model);if(!hit){console.log(`no ${w.model} to show with ${id}: build it, or name its folder in HQ_WITH`);continue}
 const i=dirs.indexOf(hit[1]),M=JSON.parse(fs.readFileSync(`${here}/../machines/${w.model}/spec.json`));
 await p.evaluate((...a)=>lisaa(...a),(i<0?'/ulos/':`/with${i}/`)+hit[0],w.pos,w.rotY||0,w.screen?(N.screen?'/repo/'+N.screen:M.screen&&'/repo/'+M.screen):null)}
if(file==='case')await p.evaluate(k=>avaa(k),ver==='auki'?1:0);
for(const n of want==='kaikki'?Object.keys(N.views):want.split(',')){if(!N.views[n]){console.log('no view',n);continue}
 const [pos,at,fov=29,w=1500,h=1100,hide=[],roll=0]=N.views[n];await p.evaluate((...a)=>ota(...a),pos,at,fov,w,h,hide,roll);
 const d=await p.evaluate(()=>c.toDataURL('image/jpeg',.92));fs.writeFileSync(`${out}-${n}${ver==='near'?'':'-'+ver}.jpg`,Buffer.from(d.split(',')[1],'base64'));await showPicture(browser,`${id} ${n} ${ver}`,d)}}
finally{await done();srv.close()}

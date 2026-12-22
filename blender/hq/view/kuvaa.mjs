// node kuvaa.mjs MACHINE OUTPREFIX view[,view]|kaikki [near|far|auki|kiinni]
// Photographs <cwd>/ulos/MACHINE.*.glb from the views in blender/hq/machines/MACHINE.json. cwd holds node_modules.
import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import {openTab,showPicture} from './chrome.mjs';
const here=import.meta.dirname,repo=path.resolve(here,'../../..');
const [,,id,out,want,ver='near']=process.argv;const N=JSON.parse(fs.readFileSync(`${here}/../machines/${id}.json`));
const file=ver==='auki'||ver==='kiinni'?'case':ver;
const mime={'.html':'text/html','.js':'text/javascript','.glb':'model/gltf-binary','.webp':'image/webp','.png':'image/png'};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u==='/'?(process.env.HQ_PAGE||here+'/kuvaa.html'):u.startsWith('/repo/')?repo+u.slice(5):process.cwd()+u;
 if(u.includes('..')||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));
const {browser,page:p,done}=await openTab();
try{p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()==='error'&&console.log(m.text()));
await p.goto(`http://127.0.0.1:${srv.address().port}/`);await p.waitForFunction('window.ok');
await p.evaluate((u,k)=>lataa(u,k),`/ulos/${id}.${file}.glb`,N.screen&&'/repo/'+N.screen);
if(file==='case')await p.evaluate(k=>avaa(k),ver==='auki'?1:0);
for(const n of want==='kaikki'?Object.keys(N.views):want.split(',')){if(!N.views[n]){console.log('no view',n);continue}
 const [pos,at,fov=29,w=1500,h=1100,hide=[],roll=0]=N.views[n];await p.evaluate((...a)=>ota(...a),pos,at,fov,w,h,hide,roll);
 const d=await p.evaluate(()=>c.toDataURL('image/jpeg',.92));fs.writeFileSync(`${out}-${n}${ver==='near'?'':'-'+ver}.jpg`,Buffer.from(d.split(',')[1],'base64'));await showPicture(browser,`${id} ${n} ${ver}`,d)}}
finally{await done();srv.close()}

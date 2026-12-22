// Export every exhibit of the running gallery as plain triangles and images.
//   node blender/halls/export_exhibits.mjs <out.json> [http://127.0.0.1:5250]
// Needs a dev server (scripts/dev/scene-v2-server.sh start 5250). Nothing is
// drawn: software WebGL would spend minutes on frames nobody looks at.
import { createRequire } from 'node:module'; import fs from 'node:fs';
const pw = createRequire('/home/wnt/kernel-hive/tests/e2e-live/')('playwright');
const out=process.argv[2]; const t0=Date.now(); const T=()=>((Date.now()-t0)/1000).toFixed(0)+'s'; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const b = await pw.chromium.launch({ channel:'chrome', headless:true, args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader'] });
const p = await b.newPage({ viewport:{width:160,height:100}, reducedMotion:'reduce' });
await p.addInitScript(()=>{for(const k of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])WebGL2RenderingContext.prototype[k]=()=>{}});
p.on('pageerror',e=>console.log('ERR '+e.message.slice(0,300)));
await p.route('**/museum/Building.tsx*', async r=>{const x=await r.fetch(); let t=await x.text(); const n=t.replace(/\[\s*\.\.\.new Set\(wanted\)\s*\]\.slice\(0, MACHINE_ROOMS\)/,'museum.rooms'); console.log('patched',n!==t); await r.fulfill({response:x,body:n});});
await p.goto((process.argv[3]??'http://127.0.0.1:5250')+'/museum/next',{waitUntil:'domcontentloaded'});
await p.waitForSelector('.museum canvas',{timeout:60000});
let prev=-1,same=0;
while(same<4&&Date.now()-t0<100000){await sleep(1500);const n=await p.evaluate(()=>{const s=window.__museumScene?.();let n=0;s?.scene.traverse(o=>{if(o.name.startsWith('exhibit:'))o.traverse(m=>{if(m.isMesh)n++})});return n});same=n&&n===prev?same+1:0;prev=n;}
console.log(T(),'meshes',prev);
const data=await p.evaluate(()=>{const s=window.__museumScene();const V=(a)=>Array.from(a,v=>+v.toFixed(4));
 const imgs=new Map(),I=[];const shot=t=>{const im=t.image;if(!imgs.has(im)){imgs.set(im,I.length);const w=Math.min(im.width,im.width>=1024?512:640),h=Math.round(im.height*w/im.width);const c=document.createElement('canvas');c.width=w;c.height=h;c.getContext('2d').drawImage(im,0,0,w,h);I.push({w,h,url:c.toDataURL('image/webp',.92)})}return imgs.get(im)};const geos=new Map(),mats=new Map(),G=[],M=[],E=[];
 s.scene.updateMatrixWorld(true);
 s.scene.traverse(o=>{if(!o.name.startsWith('exhibit:'))return; const inv=o.matrixWorld.clone().invert(); const parts=[];
  o.traverse(m=>{if(!m.isMesh)return; let vis=true;for(let q=m;q&&q!==o;q=q.parent)if(!q.visible)vis=false; if(!vis)return;
   const g=m.geometry,mt=Array.isArray(m.material)?m.material[0]:m.material;
   if(!geos.has(g)){geos.set(g,G.length);const F=(at,n)=>{const r=[];for(let k=0;k<at.count;k++)for(let c=0;c<n;c++)r.push(+at.getComponent(k,c).toFixed(5));return r};G.push({p:F(g.attributes.position,3),uv:g.attributes.uv?F(g.attributes.uv,2):null,i:g.index?Array.from(g.index.array):null});}
   if(!mats.has(mt)){mats.set(mt,M.length);const im=mt.map?.image;M.push({name:mt.name,type:mt.type,color:mt.color?[mt.color.r,mt.color.g,mt.color.b]:null,emissive:mt.emissive?[mt.emissive.r,mt.emissive.g,mt.emissive.b,mt.emissiveIntensity]:null,rough:mt.roughness,metal:mt.metalness,opacity:mt.opacity,transparent:mt.transparent,vc:mt.vertexColors,map:im?{i:shot(mt.map),flipY:mt.map.flipY,rep:mt.map.repeat.toArray(),off:mt.map.offset.toArray(),rot:mt.map.rotation}:null,screen:!!mt.emissiveMap});}
   parts.push({g:geos.get(g),m:mats.get(mt),name:m.name,parent:m.parent.name,x:V(inv.clone().multiply(m.matrixWorld).elements)});});
  E.push({key:o.name.slice(8),parts});});
 return {G,M,E,I}});
fs.writeFileSync(out,JSON.stringify(data)); console.log(T(),data.I.length,'images',data.G.length,'geos',data.M.length,'mats',data.E.length,'exhibits',(fs.statSync(out).size/1e6).toFixed(1)+'MB');
await b.close();

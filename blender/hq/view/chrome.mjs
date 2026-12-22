// One visible Chrome per profile, so each machine being modelled has its own. It starts in the background and
// stays open between runs; nothing here may take the focus: no bringToFront, no activate, background tabs only.
//   import {openTab, showPicture} from './chrome.mjs';  const {page, done} = await openTab();
// The front tab is a wall of the latest pictures, for whoever wants to look in.
// HQ_CHROME_PROFILE is the profile folder; Chrome picks a free port itself. When the machine is finished:
//   HQ_CHROME_PROFILE=... node chrome.mjs close
// macOS only: elsewhere it starts a headless one.
import {execFileSync} from 'node:child_process';import fs from 'node:fs';import os from 'node:os';import {createRequire} from 'node:module';
const pp=createRequire(process.cwd()+'/')('puppeteer-core');
const profile=process.env.HQ_CHROME_PROFILE||os.homedir()+'/.cache/hq-chrome';
const app=process.env.CHROME_APP||'Google Chrome',sleep=ms=>new Promise(r=>setTimeout(r,ms));
// Chrome writes its port and browser id into the profile; the id tells a stale file from a live browser
const up=async()=>{try{const [port,ws]=fs.readFileSync(profile+'/DevToolsActivePort','utf8').trim().split('\n');
 const v=await(await fetch(`http://127.0.0.1:${port}/json/version`)).json();return v.webSocketDebuggerUrl.endsWith(ws)&&v.webSocketDebuggerUrl}catch{return false}};
async function start(){
 fs.mkdirSync(profile,{recursive:true});const lock=profile+'/start.lock';
 for(let i=0;i<100&&!await up();i++){
  try{fs.writeFileSync(lock,String(process.pid),{flag:'wx'})}catch{ // someone else is starting it; a lock older than 20 s is stale
   try{if(Date.now()-fs.statSync(lock).mtimeMs>20000)fs.rmSync(lock)}catch{}await sleep(200);continue}
  try{if(!await up())execFileSync('open',['-g','-n','-a',app,'--args',`--user-data-dir=${profile}`,'--remote-debugging-port=0','--no-first-run','--no-default-browser-check',
    '--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding','--window-size=1100,800','--no-startup-window','--hide-crash-restore-bubble']); // Chrome fronts itself when it opens a window at startup
   for(let k=0;k<75&&!await up();k++)await sleep(200)}finally{fs.rmSync(lock,{force:true})}}
 if(!await up())throw Error('Chrome did not start: '+profile)}
export async function openTab(){
 if(process.platform!=='darwin'){const b=await pp.launch({executablePath:process.env.CHROME,headless:true,args:['--no-sandbox']});return{browser:b,page:await b.newPage(),done:()=>b.close()}}
 if(!await up())await start();
 const browser=await pp.connect({browserWSEndpoint:await up(),defaultViewport:null});
 const cdp=await browser.target().createCDPSession();
 if(!browser.targets().some(t=>t.type()==='page'))await cdp.send('Target.createTarget',{url:'about:blank',newWindow:true,background:true}); // the wall
 const {targetId}=await cdp.send('Target.createTarget',{url:'about:blank',background:true});
 const page=await(await browser.waitForTarget(t=>t._targetId===targetId,{timeout:10000})).page();
 return{browser,page,done:async()=>{try{await page.close()}finally{await browser.disconnect()}}}}
export async function showPicture(browser,name,dataUrl){try{
 for(const t of browser.targets()){if(t.type()!=='page'||t.url()!=='about:blank')continue;const p=await t.page();
  if(await p.evaluate((n,u)=>{if(!window.wall&&(document.visibilityState!=='visible'||document.body.children.length))return false;window.wall=1;document.title='Latest pictures';
   document.body.style.cssText='margin:8px;background:#222;color:#eee;font:13px sans-serif;display:grid;gap:8px;grid-template-columns:repeat(3,1fr)';
   const f=document.createElement('figure');f.style.margin=0;const i=new Image;i.src=u;i.style.width='100%';f.append(i,n);document.body.prepend(f);while(document.body.children.length>12)document.body.lastChild.remove();return true},name,dataUrl))return}
}catch{}} // the wall is a courtesy; a picture run never fails because of it
if(process.argv[1]===import.meta.filename&&process.argv[2]==='close'){const u=await up();if(u)await(await pp.connect({browserWSEndpoint:u})).close()}

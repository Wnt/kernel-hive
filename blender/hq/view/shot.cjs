// See docs/lab/HQ-MODELS.md, 'Test renders'.
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url);if(u==='/'){r.setHeader('content-type','text/html');return r.end('<canvas></canvas><script src="/b.js"></script>')}
 const f=u==='/b.js'?__dirname+'/b.js':u;if(!fs.existsSync(f)){r.statusCode=404;return r.end()}r.end(fs.readFileSync(f))}).listen(0,'127.0.0.1');
await new Promise(r=>srv.once('listening',r));
const b=await chromium.launch({timeout:60000,executablePath:process.env.CHROME||undefined,args:[...(process.platform==='darwin'?['--use-angle=metal']:['--use-angle=swiftshader','--enable-unsafe-swiftshader']),'--no-sandbox']});
const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log(m.text())});
await p.goto('http://127.0.0.1:'+srv.address().port+'/');await p.waitForFunction('window.ready');
for(const j of jobs){const r=await p.evaluate(j=>window.shot(j),j);const d=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/png'));fs.writeFileSync(j.out,Buffer.from(d.split(',')[1],'base64'));console.log(path.basename(j.out),JSON.stringify(r));}
await b.close();srv.close();})().catch(e=>{console.error(e);process.exit(1)});

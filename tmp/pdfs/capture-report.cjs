const fs = require('fs');
const path = require('path');
const http = require('http');
const { chromium } = require('C:/Users/SHANKAR A/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const out='D:/Cyber_Master/tmp/pdfs/screens';fs.mkdirSync(out,{recursive:true});
 const root='D:/Cyber_Master/frontend';
 const types={'.html':'text/html','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.gif':'image/gif','.wasm':'application/wasm'};
 const server=http.createServer((req,res)=>{
  const p=new URL(req.url,'http://127.0.0.1').pathname;
  if(p.startsWith('/api/')){res.writeHead(503,{'Content-Type':'application/json'});res.end('{"error":"Preview only"}');return;}
  const target=path.resolve(root,'.'+decodeURIComponent(p==='/'?'/index.html':p));
  if(!target.startsWith(path.resolve(root)+path.sep)){res.writeHead(403);res.end();return;}
  fs.readFile(target,(err,data)=>{if(err){res.writeHead(404);res.end();return;}res.writeHead(200,{'Content-Type':types[path.extname(target)]||'application/octet-stream'});res.end(data);});
 });
 await new Promise(resolve=>server.listen(5059,'127.0.0.1',resolve));
 const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
 const page=await browser.newPage({viewport:{width:1366,height:900},deviceScaleFactor:1});
 const pages=[['lessoon/lesson10/lesson10.html','home'],['login.html','login'],['register.html','register'],['lessoon/lesson2/lesson2.html','password-lesson'],['lessoon/lesson5/lesson5.html','network-lesson'],['lessoon/lesson9/lesson9.html','incident-lesson']];
 for(const [file,name] of pages){await page.goto('http://127.0.0.1:5059/'+file,{waitUntil:'load'});await page.waitForTimeout(800);await page.screenshot({path:path.join(out,name+'.png')});}
 await browser.close();server.close();console.log('Captured',pages.length,'project screens');
})().catch(e=>{console.error(e);process.exit(1)});

// Standalone app check: serves the repo root, imports an archive, reloads, goes offline,
// opens the farm and saves a visit. Run from the repo root after tools/build.py:
//   node tests/pwa.js
const {chromium,devices}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');
const ROOT=path.join(__dirname,'..');const T={'.html':'text/html','.js':'text/javascript','.png':'image/png','.webmanifest':'application/manifest+json','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
  if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r);}).listen(8765);
(async()=>{let fail=0;const ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m);if(!c)fail++;};
 const b=await chromium.launch();const ctx=await b.newContext({...devices['iPhone 13']});const p=await ctx.newPage();
 const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto('http://localhost:8765/');await p.waitForTimeout(1500);
 ok(await p.evaluate(()=>!document.getElementById('archBtn').hidden),'ארכיון משקים זמין');
 ok(await p.evaluate(async()=>!!(await navigator.serviceWorker.getRegistration())),'service worker רשום');
 await p.setInputFiles('#loadFile',path.join(__dirname,'fixture-archive.json'));await p.waitForTimeout(1200);
 await ctx.setOffline(true);await p.reload();await p.waitForTimeout(1500);
 await p.evaluate(()=>document.getElementById('archBtn').click());await p.waitForTimeout(600);
 ok((await p.$$('.arow')).length===1,'המשק נשמר ונטען בלי רשת');
 await p.click('.arow');await p.waitForTimeout(800);
 const rows=await p.$$('.trow');ok(rows.length===4,'מסך הבית של המשק');await rows[0].click();await p.waitForTimeout(500);
 for(let i=0;i<14;i++){const nx=await p.$('#nextBtn:visible');if(!nx)break;await nx.click();await p.waitForTimeout(200);if(await p.evaluate(()=>document.getElementById('docwrap').classList.contains('on')))break;}
 await p.waitForTimeout(1200);
 const n=await p.evaluate(async()=>{const db=await window.claude.use('db');return (await db.collection('data/users/local/f1/visits').get()).size;});
 ok(n===2,'ביקור חדש נשמר במכשיר');
 ok(!errs.length,'אין שגיאות דף '+errs.join(' | '));
 await b.close();srv.close();process.exit(fail?1:0);})();

const {chromium}=require('playwright'); const http=require('http'),fs=require('fs'),path=require('path');
const S=process.argv[2], ROOT=require('path').resolve(__dirname,'..');  // S = 作業フォルダ（vendor/ と flyer.y4m を置く）
const srv=http.createServer((q,r)=>{const f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0].split('#')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}const ext=path.extname(f);r.writeHead(200,{'content-type':{'.html':'text/html','.js':'application/javascript','.jpg':'image/jpeg','.webp':'image/webp','.png':'image/png'}[ext]||'application/octet-stream'});r.end(d)})}).listen(8766);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME,args:['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture='+S+'/flyer.y4m','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const route=async pg=>{
  await pg.route('https://cdn.jsdelivr.net/npm/@8thwall/engine-binary@1.0.0/dist/**',r=>r.fulfill({path:S+'/vendor/8thwall-engine-binary-1.0.0/package/dist/'+r.request().url().split('/dist/')[1].split('?')[0]}));
  await pg.route('https://cdn.jsdelivr.net/npm/three@0.147.0/**',r=>r.fulfill({path:S+'/vendor/three-0.147.0/package/'+r.request().url().split('three@0.147.0/')[1],contentType:'application/javascript'}));
 };
 const logs=[]; let fontBytes=0;
 // start screen on a phone-sized viewport
 const c1=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,permissions:['camera']}); const p1=await c1.newPage(); await route(p1);
 p1.on('response',async r=>{ if(/fonts\.(gstatic|googleapis)/.test(r.url())){ try{fontBytes+=(await r.body()).length}catch(e){} } });
 p1.on('pageerror',e=>logs.push('PAGEERROR '+e));
 await p1.goto('http://localhost:8766/index.html#devtest'); await p1.waitForFunction("!document.querySelector('#goBtn').disabled",null,{timeout:60000}); await p1.waitForTimeout(1500);
 await p1.screenshot({path:S+'/home.png'}); await p1.screenshot({path:S+'/home_full.png',fullPage:false});
 await p1.evaluate(()=>document.querySelector('#start').scrollTo(0,9999)); await p1.waitForTimeout(300); await p1.screenshot({path:S+'/home_bottom.png'});
 console.log('font bytes',fontBytes);
 await c1.close();
 if(process.argv[3]==='home'){await b.close(); srv.close(); console.log(logs.join('\n')); return}
 const ctx=await b.newContext({viewport:{width:600,height:800},permissions:['camera']}); const pg=await ctx.newPage(); await route(pg);
 pg.on('pageerror',e=>logs.push('PAGEERROR '+e));
 await pg.goto('http://localhost:8766/index.html#devtest');
 await pg.waitForFunction("!document.querySelector('#goBtn').disabled",null,{timeout:60000});
 await pg.click('#goBtn');
 try{await pg.waitForFunction("document.querySelector('#scan').hidden",null,{timeout:60000});console.log('FOUND')}catch(e){console.log('not found')}
 await pg.waitForTimeout(5000);
 await pg.screenshot({path:S+'/found.png'});
 await pg.click('.chip[data-i="'+(process.argv[4]||'2')+'"]'); await pg.waitForTimeout(6000);
 await pg.screenshot({path:S+'/ar.png'});
 await pg.evaluate(()=>document.querySelector('#shoot').click()); await pg.waitForSelector('#shotSheet:not([hidden])',{timeout:30000}); await pg.waitForTimeout(2000);
 const src=await pg.getAttribute('#shot','src'); const d=await pg.evaluate(async u=>{const r=await fetch(u);return Array.from(new Uint8Array(await r.arrayBuffer()))},src); fs.writeFileSync(S+'/shot.jpg',Buffer.from(d));
 console.log(logs.join('\n')); await b.close(); srv.close();
})();

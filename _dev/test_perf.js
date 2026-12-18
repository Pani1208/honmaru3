// 描画回数（calls）・1フレームの計算時間・見つけた後に作られたシェーダー数・撮影の確認
const {chromium}=require('playwright'); const http=require('http'),fs=require('fs'),path=require('path');
const S=process.argv[2], ROOT=require('path').resolve(__dirname,'..');  // node _dev/test_perf.js <作業フォルダ>
const srv=http.createServer((q,r)=>{const f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0].split('#')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}const ext=path.extname(f);r.writeHead(200,{'content-type':{'.html':'text/html','.js':'application/javascript','.jpg':'image/jpeg','.webp':'image/webp','.png':'image/png'}[ext]||'application/octet-stream'});r.end(d)})}).listen(8769);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME,args:['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture='+S+'/flyer.y4m','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:200,height:300},permissions:['camera']}); const pg=await ctx.newPage();
 await pg.route('https://cdn.jsdelivr.net/npm/@8thwall/engine-binary@1.0.0/dist/**',r=>r.fulfill({path:S+'/vendor/8thwall-engine-binary-1.0.0/package/dist/'+r.request().url().split('/dist/')[1].split('?')[0]}));
 await pg.route('https://cdn.jsdelivr.net/npm/three@0.147.0/**',r=>r.fulfill({path:S+'/vendor/three-0.147.0/package/'+r.request().url().split('three@0.147.0/')[1],contentType:'application/javascript'}));
 const logs=[]; pg.on('pageerror',e=>logs.push('PAGEERROR '+e)); pg.on('console',m=>{if(m.type()==='error')logs.push(m.text())});
 await pg.goto('http://localhost:8769/index.html#devtest');
 await pg.waitForFunction("!document.querySelector('#goBtn').disabled",null,{timeout:60000});
 await pg.click('#goBtn');
 await pg.waitForFunction("document.querySelector('#scan').hidden",null,{timeout:90000});
 const p0=await pg.evaluate(()=>XR8.Threejs.xrScene().renderer.info.programs.length);
 const res=[];
 for(const t of [0.5,1.5,2.2,2.6,3.0,3.5,5,8]){
   const r=await pg.evaluate(async t=>{window.__t=t; await new Promise(r=>setTimeout(r,700)); const ren=XR8.Threejs.xrScene().renderer, sc=XR8.Threejs.xrScene().scene, cam=XR8.Threejs.xrScene().camera;
     ren.info.autoReset=false; ren.info.reset(); const a=performance.now(); ren.render(sc,cam); const rt=performance.now()-a; const c=ren.info.render.calls, tr=ren.info.render.triangles; ren.info.autoReset=true;
     const a2=performance.now(); for(let i=0;i<20;i++) animate(); const at=(performance.now()-a2)/20;
     let tp=0; for(let i=0;i<20;i++){const q=performance.now(); ren.render(sc,cam); tp+=performance.now()-q}
     return {t,calls:c,tris:tr,animMs:+at.toFixed(2)}},t);
   res.push(r);
 }
 console.log(res.map(r=>JSON.stringify(r)).join('\n'));
 // breakdown of visible draw objects
 const br=await pg.evaluate(()=>{window.__t=5; const sc=XR8.Threejs.xrScene().scene; const m={}; sc.traverseVisible(o=>{if(o.isMesh||o.isPoints||o.isSprite){const k=(o.material.type)+(o.parent&&o.parent.parent?'':'');m[k]=(m[k]||0)+1}}); return m});
 console.log(JSON.stringify(br));
 const p1=await pg.evaluate(()=>XR8.Threejs.xrScene().renderer.info.programs.length);
 console.log('shaders made after found:',p1-p0,'(0 が正常。増えたらその瞬間にカクつく)');
 // Drain the synthetic render burst before timing a normal camera capture.
 await pg.evaluate(()=>{window.__t=null; XR8.Threejs.xrScene().renderer.getContext().finish()});
 await pg.evaluate(()=>document.querySelector('#shoot').click());
 try{await pg.waitForSelector('#shotSheet:not([hidden])',{timeout:20000}); console.log('shot OK')}catch(e){console.log('shot NG')}
 console.log(logs.join('\n')); await b.close(); srv.close();
})();

const {chromium}=require('playwright'); const http=require('http'),fs=require('fs'),path=require('path');
const S=process.argv[2], ROOT=require('path').resolve(__dirname,'..');  // S = 作業フォルダ（vendor/ と flyer.y4m を置く）
const srv=http.createServer((q,r)=>{const f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0].split('#')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}const ext=path.extname(f);r.writeHead(200,{'content-type':{'.html':'text/html','.js':'application/javascript','.jpg':'image/jpeg','.webp':'image/webp','.png':'image/png'}[ext]||'application/octet-stream'});r.end(d)})}).listen(8766);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME,args:['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture='+S+'/flyer.y4m','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const route=async pg=>{
  await pg.route('https://cdn.jsdelivr.net/npm/@8thwall/engine-binary@1.0.0/dist/**',r=>r.fulfill({path:S+'/vendor/8thwall-engine-binary-1.0.0/package/dist/'+r.request().url().split('/dist/')[1].split('?')[0]}));
  await pg.route('https://cdn.jsdelivr.net/npm/three@0.147.0/**',r=>r.fulfill({path:S+'/vendor/three-0.147.0/package/'+r.request().url().split('three@0.147.0/')[1],contentType:'application/javascript'}));
 };
 const pg=await b.newPage({viewport:{width:390,height:700},permissions:['camera']});
 await route(pg);
 pg.on('pageerror',console.error);
 if(process.argv[3]==='pause') await pg.addInitScript(()=>{
   const orig=Element.prototype.setAttribute;
   Element.prototype.setAttribute=function(k,v){
     if(this.tagName==='VIDEO' && k==='autoplay') return;
     return orig.call(this,k,v);
   };
 });
 await pg.goto('http://localhost:8766/index.html#devtest');
 await pg.click('#goBtn',{timeout:60000});
 await pg.waitForSelector('#opening:not([hidden])');
 if(process.argv[3]==='pause'){
   await pg.waitForSelector('#playCamera:not([hidden])',{timeout:15000});
   await pg.screenshot({path:S+'/paused.png'});
   await pg.click('#playCamera');
 }
 await pg.waitForSelector('#noFlyer',{timeout:60000});
 console.log('ready',await pg.isHidden('#opening'));
 if(process.argv[3]==='pause') await pg.evaluate(()=>document.querySelector('#noFlyer').click());
 await pg.waitForSelector('#ui',{timeout:90000});
 console.log('AR OK',process.argv[3]);
 await b.close(); srv.close();
})();

import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright

ROOT = '/home/claude/honmaru3'
X8 = '/home/claude/x8/node_modules/@8thwall/engine-binary/dist/'
T147 = '/home/claude/vendor/t147/package/'
FS = '/home/claude/vendor/package/'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'flyer'

async def main():
    srv = subprocess.Popen(['python3', '-m', 'http.server', '8766', '--directory', ROOT],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=[
                '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream',
                '--use-file-for-fake-video-capture=/home/claude/fakecam/flyer.y4m',
                '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
            ctx = await b.new_context(viewport={'width': 900, 'height': 600}, device_scale_factor=2,
                                      permissions=['camera'])
            pg = await ctx.new_page()
            logs = []
            pg.on('console', lambda m: logs.append(m.type + ': ' + m.text[:300]))
            pg.on('pageerror', lambda e: logs.append('PAGEERROR ' + str(e)[:300]))
            failed = []
            pg.on('requestfailed', lambda r: failed.append(r.url))

            async def x8(route):
                name = route.request.url.split('/dist/')[1].split('?')[0]
                await route.fulfill(path=X8 + name)
            await pg.route('https://cdn.jsdelivr.net/npm/@8thwall/engine-binary@1.0.0/dist/**', x8)
            async def t3(route):
                name = route.request.url.split('three@0.147.0/')[1]
                await route.fulfill(path=T147 + name, content_type='application/javascript')
            await pg.route('https://cdn.jsdelivr.net/npm/three@0.147.0/**', t3)
            css = open(FS + '400.css').read().replace('./files/', 'http://localhost:8766/_fs/files/')
            await pg.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(body=css, content_type='text/css'))
            await pg.route('**/_fs/files/**', lambda r: r.fulfill(path=FS + 'files/' + r.request.url.split('/_fs/files/')[1]))

            await pg.goto('http://localhost:8766/index.html#devtest')
            await pg.wait_for_function("!document.querySelector('#goBtn').disabled", timeout=60000)
            await pg.screenshot(path='/home/claude/x1_start.png')
            await pg.click('#goBtn')
            if MODE == 'free':
                await pg.wait_for_timeout(14000)
                await pg.click('#noFlyer')
                await pg.wait_for_timeout(3000)
            else:
                try:
                    await pg.wait_for_function("document.querySelector('#scan').hidden", timeout=60000)
                    print('TARGET FOUND')
                except Exception:
                    print('target not found in 60s')
                await pg.wait_for_timeout(400)
                await pg.screenshot(path='/home/claude/x2_pop.png')
                await pg.wait_for_timeout(2500)
            await pg.screenshot(path='/home/claude/x3_ar.png')
            if MODE == 'unit':
                await pg.click('.chip[data-i="6"]')
                await pg.wait_for_timeout(2500)
                await pg.screenshot(path='/home/claude/x3_ar.png')
            try:
                await pg.evaluate("document.querySelector('#shoot').click()")
                await pg.wait_for_selector('#shotSheet:not([hidden])', timeout=30000)
                src = await pg.get_attribute('#shot', 'src')
                data = await pg.evaluate("""async (u)=>{const r=await fetch(u);return Array.from(new Uint8Array(await r.arrayBuffer()))}""", src)
                open('/home/claude/x4_out.jpg', 'wb').write(bytes(data))
                print('shot saved')
            except Exception as e:
                print('shot failed', str(e)[:600])
            print('\n'.join(l for l in logs if 'GL Driver' not in l and 'GPU stall' not in l and 'performance warning' not in l)[-4000:])
            print('failed requests:', failed[:10])
            await b.close()
    finally:
        srv.terminate()

asyncio.run(main())

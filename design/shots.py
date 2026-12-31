"""Render mock.html to img/*.png and report clipped content. Run: uv run --with playwright shots.py"""
import asyncio
import glob
import os
import pathlib

from playwright.async_api import async_playwright

H = pathlib.Path(__file__).parent
EXE = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")))
CLIP = """()=>[...document.querySelectorAll('.s:target main>*, .s:target .chat, .s:target .code, .s:target main>*>div')].filter(x=>x.scrollHeight>x.clientHeight+2||x.scrollWidth>x.clientWidth+2).filter(x=>getComputedStyle(x).display!='inline').map(x=>(x.id||x.className||x.tagName)+' w'+x.scrollWidth+'/'+x.clientWidth+' h'+x.scrollHeight+'/'+x.clientHeight)"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EXE[-1] if EXE else None)
        async def one(n):
            pg = await b.new_page(viewport={"width": 1440, "height": 860}, device_scale_factor=2)
            pg.on("pageerror", lambda e: print(n, "ERROR", e))
            await pg.goto(f"file://{H}/mock.html#{n}"); await pg.evaluate("document.fonts.ready.then(()=>1)")
            print(n, "font", await pg.evaluate("document.fonts.check('15px Geist')"), "clipped:", await pg.evaluate(CLIP))
            await pg.locator(f"#{n}").screenshot(path=H / "img" / f"{n}.png")
        await asyncio.gather(*map(one, ["start", "live", "test", "review", "design", "debrief", "find", "paste"]))
        await b.close()
asyncio.run(main())

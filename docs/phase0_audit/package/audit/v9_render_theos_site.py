"""V9. Render thevoynichproject.com and /dashboard in headless Chromium (Playwright) and save text and screenshots
to results/theos/ — used to check whether /dashboard has content distinct from the home page."""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright

OUT = Path(__file__).resolve().parents[1] / 'results' / 'theos'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':1280,'height':2000})
        for url in ['https://thevoynichproject.com/dashboard','https://thevoynichproject.com/']:
            await pg.goto(url, wait_until='networkidle', timeout=90000)
            await pg.wait_for_timeout(2500)
            txt = await pg.inner_text('body')
            name = 'dashboard' if 'dashboard' in url else 'home'
            OUT.mkdir(parents=True, exist_ok=True)
            (OUT / f'theos_{name}_rendered.txt').write_text(txt)
            await pg.screenshot(path=str(OUT / f'theos_{name}.jpg'), full_page=False, type='jpeg', quality=70)
            links = await pg.eval_on_selector_all('a', 'els => els.map(e => e.href)')
            print(url, pg.url, len(txt), sorted(set(links))[:40])
        await b.close()
asyncio.run(main())

#!/usr/bin/env python3
"""Optional visual check: open a built deck in headless Chrome, screenshot every slide
and report slides whose content does not fit the 16:9 frame.

Usage: python3 tools/check.py dist/<name>.html [output_dir]

Needs Playwright for Python and a Chrome/Chromium binary. It is not a build dependency:
skip this step if they are not available and say so in the pull request.
"""
import asyncio, pathlib, shutil, sys


async def main():
    from playwright.async_api import async_playwright
    deck = pathlib.Path(sys.argv[1]).resolve()
    out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "shots")
    out.mkdir(parents=True, exist_ok=True)
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    problems = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        page = await browser.new_page(viewport={"width": 1600, "height": 900})
        page.on("pageerror", lambda e: problems.append(f"script error: {e}"))
        await page.goto(deck.as_uri())
        count = await page.evaluate("document.querySelectorAll('.scene').length")
        for i in range(count):
            await page.evaluate(f"location.hash='#slide-{i + 1}'")
            await page.wait_for_timeout(1200)
            await page.screenshot(path=str(out / f"slide-{i + 1:02d}.png"))
            scroll, client = await page.evaluate("[canvas.scrollHeight, canvas.clientHeight]")
            status = "ok" if scroll <= client else f"OVERFLOW by {scroll - client}px"
            print(f"slide {i + 1}: {status}")
            if scroll > client:
                problems.append(f"slide {i + 1} overflows by {scroll - client}px")
        await browser.close()
    if problems:
        print("PROBLEMS:", *problems, sep="\n  ")
        sys.exit(1)
    print(f"OK, screenshots in {out}/")


asyncio.run(main())

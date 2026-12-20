"""Exercise the shipped static site and gallery without microphone permissions."""

import os, json
from pathlib import Path
from playwright.sync_api import sync_playwright

site = Path(__file__).resolve().parents[1] / "website"
errors = []
timeline = json.loads((site.parent / "tools/film/timeline.json").read_text())
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=os.getenv("CHROME"), args=["--no-sandbox"]
    )
    for width in (360, 390, 430, 768, 1024, 1440, 1920):
        page = browser.new_page(
            viewport={"width": width, "height": 900}, reduced_motion="reduce"
        )
        page.set_default_timeout(10000)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((site / "index.html").as_uri())
        assert page.locator("html").get_attribute("data-motion") == "off"
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), width
        assert page.locator('a[href$=".apk"]').count() >= 2
        assert page.locator('a[href$=".exe"]').count() == 2
        assert page.evaluate(
            "Array.from(document.links).filter(l=>l.hash&&l.href.startsWith('file:')).every(l=>document.getElementById(l.hash.slice(1)))"
        )
        for mode, decision, expected in [
            ("find", None, "done"),
            ("arrange", None, "done"),
            ("review", "cancel", "cancelled"),
            ("review", "allow", "done"),
        ]:
            page.locator("[data-mode=" + mode + "]").click()
            page.locator("#play").click()
            if decision:
                page.locator("#" + decision).click()
            assert page.locator(".console").get_attribute("data-phase") == expected
            page.locator("#reset").click()
        for key in ["review", "tools", "settings", "home"]:
            button = page.locator("[data-screen=" + key + "]")
            button.focus()
            button.press("Enter")
            assert page.locator("[data-screen][aria-pressed=true]").count() == 1
            assert (
                page.locator(".capture").get_attribute("href") == f"android/{key}.png"
            )
            page.locator(".capture img").scroll_into_view_if_needed()
            page.locator(".capture img").evaluate("(img)=>img.decode()")
            assert page.locator(".capture img").evaluate(
                "(img)=>img.naturalWidth===320 && !img.getAnimations().length"
            )
        for key in ("access", "shortcut", "account", "welcome"):
            page.locator("[data-panel=" + key + "]").press("Enter")
            assert page.locator("[data-panel][aria-pressed=true]").count() == 1
            assert page.locator(".panel-shot").get_attribute("href") == f"windows/{key}.png"
            shot = page.locator(".panel-shot img")
            shot.scroll_into_view_if_needed()
            shot.evaluate("(img)=>img.decode()")
            assert shot.evaluate("(img)=>img.naturalWidth>350 && !img.getAnimations().length")
        for href in page.locator('a[href*="/releases/"]').evaluate_all("a=>a.map(l=>l.href)"):
            assert "/v0.12.0-rc.9" in href, href
        assert page.locator("video").get_attribute("preload") == "none"
        assert page.locator(".chapters button").count() == 8
        starts = [round(scene["start"] / 24, 3) for scene in timeline]
        for chapter in page.locator(".chapters button").all():
            assert float(chapter.get_attribute("data-time")) in starts
        for key, action in [("camera", "cancel"), ("timer", "confirm")]:
            page.locator("[data-sample=" + key + "]").click()
            page.locator("#phone-" + action).click()
            assert page.locator(".phone-controls").get_attribute("hidden") is not None
            assert ("Cancelled" if action == "cancel" else "Clock") in page.locator(
                "#phone-result"
            ).inner_text()
        page.locator(".transcript summary").click()
        assert page.locator(".transcript p").count() == len(timeline)
        page.locator(".transcript summary").click()
        if os.getenv("CAPTURE") and width in (390, 1440):
            for selector in [".hero", "#screens", "#windows", "#film"]:
                page.locator(selector).screenshot(
                    path="/tmp/" + selector[1:] + str(width) + ".png"
                )
        if not os.getenv("LAYOUT_ONLY"):
            page.locator("video").evaluate("(v)=>{v.muted=true}")
            page.locator(".chapters button").first.click()
            page.wait_for_function("Number.isFinite(document.querySelector('video').duration)")
            assert abs(page.locator("video").evaluate("v=>v.duration") - timeline[-1]["end"]/24) < 0.1
            for button in page.locator(".chapters button").all():
                button.click()
                page.wait_for_function(
                    '(s)=>Math.abs(document.querySelector("video").currentTime-s)<2',
                    arg=float(button.get_attribute("data-time")),
                )
                page.wait_for_function('!document.querySelector("video").paused')
                page.locator("video").evaluate("(v)=>v.pause()")
        page.emulate_media(reduced_motion="no-preference")
        page.wait_for_function('document.documentElement.dataset.motion==="on"')
        page.evaluate("document.querySelector('[data-mode=find]').click()")
        page.evaluate("document.getElementById('play').click()")
        page.evaluate("document.getElementById('reset').click()")
        assert page.locator(".console").get_attribute("data-phase") == "ready"
        page.evaluate(
            """() => {for(let i=0;i<17;i++)document.querySelectorAll('[data-screen]')[i%4].click()}"""
        )
        assert page.locator(".capture img").evaluate(
            "(img)=>img.getAnimations().length<=1"
        )
        page.evaluate("document.querySelector('#motion-toggle').click()")
        assert page.locator(".capture img").evaluate(
            "(img)=>!img.getAnimations().length"
        )
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        print("PASS", width, flush=True)
        page.close()
    if not os.getenv("LAYOUT_ONLY"):
        # Serve whole files even when the browser asks for just one byte range.
        page = browser.new_page(viewport={"width": 390, "height": 844}, has_touch=True)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route(
            "https://tour.test/*",
            lambda route: route.fulfill(
                status=200, path=site / route.request.url.rsplit("/", 1)[1]
            ),
        )
        requested = []
        page.on("request", lambda r: requested.append(r.url))
        page.goto("https://tour.test/index.html")
        assert not any(url.endswith(".mp4") for url in requested)
        page.locator("video").evaluate("v => {v.muted = true}")
        page.locator(".chapters button").last.tap()
        page.wait_for_function("document.querySelector('video').currentTime > 126")
        page.locator(".chapters button").nth(1).tap()
        page.wait_for_function(
            "() => {const v = document.querySelector('video'); return !v.paused && v.currentTime > 9 && v.currentTime < 12}"
        )
        print("PASS chapter jumps without range responses", flush=True)
    browser.close()
assert not errors, errors

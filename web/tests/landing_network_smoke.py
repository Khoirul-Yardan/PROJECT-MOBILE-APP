"""Periksa beban awal, mode hemat data, serta putar saat jaringan macet."""
import os
from playwright.sync_api import sync_playwright

URL = os.getenv("LANDING_URL", "http://localhost:8096/")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--autoplay-policy=no-user-gesture-required"])
        errors = []
        for case in ["slow", "stalled", "no-manifest"]:
            page = browser.new_page(viewport={"width": 390, "height": 844})
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.set_default_timeout(15000)
            urls = []
            page.on("request", lambda r: urls.append(r.url))
            if case == "slow":
                cdp = page.context.new_cdp_session(page)
                cdp.send("Network.enable")
                cdp.send("Network.emulateNetworkConditions", dict(
                    offline=False, latency=400, downloadThroughput=50000, uploadThroughput=20000))
                page.add_init_script("Object.defineProperty(navigator, 'connection', {value:{saveData:true}})")
            elif case == "stalled":
                page.add_init_script("HTMLMediaElement.prototype.play = () => new Promise(() => {})")
            else:
                page.route("**/guide/dialogues.json*", lambda route: route.abort())
            page.goto(URL, wait_until="domcontentloaded")
            page.locator('#start').click()
            page.wait_for_selector('[data-section="top"]')
            if case == "slow":
                page.wait_for_load_state("load")
                page.wait_for_function("document.querySelector('#guide-caption').textContent.includes('Yuk, lihat')")
                assert not any("/screens/" in u or ".mp3" in u or ".apk" in u for u in urls)
                size, first = page.evaluate("""() => [
                  [...performance.getEntriesByType('resource'), ...performance.getEntriesByType('navigation')]
                    .reduce((s,r)=>s+r.transferSize,0),
                  performance.getEntriesByName('first-contentful-paint')[0]?.startTime
                ]""")
                print("400 kbps / 400 ms, bytes:",size,"first content (ms):",first)
                assert 0 < size < 180000
            elif case == "stalled":
                page.wait_for_function("document.querySelector('#guide-status').textContent.includes('Koneksi lambat')")
                page.wait_for_function("document.querySelector('#guide-caption').textContent.includes('Yuk, lihat')")
            else:
                assert page.locator("#guide-play").is_disabled()
            page.select_option('#chapters','5')
            page.wait_for_selector(".patient-board")
            page.select_option('#chapters','6')
            assert page.locator(".apk").is_visible()
            page.close()
        assert not errors, errors
        browser.close()
        print("PASS: hemat data, suara macet, dialog tidak tersedia")


if __name__ == "__main__":
    main()

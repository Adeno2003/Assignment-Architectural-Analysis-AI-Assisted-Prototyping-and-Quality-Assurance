"""Exercise the dashboard in Chromium and Firefox. Optionally pass its published URL."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import sys
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def check(browser, url, width, height):
    page = browser.new_page(viewport={"width": width, "height": height})
    issues = []
    page.on("pageerror", lambda error: issues.append(str(error)))
    page.on("console", lambda message: issues.append(message.text) if message.type == "error" else None)
    page.on("response", lambda response: issues.append(str(response.status) + " " + response.url)
            if response.status >= 400 else None)
    page.on("requestfailed", lambda request: issues.append(request.url))
    assert page.goto(url, wait_until="load").status == 200
    expect(page.get_by_role("heading", name="NGINX Routing Lab")).to_be_visible()
    field = page.get_by_label("Requests to send (1–100)")
    send = page.get_by_role("button", name="Send requests")
    reset = page.get_by_role("button", name="Reset")
    count = lambda name: page.locator("#" + name).inner_text()
    def totals():
        return tuple(count(name) for name in ("total", "a-count", "b-count"))

    assert totals() == ("0", "0", "0")
    page.keyboard.press("Tab")
    expect(field).to_be_focused()
    page.keyboard.press("Tab")
    expect(send).to_be_focused()
    assert send.evaluate("el => getComputedStyle(el).outlineStyle") != "none"
    page.keyboard.press("Tab")
    expect(reset).to_be_focused()
    field.fill("10")
    field.press("Enter")
    assert totals() == ("10", "5", "5")
    assert count("a-percent") == count("b-percent") == "50%"
    field.fill("1")
    send.click()
    assert totals() == ("11", "6", "5")
    assert count("trail").endswith("#11 A")
    send.click()
    assert totals() == ("12", "6", "6") and count("trail").endswith("#12 B")
    for sample in ("", "0", "-1", "1.5", "101", "abc", "1e2"):
        field.fill(sample)
        send.click()
        expect(page.get_by_role("status")).to_contain_text("whole number")
        assert totals() == ("12", "6", "6")
    field.fill("100")
    send.dblclick()
    assert totals() == ("212", "106", "106")
    reset.click()
    assert totals() == ("0", "0", "0") and count("trail") == "No requests yet."
    checks = page.get_by_role("checkbox")
    checks.first.check()
    expect(checks.first).to_be_checked()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    first, second = [p.bounding_box() for p in page.locator("main > section").all()[:2]]
    if width < 721:
        assert second["y"] >= first["y"] + first["height"]
    else:
        assert abs(first["y"] - second["y"]) < 2
    load_ms = page.evaluate("Math.round(performance.getEntriesByType('navigation')[0].loadEventEnd)")
    assert not issues, issues
    print(f"{browser.browser_type.name} {browser.version} | {width}x{height} | "
          f"load {load_ms} ms | routing, validation, keyboard, layout and resources passed", flush=True)
    page.close()


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT))) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        url = sys.argv[1] if len(sys.argv) > 1 else f"http://127.0.0.1:{server.server_port}/"
        with sync_playwright() as engines:
            for engine in (engines.chromium, engines.firefox):
                options = {"executable_path": os.environ["CHROMIUM"]} if engine.name == "chromium" and os.getenv("CHROMIUM") else {}
                with engine.launch(**options) as browser:
                    for size in ((1920, 1080), (768, 1024), (375, 812), (320, 640)):
                        check(browser, url, *size)
        server.shutdown()

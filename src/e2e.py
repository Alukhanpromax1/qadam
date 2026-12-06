"""End-to-end check of the main scenario: suggestion → child run with sub-steps → reward → summary → report.

Run from the repository root:
    python3 -m http.server 8000 &
    pip install playwright && python3 -m playwright install chromium
    python3 src/e2e.py            # or: python3 src/e2e.py http://localhost:8000/index.html
"""
import sys

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/index.html"
errors = []

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 390, "height": 844}, locale="ru-RU")
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(URL)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.wait_for_timeout(800)

    page.click("nav.tabs button[data-v=progress]")
    tips = page.locator(".tip h4").all_inner_texts()
    print("suggestions:", tips)
    assert any("Почистить зубы" in x for x in tips), "expected the split suggestion for teeth"

    page.locator(".tip", has_text="Разбить").locator("button[data-act=applyTip]").click()
    page.click("nav.tabs button[data-v=home]")
    page.click("article.rcard >> nth=0 >> button[data-act=startKid]")
    labels = []
    for _ in range(40):
        if page.locator(".reward").count():
            break
        labels.append(page.locator(".klabel").inner_text())
        page.click("button.kdone")
        page.wait_for_timeout(600)
    print("child steps:", labels)
    assert "Верхние зубы" in labels, "teeth should run as sub-steps after the split"

    box = page.locator("[data-hold=summary]").bounding_box()
    page.mouse.move(box["x"] + 20, box["y"] + 20)
    page.mouse.down()
    page.wait_for_timeout(1100)
    page.mouse.up()
    page.wait_for_timeout(300)
    print("summary:", page.locator(".sum-h").inner_text().replace("\n", " "))

    page.click("button[data-act=tab][data-v=progress] >> nth=0")
    page.click("button.repbtn")
    print(page.locator("#rep").inner_text())
    browser.close()

print("errors:", errors or "none")
sys.exit(1 if errors else 0)

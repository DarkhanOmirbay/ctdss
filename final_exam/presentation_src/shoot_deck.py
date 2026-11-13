"""2x screenshots for the slides: E1 header/stepper, then E1 feedback → E3 DSS panel."""
import sys

from playwright.sync_api import sync_playwright

OUT = sys.argv[1]
URL = "http://localhost:8517"


def settle(page, ms=1500):
    page.wait_for_timeout(ms)
    try:
        page.wait_for_function("() => !document.querySelector('[data-testid=\"stStatusWidget\"]')", timeout=120000)
    except Exception:
        pass
    page.wait_for_timeout(800)


def full(page, path, h=3000):
    page.set_viewport_size({"width": 1440, "height": h})
    page.wait_for_timeout(1200)
    page.screenshot(path=path)
    page.set_viewport_size({"width": 1440, "height": 900})
    page.wait_for_timeout(500)


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    page = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.goto(URL)
    page.get_by_role("button", name="Load demo").wait_for(timeout=60000)
    settle(page)
    page.get_by_role("button", name="Load demo").click()
    settle(page)
    page.get_by_role("button", name="▶ Run cognitive cycle").click()
    page.get_by_role("tab", name="1 · Perception").wait_for(timeout=180000)
    settle(page, 2500)
    page.get_by_role("tab", name="5 · Decision-making").click()
    settle(page)
    full(page, f"{OUT}/E1_decision_2x.png")
    page.get_by_role("tab", name="1 · Perception").click()
    settle(page)
    full(page, f"{OUT}/E1_perception_2x.png", 1400)
    # feedback on E1 (prefilled from the scenario: dismissed + note)
    page.get_by_role("tab", name="7 · Learning").click()
    settle(page)
    page.get_by_role("button", name="Send feedback").click()
    settle(page, 2500)
    full(page, f"{OUT}/E1_learning_2x.png", 2000)
    # E3
    page.locator("[data-testid='stSelectbox']").first.click()
    page.keyboard.type("E3 —")
    page.wait_for_timeout(500)
    page.keyboard.press("Enter")
    settle(page)
    page.get_by_role("button", name="▶ Run cognitive cycle").click()
    settle(page, 4000)
    for tab, h in (("5 · Decision-making", 3000), ("3 · Memory", 1600), ("7 · Learning", 2000), ("6 · Action", 1400)):
        page.get_by_role("tab", name=tab).click()
        settle(page)
        full(page, f"{OUT}/E3_{tab.split(' · ')[1]}_2x.png", h)
    print("exceptions on page:", page.locator("[data-testid='stException']").count(), "| console errors:", errors[:3])
    b.close()

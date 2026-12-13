"""Retake the README screenshots from a running copy of Punica with the demo account.

    pip install playwright            (not needed to run the app)
    python -m scripts.seed_demo_user
    ... start the API and the website (see README), then:
    python -m scripts.capture_screenshots --web http://localhost:5173

It uses the Microsoft Edge already on Windows; elsewhere pass --browser chromium after
`playwright install chromium`. It signs up one throwaway account for the onboarding shot, so point
it at a local copy, never at the deployed site.
"""

import argparse
import time
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

OUT = Path(__file__).resolve().parents[2] / "docs" / "screenshots"
DESKTOP = {"width": 1280, "height": 800}
PHONE = {"width": 375, "height": 812}
SETTLE_MS = 1800  # entrance animations and seeds popping in


def shot(page: Page, name: str, settle: int = SETTLE_MS) -> None:
    page.wait_for_timeout(settle)
    page.screenshot(path=OUT / f"{name}.png")
    print("saved", name)


def submit(page: Page) -> None:
    page.locator("button[type=submit]").click()
    page.wait_for_timeout(700)


def onboarding_finale(page: Page, web: str) -> None:
    page.goto(f"{web}/signup")
    page.fill("input[name=email]", f"shots{int(time.time())}@example.com")
    page.fill("input[name=password]", "screenshots-only")
    submit(page)
    page.fill(".ob-text-input", "Anika")
    submit(page)
    for choices in (["Combination", "Sensitive"], ["Acne", "Pigmentation"], ["Fragrance"]):
        for label in choices:
            page.locator(".ob-picker button", has_text=label).first.click()
        submit(page)
    page.locator(".ob-option", has_text="10 minutes").click()
    submit(page)
    page.locator(".finale").wait_for()
    shot(page, "onboarding", settle=3500)  # let the confetti fall


def log_in(page: Page, web: str) -> None:
    page.goto(f"{web}/login")
    page.fill("input[name=email]", "demo@punica.app")
    page.fill("input[name=password]", "punica-demo")
    page.locator("button[type=submit]").click()
    page.wait_for_url("**/dashboard")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--web", default="http://localhost:5173")
    parser.add_argument("--browser", default="msedge", help="msedge, chrome or chromium")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        channel = None if args.browser == "chromium" else args.browser
        browser = playwright.chromium.launch(channel=channel)

        def new_page(**options) -> Page:
            context = browser.new_context(locale="en-IN", timezone_id="Asia/Kolkata", **options)
            page = context.new_page()
            page.on("pageerror", lambda error: print("PAGE ERROR:", error))
            return page

        page = new_page(viewport=DESKTOP)
        page.goto(args.web)
        shot(page, "landing")
        onboarding_finale(page, args.web)

        page = new_page(viewport=DESKTOP)
        log_in(page, args.web)
        page.locator(".streak-fruit").wait_for()
        page.locator(".readings, .bento__weather .btn").first.wait_for(timeout=20000)
        shot(page, "dashboard", settle=2800)

        page.goto(f"{args.web}/shelf")
        page.locator(".jar").first.wait_for()
        shot(page, "shelf")

        page.goto(f"{args.web}/insights")
        page.get_by_text("Cocoa Night Cream").first.wait_for(timeout=30000)
        shot(page, "insights")

        page.goto(f"{args.web}/check-in")
        face = page.locator("svg[aria-label^='Face map']")
        face.wait_for()
        page.wait_for_timeout(800)
        for zone in ("Chin", "Left cheek"):
            page.locator(f"[aria-label='{zone}: clear']").focus()
            page.keyboard.press("Enter")
            page.locator("[role=button]", has_text="mild").or_(page.get_by_role("button", name=f"{zone}: mild")).first.click()
        face.evaluate("e => e.closest('.card').scrollIntoView({block: 'start'})")
        page.mouse.wheel(0, -90)
        shot(page, "check-in")

        page.goto(f"{args.web}/chat")
        page.get_by_role("button", name="Why did I break out this week?").click()
        page.locator(".bubble--assistant:not(.bubble--typing)").wait_for(timeout=30000)
        page.evaluate("window.scrollTo(0, 0)")
        shot(page, "chat")

        phone = new_page(viewport=PHONE, device_scale_factor=2, is_mobile=True, has_touch=True)
        log_in(phone, args.web)
        phone.locator(".streak-fruit").wait_for()
        shot(phone, "dashboard-mobile", settle=2800)
        browser.close()


if __name__ == "__main__":
    main()

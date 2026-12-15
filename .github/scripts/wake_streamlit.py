"""Open a Streamlit Community Cloud app and wake it up if it is asleep.

Streamlit puts apps to sleep after a period without visitors. A visitor who
lands on a sleeping app sees a "get this app back up" screen, and many of them
leave. Opening the app in a real browser on a schedule keeps it awake.

Usage: python wake_streamlit.py https://valora-ia.streamlit.app/
"""
import re
import sys

from playwright.sync_api import TimeoutError as PWTimeout
from playwright.sync_api import sync_playwright

URL = sys.argv[1]
WAKE = re.compile(r"get this app back up", re.I)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=60_000)
    page.wait_for_timeout(8_000)

    button = page.get_by_role("button", name=WAKE)
    if button.count():
        print("App was asleep: waking it up")
        button.first.click()
        page.wait_for_timeout(5_000)
    else:
        print("App is awake")

    # The app itself renders inside an iframe; wait until Streamlit has drawn something.
    try:
        frame = page.frame_locator("iframe[src*='/~/+/']")
        frame.locator("[data-testid='stApp']").wait_for(timeout=180_000)
        print("App loaded")
    except PWTimeout:
        print("App did not finish loading within 3 minutes", file=sys.stderr)
        sys.exit(1)
    finally:
        browser.close()

import os
import sys
import time
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_URL = "http://192.168.12.17"
USERNAME = "admin"
PASSWORD = "system1234"  # Нууц үгээ шалгана уу

def click_visible_text(page, text_to_find, exact=False):
    for frame in [page] + page.frames:
        try:
            elements = frame.get_by_text(text_to_find, exact=exact)
            for i in range(elements.count()):
                el = elements.nth(i)
                if el.is_visible():
                    el.click(force=True)
                    return True
        except Exception:
            continue
    return False


def wait_and_click(page, text_to_find, retries=5, delay=2, exact=False):
    for attempt in range(1, retries + 1):
        if click_visible_text(page, text_to_find, exact=exact):
            return True
        print(f"   [retry {attempt}/{retries}] '{text_to_find}' хайж байна...")
        time.sleep(delay)
    return False

def is_text_visible(page, text_to_find):
    for frame in [page] + page.frames:
        try:
            elements = frame.get_by_text(text_to_find)
            for i in range(elements.count()):
                if elements.nth(i).is_visible():
                    return True
        except Exception:
            continue
    return False

def click_shutdown_button(page):
    """HTML tag ялгахгүйгээр 'Shutdown' гэсэн яг ижил бичигтэй элементийг олж дарна."""
    for frame in [page] + page.frames:
        try:
            elements = frame.get_by_text("Shutdown", exact=True)
            for i in range(elements.count()):
                el = elements.nth(i)
                if el.is_visible(timeout=500):
                    print("   [shutdown] товч олдлоо. Дарж байна...")
                    el.click(force=True)
                    return True
        except Exception:
            continue
    return False

def run_automation():
    headless = os.environ.get("HEADLESS", "").lower() in ("1", "true", "yes")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless, channel="msedge")
        page = browser.new_page(viewport={"width": 1920, "height": 1080})

        page.on("dialog", lambda dialog: dialog.accept())

        print("Систем рүү холбогдож байна...")
        page.goto(BASE_URL, timeout=60000, wait_until="domcontentloaded")
        time.sleep(5)

        try:
            page.locator("input[type='text'], input[id*='user'], input[class*='user']").first.fill(USERNAME, timeout=5000)
            page.locator("input[type='password']").first.fill(PASSWORD, timeout=5000)
            page.keyboard.press("Enter")
        except Exception:
            pass

        time.sleep(4)

        if not wait_and_click(page, "Setup", retries=3, delay=2):
            print("⚠️ Setup таб олдсонгүй!")
        else:
            print("-> Setup таб руу орлоо.")
        time.sleep(3)

        print("Цэснээс хайж байна...")
        if not is_text_visible(page, "Auto Maintenance"):
            print("-> System Config цэсийг дэлгэж байна...")
            wait_and_click(page, "System Config", retries=3, delay=2)
            time.sleep(3)

        if wait_and_click(page, "Auto Maintenance", retries=5, delay=2):
            print("-> Auto Maintenance цэс рүү орлоо.")
        else:
            print("⚠️ Auto Maintenance олдсонгүй!")

        time.sleep(4)

        print("Системийг унтраах (Shutdown) үйлдэл хийж байна...")
        success = False
        for attempt in range(1, 4):
            if click_shutdown_button(page):
                print("✅ Shutdown товч дарлаа. Төхөөрөмж шууд унтарч байна...")
                success = True
                break
            print(f"   [retry {attempt}/3] Shutdown товч хайж байна...")
            time.sleep(2)
        if not success:
            print("⚠️ Shutdown товч олдсонгүй!")

        time.sleep(8)
        browser.close()
        if not success:
            sys.exit(1)

if __name__ == "__main__":
    try:
        run_automation()
    except Exception as exc:
        print(f"АЛДАА: {exc}", file=sys.stderr)
        sys.exit(1)
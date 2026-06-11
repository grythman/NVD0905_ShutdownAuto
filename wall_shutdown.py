import time
from playwright.sync_api import sync_playwright

BASE_URL = "http://192.168.12.17"
USERNAME = "admin"
PASSWORD = "system1234"  # Нууц үгээ шалгана уу


def click_visible_text(page, text_to_find):
    for frame in [page] + page.frames:
        try:
            elements = frame.get_by_text(text_to_find)
            for i in range(elements.count()):
                el = elements.nth(i)
                if el.is_visible():
                    el.click(force=True)
                    return True
        except Exception:
            continue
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
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, channel="msedge")
        page = browser.new_page()

        page.on("dialog", lambda dialog: dialog.accept())

        print("Систем рүү холбогдож байна...")
        page.goto(BASE_URL)
        page.wait_for_load_state("networkidle")
        time.sleep(3)

        try:
            page.locator("input[type='text'], input[id*='user'], input[class*='user']").first.fill(USERNAME, timeout=5000)
            page.locator("input[type='password']").first.fill(PASSWORD, timeout=5000)
            page.keyboard.press("Enter")
        except Exception:
            pass

        page.wait_for_load_state("networkidle")
        time.sleep(4)

        if click_visible_text(page, "Setup"):
            print("-> Setup таб руу орлоо.")
            time.sleep(3)

        print("Цэснээс хайж байна...")
        if not is_text_visible(page, "Auto Maintenance"):
            print("-> System Config цэсийг дэлгэж байна...")
            click_visible_text(page, "System Config")
            time.sleep(2)

        if click_visible_text(page, "Auto Maintenance"):
            print("-> Auto Maintenance цэс рүү орлоо.")
        else:
            print("⚠️ Auto Maintenance олдсонгүй!")

        time.sleep(4)

        print("Системийг унтраах (Shutdown) үйлдэл хийж байна...")
        if click_shutdown_button(page):
            print("✅ Shutdown товч дарлаа. Төхөөрөмж шууд унтарч байна...")
        else:
            print("⚠️ Shutdown товч олдсонгүй!")

        time.sleep(8)
        browser.close()


if __name__ == "__main__":
    run_automation()

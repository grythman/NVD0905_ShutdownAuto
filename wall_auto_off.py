import time
from playwright.sync_api import sync_playwright

BASE_URL = "http://192.168.12.17"
USERNAME = "admin"
PASSWORD = "system1234"  # Өөрийн нууц үгээ бичнэ үү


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


def turn_off_video_walls(page):
    """tvwallable класс бүхий (ON төлөвтэй) бүх товчийг олж унтраах"""
    turned_off_any = False

    time.sleep(2)

    for frame in [page] + page.frames:
        try:
            on_toggles = frame.locator("div.tvwallable")
            count = on_toggles.count()

            for i in range(count):
                element = on_toggles.nth(i)
                if element.is_visible(timeout=1000):
                    print(f"-> Асаалттай (ON) байгаа {i + 1}-р дэлгэц олдлоо. Унтрааж байна...")
                    element.click(force=True)
                    turned_off_any = True
                    time.sleep(1.5)
        except Exception:
            continue

    return turned_off_any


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
        if not is_text_visible(page, "Video Wall Setup"):
            print("-> Display Management цэсийг дэлгэж байна...")
            click_visible_text(page, "Display Management")
            time.sleep(2)

        if click_visible_text(page, "Video Wall Setup"):
            print("-> Video Wall Setup руу орлоо.")
        else:
            print("⚠️ Video Wall Setup олдсонгүй!")

        time.sleep(4)

        print("Асаалттай (ON) байгаа дэлгэцүүдийг унтрааж байна...")
        if turn_off_video_walls(page):
            print("Бүх дэлгэцийн дүрсийг амжилттай зогсоолоо (OFF).")
        else:
            print("Асаалттай дэлгэц олдсонгүй эсвэл аль хэдийн унтарсан байна.")

        time.sleep(5)
        browser.close()


if __name__ == "__main__":
    run_automation()

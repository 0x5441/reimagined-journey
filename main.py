import re
import time
from playwright.sync_api import sync_playwright

SAUDI_HASHTAGS = [
    "السعودية", "ksa", "saudi",
    "الرياض", "riyadh",
    "جدة", "jeddah"
]

MIN_COMMENTS = 100

def extract_number(text):
    if not text:
        return 0
    nums = re.findall(r"\d+", text.replace(",", ""))
    return int(nums[0]) if nums else 0

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    page.goto("https://www.instagram.com/")
    print("🔐 سجّل دخولك يدويًا")
    time.sleep(40)  # وقت تسجيل الدخول

    found = False

    for tag in SAUDI_HASHTAGS:
        print(f"🔎 #{tag}")
        page.goto(f"https://www.instagram.com/explore/tags/{tag}/")
        time.sleep(6)

        reels = page.query_selector_all("a[href*='/reel/']")[:15]

        for reel in reels:
            link = reel.get_attribute("href")
            if not link:
                continue

            page.goto(f"https://www.instagram.com{link}")
            time.sleep(5)

            try:
                comments_text = page.locator("span", has_text="تعليق").first.text_content()
                comments_count = extract_number(comments_text)

                if comments_count >= MIN_COMMENTS:
                    print("✅ لقيت مقطع منتشر")
                    print("🔗 https://www.instagram.com" + link)
                    print("💬 التعليقات:", comments_count)
                    found = True
                    break

            except:
                pass

        if found:
            break

    if not found:
        print("❌ ما لقيت مقطع يطابق الشروط")

    browser.close()

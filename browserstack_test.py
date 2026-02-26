# browserstack_test.py

import threading
from selenium import webdriver
from selenium.webdriver.common.options import ArgOptions
from config import BS_AUTOMATE_URL, BROWSERS
from utils.scraper import scrape_opinion_articles, print_articles
from utils.translator import translate_titles, analyze_repeated_words

# Thread lock so print statements don't interleave messily
print_lock = threading.Lock()


def run_on_browser(browser_config, thread_index):
    name = browser_config.get("name", f"Thread-{thread_index}")

    with print_lock:
        print(f"\n[Thread {thread_index}] 🔵 Starting → {name}")

    options = ArgOptions()
    options.set_capability("bstack:options", browser_config["bstack:options"])
    options.set_capability("browserName", browser_config["browserName"])

    driver = None
    try:
        driver = webdriver.Remote(
            command_executor=BS_AUTOMATE_URL,
            options=options,
        )
        driver.implicitly_wait(10)

        articles = scrape_opinion_articles(driver)
        translated = translate_titles(articles)
        analyze_repeated_words(translated)

        with print_lock:
            print(f"\n[Thread {thread_index}] ✅ Done → {name}")
            print_articles(articles)

        # Mark session passed on BrowserStack dashboard
        driver.execute_script(
            'browserstack_executor: {"action": "setSessionStatus",'
            '"arguments": {"status": "passed", "reason": "Scrape and translate completed successfully"}}'
        )

    except Exception as e:
        with print_lock:
            print(f"\n[Thread {thread_index}] ❌ FAILED → {name}")
            print(f"   Error: {e}")

        if driver:
            driver.execute_script(
                f'browserstack_executor: {{"action": "setSessionStatus",'
                f'"arguments": {{"status": "failed", "reason": "{str(e)[:100]}"}}}}'
            )

    finally:
        if driver:
            driver.quit()


def run_parallel():
    print("\n" + "=" * 70)
    print("  🚀  LAUNCHING 5 PARALLEL BROWSERSTACK SESSIONS")
    print("=" * 70)
    print("  Desktop : Chrome/Windows11, Firefox/Windows10, Safari/macOS")
    print("  Mobile  : Chrome/Galaxy S23, Safari/iPhone 14")
    print("=" * 70 + "\n")

    threads = []
    for i, browser in enumerate(BROWSERS, 1):
        t = threading.Thread(target=run_on_browser, args=(browser, i), daemon=True)
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    print("\n" + "=" * 70)
    print("  🎉  ALL BROWSERSTACK SESSIONS COMPLETE")
    print("  👉  View results: https://automate.browserstack.com/dashboard")
    print("=" * 70)


if __name__ == "__main__":
    run_parallel()
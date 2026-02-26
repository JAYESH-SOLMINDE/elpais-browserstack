# local_test.py

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from utils.scraper import scrape_opinion_articles, print_articles
from utils.translator import translate_titles, analyze_repeated_words


def run_local():
    print("\n🚀  Starting LOCAL test on Chrome (macOS)...\n")

    options = Options()
    options.add_argument("--lang=es")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    # options.add_argument("--headless=new")  # uncomment to run without opening browser

    # webdriver-manager downloads and caches the correct ChromeDriver automatically
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.maximize_window()

    try:
        articles = scrape_opinion_articles(driver)
        print_articles(articles)
        translated = translate_titles(articles)
        analyze_repeated_words(translated)
    finally:
        driver.quit()
        print("✅  Local test complete.")


if __name__ == "__main__":
    run_local()
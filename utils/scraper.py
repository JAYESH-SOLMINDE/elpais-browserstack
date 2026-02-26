# utils/scraper.py

import os
import time
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from config import ELPAIS_OPINION, ARTICLE_COUNT, IMAGES_DIR


# ── Helpers ────────────────────────────────────────────────────────────────

def accept_cookies(driver):
    """Dismiss GDPR / cookie banner if present."""
    dismissal_xpaths = [
        "//button[contains(translate(text(),'ACEPTR','aceptr'),'aceptar')]",
        "//button[contains(translate(text(),'ACEPTR','aceptr'),'accept')]",
        "//button[@id='didomi-notice-agree-button']",
        "//button[contains(@class,'agree')]",
        "//button[contains(@class,'accept')]",
    ]
    for xpath in dismissal_xpaths:
        try:
            btn = WebDriverWait(driver, 4).until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )
            btn.click()
            time.sleep(1.5)
            return
        except Exception:
            continue


def safe_text(driver, selectors):
    """Try each CSS selector in order; return first non-empty text found."""
    for sel in selectors:
        try:
            el = driver.find_element(By.CSS_SELECTOR, sel)
            text = el.text.strip()
            if text:
                return text
        except NoSuchElementException:
            continue
    return ""


def safe_img(driver, selectors):
    """Try each CSS selector in order; return first valid image src found."""
    for sel in selectors:
        try:
            img = driver.find_element(By.CSS_SELECTOR, sel)
            for attr in ("src", "data-src", "data-lazy-src"):
                val = img.get_attribute(attr)
                if val and val.startswith("http"):
                    return val
        except NoSuchElementException:
            continue
    return None


# ── Article link discovery ─────────────────────────────────────────────────

def get_article_links(driver):
    """
    Robustly collect up to ARTICLE_COUNT unique opinion article URLs.
    Tries multiple selector strategies in order.
    """
    collected = []
    seen = set()

    strategies = [
        # Strategy 1: anchor tags directly inside <article> elements
        "article a[href]",
        # Strategy 2: any anchor with /opinion/ in the href
        "a[href*='/opinion/20']",
        # Strategy 3: headline anchors anywhere on the page
        "h2 a[href], h3 a[href]",
        # Strategy 4: broadest fallback
        "a[href]",
    ]

    for strategy in strategies:
        if len(collected) >= ARTICLE_COUNT:
            break

        elements = driver.find_elements(By.CSS_SELECTOR, strategy)
        for el in elements:
            try:
                href = el.get_attribute("href") or ""
            except Exception:
                continue

            # Must contain /opinion/ and look like an article (has a date slug or long path)
            if (
                "/opinion/" in href
                and href not in seen
                and "elpais.com" in href
                # Must look like a real article (has a date slug like /2026-02-26/)
                and any(f"/20{y}" in href for y in ["20","21","22","23","24","25","26","27"])
            ):
                collected.append(href)
                seen.add(href)

            if len(collected) >= ARTICLE_COUNT:
                break

        if collected:
            break  # found something — stop trying strategies

    return collected[:ARTICLE_COUNT]


# ── Main scrape function ───────────────────────────────────────────────────

def scrape_opinion_articles(driver):
    """
    Navigate to the Opinion section, scrape the first ARTICLE_COUNT articles.
    Returns list of dicts: {title, content, image_url, image_path, url}
    """
    print(f"  → Loading {ELPAIS_OPINION} ...")
    driver.get(ELPAIS_OPINION)
    time.sleep(4)
    accept_cookies(driver)
    time.sleep(1)
    # Scroll down to load more articles
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 2);")
    time.sleep(2)

    # Verify Spanish — check <html lang>
    lang = driver.find_element(By.TAG_NAME, "html").get_attribute("lang") or ""
    print(f"  → Page language detected: '{lang}'")
    if not lang.startswith("es"):
        print("  ⚠  Language not Spanish — adding ?ed=es and reloading")
        driver.get(ELPAIS_OPINION + "?ed=es")
        time.sleep(3)
        accept_cookies(driver)

    print("  → Collecting article links...")
    links = get_article_links(driver)

    if not links:
        raise RuntimeError(
            "Could not find any opinion article links on the page.\n"
            f"Current URL: {driver.current_url}\n"
            "Please check if El País has changed its page structure."
        )

    print(f"  → Found {len(links)} article links: ")
    for l in links:
        print(f"       {l}")

    os.makedirs(IMAGES_DIR, exist_ok=True)
    articles = []

    for i, url in enumerate(links):
        print(f"\n  → Scraping article {i+1}: {url}")
        driver.get(url)
        time.sleep(3)
        accept_cookies(driver)

        data = {
            "title": "",
            "content": "",
            "image_url": None,
            "image_path": None,
            "url": url,
        }

        # ── Title ──────────────────────────────────────────────────────────
        data["title"] = safe_text(driver, [
            "h1.a_t",
            "h1.article-title",
            "h1.articulo-titulo",
            "header h1",
            "h1",
        ])

        # ── Body paragraphs ────────────────────────────────────────────────
        body_selectors = [
            "div.a_c p",
            "div.article-body p",
            "div.articulo-cuerpo p",
            "div[data-dtm-region='articulo_cuerpo'] p",
            "article p",
        ]
        paragraphs = []
        for sel in body_selectors:
            els = driver.find_elements(By.CSS_SELECTOR, sel)
            if els:
                paragraphs = els
                break
        data["content"] = "\n".join(p.text for p in paragraphs if p.text.strip())

        # ── Cover image ────────────────────────────────────────────────────
        data["image_url"] = safe_img(driver, [
            "figure.a_e_m img",
            "figure img",
            "div.a_m img",
            "header img",
            "article img",
        ])

        # ── Download image ─────────────────────────────────────────────────
        if data["image_url"]:
            raw_ext = data["image_url"].split("?")[0].rsplit(".", 1)[-1].lower()
            ext = raw_ext if raw_ext in ("jpg", "jpeg", "png", "webp", "gif") else "jpg"
            filename = os.path.join(IMAGES_DIR, f"article_{i+1}.{ext}")
            try:
                headers = {"User-Agent": "Mozilla/5.0"}
                resp = requests.get(data["image_url"], timeout=10, headers=headers)
                with open(filename, "wb") as f:
                    f.write(resp.content)
                data["image_path"] = filename
                print(f"     Image saved → {filename}")
            except Exception as e:
                print(f"     ⚠  Image download failed: {e}")

        articles.append(data)

    return articles


# ── Pretty printer ─────────────────────────────────────────────────────────

def print_articles(articles):
    print("\n" + "=" * 70)
    print("  ARTÍCULOS DE OPINIÓN — EL PAÍS")
    print("=" * 70)
    for i, art in enumerate(articles, 1):
        print(f"\n[Artículo {i}]")
        print(f"  Título  : {art['title']}")
        print(f"  URL     : {art['url']}")
        print(f"  Imagen  : {art['image_path'] or 'no disponible'}")
        content_preview = art["content"][:600]
        if len(art["content"]) > 600:
            content_preview += "..."
        print(f"\n  Contenido:\n{content_preview}")
        print("-" * 70)
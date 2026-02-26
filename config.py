# config.py

# ── BrowserStack ──────────────────────────────────────────────
BS_USERNAME   = "jayeshsolminde_hmx6aj"
BS_ACCESS_KEY = "hbjviyxMzAZASmGs4pzq"
BS_AUTOMATE_URL = (
    f"https://{BS_USERNAME}:{BS_ACCESS_KEY}"
    "@hub-cloud.browserstack.com/wd/hub"
)

# ── Target website ────────────────────────────────────────────
ELPAIS_URL     = "https://elpais.com"
ELPAIS_OPINION = "https://elpais.com/opinion/"
ARTICLE_COUNT  = 5

# ── Image output folder ───────────────────────────────────────
IMAGES_DIR = "images"

# ── BrowserStack capabilities for 5 parallel browsers ─────────
BROWSERS = [
    {
        "name": "Chrome / Windows 11",
        "browserName": "Chrome",
        "bstack:options": {
            "os": "Windows",
            "osVersion": "11",
            "browserVersion": "latest",
            "sessionName": "Chrome Windows 11",
            "buildName": "ElPais-Opinion-Scraper",
        },
    },
    {
        "name": "Firefox / Windows 10",
        "browserName": "Firefox",
        "bstack:options": {
            "os": "Windows",
            "osVersion": "10",
            "browserVersion": "latest",
            "sessionName": "Firefox Windows 10",
            "buildName": "ElPais-Opinion-Scraper",
        },
    },
    {
        "name": "Safari / macOS Ventura",
        "browserName": "Safari",
        "bstack:options": {
            "os": "OS X",
            "osVersion": "Ventura",
            "browserVersion": "latest",
            "sessionName": "Safari macOS Ventura",
            "buildName": "ElPais-Opinion-Scraper",
        },
    },
    {
        "name": "Chrome / Samsung Galaxy S23",
        "browserName": "Chrome",
        "bstack:options": {
            "deviceName": "Samsung Galaxy S23",
            "osVersion": "13.0",
            "sessionName": "Chrome Android S23",
            "buildName": "ElPais-Opinion-Scraper",
            "realMobile": "true",
        },
    },
    {
        "name": "Safari / iPhone 14",
        "browserName": "Safari",
        "bstack:options": {
            "deviceName": "iPhone 14",
            "osVersion": "16",
            "sessionName": "Safari iPhone 14",
            "buildName": "ElPais-Opinion-Scraper",
            "realMobile": "true",
        },
    },
]
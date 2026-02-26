# El País Opinion Scraper

A Selenium-based web scraper for El País newspaper's Opinion section with BrowserStack cross-browser testing.

## Features
- Scrapes first 5 articles from El País Opinion section (in Spanish)
- Downloads cover images for each article
- Translates article titles from Spanish to English using Google Translate
- Identifies words repeated more than twice across all headers
- Runs across 5 parallel browsers on BrowserStack (desktop + mobile)

## Setup
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run Locally
```bash
python local_test.py
```

## Run on BrowserStack (5 parallel threads)
```bash
python browserstack_test.py
```

## BrowserStack Browsers Tested
| Browser | OS/Device |
|---|---|
| Chrome | Windows 11 |
| Firefox | Windows 10 |
| Safari | macOS Ventura |
| Chrome | Samsung Galaxy S23 |
| Safari | iPhone 14 |

# utils/translator.py

import re
from collections import Counter
from deep_translator import GoogleTranslator


def translate_titles(articles):
    """
    Translate each article title from Spanish to English.
    Adds 'title_en' key to each article dict.
    Returns the list of translated titles.
    """
    translator = GoogleTranslator(source="es", target="en")
    translated = []

    print("\n" + "=" * 70)
    print("  TRANSLATED HEADERS (Spanish → English)")
    print("=" * 70)

    for i, art in enumerate(articles, 1):
        try:
            title_en = translator.translate(art["title"])
        except Exception as e:
            title_en = f"[Translation error: {e}]"

        art["title_en"] = title_en
        translated.append(title_en)
        print(f"[{i}] ES: {art['title']}")
        print(f"    EN: {title_en}\n")

    return translated


def analyze_repeated_words(translated_titles):
    """
    Find words repeated MORE THAN TWICE across all translated titles.
    Prints each repeated word with its count.
    """
    # Tokenise: lowercase, letters only, strip stopwords
    STOPWORDS = {
        "the", "a", "an", "of", "in", "on", "to", "and", "for",
        "is", "are", "was", "were", "be", "by", "at", "or", "with",
        "that", "this", "it", "as", "from", "its", "into", "has",
        "have", "been", "not", "he", "she", "they", "we", "you", "i",
    }

    all_words = []
    for title in translated_titles:
        words = re.findall(r"[a-zA-Z]+", title.lower())
        all_words.extend([w for w in words if w not in STOPWORDS and len(w) > 2])

    word_counts = Counter(all_words)
    repeated = {word: count for word, count in word_counts.items() if count > 2}

    print("\n" + "=" * 70)
    print("  WORDS REPEATED MORE THAN TWICE ACROSS ALL HEADERS")
    print("=" * 70)

    if repeated:
        for word, count in sorted(repeated.items(), key=lambda x: -x[1]):
            print(f"  '{word}'  →  {count} occurrences")
    else:
        print("  No words repeated more than twice.")

    print("=" * 70 + "\n")
    return repeated
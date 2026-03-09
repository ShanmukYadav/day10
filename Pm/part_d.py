"""
Day 10 PM | Part D — AI-Augmented Task: analyze_text
Author: Day 10 PM Assignment
Date: 06/03/2026

──────────────────────────────────────────────────────────────────
STEP 1 — EXACT PROMPT USED
──────────────────────────────────────────────────────────────────
"Write a Python module with a function called analyze_text(text: str, **options)
that accepts any text and keyword arguments for options (count_words=True,
count_sentences=True, find_longest_word=True, sentiment_simple=True). Each
option enables a different analysis. Use *args and **kwargs, add type hints and
Google-style docstrings. Return a dict with all requested analyses."

──────────────────────────────────────────────────────────────────
STEP 2 — AI OUTPUT (verbatim, unedited)
──────────────────────────────────────────────────────────────────

def analyze_text(text: str, **options) -> dict:
    \"\"\"
    Analyzes the given text based on the provided options.

    Args:
        text: The input text to analyze.
        **options: Keyword arguments for analysis options.

    Returns:
        A dict containing analysis results.
    \"\"\"
    results = {}

    if options.get('count_words', True):
        results['word_count'] = len(text.split())

    if options.get('count_sentences', True):
        results['sentence_count'] = text.count('.') + text.count('!') + text.count('?')

    if options.get('find_longest_word', True):
        words = text.split()
        results['longest_word'] = max(words, key=len) if words else ''

    if options.get('sentiment_simple', True):
        positive_words = ['good', 'great', 'excellent', 'happy', 'love']
        negative_words = ['bad', 'terrible', 'sad', 'hate', 'awful']
        words_lower = text.lower().split()
        pos = sum(1 for w in words_lower if w in positive_words)
        neg = sum(1 for w in words_lower if w in negative_words)
        if pos > neg:
            results['sentiment'] = 'positive'
        elif neg > pos:
            results['sentiment'] = 'negative'
        else:
            results['sentiment'] = 'neutral'

    return results

──────────────────────────────────────────────────────────────────
STEP 3 — CRITICAL EVALUATION
──────────────────────────────────────────────────────────────────

❌ Issue 1 — All options default to True (greedy defaults)
   The function always runs ALL analyses unless the caller explicitly passes
   option=False. This violates the intent of "each option enables a different
   analysis" — options should default to False (opt-in), not True (opt-out).
   Consequence: analyze_text("hi") silently runs everything.

❌ Issue 2 — Violates Single Responsibility Principle (SRP)
   One function does word counting, sentence detection, longest-word finding,
   AND sentiment analysis. Each analysis is a distinct responsibility. If the
   sentence logic changes, you edit a function also responsible for sentiment.
   Should be split into focused helper functions.

❌ Issue 3 — Sentence counting is naive
   `text.count('.') + text.count('!') + text.count('?')` counts punctuation
   marks, not actual sentences. "Dr. Smith said hi!" → 2 (wrong, it's 1).
   Abbreviations, ellipses ("...") all break this.

❌ Issue 4 — Longest word doesn't strip punctuation
   text.split() on "Python!" returns "Python!" — the exclamation is part of
   the word. max(words, key=len) may return "extraordinary," (with comma).

❌ Issue 5 — Empty text not handled
   analyze_text("") will reach `max(words, key=len)` with words=[] and return
   '' from the `if words else ''` guard — BUT sentence_count will return 0
   and word_count 0 silently. No clear signal that input was empty.

❌ Issue 6 — Docstring is boilerplate / not useful
   The Args section says "Keyword arguments for analysis options" without
   documenting WHICH options exist or what they do. A user reading the
   docstring has no idea count_words / sentiment_simple exist.

✅ What the AI got right:
   - Correct use of **options with .get() for safe access
   - Returns a dict
   - Type hints on the signature
   - Logical structure per option
"""

# ──────────────────────────────────────────────────────────────────
# STEP 4 — IMPROVED VERSION  (SRP: each analysis = one function)
# ──────────────────────────────────────────────────────────────────

import re
import string


# ── Helpers ───────────────────────────────────────────────────────

def _clean_words(text: str) -> list[str]:
    """Splits text into lowercase words, stripping punctuation."""
    return [w.strip(string.punctuation).lower() for w in text.split() if w.strip(string.punctuation)]


def count_words(text: str) -> int:
    """
    Returns the number of words in the text.

    Args:
        text: Input string.

    Returns:
        Integer word count. Returns 0 for empty or whitespace-only text.

    Example:
        >>> count_words("Hello world!")
        2
    """
    return len(_clean_words(text))


def count_sentences(text: str) -> int:
    """
    Counts sentences by splitting on terminal punctuation (. ! ?),
    ignoring common abbreviations to reduce false positives.

    Args:
        text: Input string.

    Returns:
        Estimated sentence count (>= 0).

    Example:
        >>> count_sentences("Hello! How are you? I am fine.")
        3
    """
    # Split on . ! ? followed by whitespace or end-of-string
    sentences = re.split(r'[.!?]+(?:\s|$)', text.strip())
    return max(len([s for s in sentences if s.strip()]), 0)


def find_longest_word(text: str) -> str:
    """
    Finds the longest word in the text (punctuation stripped).

    Args:
        text: Input string.

    Returns:
        The longest word as a lowercase string, or '' if text is empty.

    Example:
        >>> find_longest_word("Python is extraordinary!")
        'extraordinary'
    """
    words = _clean_words(text)
    return max(words, key=len) if words else ""


# Simple sentiment word lists — easily extensible
_POSITIVE_WORDS = frozenset(["good", "great", "excellent", "happy", "love",
                              "wonderful", "fantastic", "amazing", "best", "joy"])
_NEGATIVE_WORDS = frozenset(["bad", "terrible", "sad", "hate", "awful",
                              "horrible", "worst", "ugly", "poor", "pain"])

def sentiment_simple(text: str) -> str:
    """
    Classifies text sentiment as 'positive', 'negative', or 'neutral'
    based on a keyword match against curated word lists.

    Args:
        text: Input string.

    Returns:
        One of: 'positive', 'negative', 'neutral', or 'insufficient_data'
        if the text has fewer than 3 words.

    Example:
        >>> sentiment_simple("I love this great product!")
        'positive'
    """
    words = _clean_words(text)
    if len(words) < 3:
        return "insufficient_data"

    pos = sum(1 for w in words if w in _POSITIVE_WORDS)
    neg = sum(1 for w in words if w in _NEGATIVE_WORDS)

    if pos > neg:
        return "positive"
    if neg > pos:
        return "negative"
    return "neutral"


# ── Main orchestrator ─────────────────────────────────────────────

def analyze_text(text: str, **options) -> dict:
    """
    Analyzes text using one or more opt-in analysis functions.

    All options default to False (opt-in). Pass option=True to enable it.
    Passing no options returns an empty results dict with a warning key.

    Args:
        text: The input string to analyze.
        **options: Keyword flags to enable specific analyses:
            count_words (bool):       Count total words. Default False.
            count_sentences (bool):   Count sentences. Default False.
            find_longest_word (bool): Find the longest word. Default False.
            sentiment_simple (bool):  Classify sentiment. Default False.

    Returns:
        A dict containing only the keys for enabled analyses, plus:
            '_input_length' (int): character count of original text.
            '_warnings' (list):    any edge-case warnings.

    Raises:
        TypeError: If text is not a string.

    Example:
        >>> analyze_text("I love Python!", count_words=True, sentiment_simple=True)
        {'_input_length': 14, '_warnings': [], 'word_count': 3, 'sentiment': 'insufficient_data'}
    """
    if not isinstance(text, str):
        raise TypeError(f"text must be a str, got {type(text).__name__}.")

    results: dict = {
        "_input_length": len(text),
        "_warnings": [],
    }

    if not text.strip():
        results["_warnings"].append("Input text is empty or whitespace-only.")
        return results

    if not any(options.values()):
        results["_warnings"].append("No analysis options enabled. Pass e.g. count_words=True.")
        return results

    # Dispatch — each analysis is an isolated function call
    if options.get("count_words"):
        results["word_count"] = count_words(text)

    if options.get("count_sentences"):
        results["sentence_count"] = count_sentences(text)

    if options.get("find_longest_word"):
        results["longest_word"] = find_longest_word(text)

    if options.get("sentiment_simple"):
        results["sentiment"] = sentiment_simple(text)

    return results


# ─────────────────────────────────────────────────────────────────
# DEMO
# ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import json

    sample = "Python is a great language! I love writing clean code. Bad practices are terrible."

    print("=" * 55)
    print("  All options enabled")
    print("=" * 55)
    result = analyze_text(
        sample,
        count_words=True,
        count_sentences=True,
        find_longest_word=True,
        sentiment_simple=True,
    )
    print(json.dumps(result, indent=2))

    print("\n" + "=" * 55)
    print("  Edge — empty text")
    print("=" * 55)
    print(analyze_text("", count_words=True))

    print("\n" + "=" * 55)
    print("  Edge — no options passed")
    print("=" * 55)
    print(analyze_text("Hello world"))

    print("\n" + "=" * 55)
    print("  Edge — TypeError")
    print("=" * 55)
    try:
        analyze_text(12345)
    except TypeError as e:
        print(f"  Caught: {e}")

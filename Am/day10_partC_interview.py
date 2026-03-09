"""
Day 10 | Part C — Interview Ready
Q1: Dict time complexity (see day10_concepts.md for detailed explanation)
Q2: group_anagrams() using defaultdict
Q3: Debug char_freq() — two bugs fixed
Author: Day 10 Assignment
Date: 06/03/2026
"""

from collections import defaultdict


# ─────────────────────────────────────────────
# Q2 — group_anagrams
# ─────────────────────────────────────────────

def group_anagrams(words: list[str]) -> dict[str, list[str]]:
    """
    Groups words that are anagrams of each other using their sorted-character
    signature as the dictionary key.

    Algorithm:
        - For each word, compute key = ''.join(sorted(word))
        - Append word to defaultdict[key]

    Time Complexity: O(n * k log k)  where n = number of words, k = max word length
    Space Complexity: O(n * k)

    Args:
        words: List of lowercase strings.

    Returns:
        Dict mapping anagram signature → list of words with that signature.

    Example:
        >>> group_anagrams(['eat', 'tea', 'tan', 'ate', 'nat', 'bat'])
        {'aet': ['eat', 'tea', 'ate'], 'ant': ['tan', 'nat'], 'abt': ['bat']}
    """
    anagram_map: defaultdict[str, list[str]] = defaultdict(list)

    for word in words:
        key = "".join(sorted(word))   # e.g., 'eat' → 'aet'
        anagram_map[key].append(word)

    return dict(anagram_map)


# ─────────────────────────────────────────────
# Q3 — Debug char_freq (2 bugs fixed)
# ─────────────────────────────────────────────

# ── ORIGINAL BUGGY VERSION (for reference) ──────────────────────
# def char_freq(text):
#     freq = {}
#     for char in text:
#         freq[char] += 1        # Bug 1: KeyError — key doesn't exist yet
#     sorted_freq = sorted(freq, key=freq.get, reverse=True)
#     return sorted_freq          # Bug 2: returns only keys, not (key, count) pairs

# ── BUG EXPLANATIONS ────────────────────────────────────────────
# Bug 1: freq[char] += 1
#   When 'char' is seen for the first time, freq[char] doesn't exist.
#   Python raises KeyError because you can't add to a nonexistent value.
#   FIX: Use freq.get(char, 0) + 1  OR  use collections.Counter  OR defaultdict(int)

# Bug 2: sorted(freq, key=freq.get, reverse=True)
#   sorted() on a dict iterates over KEYS only, so sorted_freq is a list of chars.
#   The caller gets no count information.
#   FIX: Return sorted(freq.items(), key=lambda x: x[1], reverse=True)
#         which gives a list of (char, count) tuples, sorted by count descending.

def char_freq(text: str) -> list[tuple[str, int]]:
    """
    Counts character frequencies in a string and returns them sorted
    by frequency in descending order.

    Args:
        text: Input string.

    Returns:
        List of (character, count) tuples, highest count first.

    Example:
        >>> char_freq("hello world")
        [('l', 3), ('o', 2), ('h', 1), ('e', 1), (' ', 1), ('w', 1), ('r', 1), ('d', 1)]
    """
    freq: dict[str, int] = {}

    for char in text:
        freq[char] = freq.get(char, 0) + 1   # ✅ Fix 1: safe initialisation

    sorted_freq = sorted(freq.items(), key=lambda x: x[1], reverse=True)  # ✅ Fix 2: .items()
    return sorted_freq


# ─────────────────────────────────────────────
# DRIVER
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 50)
    print("  Q2 — group_anagrams")
    print("=" * 50)
    words = ['eat', 'tea', 'tan', 'ate', 'nat', 'bat']
    result = group_anagrams(words)
    for key, group in result.items():
        print(f"  {key!r:8} → {group}")

    # Edge cases
    print("\nEdge cases:")
    print("  Empty list      :", group_anagrams([]))
    print("  Single word     :", group_anagrams(["hello"]))
    print("  All unique      :", group_anagrams(["abc", "def", "ghi"]))

    print("\n" + "=" * 50)
    print("  Q3 — char_freq (bugs fixed)")
    print("=" * 50)
    sample = "hello world"
    print(f"  Input: {sample!r}")
    print(f"  Output: {char_freq(sample)}")

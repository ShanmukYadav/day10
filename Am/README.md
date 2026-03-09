# 📘 Day 10 — Python Dictionaries Deep Dive

**Session:** Day 10 | AM — 06/03/2026  
**Due:** Day 11 | 07:30 PM — 09/03/2026  
**Topics:** Dict creation, CRUD, methods, nested dicts, comprehensions, `defaultdict`, `Counter`, merging

---

## 📁 File Structure

```
Day10/
├── README.md                        ← You are here
├── day10_partA_catalog.py           ← E-Commerce Product Catalog System
├── day10_partB_log_analyzer.py      ← Server Log Analyzer
├── day10_partC_interview.py         ← Interview Q2 + Q3 (code)
└── day10_partD_ai_task.py           ← AI-Augmented Grade Merger
```

---

## 🧠 Part A — E-Commerce Product Catalog

**File:** `day10_partA_catalog.py`

15 products across 4 categories (`electronics`, `clothing`, `books`, `food`) stored as nested dicts:

```python
catalog = {
    'SKU001': {'name': 'Laptop Pro', 'price': 65000, 'category': 'electronics',
               'stock': 15, 'rating': 4.5, 'tags': ['computer', 'work', 'portable']},
    ...
}
```

### Functions Implemented

| Function | Technique Used | Description |
|----------|---------------|-------------|
| `search_by_tag(tag)` | `defaultdict(list)` inverted index | Returns all products with a given tag |
| `out_of_stock()` | dict comprehension + filter | Products where `stock == 0` |
| `price_range(min, max)` | dict comprehension | Filters by price range |
| `category_summary()` | `defaultdict(lambda)` accumulator | Count, avg price, avg rating per category |
| `apply_discount(category, %)` | dict comprehension + spread `**` | Returns new catalog with discounted prices (non-mutating) |
| `merge_catalogs(c1, c2)` | `**` unpacking + conflict resolution | Merges two catalogs; averages price/rating, unions stock + tags on duplicates |

### Sample Output — `category_summary()`

```python
{
  'electronics': {'count': 5, 'avg_price': 15500.0, 'avg_rating': 4.24},
  'clothing':    {'count': 4, 'avg_price': 1899.5,  'avg_rating': 4.05},
  'books':       {'count': 3, 'avg_price': 549.0,   'avg_rating': 4.77},
  'food':        {'count': 3, 'avg_price': 999.0,   'avg_rating': 4.07}
}
```

### Key Design Decisions

**Why `defaultdict` for `search_by_tag`?**  
Building an inverted index (tag → SKUs) with `defaultdict(list)` avoids an `if tag not in index` guard before every `.append()`.

```python
tag_index = defaultdict(list)
for sku, info in catalog.items():
    for t in info.get("tags", []):
        tag_index[t].append(sku)   # no KeyError risk
```

**Why `.get()` everywhere?**  
Product dicts from real APIs may be incomplete. `info.get("price", 0)` prevents crashes on malformed data; `info["price"]` would raise `KeyError`.

**Dict comprehension vs for-loop:**

```python
# ✅ Pythonic
out_of_stock = {sku: info for sku, info in catalog.items() if info.get("stock", 0) == 0}

# ❌ Verbose
out_of_stock = {}
for sku, info in catalog.items():
    if info.get("stock", 0) == 0:
        out_of_stock[sku] = info
```

---

## 🚀 Part B — Server Log Analyzer

**File:** `day10_partB_log_analyzer.py`

Parses 25 simulated log lines in the format:

```
2026-03-06 08:00:01 — INFO — auth — User 'alice' logged in
```

Each line is parsed by regex into a structured dict:

```python
{'timestamp': '2026-03-06 08:00:01', 'level': 'INFO', 'module': 'auth', 'message': "User 'alice' logged in"}
```

### Analysis Output

```python
{
  "total_entries": 25,
  "error_rate": "40.00%",
  "level_distribution": {"INFO": 11, "WARNING": 4, "ERROR": 8, "CRITICAL": 2},
  "top_errors": [
    {"message": "Connection timeout after 30s", "count": 3},
    {"message": "Payment gateway unreachable",  "count": 2}
  ],
  "busiest_module": "auth",
  "errors_by_module": { "database": [...], "payments": [...], ... }
}
```

### Python `logging` Module — Self-Study

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s — %(levelname)s — %(name)s — %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    filename='app.log',
)

logger = logging.getLogger(__name__)
logger.info("Server started")
logger.error("Something went wrong")
```

| Placeholder | Meaning |
|-------------|---------|
| `%(asctime)s` | Human-readable timestamp |
| `%(levelname)s` | INFO / WARNING / ERROR / CRITICAL |
| `%(name)s` | Logger name (usually `__name__`) |
| `%(message)s` | The log message |
| `%(lineno)d` | Source line number |
| `%(funcName)s` | Calling function name |

---

## 💼 Part C — Interview Ready

**File:** `day10_partC_interview.py`

### Q1 — Dict Time Complexity

A Python `dict` is a **hash table**:

```
key → hash(key) → hash % table_size → bucket index → value
```

| Operation | Average | Worst Case |
|-----------|---------|-----------|
| Lookup `d[key]` | O(1) | O(n) |
| Insert `d[k] = v` | O(1) | O(n) |
| Delete `del d[k]` | O(1) | O(n) |
| Membership `k in d` | O(1) | O(n) |

**Worst-case O(n)** happens when many keys **collide** (same bucket), forcing linear probing. CPython prevents this by resizing when load factor > ⅔ and using **SipHash-1-3** with a per-process random seed (since Python 3.3) to prevent HashDoS attacks.

**Hash functions:**
- `hash(42)` → `42` — integers hash to themselves (very fast)
- `hash("hello")` → varies per process — SipHash-1-3, randomised each run

**Dict vs List:**

| Use case | Choose |
|----------|--------|
| Lookup by name/key | `dict` — O(1) vs O(n) |
| Count occurrences | `Counter` / `dict` |
| Ordered sequence | `list` |
| Sparse indexed data | `dict` |

---

### Q2 — `group_anagrams`

```python
def group_anagrams(words: list[str]) -> dict[str, list[str]]:
    anagram_map = defaultdict(list)
    for word in words:
        key = "".join(sorted(word))   # 'eat' → 'aet'
        anagram_map[key].append(word)
    return dict(anagram_map)
```

```python
>>> group_anagrams(['eat', 'tea', 'tan', 'ate', 'nat', 'bat'])
{'aet': ['eat', 'tea', 'ate'], 'ant': ['tan', 'nat'], 'abt': ['bat']}
```

**Complexity:** O(n × k log k) — n words, k = max word length (sort cost per word).

---

### Q3 — Debug `char_freq` — Two Bugs Fixed

**Original buggy code:**

```python
def char_freq(text):
    freq = {}
    for char in text:
        freq[char] += 1      # Bug 1: KeyError on first occurrence
    sorted_freq = sorted(freq, key=freq.get, reverse=True)
    return sorted_freq       # Bug 2: Returns keys only, not (key, count) pairs
```

**Bug 1 — `KeyError`:**  
`freq[char] += 1` expands to `freq[char] = freq[char] + 1`. On the first occurrence, `freq[char]` doesn't exist yet → `KeyError`.

```python
# Fix — three valid options:
freq[char] = freq.get(char, 0) + 1          # Option A: .get() with default
freq.setdefault(char, 0); freq[char] += 1   # Option B: setdefault
freq = defaultdict(int); freq[char] += 1    # Option C: defaultdict
```

**Bug 2 — Returns keys only:**  
`sorted(freq, ...)` iterates over dict **keys** — the caller gets a list of characters with no counts.

```python
# Fix:
sorted_freq = sorted(freq.items(), key=lambda x: x[1], reverse=True)
# → [('l', 3), ('o', 2), ('h', 1), ...]
```

**Fixed version:**

```python
def char_freq(text: str) -> list[tuple[str, int]]:
    freq: dict[str, int] = {}
    for char in text:
        freq[char] = freq.get(char, 0) + 1                           # ✅ Fix 1
    return sorted(freq.items(), key=lambda x: x[1], reverse=True)   # ✅ Fix 2
```

---

## 🤖 Part D — AI-Augmented Task

**File:** `day10_partD_ai_task.py`

### Prompt Used

> *"Write a Python function that takes two dictionaries representing student grades from two different semesters and produces a merged report showing: combined GPA, grade trend (improving/declining/stable), and subjects common to both semesters. Use defaultdict and dict comprehension."*

### AI Output Critique

| Issue | AI Output | My Improved Version |
|-------|-----------|-------------------|
| `.get()` safety | ❌ `sem1[sub]` — KeyError risk | ✅ `.get()` everywhere |
| `defaultdict` usage | ❌ Not used at all | ✅ `defaultdict(dict)` for subject grouping |
| Combined GPA formula | ❌ Average of averages (wrong when unequal sizes) | ✅ Pools all grades, then one average |
| Trend granularity | ❌ Semester-level only | ✅ Per-subject delta + trend |
| Type hints | ❌ None | ✅ `dict[str, float]` on all params |
| Docstring | ❌ None | ✅ Google-style with Args / Returns / Example |
| Edge cases | ⚠️ Partial | ✅ Both empty → `ValueError`, one empty, no common subjects |

### Improved Function Highlights

```python
def merge_grade_report(
    sem1: dict[str, float],
    sem2: dict[str, float],
) -> dict:
    # True combined GPA: pool ALL grades, not average of averages
    all_grades   = list(sem1.values()) + list(sem2.values())
    combined_gpa = round(sum(all_grades) / len(all_grades), 2)

    # defaultdict to group both semesters' subjects
    all_subjects: defaultdict[str, dict] = defaultdict(dict)
    for subj, grade in sem1.items(): all_subjects[subj]["sem1"] = grade
    for subj, grade in sem2.items(): all_subjects[subj]["sem2"] = grade

    # Per-subject delta via dict comprehension
    common_subjects = {
        subj: {"sem1": d.get("sem1"), "sem2": d.get("sem2"),
               "delta": round(d.get("sem2", 0) - d.get("sem1", 0), 2)}
        for subj, d in all_subjects.items()
        if "sem1" in d and "sem2" in d
    }
```

---

## 🔑 Quick Reference — Dict Methods

```python
d = {'a': 1, 'b': 2}

d.get('x', 0)          # safe access → 0 (no KeyError)
d.setdefault('c', 3)   # insert only if key missing
d.update({'b': 99})    # bulk update
d.pop('a', None)       # delete + return, safe default

d.keys()               # dict_keys(['b', 'c'])
d.values()             # dict_values([99, 3])
d.items()              # dict_items([('b', 99), ('c', 3)])

# Merging (Python 3.9+)
merged = d1 | d2       # new dict, d2 wins on conflict
d1 |= d2               # in-place merge

# Merging (all versions)
merged = {**d1, **d2}  # d2 wins on conflict
```

# 📘 Day 10 PM — Python Functions Deep Dive

**Session:** Day 10 | PM — 06/03/2026  
**Due:** Day 11 | 07:30 PM — 09/03/2026  
**Topics:** `def`, `return`, positional/keyword/default params, `*args`, `**kwargs`, multiple return values, type hints (PEP 484), Google-style docstrings, LEGB scope, lambda, closures, decorators

---

## 📁 File Structure

```
Day10/
├── README.md                          ← You are here
├── student_analytics.py               ← Part A: Student analytics module
├── test_analytics.py                  ← Part A: 31 assert-based tests
├── day10_pm_partB_decorators.py       ← Part B: @timer, @logger, @retry
├── day10_pm_partC_interview.py        ← Part C: memoize + bug fixes
└── day10_pm_partD_ai_task.py          ← Part D: analyze_text (AI critique + improved)
```

---

## 🧠 Part A — Student Performance Analytics

**Files:** `student_analytics.py`, `test_analytics.py`

### Data Structure

```python
students = [
    {'name': str, 'roll': str, 'marks': {'math': int, 'python': int, 'ml': int}, 'attendance': float}
]
```

### Functions

| Function | Key Technique | Description |
|----------|--------------|-------------|
| `create_student(name, roll, **marks)` | `**kwargs` | Creates a validated student dict |
| `calculate_gpa(*marks, scale=10.0)` | `*args` + default param | GPA from any number of marks |
| `get_top_performers(students, n=5, subject=None)` | default params + sort | Top n students by subject or average |
| `generate_report(student, **options)` | `**kwargs` | Formatted text report with optional sections |
| `classify_students(students)` | `defaultdict(list)` | Buckets students into A/B/C/D by average |

### `*args` vs `**kwargs` — Quick Recap

```python
# *args — captures extra POSITIONAL args as a tuple
def calculate_gpa(*marks, scale=10.0):
    return round((sum(marks) / len(marks) / 100) * scale, 2)

calculate_gpa(85, 92, 78)           # marks = (85, 92, 78)
calculate_gpa(85, 92, scale=4.0)    # marks = (85, 92), scale = 4.0

# **kwargs — captures extra KEYWORD args as a dict
def create_student(name, roll, **marks):
    return {'name': name, 'roll': roll, 'marks': marks}

create_student('Amit', 'R001', math=85, python=92)  # marks = {'math': 85, 'python': 92}
```

### Test Results

```
✅ create_student      (6 tests)
✅ calculate_gpa       (8 tests)
✅ get_top_performers  (6 tests)
✅ generate_report     (5 tests)
✅ classify_students   (6 tests)
─────────────────────────────────
✅ All 31 tests passed
```

---

## 🚀 Part B — Decorators from Scratch

**File:** `day10_pm_partB_decorators.py`

### How a Decorator Works

```
Original function
      │
      ▼
 decorator(func)
      │  defines wrapper(*args, **kwargs)
      │    ← add behaviour before
      │    → calls func(*args, **kwargs)
      │    ← add behaviour after
      │  returns wrapper
      ▼
 Decorated function (is now wrapper)
```

`functools.wraps(func)` copies `__name__`, `__doc__`, `__module__` from the original onto the wrapper. Without it, `help(my_func)` would show `wrapper` instead of the real name.

### `@timer`

```python
@timer
def slow_sum(n):
    return sum(range(n))

slow_sum(5_000_000)
# ⏱  'slow_sum' finished in 0.0559s
```

### `@logger`

```python
@logger
def multiply(a, b):
    return a * b

multiply(6, 7)
# 10:05:01 [DEBUG] → Calling 'multiply' | args=(6, 7) kwargs={}
# 10:05:01 [DEBUG] ← 'multiply' returned: 42
```

### `@retry(max_attempts=3)`

This is a **decorator factory** — it has 3 levels of nesting:

```python
def retry(max_attempts=3):      # Level 1: factory — accepts config
    def decorator(func):        # Level 2: decorator — accepts function
        @functools.wraps(func)
        def wrapper(*args, **kwargs):  # Level 3: wrapper — called at runtime
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    ...  # log and retry
        return wrapper
    return decorator
```

```python
@retry(max_attempts=3)
def flaky_api():
    ...  # might raise ConnectionError

# ⚠  'flaky_api' attempt 1/3 failed: ConnectionError
# ⚠  'flaky_api' attempt 2/3 failed: ConnectionError
# ✓  Connected!
```

### Stacking Decorators

```python
@timer
@logger
def power(base, exp):
    return base ** exp

# Applied bottom-up: power = timer(logger(power))
# logger fires first (inner), timer wraps the whole thing (outer)
```

---

## 💼 Part C — Interview Ready

**File:** `day10_pm_partC_interview.py`

### Q1 — LEGB Rule

Python resolves variable names by searching four scopes in order:

```
┌──────────────────────────────────────────┐
│  B — Built-in   (len, print, range ...)  │  ← searched last
├──────────────────────────────────────────┤
│  E — Enclosing  (outer function scope)   │
├──────────────────────────────────────────┤
│  G — Global     (module-level names)     │
├──────────────────────────────────────────┤
│  L — Local      (inside current def)     │  ← searched first
└──────────────────────────────────────────┘
```

**Concrete example:**

```python
x = "global"          # G

def outer():
    x = "enclosing"   # E

    def inner():
        x = "local"   # L
        print(x)      # → "local"   (L found first)

    inner()
    print(x)          # → "enclosing"

outer()
print(x)              # → "global"
```

**`global` keyword:** Forces Python to treat a name as module-level even inside a function.  
**Why it's a code smell:** Any function that uses `global` creates hidden side-effects — the function's behaviour depends on (and mutates) external state, making it hard to test, reuse, or reason about.  
**Alternative:** Pass the value as a parameter and return the updated value. Pure functions are testable and composable.

---

### Q2 — `memoize` Decorator

```python
def memoize(func):
    cache = {}                          # dict survives between calls (closure)

    @functools.wraps(func)
    def wrapper(*args):
        if args not in cache:
            cache[args] = func(*args)   # compute and store
        return cache[args]              # return cached result

    wrapper.cache = cache               # expose for inspection
    return wrapper

@memoize
def fibonacci(n):
    if n <= 1: return n
    return fibonacci(n - 1) + fibonacci(n - 2)

fibonacci(50)   # 0.000025s  (vs ~hours without cache)
```

Without memoization, `fibonacci(n)` has time complexity **O(2ⁿ)** — exponential.  
With memoization, each value is computed once → **O(n)**.

---

### Q3 — Two Bugs in `add_to_cart`

```python
# ORIGINAL (buggy)
total = 0
def add_to_cart(item, cart=[]):      # Bug 1
    cart.append(item)
    total = total + len(cart)         # Bug 2
    return cart
```

**Bug 1 — Mutable default argument:**  
Python evaluates `cart=[]` **once** at function definition time, not on each call. The same list object is reused, so items accumulate across calls.

```python
add_to_cart('apple')   # → ['apple']
add_to_cart('banana')  # → ['apple', 'banana']  ← WRONG — not a fresh cart
```

**Fix:** Use `None` as the sentinel; create a new list inside the body.

```python
def add_to_cart(item, cart=None):
    if cart is None:
        cart = []          # ✅ new list every call
    ...
```

**Bug 2 — `UnboundLocalError` (scope):**  
`total = total + len(cart)` contains an assignment to `total`. Python sees any assignment inside a function → treats `total` as **local** for the entire function. When the right-hand side tries to read `total` (not yet assigned locally) → `UnboundLocalError`.

**Fix:** Don't rely on global state — compute locally and return the value.

```python
def add_to_cart(item, cart=None):
    if cart is None:
        cart = []
    cart.append(item)
    total = len(cart)      # ✅ purely local — no global dependency
    return cart, total
```

---

## 🤖 Part D — AI-Augmented Task: `analyze_text`

**File:** `day10_pm_partD_ai_task.py`

### AI Output Critique

| Issue | AI Output | My Improved Version |
|-------|-----------|-------------------|
| Option defaults | ❌ All `True` (opt-out) — runs everything silently | ✅ All `False` (opt-in) — explicit activation |
| SRP | ❌ One monolithic function | ✅ Each analysis = its own function |
| Sentence counting | ❌ Counts punctuation chars (breaks on "Dr. Smith") | ✅ Regex split on terminal punctuation |
| Longest word | ❌ `text.split()` keeps punctuation ("Python!") | ✅ `strip(string.punctuation)` before comparison |
| Empty text | ❌ Silent zero results | ✅ Returns `_warnings` key with explanation |
| No options passed | ❌ Runs all analyses anyway | ✅ Returns warning: no options enabled |
| Docstring | ❌ Doesn't document which options exist | ✅ Each option documented with type + default |
| `TypeError` | ❌ Not handled | ✅ `isinstance` check with helpful message |

### Improved Design — Decomposed Functions

```python
# Each responsibility isolated and independently testable
count_words(text)          → int
count_sentences(text)      → int
find_longest_word(text)    → str
sentiment_simple(text)     → str   # 'positive' | 'negative' | 'neutral'

# Orchestrator — dispatches based on options
analyze_text(text, **options) → dict
```

```python
>>> analyze_text("I love Python!", count_words=True, sentiment_simple=True)
{
  '_input_length': 14,
  '_warnings': [],
  'word_count': 3,
  'sentiment': 'insufficient_data'   # < 3 words for reliable sentiment
}
```

---

## 🔑 Quick Reference — Functions

```python
# Default parameters — evaluated once at definition
def greet(name, greeting="Hello"):
    return f"{greeting}, {name}!"

# *args — variable positional arguments (tuple inside)
def total(*values):
    return sum(values)

total(1, 2, 3, 4)     # values = (1, 2, 3, 4)

# **kwargs — variable keyword arguments (dict inside)
def config(**settings):
    return settings

config(debug=True, port=8080)   # settings = {'debug': True, 'port': 8080}

# Type hints (PEP 484)
def calculate_gpa(*marks: float, scale: float = 10.0) -> float: ...

# Google-style docstring
def my_func(x: int) -> str:
    """
    One-line summary.

    Args:
        x: Description of x.

    Returns:
        Description of return value.

    Raises:
        ValueError: If x is negative.

    Example:
        >>> my_func(5)
        'five'
    """
```

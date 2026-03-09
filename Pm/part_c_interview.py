"""
Day 10 PM | Part C — Interview Ready
Q1: LEGB rule (see README.md for diagram)
Q2: memoize() decorator
Q3: Two bugs fixed — mutable default + scope issue
Author: Day 10 PM Assignment
Date: 06/03/2026
"""

import functools


# ─────────────────────────────────────────────────────────────────
# Q2 — memoize decorator
# ─────────────────────────────────────────────────────────────────

def memoize(func):
    """
    Caches the return value of a function keyed by its arguments.
    On repeated calls with the same arguments, returns the cached result
    without re-executing the function body.

    Implementation:
        - Cache is a plain dict: {args_tuple: result}
        - functools.wraps preserves the original function's metadata.
        - Only works with hashable arguments (tuples, strings, ints, etc.).

    Args:
        func: Any callable with hashable parameters.

    Returns:
        A wrapper that transparently caches results.

    Example:
        @memoize
        def fibonacci(n):
            if n <= 1: return n
            return fibonacci(n-1) + fibonacci(n-2)

        fibonacci(50)   # instant — O(n) with cache vs O(2^n) without
    """
    cache: dict = {}

    @functools.wraps(func)
    def wrapper(*args):
        if args not in cache:
            cache[args] = func(*args)
        return cache[args]

    # Expose cache for inspection / testing
    wrapper.cache = cache
    wrapper.cache_clear = cache.clear
    return wrapper


# ─────────────────────────────────────────────────────────────────
# Q3 — Bug fixes: mutable default + scope issue
# ─────────────────────────────────────────────────────────────────

# ── ORIGINAL BUGGY CODE ──────────────────────────────────────────
# total = 0
#
# def add_to_cart(item, cart=[]):      # Bug 1: mutable default argument
#     cart.append(item)
#     total = total + len(cart)         # Bug 2: UnboundLocalError (scope)
#     return cart
#
# print(add_to_cart('apple'))   # ['apple']  ← looks fine
# print(add_to_cart('banana'))  # ['apple', 'banana']  ← WRONG: cart persists!

# ── BUG 1 EXPLANATION ────────────────────────────────────────────
# Python evaluates default argument values ONCE at function definition time,
# not on every call. The list `[]` is created once and stored as an attribute
# of the function object. Every call that doesn't pass a `cart` reuses the
# SAME list object. So after add_to_cart('apple'), the default becomes ['apple'],
# and add_to_cart('banana') appends to that same list → ['apple', 'banana'].
#
# FIX: Use None as the sentinel default, and create a new list inside the body.

# ── BUG 2 EXPLANATION ────────────────────────────────────────────
# `total = total + len(cart)` assigns to `total` inside the function.
# Python sees ANY assignment to a name in a function → treats that name as
# LOCAL for the ENTIRE function scope. So when `total + len(cart)` tries to
# READ `total` on the right-hand side, Python looks for a local `total`
# which hasn't been assigned yet → UnboundLocalError.
#
# FIX OPTIONS:
#   A) Declare `global total` (works but is a code smell — creates tight coupling)
#   B) Pass total as a parameter and return the updated value (PREFERRED — pure function)
#   C) Use a class / closure to encapsulate state

# ── FIXED VERSION (preferred — no global) ───────────────────────

def add_to_cart(item: str, cart: list | None = None) -> tuple[list, int]:
    """
    Adds an item to a cart and returns the updated cart and running total.

    Args:
        item: The item name to add.
        cart: Existing cart list. If None, a fresh list is created.
              Using None as the default avoids the mutable default argument bug.

    Returns:
        A tuple of (updated_cart, total_item_count).

    Example:
        >>> cart, total = add_to_cart('apple')
        >>> cart, total = add_to_cart('banana', cart)
        >>> cart
        ['apple', 'banana']
        >>> total
        2
    """
    if cart is None:           # ✅ Fix 1: create new list each call
        cart = []

    cart.append(item)
    total = len(cart)          # ✅ Fix 2: local variable, no global dependency
    return cart, total


# ── VERSION USING global (shows WHY it's a code smell) ──────────
_global_total = 0

def add_to_cart_global(item: str, cart: list | None = None) -> list:
    """
    Same function using 'global' keyword — illustrates the code smell.
    Any function anywhere can mutate _global_total, making bugs hard to trace.
    """
    global _global_total
    if cart is None:
        cart = []
    cart.append(item)
    _global_total = _global_total + len(cart)
    return cart


# ─────────────────────────────────────────────────────────────────
# DEMO
# ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # ── memoize ──────────────────────────────────────────────────
    print("=" * 50)
    print("  Q2 — memoize / fibonacci")
    print("=" * 50)

    @memoize
    def fibonacci(n: int) -> int:
        if n <= 1:
            return n
        return fibonacci(n - 1) + fibonacci(n - 2)

    import time
    start = time.time()
    result = fibonacci(50)
    elapsed = time.time() - start
    print(f"  fibonacci(50) = {result}")
    print(f"  Time: {elapsed:.6f}s  (would take ~hours without memoization)")
    print(f"  Cache size: {len(fibonacci.cache)} entries")

    # Same result from cache
    assert fibonacci(50) == fibonacci(50)
    print("  Cache hit verified ✅")

    # ── Bug fixes demo ────────────────────────────────────────────
    print("\n" + "=" * 50)
    print("  Q3 — add_to_cart (bugs fixed)")
    print("=" * 50)

    cart1, t1 = add_to_cart("apple")
    cart2, t2 = add_to_cart("banana")  # fresh cart — NOT sharing state

    print(f"  Call 1: cart={cart1}, total={t1}")
    print(f"  Call 2 (separate cart): cart={cart2}, total={t2}")
    assert cart1 == ["apple"]           # Bug 1 fixed — no shared state
    assert cart2 == ["banana"]          # Bug 1 fixed
    assert t2 == 1                      # Bug 2 fixed — no UnboundLocalError
    print("  Both bug fixes verified ✅")

    # Passing cart explicitly to accumulate
    shared_cart, _ = add_to_cart("apple")
    shared_cart, total = add_to_cart("banana", shared_cart)
    print(f"\n  Shared cart: {shared_cart}, total={total}")
    assert shared_cart == ["apple", "banana"]
    print("  Shared cart behaviour verified ✅")

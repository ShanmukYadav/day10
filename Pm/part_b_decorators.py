"""
Day 10 PM | Part B — Decorators from Scratch
Implements: @timer, @logger, @retry(max_attempts=n)
Author: Day 10 PM Assignment
Date: 06/03/2026

Self-Study Notes:
─────────────────
A decorator is a function that:
  1. Accepts a function as its argument.
  2. Defines an inner "wrapper" function that adds behaviour.
  3. Returns the wrapper.

functools.wraps(func) copies __name__, __doc__, __module__ etc. from the
original function onto the wrapper — without it, introspection tools
(help(), debuggers, pytest) see 'wrapper' instead of the real function name.

*args / **kwargs in the wrapper allow the decorator to work with ANY
function signature — it simply forwards all arguments unchanged.
"""

import time
import functools
import logging

# Module-level logger for the @logger decorator output
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
_log = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────
# 1. @timer  — measures wall-clock execution time
# ─────────────────────────────────────────────────────────────────

def timer(func):
    """
    Decorator that measures and prints the execution time of any function.

    Uses time.time() for wall-clock timing. The original function's metadata
    (name, docstring) is preserved via functools.wraps.

    Args:
        func: The function to be timed.

    Returns:
        A wrapper function that prints elapsed time and returns the original result.

    Example:
        @timer
        def slow_sum(n):
            return sum(range(n))

        slow_sum(10_000_000)
        # ⏱  slow_sum finished in 0.3142s
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start  = time.time()
        result = func(*args, **kwargs)
        end    = time.time()
        elapsed = end - start
        print(f"⏱  {func.__name__!r} finished in {elapsed:.4f}s")
        return result

    return wrapper


# ─────────────────────────────────────────────────────────────────
# 2. @logger  — logs function name, args, and return value
# ─────────────────────────────────────────────────────────────────

def logger(func):
    """
    Decorator that logs a function's name, arguments, and return value
    on every call, using Python's logging module.

    Args:
        func: The function to be logged.

    Returns:
        A wrapper that logs call details and returns the original result.

    Example:
        @logger
        def add(a, b):
            return a + b

        add(3, 4)
        # 10:05:01 [DEBUG] → Calling 'add' | args=(3, 4) kwargs={}
        # 10:05:01 [DEBUG] ← 'add' returned: 7
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        _log.debug(f"→ Calling {func.__name__!r} | args={args} kwargs={kwargs}")
        result = func(*args, **kwargs)
        _log.debug(f"← {func.__name__!r} returned: {result!r}")
        return result

    return wrapper


# ─────────────────────────────────────────────────────────────────
# 3. @retry(max_attempts=3)  — retries on exception
# ─────────────────────────────────────────────────────────────────

def retry(max_attempts: int = 3, delay: float = 0.0, exceptions: tuple = (Exception,)):
    """
    Decorator factory that retries a function up to max_attempts times
    if it raises an exception.

    Args:
        max_attempts: Maximum number of attempts before re-raising. Defaults to 3.
        delay:        Seconds to wait between retries. Defaults to 0.0.
        exceptions:   Tuple of exception types to catch. Defaults to (Exception,).

    Returns:
        A decorator that wraps the function with retry logic.

    Raises:
        ValueError: If max_attempts < 1.
        The original exception after all attempts are exhausted.

    Example:
        @retry(max_attempts=3, delay=0.5)
        def flaky_api_call():
            ...  # might raise ConnectionError

    Notes:
        This is a decorator *factory* — it returns a decorator, not a wrapper directly.
        That is why there are three levels of nesting:
          retry(args) → decorator(func) → wrapper(*args, **kwargs)
    """
    if max_attempts < 1:
        raise ValueError(f"max_attempts must be >= 1, got {max_attempts}.")

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    last_exception = exc
                    print(
                        f"⚠  {func.__name__!r} attempt {attempt}/{max_attempts} "
                        f"failed: {type(exc).__name__}: {exc}"
                    )
                    if attempt < max_attempts and delay > 0:
                        time.sleep(delay)
            print(f"✗  {func.__name__!r} failed after {max_attempts} attempts.")
            raise last_exception  # re-raise the last exception

        return wrapper
    return decorator


# ─────────────────────────────────────────────────────────────────
# DEMO
# ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # ── @timer demo ────────────────────────────────────────────────
    print("=" * 50)
    print("  @timer demo")
    print("=" * 50)

    @timer
    def slow_sum(n: int) -> int:
        return sum(range(n))

    result = slow_sum(5_000_000)
    print(f"  Result: {result}\n")

    # ── @logger demo ───────────────────────────────────────────────
    print("=" * 50)
    print("  @logger demo")
    print("=" * 50)

    @logger
    def multiply(a: float, b: float) -> float:
        return a * b

    multiply(6, 7)
    multiply(3.14, 2, )

    # ── @retry demo ────────────────────────────────────────────────
    print("\n" + "=" * 50)
    print("  @retry demo — succeeds on 3rd attempt")
    print("=" * 50)

    call_count = {"n": 0}

    @retry(max_attempts=3)
    def flaky_function():
        call_count["n"] += 1
        if call_count["n"] < 3:
            raise ConnectionError("Server not ready")
        return "✓ Connected!"

    print(flaky_function())

    # ── @retry + exhausted demo ────────────────────────────────────
    print("\n" + "=" * 50)
    print("  @retry demo — all attempts fail")
    print("=" * 50)

    @retry(max_attempts=2)
    def always_fails():
        raise RuntimeError("Always broken")

    try:
        always_fails()
    except RuntimeError as e:
        print(f"  Caught final exception: {e}")

    # ── Combined decorators ────────────────────────────────────────
    print("\n" + "=" * 50)
    print("  Combined @timer + @logger")
    print("=" * 50)

    @timer
    @logger
    def power(base: float, exp: int) -> float:
        return base ** exp

    power(2, 10)

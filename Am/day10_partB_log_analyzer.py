"""
Day 10 | Part B — Server Log Analyzer
Uses: Counter, defaultdict, log parsing, summary generation
Author: Day 10 Assignment
Date: 06/03/2026

Self-Study Note:
  Python's `logging` module uses a format string like:
    '%(asctime)s — %(levelname)s — %(name)s — %(message)s'
  Each %(field)s maps to a LogRecord attribute.
  To add this to a real app:
    import logging
    logging.basicConfig(level=logging.DEBUG,
                        format='%(asctime)s — %(levelname)s — %(name)s — %(message)s')
    logger = logging.getLogger(__name__)
    logger.info("Server started")
"""

from collections import Counter, defaultdict
import re


# ─────────────────────────────────────────────
# 1. SIMULATED SERVER LOG
# Format: TIMESTAMP — LEVEL — MODULE — MESSAGE
# ─────────────────────────────────────────────

RAW_LOGS = [
    "2026-03-06 08:00:01 — INFO    — auth       — User 'alice' logged in",
    "2026-03-06 08:00:45 — INFO    — payments   — Payment processed for order #1021",
    "2026-03-06 08:01:10 — WARNING — auth       — Failed login attempt for user 'bob'",
    "2026-03-06 08:01:33 — ERROR   — database   — Connection timeout after 30s",
    "2026-03-06 08:02:05 — INFO    — auth       — User 'charlie' logged in",
    "2026-03-06 08:02:40 — ERROR   — payments   — Payment gateway unreachable",
    "2026-03-06 08:03:00 — INFO    — api        — GET /products 200 OK",
    "2026-03-06 08:03:15 — ERROR   — database   — Connection timeout after 30s",
    "2026-03-06 08:03:50 — CRITICAL— database   — Max connections exceeded. Shutting down pool",
    "2026-03-06 08:04:10 — INFO    — auth       — User 'alice' logged out",
    "2026-03-06 08:04:45 — WARNING — api        — Rate limit exceeded for IP 192.168.1.5",
    "2026-03-06 08:05:00 — ERROR   — auth       — Token validation failed for user 'dave'",
    "2026-03-06 08:05:30 — INFO    — api        — POST /orders 201 Created",
    "2026-03-06 08:06:00 — ERROR   — payments   — Payment gateway unreachable",
    "2026-03-06 08:06:20 — INFO    — database   — Query executed in 12ms",
    "2026-03-06 08:06:55 — WARNING — auth       — Session expired for user 'charlie'",
    "2026-03-06 08:07:10 — ERROR   — database   — Deadlock detected on table 'orders'",
    "2026-03-06 08:07:45 — INFO    — api        — GET /users 200 OK",
    "2026-03-06 08:08:00 — CRITICAL— payments   — Stripe API key invalid. All payments halted",
    "2026-03-06 08:08:30 — INFO    — auth       — User 'eve' logged in",
    "2026-03-06 08:09:00 — ERROR   — api        — Internal server error on POST /checkout",
    "2026-03-06 08:09:40 — WARNING — database   — Slow query detected: 4200ms on table 'products'",
    "2026-03-06 08:10:00 — INFO    — payments   — Refund issued for order #1019",
    "2026-03-06 08:10:30 — ERROR   — database   — Connection timeout after 30s",
    "2026-03-06 08:11:00 — INFO    — api        — DELETE /sessions 204 No Content",
]


# ─────────────────────────────────────────────
# 2. PARSER
# ─────────────────────────────────────────────

LOG_PATTERN = re.compile(
    r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})"
    r"\s*—\s*"
    r"(?P<level>\w+)"
    r"\s*—\s*"
    r"(?P<module>\w+)"
    r"\s*—\s*"
    r"(?P<message>.+)"
)


def parse_log_line(line: str) -> dict | None:
    """
    Parses a single log line into a structured dict.

    Args:
        line: Raw log string.

    Returns:
        Dict with keys: timestamp, level, module, message.
        Returns None if the line doesn't match the expected format.

    Example:
        >>> parse_log_line("2026-03-06 08:00:01 — INFO — auth — User logged in")
        {'timestamp': '2026-03-06 08:00:01', 'level': 'INFO', ...}
    """
    match = LOG_PATTERN.match(line.strip())
    if not match:
        return None
    return {
        "timestamp": match.group("timestamp"),
        "level":     match.group("level").strip(),
        "module":    match.group("module").strip(),
        "message":   match.group("message").strip(),
    }


def parse_all_logs(raw_logs: list[str]) -> list[dict]:
    """Parses a list of raw log strings, skipping malformed lines."""
    parsed = []
    for line in raw_logs:
        entry = parse_log_line(line)
        if entry:
            parsed.append(entry)
        else:
            print(f"[SKIP] Could not parse: {line!r}")
    return parsed


# ─────────────────────────────────────────────
# 3. ANALYZER
# ─────────────────────────────────────────────

def analyze_logs(parsed_logs: list[dict]) -> dict:
    """
    Analyzes parsed log entries and returns a comprehensive summary.

    Uses:
        - Counter   → level distribution, top error messages, active modules
        - defaultdict(list) → errors grouped by module

    Args:
        parsed_logs: List of parsed log dicts.

    Returns:
        Summary dict with total_entries, error_rate, level_distribution,
        top_errors, busiest_module, errors_by_module.

    Example:
        >>> summary = analyze_logs(parse_all_logs(RAW_LOGS))
        >>> summary['error_rate']
        '24.00%'
    """
    if not parsed_logs:
        return {"error": "No logs to analyze"}

    level_counter:   Counter = Counter()
    message_counter: Counter = Counter()
    module_counter:  Counter = Counter()
    errors_by_module: defaultdict[str, list] = defaultdict(list)

    for entry in parsed_logs:
        level   = entry.get("level", "UNKNOWN")
        module  = entry.get("module", "unknown")
        message = entry.get("message", "")

        level_counter[level]   += 1
        module_counter[module] += 1

        if level in ("ERROR", "CRITICAL"):
            message_counter[message] += 1
            errors_by_module[module].append({
                "timestamp": entry.get("timestamp"),
                "level":     level,
                "message":   message,
            })

    total         = len(parsed_logs)
    error_count   = level_counter.get("ERROR", 0) + level_counter.get("CRITICAL", 0)
    error_rate    = (error_count / total * 100) if total else 0
    top_errors    = message_counter.most_common(3)
    busiest_module = module_counter.most_common(1)[0][0] if module_counter else "N/A"

    return {
        "total_entries":    total,
        "error_rate":       f"{error_rate:.2f}%",
        "level_distribution": dict(level_counter),
        "top_errors":       [{"message": msg, "count": cnt} for msg, cnt in top_errors],
        "busiest_module":   busiest_module,
        "module_activity":  dict(module_counter),
        "errors_by_module": dict(errors_by_module),
    }


# ─────────────────────────────────────────────
# 4. DRIVER
# ─────────────────────────────────────────────

if __name__ == "__main__":
    import json

    print("=" * 60)
    print("  SERVER LOG ANALYZER")
    print("=" * 60)

    parsed = parse_all_logs(RAW_LOGS)
    print(f"\n✅ Parsed {len(parsed)}/{len(RAW_LOGS)} log lines successfully.\n")

    summary = analyze_logs(parsed)

    print(json.dumps(summary, indent=2, default=str))

    print("\n📌 Self-Study: Real Python Logging Integration")
    print("""
    import logging
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s — %(levelname)s — %(name)s — %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    logger = logging.getLogger(__name__)
    logger.info("Application started")
    logger.error("Something went wrong")
    """)

"""
Day 10 | Part D — AI-Augmented Task: Student Grade Merger
Author: Day 10 Assignment
Date: 06/03/2026

──────────────────────────────────────────────────────────
STEP 1 — EXACT PROMPT USED
──────────────────────────────────────────────────────────
"Write a Python function that takes two dictionaries representing student
grades from two different semesters and produces a merged report showing:
combined GPA, grade trend (improving/declining/stable), and subjects common
to both semesters. Use defaultdict and dict comprehension."

──────────────────────────────────────────────────────────
STEP 2 — AI OUTPUT (pasted verbatim, unedited)
──────────────────────────────────────────────────────────

from collections import defaultdict

def merge_grade_report(sem1: dict, sem2: dict) -> dict:
    # Find common subjects
    common_subjects = {sub: (sem1[sub], sem2[sub]) for sub in sem1 if sub in sem2}

    # Compute GPA per semester
    gpa1 = sum(sem1.values()) / len(sem1) if sem1 else 0
    gpa2 = sum(sem2.values()) / len(sem2) if sem2 else 0

    combined_gpa = (gpa1 + gpa2) / 2

    # Grade trend
    if gpa2 > gpa1:
        trend = "improving"
    elif gpa2 < gpa1:
        trend = "declining"
    else:
        trend = "stable"

    return {
        "combined_gpa": round(combined_gpa, 2),
        "trend": trend,
        "common_subjects": common_subjects,
        "sem1_gpa": round(gpa1, 2),
        "sem2_gpa": round(gpa2, 2),
    }

──────────────────────────────────────────────────────────
STEP 3 — CRITICAL EVALUATION
──────────────────────────────────────────────────────────

❌ Issue 1 — Does NOT use .get() for safe access
   `sem1[sub]` in the dict comprehension will raise KeyError if called with
   non-standard inputs. Should use sem1.get(sub) / sem2.get(sub).

❌ Issue 2 — Does NOT use defaultdict anywhere
   The prompt explicitly asked for defaultdict; AI ignored it. A defaultdict
   is useful for accumulating all subjects across both semesters.

❌ Issue 3 — Combined GPA is wrong
   Averaging two averages (gpa1 + gpa2) / 2 gives incorrect results when
   sem1 and sem2 have different numbers of subjects. Correct approach:
   pool all grades and compute one average.

❌ Issue 4 — Trend based only on GPA averages, not per-subject improvement
   A student might improve in 4 subjects and decline in 1; pure average
   masks this. A per-subject delta is more informative.

❌ Issue 5 — No type hints, no docstring, no edge-case handling
   Missing: empty dict handling (though partially there), non-numeric grades,
   single-semester reports.

✅ What the AI got right:
   - Basic structure is sensible
   - Edge case for empty sem1/sem2 partially handled
   - Trend logic is understandable
"""

# ──────────────────────────────────────────────────────────
# STEP 4 — IMPROVED VERSION
# ──────────────────────────────────────────────────────────

from collections import defaultdict


def merge_grade_report(
    sem1: dict[str, float],
    sem2: dict[str, float],
) -> dict:
    """
    Merges grade dictionaries from two semesters into a comprehensive report.

    Args:
        sem1: Subject → grade mapping for semester 1.
              e.g. {'Math': 85.0, 'Physics': 78.0}
        sem2: Subject → grade mapping for semester 2.

    Returns:
        A dict containing:
            - sem1_gpa (float)       : Average grade in semester 1.
            - sem2_gpa (float)       : Average grade in semester 2.
            - combined_gpa (float)   : True average across ALL grades from both semesters.
            - trend (str)            : 'improving' | 'declining' | 'stable'.
            - common_subjects (dict) : {subject: {'sem1': g1, 'sem2': g2, 'delta': d}}.
            - only_in_sem1 (list)    : Subjects present only in semester 1.
            - only_in_sem2 (list)    : Subjects present only in semester 2.
            - per_subject_trend (dict): 'improving'/'declining'/'stable' per common subject.

    Raises:
        ValueError: If both semesters are empty.

    Example:
        >>> sem1 = {'Math': 75, 'Physics': 80, 'English': 70}
        >>> sem2 = {'Math': 85, 'Physics': 78, 'Chemistry': 90}
        >>> report = merge_grade_report(sem1, sem2)
        >>> report['trend']
        'improving'
    """
    # Edge case: both empty
    if not sem1 and not sem2:
        raise ValueError("Both semester dicts are empty. Nothing to report.")

    # ── GPA calculations ──────────────────────────────────────────
    def _safe_gpa(grades: dict[str, float]) -> float:
        """Returns average of grade values; 0.0 for empty dict."""
        values = [v for v in grades.values() if isinstance(v, (int, float))]
        return round(sum(values) / len(values), 2) if values else 0.0

    sem1_gpa = _safe_gpa(sem1)
    sem2_gpa = _safe_gpa(sem2)

    # True combined GPA: pool all grades, not average of averages
    all_grades = list(sem1.values()) + list(sem2.values())
    valid_grades = [g for g in all_grades if isinstance(g, (int, float))]
    combined_gpa = round(sum(valid_grades) / len(valid_grades), 2) if valid_grades else 0.0

    # ── Trend ─────────────────────────────────────────────────────
    # Use a small epsilon to avoid floating-point "noise" marking stable as improving
    EPSILON = 0.5
    if sem1_gpa == 0.0:
        trend = "no_sem1_data"
    elif sem2_gpa == 0.0:
        trend = "no_sem2_data"
    elif sem2_gpa - sem1_gpa > EPSILON:
        trend = "improving"
    elif sem1_gpa - sem2_gpa > EPSILON:
        trend = "declining"
    else:
        trend = "stable"

    # ── Subject grouping using defaultdict ────────────────────────
    all_subjects: defaultdict[str, dict] = defaultdict(dict)

    for subj, grade in sem1.items():
        all_subjects[subj]["sem1"] = grade

    for subj, grade in sem2.items():
        all_subjects[subj]["sem2"] = grade

    # ── Common subjects with delta ────────────────────────────────
    common_subjects = {
        subj: {
            "sem1":  data.get("sem1"),
            "sem2":  data.get("sem2"),
            "delta": round(data.get("sem2", 0) - data.get("sem1", 0), 2),
        }
        for subj, data in all_subjects.items()
        if "sem1" in data and "sem2" in data
    }

    # ── Per-subject trend ─────────────────────────────────────────
    per_subject_trend = {
        subj: (
            "improving" if info["delta"] > EPSILON
            else "declining" if info["delta"] < -EPSILON
            else "stable"
        )
        for subj, info in common_subjects.items()
    }

    # ── Exclusive subjects ────────────────────────────────────────
    only_in_sem1 = [s for s, d in all_subjects.items() if "sem2" not in d]
    only_in_sem2 = [s for s, d in all_subjects.items() if "sem1" not in d]

    return {
        "sem1_gpa":         sem1_gpa,
        "sem2_gpa":         sem2_gpa,
        "combined_gpa":     combined_gpa,
        "trend":            trend,
        "common_subjects":  common_subjects,
        "per_subject_trend":per_subject_trend,
        "only_in_sem1":     only_in_sem1,
        "only_in_sem2":     only_in_sem2,
    }


# ─────────────────────────────────────────────
# DRIVER
# ─────────────────────────────────────────────

if __name__ == "__main__":
    import json

    print("=" * 55)
    print("  NORMAL CASE")
    print("=" * 55)
    sem1 = {"Math": 75, "Physics": 80, "English": 70, "History": 65}
    sem2 = {"Math": 85, "Physics": 78, "Chemistry": 90, "English": 88}
    report = merge_grade_report(sem1, sem2)
    print(json.dumps(report, indent=2))

    print("\n" + "=" * 55)
    print("  EDGE CASE — Only sem1 has data")
    print("=" * 55)
    report2 = merge_grade_report({"Math": 80}, {})
    print(json.dumps(report2, indent=2))

    print("\n" + "=" * 55)
    print("  EDGE CASE — No common subjects")
    print("=" * 55)
    report3 = merge_grade_report({"Biology": 90}, {"French": 72})
    print(json.dumps(report3, indent=2))

    print("\n" + "=" * 55)
    print("  EDGE CASE — Both empty → ValueError")
    print("=" * 55)
    try:
        merge_grade_report({}, {})
    except ValueError as e:
        print(f"  Caught expected error: {e}")

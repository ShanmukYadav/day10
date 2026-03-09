"""
Day 10 PM | Part A — Test Suite for student_analytics.py
Run: python test_analytics.py
All tests use assert statements (no test framework required).
"""

from student_analytics import (
    create_student,
    calculate_gpa,
    get_top_performers,
    generate_report,
    classify_students,
    _average,
)


# ─────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────

def _sample_students():
    return [
        create_student("Amit",  "R001", math=85, python=92, ml=78),
        create_student("Priya", "R002", math=95, python=88, ml=91),
        create_student("Ravi",  "R003", math=60, python=55, ml=62),
        create_student("Karan", "R004", math=45, python=50, ml=40),
        create_student("Divya", "R005", math=88, python=95, ml=90),
    ]


def run(label, fn):
    fn()
    print(f"  ✅ {label}")


# ─────────────────────────────────────────────────────────────────
# 1. create_student
# ─────────────────────────────────────────────────────────────────

def test_create_student():
    # Happy path — basic structure
    s = create_student("Amit", "R001", math=85, python=92)
    assert s["name"] == "Amit"
    assert s["roll"] == "R001"
    assert s["marks"] == {"math": 85, "python": 92}
    assert s["attendance"] == 100.0

    # **kwargs stores marks with lowercase keys
    s2 = create_student("X", "R999", MATH=70, Python=80)
    assert "math" in s2["marks"]
    assert "python" in s2["marks"]

    # Custom attendance
    s3 = create_student("Y", "R100", attendance=75.5, ml=60)
    assert s3["attendance"] == 75.5

    # Empty marks is allowed
    s4 = create_student("NoMarks", "R000")
    assert s4["marks"] == {}

    # ValueError — empty name
    try:
        create_student("", "R001", math=80)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass

    # ValueError — mark out of range
    try:
        create_student("Z", "R001", math=150)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass

    # ValueError — invalid attendance
    try:
        create_student("Z", "R001", attendance=110.0, math=80)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass


# ─────────────────────────────────────────────────────────────────
# 2. calculate_gpa
# ─────────────────────────────────────────────────────────────────

def test_calculate_gpa():
    # Default scale=10.0
    assert calculate_gpa(85, 92, 78) == 8.5

    # Scale 4.0
    assert calculate_gpa(85, 92, 78, scale=4.0) == 3.4

    # Perfect score
    assert calculate_gpa(100, 100, scale=10.0) == 10.0

    # Zero score
    assert calculate_gpa(0, scale=10.0) == 0.0

    # Single mark
    assert calculate_gpa(90) == 9.0

    # No marks → ValueError
    try:
        calculate_gpa()
        assert False, "Should have raised ValueError"
    except ValueError:
        pass

    # Mark out of range
    try:
        calculate_gpa(105)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass

    # Negative scale
    try:
        calculate_gpa(80, scale=-1)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass


# ─────────────────────────────────────────────────────────────────
# 3. get_top_performers
# ─────────────────────────────────────────────────────────────────

def test_get_top_performers():
    students = _sample_students()

    # Top 1 overall — Priya has highest avg (91.33)
    top1 = get_top_performers(students, n=1)
    assert top1[0]["name"] == "Priya"

    # Top 1 by python — Divya scored 95
    top_py = get_top_performers(students, n=1, subject="python")
    assert top_py[0]["name"] == "Divya"

    # n larger than list — returns all
    all_top = get_top_performers(students, n=100)
    assert len(all_top) == len(students)

    # Empty list → empty list
    assert get_top_performers([]) == []

    # Invalid n
    try:
        get_top_performers(students, n=0)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass

    # Subject not in any student returns sorted by 0 safely
    result = get_top_performers(students, n=2, subject="nonexistent")
    assert len(result) == 2  # no crash, just all 0 scores


# ─────────────────────────────────────────────────────────────────
# 4. generate_report
# ─────────────────────────────────────────────────────────────────

def test_generate_report():
    s = create_student("Amit", "R001", math=85, python=92, ml=78)

    report = generate_report(s)
    assert "Amit" in report
    assert "R001" in report

    # verbose=True includes subject names
    verbose_report = generate_report(s, verbose=True)
    assert "Math" in verbose_report or "math" in verbose_report.lower()

    # include_grade=False hides grade
    no_grade = generate_report(s, include_grade=False)
    assert "Grade" not in no_grade

    # include_rank=False hides rank
    no_rank = generate_report(s, include_rank=False)
    assert "Rank" not in no_rank

    # Missing key → ValueError
    try:
        generate_report({"name": "X"})
        assert False, "Should have raised ValueError"
    except ValueError:
        pass


# ─────────────────────────────────────────────────────────────────
# 5. classify_students
# ─────────────────────────────────────────────────────────────────

def test_classify_students():
    students = _sample_students()
    result = classify_students(students)

    # All four grade keys always present
    assert set(result.keys()) == {"A", "B", "C", "D"}

    # Total count matches input
    total = sum(len(v) for v in result.values())
    assert total == len(students)

    # Karan (avg ~45) → D
    d_names = [s["name"] for s in result["D"]]
    assert "Karan" in d_names

    # Priya (avg ~91.33) → A
    a_names = [s["name"] for s in result["A"]]
    assert "Priya" in a_names

    # Empty list → all empty buckets
    empty = classify_students([])
    assert all(len(v) == 0 for v in empty.values())

    # No student falls in wrong bucket
    for grade, group in result.items():
        for student in group:
            avg = _average(student["marks"])
            if grade == "A":
                assert avg >= 80
            elif grade == "B":
                assert 65 <= avg < 80
            elif grade == "C":
                assert 50 <= avg < 65
            else:
                assert avg < 50


# ─────────────────────────────────────────────────────────────────
# RUNNER
# ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n🧪 Running test_analytics.py\n")
    run("create_student     (6 tests)", test_create_student)
    run("calculate_gpa      (8 tests)", test_calculate_gpa)
    run("get_top_performers (6 tests)", test_get_top_performers)
    run("generate_report    (5 tests)", test_generate_report)
    run("classify_students  (6 tests)", test_classify_students)
    print("\n✅ All tests passed!\n")

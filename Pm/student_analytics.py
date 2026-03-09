"""
Day 10 PM | Part A — Student Performance Analytics Module
Author: Day 10 PM Assignment
Date: 06/03/2026
"""

from collections import defaultdict


# ─────────────────────────────────────────────────────────────────
# GRADE BOUNDARY CONSTANTS
# ─────────────────────────────────────────────────────────────────
GRADE_BOUNDARIES = {
    "A": (80, 100),
    "B": (65, 79.99),
    "C": (50, 64.99),
    "D": (0,  49.99),
}


def _average(marks: dict) -> float:
    """Returns the mean of numeric values in a marks dict. Returns 0.0 if empty."""
    values = [v for v in marks.values() if isinstance(v, (int, float))]
    return round(sum(values) / len(values), 2) if values else 0.0


def _letter_grade(avg: float) -> str:
    """Maps a numeric average to a letter grade (A/B/C/D)."""
    for grade, (low, high) in GRADE_BOUNDARIES.items():
        if low <= avg <= high:
            return grade
    return "D"


# ─────────────────────────────────────────────────────────────────
# 1. create_student
# ─────────────────────────────────────────────────────────────────

def create_student(name: str, roll: str, attendance: float = 100.0, **marks) -> dict:
    """
    Creates and returns a student record dict.

    Args:
        name:       Full name of the student.
        roll:       Unique roll number (e.g. 'R001').
        attendance: Attendance percentage (0–100). Defaults to 100.0.
        **marks:    Keyword arguments for subject marks (e.g. math=85, python=92).

    Returns:
        A dict with keys: name, roll, marks, attendance.

    Raises:
        ValueError: If name or roll is empty, or if any mark is outside 0–100.

    Example:
        >>> create_student('Amit', 'R001', math=85, python=92, ml=78)
        {'name': 'Amit', 'roll': 'R001', 'marks': {'math': 85, 'python': 92, 'ml': 78}, 'attendance': 100.0}
    """
    if not name or not name.strip():
        raise ValueError("Student name cannot be empty.")
    if not roll or not roll.strip():
        raise ValueError("Roll number cannot be empty.")
    if not (0.0 <= attendance <= 100.0):
        raise ValueError(f"Attendance must be between 0 and 100, got {attendance}.")

    validated_marks = {}
    for subject, score in marks.items():
        if not isinstance(score, (int, float)):
            raise ValueError(f"Mark for '{subject}' must be numeric, got {type(score).__name__}.")
        if not (0 <= score <= 100):
            raise ValueError(f"Mark for '{subject}' must be 0–100, got {score}.")
        validated_marks[subject.lower()] = score

    return {
        "name":       name.strip(),
        "roll":       roll.strip(),
        "marks":      validated_marks,
        "attendance": round(attendance, 2),
    }


# ─────────────────────────────────────────────────────────────────
# 2. calculate_gpa
# ─────────────────────────────────────────────────────────────────

def calculate_gpa(*marks: float, scale: float = 10.0) -> float:
    """
    Calculates GPA from any number of marks, normalised to the given scale.

    Args:
        *marks: Variable number of numeric marks (each 0–100).
        scale:  The GPA scale to normalise to. Defaults to 10.0.

    Returns:
        GPA value rounded to 2 decimal places.

    Raises:
        ValueError: If no marks provided, any mark is outside 0–100, or scale <= 0.

    Example:
        >>> calculate_gpa(85, 92, 78)
        8.5
        >>> calculate_gpa(85, 92, 78, scale=4.0)
        3.4
    """
    if not marks:
        raise ValueError("At least one mark must be provided.")
    if scale <= 0:
        raise ValueError(f"Scale must be positive, got {scale}.")

    for m in marks:
        if not isinstance(m, (int, float)):
            raise ValueError(f"All marks must be numeric, got {type(m).__name__}.")
        if not (0 <= m <= 100):
            raise ValueError(f"Each mark must be 0–100, got {m}.")

    average = sum(marks) / len(marks)
    return round((average / 100) * scale, 2)


# ─────────────────────────────────────────────────────────────────
# 3. get_top_performers
# ─────────────────────────────────────────────────────────────────

def get_top_performers(
    students: list[dict],
    n: int = 5,
    subject: str = None,
) -> list[dict]:
    """
    Returns the top n students ranked by a subject or overall average.

    Args:
        students: List of student dicts (as produced by create_student).
        n:        Number of top students to return. Defaults to 5.
        subject:  If given, rank by this subject's mark; otherwise rank by average.

    Returns:
        List of up to n student dicts, sorted in descending order of score.

    Raises:
        ValueError: If n < 1.

    Example:
        >>> get_top_performers(students, n=1, subject='python')
        [{'name': 'Amit', ...}]
    """
    if not students:
        return []
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}.")

    subject = subject.lower() if subject else None

    def score_key(student: dict) -> float:
        marks = student.get("marks", {})
        if subject:
            return marks.get(subject, 0.0)
        return _average(marks)

    sorted_students = sorted(students, key=score_key, reverse=True)
    return sorted_students[:n]


# ─────────────────────────────────────────────────────────────────
# 4. generate_report
# ─────────────────────────────────────────────────────────────────

def generate_report(student: dict, **options) -> str:
    """
    Generates a formatted text report for a student.

    Args:
        student:          A student dict (as produced by create_student).
        **options:        Keyword options to customise the report:
            include_rank (bool):  Include a placeholder rank line. Default True.
            include_grade (bool): Include the letter grade. Default True.
            verbose (bool):       Include per-subject marks. Default False.

    Returns:
        A formatted multi-line report string.

    Raises:
        ValueError: If student dict is missing required keys.

    Example:
        >>> print(generate_report(student, verbose=True))
        ── Student Report ──────────────────
        Name       : Amit
        Roll       : R001
        Average    : 85.0
        Grade      : A
        Math       : 85
        Python     : 92
        ML         : 78
        Attendance : 100.0%
        ────────────────────────────────────
    """
    required_keys = {"name", "roll", "marks", "attendance"}
    missing = required_keys - student.keys()
    if missing:
        raise ValueError(f"Student dict is missing keys: {missing}")

    include_rank  = options.get("include_rank",  True)
    include_grade = options.get("include_grade", True)
    verbose       = options.get("verbose",       False)

    marks   = student.get("marks", {})
    avg     = _average(marks)
    grade   = _letter_grade(avg)
    divider = "─" * 38

    lines = [
        f"── Student Report {divider[:20]}",
        f"{'Name':<12}: {student['name']}",
        f"{'Roll':<12}: {student['roll']}",
        f"{'Average':<12}: {avg}",
    ]

    if include_grade:
        lines.append(f"{'Grade':<12}: {grade}")

    if include_rank:
        lines.append(f"{'Rank':<12}: (compute via get_top_performers)")

    if verbose:
        for subj, score in marks.items():
            lines.append(f"  {subj.capitalize():<10}: {score}")

    lines.append(f"{'Attendance':<12}: {student['attendance']}%")
    lines.append(divider)

    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────
# 5. classify_students
# ─────────────────────────────────────────────────────────────────

def classify_students(students: list[dict]) -> dict:
    """
    Classifies students into grade buckets A, B, C, D based on average marks.

    Args:
        students: List of student dicts.

    Returns:
        Dict with keys 'A', 'B', 'C', 'D', each mapping to a list of student dicts.

    Example:
        >>> classify_students(students)
        {'A': [{'name': 'Priya', ...}], 'B': [...], 'C': [...], 'D': [...]}
    """
    if not students:
        return {"A": [], "B": [], "C": [], "D": []}

    buckets: defaultdict[str, list] = defaultdict(list)

    for student in students:
        avg   = _average(student.get("marks", {}))
        grade = _letter_grade(avg)
        buckets[grade].append(student)

    # Ensure all grade keys are present even if empty
    return {g: buckets[g] for g in ("A", "B", "C", "D")}


# ─────────────────────────────────────────────────────────────────
# DEMO
# ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    students = [
        create_student("Amit",    "R001", math=85, python=92, ml=78),
        create_student("Priya",   "R002", math=95, python=88, ml=91),
        create_student("Ravi",    "R003", math=60, python=55, ml=62),
        create_student("Sneha",   "R004", math=72, python=80, ml=75),
        create_student("Karan",   "R005", math=45, python=50, ml=40),
        create_student("Divya",   "R006", math=88, python=95, ml=90),
        create_student("Arjun",   "R007", math=30, python=35, ml=28, attendance=55.0),
        create_student("Meera",   "R008", math=78, python=70, ml=82),
    ]

    print("── calculate_gpa(85, 92, 78) →", calculate_gpa(85, 92, 78))
    print("── calculate_gpa(85, 92, 78, scale=4.0) →", calculate_gpa(85, 92, 78, scale=4.0))

    print("\n── Top 3 Overall ──")
    for s in get_top_performers(students, n=3):
        print(f"  {s['name']}: avg={_average(s['marks'])}")

    print("\n── Top 2 by Python ──")
    for s in get_top_performers(students, n=2, subject="python"):
        print(f"  {s['name']}: python={s['marks'].get('python')}")

    print("\n── Report (verbose) ──")
    print(generate_report(students[0], verbose=True))

    print("\n── classify_students ──")
    classified = classify_students(students)
    for grade, group in classified.items():
        print(f"  {grade}: {[s['name'] for s in group]}")

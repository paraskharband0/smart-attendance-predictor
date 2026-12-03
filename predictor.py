"""
predictor.py
------------
Core Attendance Prediction & Simulation Engine.
Author: Paras (Enrollment No: S26CSEU2330)
Team: Smart Attendance Predictor - B.Tech CSE (1st Year)

This module contains pure Python mathematical functions to:
1. Calculate current attendance percentage.
2. Predict how many upcoming classes a student can safely skip (bunk)
   while staying above the required threshold (default: 75%).
3. Predict how many consecutive classes a student must attend to recover
   from an attendance shortage.
4. Classify risk level (SAFE, BORDERLINE, SHORTAGE).
5. Run "What-If" attendance simulations.
"""

import math
from typing import Any, Dict, List


DEFAULT_TARGET = 75.0


def clamp_target(target: float) -> float:
    """Keep target percentage within a valid practical range (1% to 99%)."""
    try:
        value = float(target)
    except (TypeError, ValueError):
        return DEFAULT_TARGET
    return max(1.0, min(99.0, round(value, 2)))


def calculate_percentage(attended: int, total: int) -> float:
    """Return attendance percentage rounded to 2 decimal places."""
    if total <= 0:
        return 0.0
    return round((attended / total) * 100.0, 2)


def analyze_subject(attended: int, total: int, target: float = DEFAULT_TARGET) -> Dict[str, Any]:
    """
    Analyze a single subject's attendance and predict safe bunks or recovery classes.

    Formulas:
    - Safe Bunks (when current >= target):
        floor((100 * attended - target * total) / target)
    - Classes Needed (when current < target):
        ceil((target * total - 100 * attended) / (100 - target))
    """
    target = clamp_target(target)
    attended = max(0, int(attended))
    total = max(attended, int(total))

    if total == 0:
        return {
            "attended": 0,
            "total": 0,
            "missed": 0,
            "target": target,
            "percentage": 0.0,
            "status": "NO_DATA",
            "status_label": "No Classes Yet",
            "can_skip": 0,
            "must_attend": 0,
            "recommendation": "Mark your first Present or Absent class to start predicting.",
        }

    percentage = calculate_percentage(attended, total)
    missed = total - attended

    if (attended * 100.0) >= (target * total) - 1e-9:
        # Student meets or exceeds target attendance
        raw_skip = ((100.0 * attended) - (target * total)) / target
        can_skip = max(0, math.floor(raw_skip + 1e-9))
        must_attend = 0

        if percentage >= target + 5.0:
            status = "SAFE"
            status_label = "Safe Zone"
        else:
            status = "BORDERLINE"
            status_label = "Borderline"

        if can_skip == 0:
            recommendation = (
                f"Right on the edge! Attend the next class to stay at or above {target:g}%."
            )
        elif can_skip == 1:
            recommendation = (
                f"You can safely skip 1 upcoming class and still stay above {target:g}%."
            )
        else:
            recommendation = (
                f"You can safely skip up to {can_skip} upcoming classes and stay above {target:g}%."
            )
    else:
        # Student is below target attendance
        raw_needed = ((target * total) - (100.0 * attended)) / (100.0 - target)
        must_attend = max(1, math.ceil(raw_needed - 1e-9))
        can_skip = 0
        status = "SHORTAGE"
        status_label = "Shortage Risk"

        if must_attend == 1:
            recommendation = (
                f"Attend the next 1 class in a row to reach {target:g}%."
            )
        else:
            recommendation = (
                f"Attend the next {must_attend} consecutive classes to reach {target:g}%."
            )

    return {
        "attended": attended,
        "total": total,
        "missed": missed,
        "target": target,
        "percentage": percentage,
        "status": status,
        "status_label": status_label,
        "can_skip": can_skip,
        "must_attend": must_attend,
        "recommendation": recommendation,
    }


def simulate_future(
    attended: int,
    total: int,
    add_attend: int,
    add_miss: int,
    target: float = DEFAULT_TARGET,
) -> Dict[str, Any]:
    """
    Simulate what happens to attendance if the student attends `add_attend`
    and misses `add_miss` future classes.
    """
    add_attend = max(0, int(add_attend))
    add_miss = max(0, int(add_miss))

    current = analyze_subject(attended, total, target)
    new_attended = current["attended"] + add_attend
    new_total = current["total"] + add_attend + add_miss
    projected = analyze_subject(new_attended, new_total, target)

    delta = round(projected["percentage"] - current["percentage"], 2)
    return {
        "current": current,
        "projected": projected,
        "add_attend": add_attend,
        "add_miss": add_miss,
        "delta": delta,
    }


def compute_overall_summary(subjects: List[Dict[str, Any]], target: float = DEFAULT_TARGET) -> Dict[str, Any]:
    """Aggregate attendance stats across all subjects."""
    total_attended = sum(int(s.get("attended", 0)) for s in subjects)
    total_classes = sum(int(s.get("total", 0)) for s in subjects)

    overall = analyze_subject(total_attended, total_classes, target)
    safe_count = 0
    borderline_count = 0
    shortage_count = 0

    for subj in subjects:
        analysis = analyze_subject(subj.get("attended", 0), subj.get("total", 0), target)
        if analysis["status"] == "SAFE":
            safe_count += 1
        elif analysis["status"] == "BORDERLINE":
            borderline_count += 1
        elif analysis["status"] == "SHORTAGE":
            shortage_count += 1

    overall.update(
        {
            "subject_count": len(subjects),
            "safe_count": safe_count,
            "borderline_count": borderline_count,
            "shortage_count": shortage_count,
        }
    )
    return overall

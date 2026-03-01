"""
Performance metrics for the Data Cleaning & Validation Agent.

Scoring formula:
  Final Score = (Accuracy × 0.35 + Plan Quality × 0.30 + Code Usability × 0.20 + Clarity × 0.15) × 1000
  Scale: 1–10,000 (inputs 1–10 per metric)
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class AgentScores:
    """Scores for each metric (1–10 scale)."""

    issue_detection_accuracy: float  # 35%
    cleaning_plan_quality: float  # 30%
    code_usability: float  # 20%
    report_clarity: float  # 15%

    def validate(self) -> None:
        for name, val in [
            ("issue_detection_accuracy", self.issue_detection_accuracy),
            ("cleaning_plan_quality", self.cleaning_plan_quality),
            ("code_usability", self.code_usability),
            ("report_clarity", self.report_clarity),
        ]:
            if not (0 <= val <= 10):
                raise ValueError(f"{name} must be in [0, 10], got {val}")

    def final_score(self) -> float:
        """Compute final score on 1–10,000 scale."""
        self.validate()
        raw = (
            self.issue_detection_accuracy * 0.35
            + self.cleaning_plan_quality * 0.30
            + self.code_usability * 0.20
            + self.report_clarity * 0.15
        )
        return round(raw * 1000, 2)


def evaluate_agent_output(
    accuracy: float,
    plan_quality: float,
    code_usability: float,
    clarity: float,
) -> dict[str, float]:
    """
    Evaluate agent output and return per-metric and final scores.

    Args:
        accuracy: Issue Detection Accuracy (1–10)
        plan_quality: Cleaning Plan Quality (1–10)
        code_usability: Code Usability (1–10)
        clarity: Report Clarity (1–10)

    Returns:
        Dict with per-metric weights and final_score (1–10,000)
    """
    scores = AgentScores(
        issue_detection_accuracy=accuracy,
        cleaning_plan_quality=plan_quality,
        code_usability=code_usability,
        report_clarity=clarity,
    )
    return {
        "issue_detection_accuracy": scores.issue_detection_accuracy,
        "cleaning_plan_quality": scores.cleaning_plan_quality,
        "code_usability": scores.code_usability,
        "report_clarity": scores.report_clarity,
        "final_score": scores.final_score(),
    }


def example_evaluations() -> None:
    """Run example evaluations and print results."""
    cases = [
        ("Strong agent", AgentScores(9.0, 8.5, 8.8, 8.2)),
        ("Weak agent", AgentScores(4.0, 5.0, 4.5, 5.0)),
        ("Perfect", AgentScores(10.0, 10.0, 10.0, 10.0)),
    ]
    print("Example Evaluations (1–10,000 scale)\n" + "=" * 40)
    for label, s in cases:
        fs = s.final_score()
        print(f"{label}: {fs}")


if __name__ == "__main__":
    example_evaluations()
    print()
    result = evaluate_agent_output(
        accuracy=8.5,
        plan_quality=9.0,
        code_usability=8.8,
        clarity=8.2,
    )
    print("Detailed evaluation:", result)

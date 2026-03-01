"""Backward-compatible entry point; delegates to evaluation.metrics."""

from evaluation.metrics import AgentScores, evaluate_agent_output


def calculate_score(accuracy, quality, code, clarity):
    s = AgentScores(
        issue_detection_accuracy=accuracy,
        cleaning_plan_quality=quality,
        code_usability=code,
        report_clarity=clarity,
    )
    return s.final_score()


if __name__ == "__main__":
    score = calculate_score(
        accuracy=8.5,
        quality=9.0,
        code=8.8,
        clarity=8.2,
    )
    print(f"Final Data Quality Score: {score} / 10,000")
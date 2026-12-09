"""Print the frozen Phase XXII aggregate comparison for dashboard consumers."""

import json

from phase22_benchmark import TARGETS, evaluate, load


def benchmark_summary(rows):
    """Keep every registered session visible while projecting aggregate errors only."""
    result = evaluate(rows)
    return {
        "schema": "oracle-phase22-dashboard-v1",
        "evidence_grade": result["status"],
        "target_dates": list(TARGETS),
        "scored_dates": result["scored_dates"],
        "missing_dates": result["missing_dates"],
        "policies": result["summary"],
        "error_unit": "index points",
        "forecast_issue_time_authenticated": False,
        "execution_authorized": False,
    }


if __name__ == "__main__":
    print(json.dumps(benchmark_summary(load()), indent=2, sort_keys=True, allow_nan=False))

"""Regression validator — fit pricing models on historical data, report R², MAPE, confidence intervals."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_percentage_error, r2_score

from src.shared.interfaces import ValidationEngine

# Default thresholds
R2_PASS = 0.80
R2_CONDITIONAL = 0.70
MAPE_PASS = 0.10
MAPE_CONDITIONAL = 0.15


class RegressionValidator(ValidationEngine):
    """Validate pricing proposals against historical price-factor data."""

    def validate(
        self,
        proposal: dict[str, Any],
        market_context: dict[str, Any],
        historical_data: Any = None,
    ) -> dict[str, Any]:
        """Run regression-based validation on every segment in the proposal.

        *historical_data* should be a dict mapping segment_id to
        {"X": 2-D list/array of features, "y": 1-D list/array of prices}.
        If None, returns a placeholder report indicating no historical data.
        """
        segment_proposals = proposal.get("segment_proposals", {})
        segment_results: dict[str, dict] = {}
        failed_metrics: list[dict] = []
        overall_verdict = "pass"

        for seg_id, seg_data in segment_proposals.items():
            proposed_price = seg_data.get("recommended_price", 0)

            if historical_data is None or seg_id not in historical_data:
                segment_results[seg_id] = {
                    "proposed_price": proposed_price,
                    "predicted_price": 0,
                    "verdict": "conditional_pass",
                    "metrics": None,
                    "sensitivity": {},
                    "outliers_detected": [],
                    "note": "No historical data available; skipping regression.",
                }
                overall_verdict = _downgrade(overall_verdict, "conditional_pass")
                continue

            hist = historical_data[seg_id]
            X = np.array(hist["X"])
            y = np.array(hist["y"])

            model = LinearRegression()
            model.fit(X, y)
            y_pred = model.predict(X)

            r2 = float(r2_score(y, y_pred))
            mape = float(mean_absolute_percentage_error(y, y_pred))
            residuals = y - y_pred
            std_err = float(np.std(residuals))

            # Predict for the current context (use last row as proxy)
            predicted = float(model.predict(X[-1:].reshape(1, -1))[0])
            ci_lower = round(predicted - 1.96 * std_err, 2)
            ci_upper = round(predicted + 1.96 * std_err, 2)
            within_ci = ci_lower <= proposed_price <= ci_upper

            # Verdict for this segment
            seg_verdict = "pass"
            if r2 < R2_CONDITIONAL or mape > MAPE_CONDITIONAL or not within_ci:
                seg_verdict = "fail"
            elif r2 < R2_PASS or mape > MAPE_PASS:
                seg_verdict = "conditional_pass"

            if seg_verdict == "fail":
                if r2 < R2_CONDITIONAL:
                    failed_metrics.append({"metric": "r_squared", "threshold": R2_CONDITIONAL, "actual": round(r2, 4), "segment": seg_id})
                if mape > MAPE_CONDITIONAL:
                    failed_metrics.append({"metric": "mape", "threshold": MAPE_CONDITIONAL, "actual": round(mape, 4), "segment": seg_id})
                if not within_ci:
                    failed_metrics.append({"metric": "within_ci", "threshold": 1, "actual": 0, "segment": seg_id})

            overall_verdict = _downgrade(overall_verdict, seg_verdict)

            segment_results[seg_id] = {
                "proposed_price": proposed_price,
                "predicted_price": round(predicted, 2),
                "verdict": seg_verdict,
                "metrics": {
                    "r_squared": round(r2, 4),
                    "mape": round(mape, 4),
                    "residual_std_error": round(std_err, 2),
                    "confidence_interval_95": {"lower": ci_lower, "upper": ci_upper},
                    "within_confidence_interval": within_ci,
                },
                "sensitivity": {},
                "outliers_detected": [],
            }

        return {
            "overall_verdict": overall_verdict,
            "segment_results": segment_results,
            "failed_metrics": failed_metrics,
        }


def _downgrade(current: str, new: str) -> str:
    order = {"pass": 0, "conditional_pass": 1, "fail": 2}
    return new if order.get(new, 0) > order.get(current, 0) else current

import numpy as np
from sklearn.linear_model import LogisticRegression

class Predictor:
    """Simple risk predictor using LogisticRegression.
    It classifies students into four risk categories based on marks and attendance.
    If the model cannot be trained (e.g., no data), it falls back to rule‑based logic.
    """

    # Pre‑trained model placeholder – will be lazily initialized
    _model = None

    @classmethod
    def _train_model(cls):
        """Train a tiny LogisticRegression on synthetic data.
        In a production system you would train on historical records.
        Here we generate a minimal dataset to keep the model functional.
        """
        # synthetic training data: marks, attendance => risk (0=low,1=medium,2=high,3=critical)
        X = np.array([
            [90, 95],  # High performer
            [75, 80],  # Steady
            [55, 60],  # Needs attention
            [30, 40],  # At risk
        ])
        y = np.array([0, 1, 2, 3])
        model = LogisticRegression(multi_class='multinomial', max_iter=200)
        model.fit(X, y)
        cls._model = model

    @classmethod
    def predict_risk(cls, marks: float | None, attendance_pct: float | None) -> str:
        """Return a human‑readable risk label.
        If the model is ready, use it; otherwise fall back to deterministic thresholds.
        """
        # Guard against missing values
        if marks is None or attendance_pct is None:
            return "Insufficient Data"

        # Ensure model is trained
        if cls._model is None:
            try:
                cls._train_model()
            except Exception:
                # Training failed – fall back
                pass

        if cls._model is not None:
            try:
                prob = cls._model.predict_proba([[marks, attendance_pct]])[0]
                pred = prob.argmax()
                # Map numeric class to label
                mapping = {0: "High Performer (Grade A Expected)",
                           1: "Steady Performer (Grade B Expected)",
                           2: "Needs Attention (Grade C Expected)",
                           3: "At Risk (Failing)"}
                return mapping.get(pred, "Insufficient Data")
            except Exception:
                # If prediction fails, fall back
                pass

        # Rule‑based fallback (same thresholds used previously)
        score = (marks * 0.6) + (attendance_pct * 0.4)
        if score >= 85:
            return "High Performer (Grade A Expected)"
        elif score >= 65:
            return "Steady Performer (Grade B Expected)"
        elif score >= 40:
            return "Needs Attention (Grade C Expected)"
        else:
            return "At Risk (Failing)"

# Global instance for easy import
predictor = Predictor()

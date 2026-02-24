import os
from pathlib import Path

import numpy as np
import pandas as pd


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_CSV = DATA_DIR / "students_sample.csv"


def generate_synthetic_dataset(n_samples: int = 1000, random_state: int = 42) -> pd.DataFrame:
    """
    Generate a synthetic dataset of student records with engineered relationships
    between features and dropout risk.
    """
    rng = np.random.default_rng(random_state)

    # Core features (scaled to intuitive ranges)
    attendance = rng.normal(loc=0.85, scale=0.12, size=n_samples).clip(0.0, 1.0)
    grades = rng.normal(loc=0.75, scale=0.15, size=n_samples).clip(0.0, 1.0)
    assignment_submission_rate = rng.normal(loc=0.8, scale=0.18, size=n_samples).clip(0.0, 1.0)
    engagement = rng.normal(loc=0.7, scale=0.2, size=n_samples).clip(0.0, 1.0)

    # Socio-economic indicator: 0 (low) to 1 (high) – here we invert risk
    # by making lower socio_econ correlate with higher dropout.
    socio_econ = rng.beta(a=2.0, b=2.0, size=n_samples)

    # Linear risk signal with noise; negative contributions reduce risk.
    # Coefficients are chosen to emphasize attendance and assignments.
    base_risk = (
        1.6 * (1 - attendance)
        + 1.2 * (1 - grades)
        + 1.4 * (1 - assignment_submission_rate)
        + 0.8 * (1 - engagement)
        + 0.8 * (1 - socio_econ)
    )
    noise = rng.normal(loc=0.0, scale=0.3, size=n_samples)
    risk_score_continuous = base_risk + noise

    # Convert continuous risk into three classes.
    # We use quantiles to roughly balance the classes.
    low_threshold = np.quantile(risk_score_continuous, 0.4)
    high_threshold = np.quantile(risk_score_continuous, 0.75)

    labels = np.where(
        risk_score_continuous <= low_threshold,
        "LOW",
        np.where(risk_score_continuous >= high_threshold, "HIGH", "MEDIUM"),
    )

    df = pd.DataFrame(
        {
            "attendance": attendance,
            "grades": grades,
            "assignment_submission_rate": assignment_submission_rate,
            "engagement": engagement,
            "socio_econ": socio_econ,
            "dropout_risk": labels,
        }
    )

    return df


def main() -> None:
    """Generate and save the synthetic dataset to the data directory."""
    df = generate_synthetic_dataset()
    df.to_csv(OUTPUT_CSV, index=False)
    print(f"Synthetic dataset written to: {OUTPUT_CSV}")


if __name__ == "__main__":
    main()


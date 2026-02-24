from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
import tensorflow as tf
from tensorflow.keras import layers, models

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
ARTIFACT_DIR = Path(__file__).resolve().parents[0] / "artifacts"
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

CSV_PATH = DATA_DIR / "students_sample.csv"
MODEL_PATH = ARTIFACT_DIR / "dropout_model.h5"
SCALER_PATH = ARTIFACT_DIR / "scaler.npy"
LABEL_ENCODER_PATH = ARTIFACT_DIR / "label_encoder.npy"
METADATA_PATH = ARTIFACT_DIR / "metadata.json"


FEATURE_COLUMNS = [
    "attendance",
    "grades",
    "assignment_submission_rate",
    "engagement",
    "socio_econ",
]
TARGET_COLUMN = "dropout_risk"


def load_data(csv_path: Path) -> Tuple[np.ndarray, np.ndarray]:
    """Load dataset from CSV and return features and encoded labels."""
    df = pd.read_csv(csv_path)
    X = df[FEATURE_COLUMNS].values.astype("float32")

    label_encoder = LabelEncoder()
    y = label_encoder.fit_transform(df[TARGET_COLUMN].values)

    # Persist label encoder classes for later inference.
    np.save(LABEL_ENCODER_PATH, label_encoder.classes_)

    return X, y


def create_scaler(X: np.ndarray) -> StandardScaler:
    """Fit a StandardScaler on features and persist it."""
    scaler = StandardScaler()
    scaler.fit(X)

    # Save scaler parameters to disk.
    np.save(SCALER_PATH, {"mean_": scaler.mean_, "scale_": scaler.scale_})
    return scaler


def build_model(input_dim: int, num_classes: int) -> tf.keras.Model:
    """
    Build a simple feedforward neural network for multiclass classification.

    This model is intentionally compact for local experimentation but can be
    extended with more layers and regularization for production-scale use.
    """
    model = models.Sequential(
        [
            layers.Input(shape=(input_dim,)),
            layers.Dense(32, activation="relu"),
            layers.Dropout(0.2),
            layers.Dense(16, activation="relu"),
            layers.Dense(num_classes, activation="softmax"),
        ]
    )

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def train(initial_epochs: int = 30, validation_split: float = 0.2) -> Dict:
    """
    Train the model from scratch on the synthetic dataset and persist all artifacts.
    Returns a dict of training metrics for logging.
    """
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Dataset CSV not found at {CSV_PATH}. Run data_generation first.")

    X, y = load_data(CSV_PATH)
    scaler = create_scaler(X)
    X_scaled = scaler.transform(X)

    X_train, X_val, y_train, y_val = train_test_split(
        X_scaled, y, test_size=validation_split, random_state=42, stratify=y
        )

    num_classes = len(np.unique(y))
    model = build_model(input_dim=X_train.shape[1], num_classes=num_classes)

    history = model.fit(
        X_train,
        y_train,
        epochs=initial_epochs,
        batch_size=32,
        validation_data=(X_val, y_val),
        verbose=1,
    )

    # Evaluate on validation set for summary metrics.
    val_loss, val_accuracy = model.evaluate(X_val, y_val, verbose=0)

    # Persist model to disk.
    model.save(MODEL_PATH)

    # Store metadata that will be used by the API for explainability and I/O.
    metadata = {
        "feature_columns": FEATURE_COLUMNS,
        "target_column": TARGET_COLUMN,
        "classes": list(np.load(LABEL_ENCODER_PATH, allow_pickle=True)),
        "val_loss": float(val_loss),
        "val_accuracy": float(val_accuracy),
        "epochs": int(initial_epochs),
    }
    with METADATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print(f"Model saved to: {MODEL_PATH}")
    print(f"Scaler saved to: {SCALER_PATH}")
    print(f"Label encoder saved to: {LABEL_ENCODER_PATH}")
    print(f"Metadata saved to: {METADATA_PATH}")

    return {
        "val_loss": val_loss,
        "val_accuracy": val_accuracy,
        "history": {k: [float(x) for x in v] for k, v in history.history.items()},
    }


if __name__ == "__main__":
    metrics = train()
    print("Training completed.")
    print(metrics)


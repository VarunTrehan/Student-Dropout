from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import tensorflow as tf

from ..core.config import settings


class DropoutModelService:
    """
    Encapsulates model loading, prediction, simple explainability, and
    continuous learning capabilities.
    """

    def __init__(self) -> None:
        self.model_dir = Path(settings.model_dir)
        self.model_path = self.model_dir / "dropout_model.h5"
        self.scaler_path = self.model_dir / "scaler.npy"
        self.label_encoder_path = self.model_dir / "label_encoder.npy"
        self.metadata_path = self.model_dir / "metadata.json"

        self.model: tf.keras.Model | None = None
        self.scaler_mean: np.ndarray | None = None
        self.scaler_scale: np.ndarray | None = None
        self.classes_: np.ndarray | None = None
        self.feature_columns: List[str] = []

        self._load_artifacts()

    def _load_artifacts(self) -> None:
        if not self.model_path.exists():
            raise RuntimeError(
                f"Model file not found at {self.model_path}. Train the model before starting the API."
            )
        if not self.scaler_path.exists():
            raise RuntimeError(f"Scaler file not found at {self.scaler_path}.")
        if not self.label_encoder_path.exists():
            raise RuntimeError(f"Label encoder file not found at {self.label_encoder_path}.")
        if not self.metadata_path.exists():
            raise RuntimeError(f"Metadata file not found at {self.metadata_path}.")

        self.model = tf.keras.models.load_model(self.model_path)

        scaler_data = np.load(self.scaler_path, allow_pickle=True).item()
        self.scaler_mean = scaler_data["mean_"]
        self.scaler_scale = scaler_data["scale_"]

        self.classes_ = np.load(self.label_encoder_path, allow_pickle=True)

        with self.metadata_path.open("r", encoding="utf-8") as f:
            metadata = json.load(f)
        self.feature_columns = metadata["feature_columns"]

    def _scale(self, X: np.ndarray) -> np.ndarray:
        if self.scaler_mean is None or self.scaler_scale is None:
            raise RuntimeError("Scaler parameters are not loaded.")
        return (X - self.scaler_mean) / self.scaler_scale

    def predict_single(self, features: Dict[str, float]) -> Tuple[str, float, Dict[str, float]]:
        """
        Perform a single prediction and return:
        - predicted class label
        - associated probability
        - simple per-feature contribution scores (sum to ~1.0)
        """
        if self.model is None or self.classes_ is None:
            raise RuntimeError("Model artifacts are not loaded.")

        x_vec = np.array([[features[col] for col in self.feature_columns]], dtype="float32")
        x_scaled = self._scale(x_vec)

        probs = self.model.predict(x_scaled, verbose=0)[0]
        top_idx = int(np.argmax(probs))
        top_class = str(self.classes_[top_idx])
        top_prob = float(probs[top_idx])

        # Simple explainability: use absolute first-layer weights for the predicted class
        # multiplied by the scaled input as importance proxy.
        first_layer = self.model.layers[0]
        if not isinstance(first_layer, tf.keras.layers.Dense):
            contrib = {col: 0.0 for col in self.feature_columns}
        else:
            weights, _bias = first_layer.get_weights()
            # Aggregate weights that flow into the top class through subsequent layers
            # by using L2 norm per input feature as a rough importance proxy.
            # For simplicity, we just use absolute weights from the first layer.
            w_abs = np.abs(weights).mean(axis=1)
            raw_contrib = np.abs(x_scaled[0]) * w_abs
            if raw_contrib.sum() > 0:
                norm_contrib = raw_contrib / raw_contrib.sum()
            else:
                norm_contrib = np.zeros_like(raw_contrib)
            contrib = {
                col: float(val)
                for col, val in zip(self.feature_columns, norm_contrib.tolist())
            }

        return top_class, top_prob, contrib

    def continue_training(self, csv_path: Path, epochs: int = 5, batch_size: int = 32) -> Dict:
        """
        Continue training the existing model with new data provided in a CSV file.
        The CSV must contain the same feature columns and target column as the original dataset.
        """
        if self.model is None or self.classes_ is None:
            raise RuntimeError("Model artifacts are not loaded.")
        if not csv_path.exists():
            raise FileNotFoundError(f"Provided training CSV not found at {csv_path}")

        df = pd.read_csv(csv_path)
        for col in self.feature_columns + ["dropout_risk"]:
            if col not in df.columns:
                raise ValueError(f"Column '{col}' missing from training CSV.")

        X_new = df[self.feature_columns].values.astype("float32")
        y_labels = df["dropout_risk"].values

        # Map labels into existing classes; unknown labels will raise.
        label_to_index = {cls: idx for idx, cls in enumerate(self.classes_)}
        try:
            y_new = np.array([label_to_index[label] for label in y_labels], dtype="int64")
        except KeyError as exc:
            raise ValueError(f"Unknown label in new dataset: {exc}") from exc

        X_new_scaled = self._scale(X_new)

        history = self.model.fit(
            X_new_scaled,
            y_new,
            epochs=epochs,
            batch_size=batch_size,
            verbose=1,
            validation_split=0.2,
        )

        # Save updated model weights.
        self.model.save(self.model_path)

        metrics = {
            "epochs": epochs,
            "history": {k: [float(x) for x in v] for k, v in history.history.items()},
        }
        return metrics


model_service = DropoutModelService()



import os
import numpy as np
import tensorflow as tf

class SignPredictor:

    def __init__(self, project_dir):

        model_path = os.path.join(
            project_dir,
            "models",
            "signbridge_phase3_best.keras"
        )

        classes_path = os.path.join(
            project_dir,
            "models",
            "phase3_label_classes.npy"
        )

        normalization_path = os.path.join(
            project_dir,
            "models",
            "phase3_normalization.npz"
        )

        if not os.path.exists(model_path):
            raise FileNotFoundError(model_path)

        if not os.path.exists(classes_path):
            raise FileNotFoundError(classes_path)

        if not os.path.exists(normalization_path):
            raise FileNotFoundError(normalization_path)

        self.model = tf.keras.models.load_model(model_path)

        self.classes = np.load(
            classes_path,
            allow_pickle=True
        )

        normalization = np.load(normalization_path)

        self.mean = np.asarray(
            normalization["mean"],
            dtype=np.float32
        ).reshape(-1)

        self.std = np.asarray(
            normalization["std"],
            dtype=np.float32
        ).reshape(-1)

        if self.model.input_shape[-2:] != (30, 126):
            raise ValueError("Model input shape mismatch.")

        if len(self.classes) != self.model.output_shape[-1]:
            raise ValueError("Model and class count mismatch.")

        if self.mean.shape != (126,) or self.std.shape != (126,):
            raise ValueError("Normalization shape mismatch.")

        self.std = np.where(
            self.std < 1e-7,
            1.0,
            self.std
        )

    def predict(self, features):

        features = np.asarray(
            features,
            dtype=np.float32
        )

        features = np.squeeze(features)

        if features.shape != (30, 126):
            raise ValueError(
                f"Expected (30,126), received {features.shape}"
            )

        if not np.isfinite(features).all():
            raise ValueError("Features contain invalid values.")

        normalized = (features - self.mean) / self.std

        normalized = normalized.reshape(1, 30, 126)

        probabilities = self.model.predict(
            normalized,
            verbose=0
        )[0]

        predicted_index = int(np.argmax(probabilities))

        return {
            "predicted_sign": str(self.classes[predicted_index]),
            "confidence": float(probabilities[predicted_index]),
            "probabilities": probabilities
        }
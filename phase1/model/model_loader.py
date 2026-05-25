# Pluggable model loader so the rest of the app stays backend-agnostic
import json
import numpy as np
import tensorflow as tf


class KerasLandmarkModel:
    def __init__(self, model_path: str, label_map_path: str):
        self.model = tf.keras.models.load_model(model_path)
        with open(label_map_path) as f:
            label_map = json.load(f)
        self.id_to_label = {v: k for k, v in label_map.items()}

    # Predict from a 63-d feature vector; returns (top_label, confidence, top_k list)
    def predict(self, feature_vector, top_k=5):
        x = np.expand_dims(feature_vector, axis=0).astype(np.float32)
        probs = self.model.predict(x, verbose=0)[0]
        order = np.argsort(probs)[::-1]
        top_label = self.id_to_label[int(order[0])]
        confidence = float(probs[order[0]])
        topk = [(self.id_to_label[int(i)], float(probs[i])) for i in order[:top_k]]
        return top_label, confidence, topk


def load_model(backend: str = "keras", **kwargs):
    backend = backend.lower()
    if backend == "keras":
        return KerasLandmarkModel(**kwargs)
    raise ValueError(f"Unknown model backend: {backend}")
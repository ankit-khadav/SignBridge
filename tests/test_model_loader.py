# Verify the loader produces correct predictions on a few processed samples
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import json
import numpy as np
from phase1.model.model_loader import load_model
from utils import config


def main():
    model = load_model(
        backend=config.MODEL_BACKEND,
        model_path=config.MODEL_PATH,
        label_map_path=config.LABEL_MAP_PATH,
    )

    data = np.load("datasets/processed/asl_landmarks.npz")
    with open("datasets/processed/label_map.json") as f:
        raw_map = {v: k for k, v in json.load(f).items()}

    rng = np.random.default_rng(42)
    idx = rng.choice(len(data["features"]), size=10, replace=False)

    correct, evaluated = 0, 0
    for i in idx:
        true_name = raw_map[int(data["labels"][i])]
        if true_name == "nothing":
            continue
        label, conf, top5 = model.predict(data["features"][i])
        hit = "✓" if true_name == label else "✗"
        correct += int(true_name == label)
        evaluated += 1
        print(f"{hit} true={true_name:6s}  pred={label:6s}  conf={conf:.3f}  "
              f"top5={[t[0] for t in top5]}")
    print(f"\nQuick accuracy: {correct}/{evaluated}")
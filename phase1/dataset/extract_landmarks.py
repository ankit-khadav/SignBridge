# Extract MediaPipe hand landmarks from ASL Alphabet dataset
import sys
from pathlib import Path
import json
import argparse

sys.path.append(str(Path(__file__).resolve().parents[2]))

import cv2
import numpy as np
from tqdm import tqdm
from phase1.landmarks.hand_landmarker import HandLandmarker


def extract(dataset_dir: Path, output_dir: Path, per_class_limit=None):
    landmarker = HandLandmarker(max_hands=1, detection_confidence=0.5)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Build a sorted label map so class indices are reproducible
    class_names = sorted([d.name for d in dataset_dir.iterdir() if d.is_dir()])
    label_map = {name: idx for idx, name in enumerate(class_names)}

    features, labels = [], []
    summary = {}

    for class_name in class_names:
        class_dir = dataset_dir / class_name
        images = sorted(list(class_dir.glob("*.jpg")) + list(class_dir.glob("*.png")))
        if per_class_limit:
            images = images[:per_class_limit]

        ok, miss = 0, 0
        for img_path in tqdm(images, desc=f"{class_name:8s}"):
            img = cv2.imread(str(img_path))
            if img is None:
                miss += 1
                continue
            results = landmarker.process(img)
            if not results.multi_hand_landmarks:
                miss += 1
                continue
            vec = HandLandmarker.to_feature_vector(results.multi_hand_landmarks[0])
            features.append(vec)
            labels.append(label_map[class_name])
            ok += 1
        summary[class_name] = {"ok": ok, "skipped": miss}

    # Save outputs
    features = np.array(features, dtype=np.float32)
    labels = np.array(labels, dtype=np.int64)
    np.savez(output_dir / "asl_landmarks.npz", features=features, labels=labels)
    with open(output_dir / "label_map.json", "w") as f:
        json.dump(label_map, f, indent=2)
    with open(output_dir / "extraction_summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    landmarker.close()

    # Print summary
    print(f"\nSaved {features.shape[0]} samples of dim {features.shape[1]} "
          f"to {output_dir / 'asl_landmarks.npz'}")
    print("Per-class detection rate:")
    for k, v in summary.items():
        total = v["ok"] + v["skipped"]
        rate = (v["ok"] / total * 100) if total else 0
        print(f"  {k:8s} ok={v['ok']:5d}  skipped={v['skipped']:5d}  ({rate:.1f}%)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="datasets/asl_alphabet/asl_alphabet_train")
    parser.add_argument("--out", default="datasets/processed")
    parser.add_argument("--limit", type=int, default=None,
                        help="Per-class image limit (use small number for quick test)")
    args = parser.parse_args()
    extract(Path(args.dataset), Path(args.out), args.limit)
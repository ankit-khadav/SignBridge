import sys
import json
from pathlib import Path

import cv2
import mediapipe as mp

ROOT = Path(__file__).resolve().parent.parent
BANK_DIR = ROOT / "phase2" / "signs" / "image_bank"
SOURCE_DIR = ROOT / "datasets" / "asl_alphabet" / "asl_alphabet_train"
OUTPUT = ROOT / "frontend" / "public" / "hand_poses.json"
MAX_FALLBACK = 200
OUT_SIZE = 400


def detect_pose(img, hands):
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)
    if not result.multi_hand_landmarks:
        return None
    hand = result.multi_hand_landmarks[0]
    return [[float(lm.x), float(lm.y), float(lm.z)] for lm in hand.landmark]


def extract_for_token(token, hands):
    bank_path = BANK_DIR / f"{token}.jpg"

    # 1. Try the current image_bank image
    if bank_path.exists():
        img = cv2.imread(str(bank_path))
        if img is not None:
            pose = detect_pose(img, hands)
            if pose is not None:
                return pose, "bank"

    # 2. Fall back to scanning the source dataset folder
    src_folder = SOURCE_DIR / token
    if src_folder.exists():
        files = sorted([p for p in src_folder.iterdir()
                        if p.suffix.lower() in (".jpg", ".jpeg", ".png")])[:MAX_FALLBACK]
        for f in files:
            img = cv2.imread(str(f))
            if img is None:
                continue
            pose = detect_pose(img, hands)
            if pose is not None:
                # Overwrite image_bank so the static image matches the extracted pose
                cv2.imwrite(str(bank_path), cv2.resize(img, (OUT_SIZE, OUT_SIZE)))
                return pose, f"source:{f.name}"

    return None, None


def main():
    hands = mp.solutions.hands.Hands(
        static_image_mode=True,
        max_num_hands=1,
        min_detection_confidence=0.3,
    )
    tokens = [chr(c) for c in range(ord("A"), ord("Z") + 1)] + ["space"]
    poses = {}
    failed = []
    for token in tokens:
        pose, source = extract_for_token(token, hands)
        if pose is None:
            print(f"  [skip] {token}: no hand detected in bank or {MAX_FALLBACK} fallback images")
            failed.append(token)
            continue
        poses[token] = pose
        print(f"  [ok] {token} ({source})")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT, "w") as f:
        json.dump(poses, f)
    print(f"\nSaved {len(poses)} poses to {OUTPUT}")
    if failed:
        print(f"Still failed: {failed}")
    hands.close()


if __name__ == "__main__":
    main()
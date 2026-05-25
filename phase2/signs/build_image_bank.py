import sys
from pathlib import Path
import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from phase1.landmarks.hand_landmarker import HandLandmarker

SOURCE_DIR = Path(__file__).resolve().parents[2] / "datasets" / "asl_alphabet" / "asl_alphabet_train"
OUTPUT_DIR = Path(__file__).resolve().parent / "image_bank"
LETTERS = [chr(c) for c in range(ord("A"), ord("Z") + 1)]
EXTRA = ["space"]
MAX_SCAN = 80
OUT_SIZE = 400


def pick_best_image(folder: Path, landmarker: HandLandmarker):
    files = sorted([p for p in folder.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")])[:MAX_SCAN]
    for f in files:
        img = cv2.imread(str(f))
        if img is None:
            continue
        result = landmarker.process(img)
        if result is not None and result.multi_hand_landmarks:
            return img
    if files:
        return cv2.imread(str(files[0]))
    return None


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    landmarker = HandLandmarker()
    classes = LETTERS + EXTRA
    saved = 0
    for cls in classes:
        folder = SOURCE_DIR / cls
        if not folder.exists():
            print(f"  [skip] {cls}: folder missing")
            continue
        img = pick_best_image(folder, landmarker)
        if img is None:
            print(f"  [skip] {cls}: no usable image")
            continue
        img = cv2.resize(img, (OUT_SIZE, OUT_SIZE))
        out_path = OUTPUT_DIR / f"{cls}.jpg"
        cv2.imwrite(str(out_path), img)
        saved += 1
        print(f"  [ok] {cls} -> {out_path.name}")
    print(f"\nSaved {saved}/{len(classes)} reference images to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
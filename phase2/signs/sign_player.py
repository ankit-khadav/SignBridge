from pathlib import Path
import cv2
import numpy as np

BANK_DIR = Path(__file__).resolve().parent / "image_bank"


class SignPlayer:
    def __init__(self, bank_dir=None, image_size=400, letter_ms=600, space_ms=1200, window_name="SignBridge - Sign Output"):
        self.bank_dir = Path(bank_dir) if bank_dir else BANK_DIR
        self.image_size = image_size
        self.letter_ms = letter_ms
        self.space_ms = space_ms
        self.window_name = window_name
        self._cache = {}

    def _load(self, token):
        if token in self._cache:
            return self._cache[token]
        path = self.bank_dir / f"{token}.jpg"
        if not path.exists():
            img = np.full((self.image_size, self.image_size, 3), 30, dtype=np.uint8)
            cv2.putText(img, "?", (self.image_size // 2 - 40, self.image_size // 2 + 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 4.0, (0, 0, 255), 6)
        else:
            img = cv2.imread(str(path))
            img = cv2.resize(img, (self.image_size, self.image_size))
        self._cache[token] = img
        return img

    def _canvas(self, sign_img, token, idx, total, transcript):
        h, w = self.image_size + 140, self.image_size + 40
        canvas = np.full((h, w, 3), 20, dtype=np.uint8)
        y0 = 20
        canvas[y0:y0 + self.image_size, 20:20 + self.image_size] = sign_img
        label = token.upper() if token != "space" else "[SPACE]"
        cv2.putText(canvas, label, (20, self.image_size + 60), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 2)
        cv2.putText(canvas, f"{idx}/{total}", (w - 100, self.image_size + 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (180, 180, 180), 2)
        cv2.putText(canvas, transcript[:40], (20, self.image_size + 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        cv2.putText(canvas, "ESC to skip", (20, self.image_size + 125),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (120, 120, 120), 1)
        return canvas

    def play(self, tokens, transcript=""):
        if not tokens:
            return
        total = len(tokens)
        for i, token in enumerate(tokens, start=1):
            sign_img = self._load(token)
            canvas = self._canvas(sign_img, token, i, total, transcript)
            cv2.imshow(self.window_name, canvas)
            duration = self.space_ms if token == "space" else self.letter_ms
            key = cv2.waitKey(duration) & 0xFF
            if key == 27:
                break

    def close(self):
        try:
            cv2.destroyWindow(self.window_name)
        except Exception:
            pass


def main():
    player = SignPlayer()
    demo_tokens = ["H", "I", "space", "A", "N", "K", "I", "T"]
    player.play(demo_tokens, transcript="Hi Ankit")
    cv2.waitKey(800)
    player.close()


if __name__ == "__main__":
    main()
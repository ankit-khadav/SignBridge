# Live ASL prediction loop with on-screen HUD
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

import cv2
from phase1.camera.camera_stream import CameraStream
from phase1.landmarks.hand_landmarker import HandLandmarker
from phase1.model.model_loader import load_model
from phase1.prediction.sentence_builder import SentenceBuilder
from phase1.tts.speaker import Speaker
from utils import config


def draw_hud(frame, sentence, label, conf, top5, hold_pct):
    h, w = frame.shape[:2]
    cv2.rectangle(frame, (0, 0), (w, 80), (15, 15, 30), -1)
    cv2.putText(frame, f"PREDICTION: {label or '--'}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (90, 200, 255), 2)
    cv2.putText(frame, f"conf {conf*100:.0f}%" if label else "no hand detected",
                (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    bx, by, bw, bh = 240, 35, 200, 14
    cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), (60, 60, 80), -1)
    cv2.rectangle(frame, (bx, by), (bx + int(bw * hold_pct), by + bh),
                  (0, 220, 120), -1)
    cv2.rectangle(frame, (0, h - 60), (w, h), (15, 15, 30), -1)
    cv2.putText(frame, "SENTENCE:", (10, h - 38),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (140, 140, 140), 1)
    cv2.putText(frame, sentence + "_", (10, h - 12),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)
    for i, (l, c) in enumerate(top5):
        color = (0, 220, 120) if i == 0 else (220, 220, 220)
        cv2.putText(frame, f"{i+1}. {l:<5s} {c*100:.0f}%",
                    (w - 150, 30 + i * 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    return frame


# Reusable entry point: callable from main.py with any args
def run(source=0, width=960, height=540,
        model_path=None, label_map_path=None, backend="keras",
        hold_ms=700, threshold=0.80,
        tts_rate=170, tts_voice=None):

    model_path = model_path or config.MODEL_PATH
    label_map_path = label_map_path or config.LABEL_MAP_PATH

    cam = CameraStream(source=source, width=width, height=height).open()
    landmarker = HandLandmarker(max_hands=1)
    model = load_model(backend=backend,
                       model_path=model_path,
                       label_map_path=label_map_path)
    builder = SentenceBuilder(hold_ms=hold_ms, confidence_threshold=threshold)
    speaker = Speaker(rate=tts_rate, voice=tts_voice)

    print("\nSignBridge Phase 1 — Sign to Text to Speech")
    print(f"  model   : {model_path}")
    print(f"  hold    : {hold_ms}ms   threshold: {threshold}")
    print(f"  voice   : {tts_voice or 'system default'}   rate: {tts_rate}")
    print("  keys    : c = clear | s = speak | q = quit\n")

    label, conf, top5 = None, 0.0, []
    try:
        while True:
            ok, frame = cam.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            results = landmarker.process(frame)
            frame = landmarker.draw(frame, results)

            if results.multi_hand_landmarks:
                vec = HandLandmarker.to_feature_vector(results.multi_hand_landmarks[0])
                label, conf, top5 = model.predict(vec)
                committed = builder.update(label, conf)
                if committed:
                    print(f"Committed: {committed!r}  ->  '{builder.sentence}'")
            else:
                label, conf, top5 = None, 0.0, []
                builder.update(None, 0.0)

            hold_pct = builder.hold_progress(label, conf)
            frame = draw_hud(frame, builder.sentence, label, conf, top5, hold_pct)
            cv2.imshow("SignBridge - Phase 1", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            if key == ord('c'):
                builder.clear()
                print("Sentence cleared.")
            if key == ord('s'):
                speaker.say(builder.sentence)
                print(f"Speaking: '{builder.sentence}'")
    finally:
        landmarker.close()
        cam.release()


# Direct module run uses config defaults
def main():
    run(
        source=0,
        model_path=config.MODEL_PATH,
        label_map_path=config.LABEL_MAP_PATH,
        backend=config.MODEL_BACKEND,
        hold_ms=config.HOLD_DURATION_MS,
        threshold=config.CONFIDENCE_THRESHOLD,
        tts_rate=config.TTS_RATE,
        tts_voice=config.TTS_VOICE,
    )


if __name__ == "__main__":
    main()
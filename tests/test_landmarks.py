# Visual test: live camera + MediaPipe landmark overlay
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import cv2
from phase1.camera.camera_stream import CameraStream
from phase1.landmarks.hand_landmarker import HandLandmarker


def main():
    cam = CameraStream(source=0).open()
    landmarker = HandLandmarker(max_hands=1)
    print("Live landmark overlay. Show your hand to the camera. Press 'q' to quit.")
    while True:
        ok, frame = cam.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        results = landmarker.process(frame)
        frame = landmarker.draw(frame, results)
        if results.multi_hand_landmarks:
            features = HandLandmarker.to_feature_vector(results.multi_hand_landmarks[0])
            cv2.putText(frame, f"Hand detected | feature dim: {features.shape[0]}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        else:
            cv2.putText(frame, "No hand detected",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        cv2.imshow("SignBridge - Landmarks Test", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    landmarker.close()
    cam.release()


if __name__ == "__main__":
    main()
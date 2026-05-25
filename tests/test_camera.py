# Visual sanity check for CameraStream
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import cv2
from phase1.camera.camera_stream import CameraStream


def main():
    cam = CameraStream(source=0).open()
    print("Camera opened. Press 'q' in the preview window to quit.")
    while True:
        ok, frame = cam.read()
        if not ok:
            print("Failed to read frame")
            break
        # Mirror the frame so it feels like a selfie cam
        frame = cv2.flip(frame, 1)
        cv2.imshow("SignBridge - Camera Test", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cam.release()


if __name__ == "__main__":
    main()
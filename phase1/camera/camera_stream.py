# Reusable webcam wrapper for SignBridge
import cv2


class CameraStream:
    def __init__(self, source=0, width=640, height=480):
        self.source = source
        self.width = width
        self.height = height
        self.cap = None

    # Open the webcam and apply resolution
    def open(self):
        self.cap = cv2.VideoCapture(self.source)
        if not self.cap.isOpened():
            raise RuntimeError(
                "Could not open camera. On macOS, grant camera permission to "
                "VS Code / Terminal in System Settings > Privacy & Security > Camera."
            )
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        return self

    # Read a single frame; returns (ok, frame)
    def read(self):
        return self.cap.read()

    # Release the camera and close any OpenCV windows
    def release(self):
        if self.cap is not None:
            self.cap.release()
        cv2.destroyAllWindows()
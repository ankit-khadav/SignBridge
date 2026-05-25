# Hand landmark extractor using MediaPipe
import cv2
import mediapipe as mp
import numpy as np


class HandLandmarker:
    def __init__(self, max_hands=1, detection_confidence=0.6, tracking_confidence=0.5):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.connections = self.mp_hands.HAND_CONNECTIONS

    # Run detection on a BGR frame; returns MediaPipe results object
    def process(self, frame_bgr):
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        return self.hands.process(rgb)

    # Overlay landmarks and connections on the frame
    def draw(self, frame, results):
        if results.multi_hand_landmarks:
            for hand in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(frame, hand, self.connections)
        return frame

    # Convert a single hand's 21 landmarks into a normalized 63-dim feature vector
    @staticmethod
    def to_feature_vector(hand_landmarks):
        coords = np.array([[lm.x, lm.y, lm.z] for lm in hand_landmarks.landmark])
        # translate so wrist (landmark 0) sits at origin
        coords -= coords[0]
        # scale so largest absolute value is 1 (position/scale invariance)
        max_val = np.max(np.abs(coords))
        if max_val > 0:
            coords /= max_val
        return coords.flatten().astype(np.float32)

    def close(self):
        self.hands.close()
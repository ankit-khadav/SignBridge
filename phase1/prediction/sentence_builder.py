# State machine that turns frame-by-frame predictions into a stable sentence
import time


class SentenceBuilder:
    def __init__(self, hold_ms=700, confidence_threshold=0.80):
        self.hold_s = hold_ms / 1000.0
        self.threshold = confidence_threshold
        self.sentence = ""
        self._current_label = None
        self._hold_start = None
        self._last_committed = None
        self._armed = True

    # Feed in current frame's prediction; returns committed label or None
    def update(self, label, confidence):
        now = time.time()

        # No usable prediction → re-arm and reset hold
        if label is None or confidence < self.threshold:
            self._current_label = None
            self._hold_start = None
            self._armed = True
            return None

        # User must "release" before committing the same letter again
        if not self._armed and label == self._last_committed:
            self._current_label = None
            self._hold_start = None
            return None
        if label != self._last_committed:
            self._armed = True

        # Same label as we're tracking → check hold duration
        if label == self._current_label:
            if (now - self._hold_start) >= self.hold_s:
                self._commit(label)
                self._current_label = None
                self._hold_start = None
                self._armed = False
                return label
            return None

        # Different label → start a new hold timer
        self._current_label = label
        self._hold_start = now
        return None

    def _commit(self, label):
        if label == "space":
            self.sentence += " "
        elif label == "del":
            self.sentence = self.sentence[:-1]
        else:
            self.sentence += label
        self._last_committed = label

    def hold_progress(self, label, confidence):
        # 0.0 - 1.0 for the UI progress bar
        if (label != self._current_label
                or self._hold_start is None
                or confidence < self.threshold):
            return 0.0
        return min(1.0, (time.time() - self._hold_start) / self.hold_s)

    def clear(self):
        self.sentence = ""
        self._current_label = None
        self._hold_start = None
        self._last_committed = None
        self._armed = True
# Push-to-talk microphone recorder for Whisper input
import numpy as np
import sounddevice as sd


class AudioRecorder:
    def __init__(self, sample_rate=16000, channels=1):
        self.sample_rate = sample_rate
        self.channels = channels
        self._frames = []
        self._recording = False
        self._stream = None

    def _callback(self, indata, frames, time_info, status):
        if self._recording:
            self._frames.append(indata.copy())

    # Begin streaming audio into the buffer
    def start(self):
        self._frames = []
        self._recording = True
        self._stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype="float32",
            callback=self._callback,
        )
        self._stream.start()

    # Stop streaming and return a 1-D float32 numpy array of audio
    def stop(self):
        self._recording = False
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None
        if not self._frames:
            return np.zeros(0, dtype=np.float32)
        return np.concatenate(self._frames, axis=0).flatten().astype(np.float32)

    # Convenience: blocking record-until-ENTER
    def record_until_enter(self):
        self.start()
        input("[ recording... press ENTER to stop ] ")
        return self.stop()
# Text-to-speech wrapper: native `say` on macOS, pyttsx3 elsewhere
import subprocess
import sys
import threading


class Speaker:
    def __init__(self, rate=170, voice=None):
        self.rate = rate
        self.voice = voice
        self._lock = threading.Lock()
        self._is_mac = sys.platform == "darwin"

    # Non-blocking: spawns a worker thread so the camera loop never freezes
    def say(self, text):
        if not text or not text.strip():
            return
        threading.Thread(target=self._speak, args=(text,), daemon=True).start()

    def _speak(self, text):
        with self._lock:
            if self._is_mac:
                cmd = ["say", "-r", str(self.rate)]
                if self.voice:
                    cmd.extend(["-v", self.voice])
                cmd.append(text)
                subprocess.run(cmd, check=False)
            else:
                import pyttsx3
                engine = pyttsx3.init()
                engine.setProperty('rate', self.rate)
                if self.voice:
                    engine.setProperty('voice', self.voice)
                engine.say(text)
                engine.runAndWait()
                engine.stop()

    def list_voices(self):
        if self._is_mac:
            out = subprocess.run(["say", "-v", "?"], capture_output=True, text=True)
            # Each line is: "Samantha   en_US    # comment..."
            voices = []
            for line in out.stdout.strip().splitlines():
                parts = line.split()
                if parts:
                    voices.append((parts[0], parts[0]))
            return voices
        import pyttsx3
        engine = pyttsx3.init()
        voices = [(v.id, v.name) for v in engine.getProperty('voices')]
        engine.stop()
        return voices
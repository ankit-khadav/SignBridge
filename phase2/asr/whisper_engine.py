# Local OpenAI Whisper ASR engine
import warnings
import numpy as np
import whisper


class WhisperEngine:
    SAMPLE_RATE = 16000  # Whisper's required input rate

    def __init__(self, model_size="base", device="cpu"):
        # MPS works for many models but Whisper's sparse ops still fall back to CPU
        # and frequently crash on Apple Silicon, so we default to CPU for stability.
        self.model_size = model_size
        self.device = device
        print(f"Loading Whisper '{model_size}' on {device} (first run downloads ~140 MB)...")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            self.model = whisper.load_model(model_size, device=device)
        print("Whisper ready.")

    # Transcribe a 1-D float32 numpy array (mono, 16 kHz)
    def transcribe(self, audio_np, language="en"):
        if audio_np is None or len(audio_np) < self.SAMPLE_RATE * 0.1:
            return ""
        audio_np = audio_np.astype(np.float32)
        result = self.model.transcribe(
            audio_np,
            language=language,
            fp16=False,    # CPU/MPS don't support fp16
        )
        return result["text"].strip()
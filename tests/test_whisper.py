# Record from mic, then transcribe with Whisper
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import time
from phase2.audio.recorder import AudioRecorder
from phase2.asr.whisper_engine import WhisperEngine
from utils import config


def main():
    asr = WhisperEngine(model_size=config.WHISPER_MODEL)
    rec = AudioRecorder()

    print("\nSpeak a sentence clearly.")
    input("[ press ENTER to start recording ] ")
    audio = rec.record_until_enter()

    duration = len(audio) / rec.sample_rate
    print(f"Captured {duration:.2f}s. Transcribing...")

    t0 = time.time()
    text = asr.transcribe(audio, language=config.ASR_LANGUAGE)
    elapsed = time.time() - t0

    print(f"\nTRANSCRIPT: {text!r}")
    print(f"Transcription took {elapsed:.2f}s (speedup {duration / max(elapsed, 0.01):.2f}x)")


if __name__ == "__main__":
    main()
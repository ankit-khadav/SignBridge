# Record 3-5 seconds of audio from the mic and save to WAV for verification
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write
from phase2.audio.recorder import AudioRecorder


def main():
    rec = AudioRecorder()
    print("Say something into your Mac microphone.")
    print("Press ENTER to start, then ENTER again to stop.")
    input("[ press ENTER to start recording ] ")
    audio = rec.record_until_enter()

    duration = len(audio) / rec.sample_rate
    rms = float(np.sqrt(np.mean(audio ** 2)))
    print(f"\nRecorded {duration:.2f}s of audio")
    print(f"Sample rate: {rec.sample_rate} Hz   shape: {audio.shape}   rms volume: {rms:.4f}")

    # Save to disk so you can play it back and confirm it captured your voice
    out_path = Path("datasets/processed/recording_test.wav")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # scipy wants int16 for PCM WAV
    pcm = np.clip(audio * 32767, -32768, 32767).astype(np.int16)
    write(str(out_path), rec.sample_rate, pcm)
    print(f"Saved to: {out_path}")

    print("\nPlaying back the recording...")
    sd.play(audio, rec.sample_rate)
    sd.wait()
    print("Done.")


if __name__ == "__main__":
    main()
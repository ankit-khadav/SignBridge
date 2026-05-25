import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from utils import config
from phase2.audio.recorder import AudioRecorder
from phase2.asr.whisper_engine import WhisperEngine
from phase2.nlp.gloss_mapper import GlossMapper
from phase2.signs.sign_player import SignPlayer


def run(model_size, language, letter_ms, space_ms, bank_dir):
    print("Loading Whisper model...")
    asr = WhisperEngine(model_size=model_size)
    print("Whisper ready.\n")

    recorder = AudioRecorder()
    mapper = GlossMapper()
    player = SignPlayer(bank_dir=bank_dir, letter_ms=letter_ms, space_ms=space_ms)

    print("=== SignBridge Phase 2 ===")
    print("Press ENTER to start recording. Press ENTER again to stop.")
    print("Type 'q' then ENTER to quit.\n")

    try:
        while True:
            cmd = input("[ENTER to record / q to quit] > ").strip().lower()
            if cmd == "q":
                break

            print("Recording... press ENTER to stop.")
            audio = recorder.record_until_enter()
            if audio is None or len(audio) == 0:
                print("No audio captured.\n")
                continue

            print("Transcribing...")
            text = asr.transcribe(audio, language=language)
            if not text:
                print("(empty transcript)\n")
                continue
            print(f"TRANSCRIPT: {text}")

            tokens = mapper.to_gloss(text)
            skipped = mapper.last_skipped()
            if skipped:
                print(f"  (skipped: {''.join(sorted(set(skipped)))})")
            if not tokens:
                print("Nothing to sign.\n")
                continue
            print(f"GLOSS ({len(tokens)} tokens): {' '.join(tokens)}\n")

            player.play(tokens, transcript=text)
    except KeyboardInterrupt:
        print("\nInterrupted.")
    finally:
        player.close()
        print("Goodbye.")


def main():
    parser = argparse.ArgumentParser(description="SignBridge Phase 2: Speech -> Sign")
    parser.add_argument("--model", default=config.WHISPER_MODEL, help="Whisper model size")
    parser.add_argument("--language", default=config.ASR_LANGUAGE, help="ASR language code")
    parser.add_argument("--letter-ms", type=int, default=600, help="Display duration per letter")
    parser.add_argument("--space-ms", type=int, default=1200, help="Display duration per space")
    parser.add_argument("--bank", default=None, help="Override image bank directory")
    args = parser.parse_args()
    run(args.model, args.language, args.letter_ms, args.space_ms, args.bank)


if __name__ == "__main__":
    main()
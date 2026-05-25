# Verify TTS works and list available voices
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import time
from phase1.tts.speaker import Speaker


def main():
    speaker = Speaker(rate=170)
    print("Available voices (first 5):")
    for vid, name in speaker.list_voices()[:5]:
        print(f"  {name:25s}  -> {vid}")

    print("\nSpeaking: 'Hello SignBridge'")
    speaker.say("Hello SignBridge")
    time.sleep(3)  # give the background thread time to finish before exit


if __name__ == "__main__":
    main()
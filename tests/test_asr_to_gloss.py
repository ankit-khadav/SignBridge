# Record audio → Whisper → gloss tokens
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from phase2.audio.recorder import AudioRecorder
from phase2.asr.whisper_engine import WhisperEngine
from phase2.nlp.gloss_mapper import GlossMapper
from utils import config


def main():
    asr = WhisperEngine(model_size=config.WHISPER_MODEL)
    mapper = GlossMapper()
    rec = AudioRecorder()

    input("[ press ENTER to start speaking ] ")
    audio = rec.record_until_enter()

    text = asr.transcribe(audio, language=config.ASR_LANGUAGE)
    tokens = mapper.to_gloss(text)
    skipped = mapper.last_skipped()

    print(f"\nTRANSCRIPT : {text!r}")
    print(f"GLOSS      : {tokens}")
    print(f"TOTAL      : {len(tokens)} tokens to sign")
    if skipped:
        print(f"SKIPPED    : {skipped}")


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
# SignBridge — Phase 1 entry point (Sign → Text → Speech)
import argparse
from phase1.prediction.live_predictor import run
from utils import config


def parse_args():
    p = argparse.ArgumentParser(
        description="SignBridge Phase 1 — Sign Language to Speech",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--source", type=int, default=0,
                   help="Camera index")
    p.add_argument("--width", type=int, default=960)
    p.add_argument("--height", type=int, default=540)
    p.add_argument("--model", default=config.MODEL_PATH,
                   help="Path to trained .keras model")
    p.add_argument("--labels", default=config.LABEL_MAP_PATH,
                   help="Path to label_map.json")
    p.add_argument("--backend", default=config.MODEL_BACKEND, choices=["keras"],
                   help="Model backend")
    p.add_argument("--hold-ms", type=int, default=config.HOLD_DURATION_MS,
                   help="Hold duration in ms to commit a letter")
    p.add_argument("--threshold", type=float, default=config.CONFIDENCE_THRESHOLD,
                   help="Confidence threshold (0.0 – 1.0)")
    p.add_argument("--tts-rate", type=int, default=config.TTS_RATE,
                   help="TTS speech rate (~words per minute)")
    p.add_argument("--tts-voice", default=config.TTS_VOICE,
                   help="macOS voice short name, e.g. Samantha")
    return p.parse_args()


def main():
    args = parse_args()
    run(
        source=args.source, width=args.width, height=args.height,
        model_path=args.model, label_map_path=args.labels, backend=args.backend,
        hold_ms=args.hold_ms, threshold=args.threshold,
        tts_rate=args.tts_rate, tts_voice=args.tts_voice,
    )


if __name__ == "__main__":
    main()
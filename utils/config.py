# Central project configuration
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# --- Model selection (change these two lines to swap models) ---
MODEL_BACKEND = "keras"                                          # "keras" | future: "tflite" | "torch"
MODEL_PATH    = str(ROOT / "models" / "asl_landmark_classifier.keras")
LABEL_MAP_PATH = str(ROOT / "models" / "asl_label_map.json")

# --- Live prediction parameters (used in Module 1.7) ---
HOLD_DURATION_MS       = 700
CONFIDENCE_THRESHOLD   = 0.80
PREDICTION_INTERVAL_MS = 50
# --- TTS parameters (Module 1.8) ---
TTS_RATE  = 170
TTS_VOICE = "Samantha"  # e.g. "com.apple.speech.synthesis.voice.samantha"
# --- Phase 2 — ASR ---
WHISPER_MODEL = "base"     # "tiny" | "base" | "small" | "medium" | "large"
ASR_LANGUAGE  = "en"        # ISO-639-1 code; None = autodetect
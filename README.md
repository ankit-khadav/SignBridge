# SignBridge — Bidirectional Real-Time Sign Language Translation

A final-year B.Tech research project that bridges the communication gap between the Deaf and hearing communities through two-way translation between American Sign Language (ASL) and spoken English. All inference runs locally; no audio, video, or transcripts ever leave the user's device.

## Features

- **Sign → Speech.** Recognises ASL alphabet hand-shapes from a webcam (98.6% test accuracy), assembles them into sentences using a hold-to-commit state machine, and speaks the final sentence aloud through the browser's speech synthesis or the macOS `say` engine.
- **Speech → Sign.** Captures microphone audio, transcribes it locally with OpenAI Whisper (≈4.7× real-time on Apple Silicon CPU), maps the transcript to ASL gloss tokens, and renders each sign on an animated 3-D hand avatar built with Three.js.
- **Three runtimes.** Phase 1 (CLI sign→speech), Phase 2 (CLI speech→sign), and Phase 3 (full React + FastAPI web application that integrates both pipelines).

## Tech Stack

| Layer | Technology |
| --- | --- |
| Computer Vision | MediaPipe Hand Landmarker 0.10.14, OpenCV 4.11 |
| Machine Learning | TensorFlow 2.17 / Keras (MLP classifier, 98.6% test accuracy) |
| Speech Recognition | OpenAI Whisper (base, local CPU inference) |
| Audio I/O | sounddevice (Python), Web Audio API + MediaRecorder (browser) |
| Backend | FastAPI + Uvicorn, WebSocket for streaming predictions |
| Frontend | React 18, Vite, Tailwind CSS, Three.js, MediaPipe Tasks (JS) |
| TTS | Web Speech API in browser, macOS `say` subprocess as fallback |
| Language | Python 3.11, JavaScript (ES2022) |

## Project Structure

```
SignBridge/
├── backend/                # FastAPI WebSocket + REST server (Phase 3)
│   └── server.py
├── phase1/                 # Sign → Speech pipeline
│   ├── camera/             # OpenCV webcam wrapper
│   ├── landmarks/          # MediaPipe hand landmark extractor
│   ├── dataset/            # Bulk landmark extraction script
│   ├── model/              # Keras MLP training + inference
│   ├── prediction/         # Hold-to-commit sentence builder + live predictor
│   └── tts/                # macOS `say` TTS wrapper
├── phase2/                 # Speech → Sign pipeline
│   ├── audio/              # Microphone capture
│   ├── asr/                # Whisper transcription engine
│   ├── nlp/                # Text → ASL gloss mapper
│   └── signs/              # Image bank + OpenCV sign player
├── frontend/               # React + Vite web UI (Phase 3)
│   ├── src/views/          # SignToSpeech, SpeechToSign, About
│   ├── src/components/     # HandAvatar (Three.js), AlphabetGrid, HealthBadge, ToastHost
│   ├── src/lib/            # landmarks.js, sentenceBuilder.js, audio.js, toast.js
│   └── public/hand_poses.json
├── scripts/                # Data preparation utilities
│   └── extract_hand_poses.py
├── datasets/               # ASL alphabet dataset (not committed)
├── models/                 # Trained Keras model + label map
├── utils/                  # Shared config (config.py)
├── tests/                  # Smoke tests
├── main.py                 # Phase 1 CLI entry
├── main_phase2.py          # Phase 2 CLI entry
└── requirements.txt
```

## Prerequisites

- macOS 14 or later, Apple Silicon recommended (project developed on M5)
- Python 3.11.x
- Node.js 18 or later (Node 20 recommended)
- A working webcam and microphone
- ~3 GB free disk space for the ASL alphabet dataset

## One-Time Setup

1. **Clone or place the project under** `~/Desktop/Projects/SignBridge`.

2. **Create the Python virtual environment** and install dependencies:

   ```bash
   cd ~/Desktop/Projects/SignBridge
   python3.11 -m venv venv
   source venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Download the ASL alphabet dataset** from Kaggle (grassknoted/asl-alphabet) and extract into:

   ```
   datasets/asl_alphabet/asl_alphabet_train/A/
   datasets/asl_alphabet/asl_alphabet_train/B/
   ...
   datasets/asl_alphabet/asl_alphabet_train/space/
   ```

4. **Extract landmarks and train the classifier:**

   ```bash
   python phase1/dataset/extract_landmarks.py
   python phase1/model/train.py
   ```

   Expect ~72,000 successful landmark extractions and a final test accuracy ≈ 98–99%.

5. **Build the sign image bank** used by Phase 2 and the frontend reference grid:

   ```bash
   python phase2/signs/build_image_bank.py
   ```

6. **Extract per-letter 3-D hand poses** for the Three.js avatar:

   ```bash
   python scripts/extract_hand_poses.py
   ```

7. **Install frontend dependencies:**

   ```bash
   cd frontend
   npm install
   ```

## Running

### Phase 1 — Sign → Speech (terminal only)

```bash
python main.py
```

Hold an ASL letter steady for ~700 ms; it is committed to the sentence and spoken aloud when you press **s**.

### Phase 2 — Speech → Sign (terminal only)

```bash
python main_phase2.py
```

Press Enter to record, Enter again to stop. Whisper transcribes; an OpenCV window finger-spells the sentence.

### Phase 3 — Full web application

In one terminal:

```bash
cd ~/Desktop/Projects/SignBridge
source venv/bin/activate
python backend/server.py
```

In a second terminal:

```bash
cd ~/Desktop/Projects/SignBridge/frontend
npm run dev
```

Open `http://localhost:5173/` in Safari or Chrome and grant camera and microphone permissions.

## Re-Training and Data Refresh

- **Retrain the classifier:** rerun `phase1/model/train.py`. Settings (hold duration, confidence threshold, prediction interval) live in `utils/config.py`.
- **Refresh the image bank or 3-D avatar poses:** rerun `phase2/signs/build_image_bank.py` followed by `scripts/extract_hand_poses.py`.
- **Switch Whisper model size:** change `WHISPER_MODEL` in `utils/config.py` (tiny, base, small, medium, large).

## Team

- **Ankit Khadav** — System Developer & Integration Lead
- **Aayushi** — Machine Learning Engineer
- **Kamya** — Frontend Developer
- **Aarav** — Data Engineer
- **Rohan** — Audio & NLP Engineer

## License

MIT License. See `LICENSE` for the full text.

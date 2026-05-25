export default function About() {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <section className="lg:col-span-2 rounded-2xl bg-panel/70 border border-edge p-8">
        <h2 className="text-cyan-300 text-sm font-semibold tracking-widest">ABOUT SIGNBRIDGE</h2>
        <h3 className="text-2xl text-slate-100 mt-3 font-semibold">
          Real-time, bidirectional sign language translation.
        </h3>
        <p className="text-slate-400 mt-4 leading-relaxed text-sm">
          SignBridge is a final-year research project that bridges the communication gap between
          the Deaf and hearing communities. The system supports both directions of translation:
          recognising American Sign Language (ASL) hand-shapes from a webcam and converting them
          to speech, and transcribing spoken language and rendering the corresponding signs.
        </p>
        <p className="text-slate-400 mt-3 leading-relaxed text-sm">
          All inference runs locally on the user's machine — no video or audio data is uploaded.
          The pipeline is built around MediaPipe Hand Landmarks, a TensorFlow/Keras classifier
          trained to 98.6% test accuracy on 72,063 landmark samples, OpenAI's Whisper for speech
          recognition, and a custom gloss mapper that turns natural language into a sign sequence.
        </p>

        <h4 className="text-cyan-300 text-xs font-semibold tracking-widest mt-6">PIPELINE</h4>
        <ol className="text-sm text-slate-300 mt-3 space-y-2 list-decimal list-inside">
          <li>Webcam frame → MediaPipe 21 hand keypoints → normalised 63-dim vector</li>
          <li>MLP classifier (128→64→32→28) → top-1 letter prediction with confidence</li>
          <li>Hold-to-commit sentence builder → Web Speech API speaks the full sentence</li>
          <li>Microphone → Whisper (local) → gloss tokens → animated sign avatar</li>
        </ol>
      </section>

      <section className="rounded-2xl bg-panel/70 border border-edge p-8">
        <h2 className="text-cyan-300 text-sm font-semibold tracking-widest">STACK</h2>
        <ul className="text-sm text-slate-300 mt-4 space-y-2">
          <li>· React + Vite frontend</li>
          <li>· Three.js avatar renderer</li>
          <li>· FastAPI + WebSocket backend</li>
          <li>· TensorFlow / Keras classifier</li>
          <li>· MediaPipe Hand Landmarker</li>
          <li>· OpenAI Whisper ASR</li>
          <li>· Tailwind CSS</li>
        </ul>

        <h2 className="text-cyan-300 text-sm font-semibold tracking-widest mt-8">PRIVACY</h2>
        <p className="text-xs text-slate-400 mt-3 leading-relaxed">
          Every model runs on-device. No frames, audio, or transcripts ever leave your computer.
        </p>
      </section>
    </div>
  );
}
import { useEffect, useRef, useState } from "react";
import { audioToWav } from "../lib/audio";
import HandAvatar from "../components/HandAvatar";
import { toast } from "../lib/toast";

export default function SpeechToSign() {
  const recorderRef = useRef(null);
  const streamRef = useRef(null);
  const chunksRef = useRef([]);
  const playbackTimerRef = useRef(null);
  const audioCtxRef = useRef(null);
  const levelRafRef = useRef(null);
  const [level, setLevel] = useState(0);

  const [status, setStatus] = useState("IDLE");
  const [recording, setRecording] = useState(false);
  const [busy, setBusy] = useState(false);
  const [transcript, setTranscript] = useState("");
  const [tokens, setTokens] = useState([]);
  const [currentIdx, setCurrentIdx] = useState(-1);
  const [textInput, setTextInput] = useState("");
  const [poses, setPoses] = useState(null);

  useEffect(() => {
    fetch("/hand_poses.json")
      .then((r) => r.ok ? r.json() : null)
      .then((data) => { if (data) setPoses(data); })
      .catch(() => {});
  }, []);

  useEffect(() => {
    return () => {
      if (recorderRef.current && recorderRef.current.state !== "inactive") {
        try { recorderRef.current.stop(); } catch {}
      }
      if (streamRef.current) streamRef.current.getTracks().forEach((t) => t.stop());
      if (playbackTimerRef.current) clearTimeout(playbackTimerRef.current);
      if (levelRafRef.current) cancelAnimationFrame(levelRafRef.current);
      if (audioCtxRef.current) { try { audioCtxRef.current.close(); } catch {} }
    };
  }, []);

  async function startRecording() {
    if (recording || busy) return;
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;

      // Mic level meter
      const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const analyser = audioCtx.createAnalyser();
      analyser.fftSize = 256;
      audioCtx.createMediaStreamSource(stream).connect(analyser);
      audioCtxRef.current = audioCtx;
      const buf = new Uint8Array(analyser.frequencyBinCount);
      const tick = () => {
        analyser.getByteTimeDomainData(buf);
        let sum = 0;
        for (let i = 0; i < buf.length; i++) {
          const v = (buf[i] - 128) / 128;
          sum += v * v;
        }
        const rms = Math.sqrt(sum / buf.length);
        setLevel(Math.min(1, rms * 3));
        levelRafRef.current = requestAnimationFrame(tick);
      };
      tick();

      const recorder = new MediaRecorder(stream);
      chunksRef.current = [];
      recorder.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) chunksRef.current.push(e.data);
      };
      recorder.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        streamRef.current = null;
        if (levelRafRef.current) cancelAnimationFrame(levelRafRef.current);
        levelRafRef.current = null;
        if (audioCtxRef.current) {
          try { await audioCtxRef.current.close(); } catch {}
          audioCtxRef.current = null;
        }
        setLevel(0);
        const blob = new Blob(chunksRef.current, { type: recorder.mimeType || "audio/webm" });
        await sendAudio(blob);
      };
      recorder.start();
      recorderRef.current = recorder;
      setRecording(true);
      setStatus("RECORDING");
    } catch (e) {
      toast("Microphone access denied or unavailable", "error");
      setStatus("Mic error: " + e.message);
    }
  }

  function stopRecording() {
    if (recorderRef.current && recorderRef.current.state !== "inactive") {
      recorderRef.current.stop();
    }
    setRecording(false);
    setStatus("TRANSCRIBING");
  }

  async function sendAudio(blob) {
    setBusy(true);
    try {
      const wav = await audioToWav(blob, 16000);
      const form = new FormData();
      form.append("file", wav, "audio.wav");
      const resp = await fetch("/api/asr", { method: "POST", body: form });
      if (!resp.ok) throw new Error("ASR failed (" + resp.status + ")");
      const data = await resp.json();
      setTranscript(data.transcript || "");
      setTokens(data.tokens || []);
      if ((data.tokens || []).length > 0) {
        playTokens(data.tokens);
      } else {
        toast("Nothing recognised in audio", "info");
        setStatus("Nothing to sign.");
      }
    } catch (e) {
      toast(e.message || "Transcription failed", "error");
      setStatus("Error: " + e.message);
    } finally {
      setBusy(false);
    }
  }

  function playTokens(toks) {
    if (playbackTimerRef.current) clearTimeout(playbackTimerRef.current);
    let i = 0;
    setStatus("PLAYING");
    const playNext = () => {
      if (i >= toks.length) {
        setCurrentIdx(-1);
        setStatus("DONE");
        playbackTimerRef.current = null;
        return;
      }
      setCurrentIdx(i);
      const duration = toks[i] === "space" ? 1200 : 600;
      i++;
      playbackTimerRef.current = setTimeout(playNext, duration);
    };
    playNext();
  }

  function replay() {
    if (tokens.length > 0) playTokens(tokens);
  }

  function submitText() {
    const text = textInput.trim();
    if (!text || busy) return;
    const toks = textToGloss(text);
    setTranscript(text);
    setTokens(toks);
    if (toks.length > 0) playTokens(toks);
    else setStatus("Nothing to sign.");
  }

  const currentToken =
    currentIdx >= 0 && currentIdx < tokens.length ? tokens[currentIdx] : null;
  const totalTokens = tokens.length;

  return (
    <div className="grid grid-cols-1 xl:grid-cols-[1.5fr_1fr] gap-6">
      <div className="rounded-2xl bg-panel/70 border border-edge p-6">
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-cyan-300 text-sm font-semibold tracking-widest">AVATAR OUTPUT</h2>
          <span className={
            "text-[10px] font-semibold tracking-widest px-2 py-1 rounded " +
            (status === "PLAYING" || status === "RECORDING"
              ? "text-emerald-300 border border-emerald-500/40 bg-emerald-500/10"
              : "text-slate-400 border border-edge")
          }>
            {status}
          </span>
        </div>

        <div className="relative aspect-video bg-black rounded-xl overflow-hidden">
          <HandAvatar poses={poses} currentToken={currentToken} />
          {currentToken && (
            <div className="absolute bottom-3 left-0 right-0 text-center">
              <div className="inline-block px-3 py-1 rounded-full bg-ink/80 border border-edge">
                <span className="text-cyan-200 text-sm font-semibold mr-2">
                  {currentToken === "space" ? "[SPACE]" : currentToken}
                </span>
                <span className="text-xs text-slate-400">{currentIdx + 1} / {totalTokens}</span>
              </div>
            </div>
          )}
        </div>

        {transcript && (
          <p className="text-sm text-slate-300 mt-4">
            <span className="text-slate-500 text-xs tracking-widest mr-2">TRANSCRIPT</span>
            {transcript}
          </p>
        )}

        <p className="text-xs text-slate-400 mt-4 leading-relaxed">
          Speak into the microphone or type a sentence. The system transcribes, maps to ASL gloss,
          and renders the gesture sequence on the 3D hand avatar.
        </p>
      </div>

      <div className="space-y-6">
        <div className="rounded-2xl bg-panel/70 border border-edge p-6">
          <h2 className="text-cyan-300 text-sm font-semibold tracking-widest">SPEECH INPUT</h2>
          <div className="mt-4 flex flex-wrap gap-2">
            {!recording ? (
              <button onClick={startRecording} disabled={busy}
                className="px-4 py-2 rounded-lg bg-cyan-500/20 text-cyan-200 border border-cyan-500/40 hover:bg-cyan-500/30 text-sm font-medium disabled:opacity-50">
                🎙️ Start recording
              </button>
            ) : (
              <button onClick={stopRecording}
                className="px-4 py-2 rounded-lg bg-rose-500/10 text-rose-200 border border-rose-500/40 hover:bg-rose-500/20 text-sm font-medium">
                ⏹ Stop
              </button>
            )}
            <button onClick={replay} disabled={tokens.length === 0 || busy}
              className="px-4 py-2 rounded-lg bg-emerald-500/20 text-emerald-200 border border-emerald-500/40 hover:bg-emerald-500/30 text-sm font-medium disabled:opacity-50">
              ▶ Play sentence
            </button>
            {recording && (
            <div className="mt-3">
              <div className="text-[10px] tracking-widest text-slate-400 mb-1">MIC LEVEL</div>
              <div className="h-2 rounded-full bg-edge overflow-hidden">
                <div
                  className="h-full bg-cyan-400 transition-[width] duration-75"
                  style={{ width: `${Math.round(level * 100)}%` }}
                />
              </div>
            </div>
          )}
          </div>
          <div className="mt-4">
            <input value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
              onKeyDown={(e) => { if (e.key === "Enter") submitText(); }}
              placeholder='Or type: e.g. "Hello, how are you?"'
              className="w-full px-3 py-2 rounded-lg bg-ink/60 border border-edge text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500/50"
            />
            <button onClick={submitText} disabled={!textInput.trim() || busy}
              className="mt-2 px-4 py-2 rounded-lg bg-slate-700/30 text-slate-200 border border-edge hover:bg-slate-700/50 text-sm font-medium disabled:opacity-50">
              Sign this text
            </button>
          </div>
        </div>

        <div className="rounded-2xl bg-panel/70 border border-edge p-6">
          <h2 className="text-cyan-300 text-sm font-semibold tracking-widest">VOCABULARY</h2>
          <p className="text-xs text-slate-400 mt-3 leading-relaxed">
            The 3D hand renders 21 keypoints per pose, interpolating smoothly between letters.
            Pose data is extracted offline from your trained image bank using MediaPipe.
          </p>
        </div>

        <div className="rounded-2xl bg-panel/70 border border-edge p-6">
          <h2 className="text-cyan-300 text-sm font-semibold tracking-widest">TOKENS</h2>
          <div className="mt-3 flex flex-wrap gap-2">
            {tokens.length === 0 && <span className="text-slate-500 text-sm">—</span>}
            {tokens.map((t, i) => (
              <span key={i} className={
                "px-2 py-1 rounded text-xs font-mono " +
                (i === currentIdx
                  ? "bg-cyan-500/30 text-cyan-100 border border-cyan-400"
                  : "bg-edge/50 text-slate-300 border border-edge")
              }>
                {t === "space" ? "␣" : t}
              </span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

function textToGloss(text) {
  const tokens = [];
  let prevSpace = true;
  for (const ch of text.toUpperCase()) {
    if (/[A-Z]/.test(ch)) {
      tokens.push(ch);
      prevSpace = false;
    } else if (/['\u2018\u2019]/.test(ch)) {
      continue;
    } else if (/\s/.test(ch) || /[.,!?;:"\-]/.test(ch)) {
      if (!prevSpace) { tokens.push("space"); prevSpace = true; }
    }
  }
  if (tokens.length && tokens[tokens.length - 1] === "space") tokens.pop();
  return tokens;
}
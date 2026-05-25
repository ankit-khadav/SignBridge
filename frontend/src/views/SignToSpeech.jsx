import { useEffect, useRef, useState } from "react";
import { FilesetResolver, HandLandmarker } from "@mediapipe/tasks-vision";
import { landmarksToFeatureVector } from "../lib/landmarks";
import { SentenceBuilder } from "../lib/sentenceBuilder";
import AlphabetGrid from "../components/AlphabetGrid";
import { toast } from "../lib/toast";

const HAND_CONNECTIONS = [
  [0,1],[1,2],[2,3],[3,4],
  [0,5],[5,6],[6,7],[7,8],
  [5,9],[9,10],[10,11],[11,12],
  [9,13],[13,14],[14,15],[15,16],
  [13,17],[17,18],[18,19],[19,20],
  [0,17],
];

export default function SignToSpeech() {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const landmarkerRef = useRef(null);
  const wsRef = useRef(null);
  const builderRef = useRef(new SentenceBuilder());
  const rafRef = useRef(null);
  const lastSentRef = useRef(0);
  const lastSentTimeRef = useRef(0);

  const [status, setStatus] = useState("Initialising hand landmarker...");
  const [streaming, setStreaming] = useState(false);
  const [topLabel, setTopLabel] = useState("--");
  const [confidence, setConfidence] = useState(0);
  const [latency, setLatency] = useState(0);
  const [top5, setTop5] = useState([]);
  const [sentence, setSentence] = useState("");
  const [holdProgress, setHoldProgress] = useState(0);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const vision = await FilesetResolver.forVisionTasks(
          "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm"
        );
        const lm = await HandLandmarker.createFromOptions(vision, {
          baseOptions: {
            modelAssetPath:
              "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
            delegate: "GPU",
          },
          numHands: 1,
          runningMode: "VIDEO",
        });
        if (cancelled) { lm.close?.(); return; }
        landmarkerRef.current = lm;
        setStatus("Hand landmarker ready. Click Start camera.");
      } catch (e) {
        setStatus("Failed to initialise landmarker: " + e.message);
      }
    })();
    return () => {
      cancelled = true;
      stopCameraInternal();
      landmarkerRef.current?.close?.();
      landmarkerRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function onWsMessage(ev) {
    let data;
    try { data = JSON.parse(ev.data); } catch { return; }
    if (data.error) return;
    setTopLabel(data.label);
    setConfidence(data.confidence);
    setTop5(data.top5 || []);
    setLatency(Math.max(0, Math.round(performance.now() - lastSentTimeRef.current)));

    builderRef.current.update(data.label, data.confidence);
    setHoldProgress(builderRef.current.holdProgress());
    setSentence(builderRef.current.sentence);
  }

  function loop() {
    const v = videoRef.current;
    const c = canvasRef.current;
    const lm = landmarkerRef.current;
    if (!v || !c || !lm) return;

    if (v.readyState >= 2) {
      if (c.width !== v.videoWidth || c.height !== v.videoHeight) {
        c.width = v.videoWidth;
        c.height = v.videoHeight;
      }
      const ctx = c.getContext("2d");
      ctx.clearRect(0, 0, c.width, c.height);

      const results = lm.detectForVideo(v, performance.now());
      if (results?.landmarks?.length > 0) {
        const hand = results.landmarks[0];
        drawHand(ctx, hand, c.width, c.height);

        const now = performance.now();
        if (now - lastSentRef.current > 50 && wsRef.current?.readyState === 1) {
          const vec = landmarksToFeatureVector(hand);
          if (vec) {
            lastSentRef.current = now;
            lastSentTimeRef.current = now;
            wsRef.current.send(JSON.stringify({ landmarks: vec }));
          }
        }
      } else {
        // No hand in frame — clear the prediction UI so we don't keep
        // showing the last received letter/confidence/top-5.
        builderRef.current.update(null, 0);
        setHoldProgress(0);
        setTopLabel("--");
        setConfidence(0);
        setTop5([]);
        setLatency(0);
      }
    }
    rafRef.current = requestAnimationFrame(loop);
  }

  async function startCamera() {
    if (streaming) return;
    if (!landmarkerRef.current) {
      setStatus("Landmarker not ready yet.");
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480 },
      });
      const v = videoRef.current;
      v.srcObject = stream;
      await new Promise((res) => { v.onloadedmetadata = res; });
      await v.play();

      const wsUrl =
        (location.protocol === "https:" ? "wss://" : "ws://") +
        location.host +
        "/ws/predict";
      const ws = new WebSocket(wsUrl);
      ws.onopen = () => setStatus("Streaming live predictions...");
      ws.onmessage = onWsMessage;
      ws.onerror = () => { toast("Backend WebSocket error", "error"); setStatus("WebSocket error — is the backend running?"); };
      ws.onclose = () => setStatus("Connection closed.");
      wsRef.current = ws;

      setStreaming(true);
      loop();
    } catch (e) {
      toast("Camera access denied or unavailable", "error");
      setStatus("Camera error: " + e.message);
    }
  }

  function stopCameraInternal() {
    if (rafRef.current) cancelAnimationFrame(rafRef.current);
    rafRef.current = null;
    if (wsRef.current) { try { wsRef.current.close(); } catch {} wsRef.current = null; }
    const v = videoRef.current;
    if (v && v.srcObject) {
      v.srcObject.getTracks().forEach((t) => t.stop());
      v.srcObject = null;
    }
  }

  function stopCamera() {
    stopCameraInternal();
    setStreaming(false);
    setTopLabel("--");
    setConfidence(0);
    setTop5([]);
    setStatus("Camera stopped.");
  }

  function clearSentence() {
    builderRef.current.clear();
    setSentence("");
    setHoldProgress(0);
  }

  function speakSentence() {
    if (!sentence.trim()) return;
    const u = new SpeechSynthesisUtterance(sentence);
    u.rate = 1.0;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(u);
  }

  // When no hand is in the frame we set topLabel back to "--" — render an
  // empty glyph in that case so the panel doesn't keep flashing the last letter.
  const noHand = topLabel === "--" || topLabel === "nothing" || !topLabel;
  const displayLabel =
    noHand ? "" :
    topLabel === "space" ? "␣" :
    topLabel === "del" ? "⌫" :
    topLabel;

  return (
    <div className="grid grid-cols-1 xl:grid-cols-[1.5fr_1fr] gap-6">
      {/* LEFT: Camera */}
      <div className="rounded-2xl bg-panel/70 border border-edge p-6">
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-cyan-300 text-sm font-semibold tracking-widest">CAMERA INPUT</h2>
          <span className={
            "text-[10px] font-semibold tracking-widest px-2 py-1 rounded " +
            (streaming
              ? "text-emerald-300 border border-emerald-500/40 bg-emerald-500/10"
              : "text-slate-400 border border-edge")
          }>
            {streaming ? "LIVE" : "OFFLINE"}
          </span>
        </div>

        <div className="relative aspect-video bg-black rounded-xl overflow-hidden">
          <video ref={videoRef} className="absolute inset-0 w-full h-full object-cover -scale-x-100" muted playsInline />
          <canvas ref={canvasRef} className="absolute inset-0 w-full h-full -scale-x-100" />
        </div>

        <div className="mt-4 flex flex-wrap gap-2">
          {!streaming ? (
            <button onClick={startCamera}
              className="px-4 py-2 rounded-lg bg-cyan-500/20 text-cyan-200 border border-cyan-500/40 hover:bg-cyan-500/30 text-sm font-medium">
              Start camera
            </button>
          ) : (
            <button onClick={stopCamera}
              className="px-4 py-2 rounded-lg bg-rose-500/10 text-rose-200 border border-rose-500/40 hover:bg-rose-500/20 text-sm font-medium">
              Stop
            </button>
          )}
          <button onClick={speakSentence}
            className="px-4 py-2 rounded-lg bg-emerald-500/20 text-emerald-200 border border-emerald-500/40 hover:bg-emerald-500/30 text-sm font-medium">
            🔊 Speak sentence
          </button>
          <button onClick={clearSentence}
            className="px-4 py-2 rounded-lg bg-slate-700/30 text-slate-200 border border-edge hover:bg-slate-700/50 text-sm font-medium">
            Clear
          </button>
        </div>

        <p className="text-xs text-slate-400 mt-4 leading-relaxed">
          Hold a single ASL hand-shape steady for ~700 ms. The recogniser commits the letter to the sentence and waits for the next.
          Make a flat-open palm to insert a <span className="text-cyan-200 font-semibold">SPACE</span>.
        </p>

        <AlphabetGrid />
      </div>

      {/* RIGHT: Prediction */}
      <div className="space-y-6">
        <div className="rounded-2xl bg-panel/70 border border-edge p-6">
          <h2 className="text-cyan-300 text-sm font-semibold tracking-widest">PREDICTION</h2>
          <div className="mt-4 rounded-xl border border-edge bg-ink/40 p-5 flex items-center gap-4">
            <div className="text-5xl font-bold text-cyan-200 w-20 text-center">{displayLabel}</div>
            <div className="flex-1">
              <div className="text-[10px] tracking-widest text-slate-400">TOP-1 LETTER</div>
              <div className="text-lg text-slate-100 font-medium mt-1">
                {topLabel === "--" ? "No hand detected" : topLabel.toUpperCase()}
              </div>
              <div className="mt-3 h-1.5 rounded-full bg-edge overflow-hidden">
                <div className="h-full bg-cyan-400 transition-all" style={{ width: `${Math.round(confidence * 100)}%` }} />
              </div>
              <div className="mt-2 text-xs text-slate-400">
                {(confidence * 100).toFixed(0)}% confidence · {latency} ms latency
              </div>
            </div>
          </div>
        </div>

        <div className="rounded-2xl bg-panel/70 border border-edge p-6">
          <h2 className="text-cyan-300 text-sm font-semibold tracking-widest">SENTENCE BUILDER</h2>
          <div className="mt-4 rounded-xl border border-edge bg-ink/40 p-5 min-h-[60px] text-slate-100 text-lg break-words">
            {sentence || <span className="text-slate-500 italic text-base">Begin signing letters...</span>}
          </div>
          <div className="mt-3 h-1.5 rounded-full bg-edge overflow-hidden">
            <div className="h-full bg-emerald-400 transition-all" style={{ width: `${Math.round(holdProgress * 100)}%` }} />
          </div>
          <div className="mt-1 text-xs text-slate-400">Hold progress</div>
        </div>

        <div className="rounded-2xl bg-panel/70 border border-edge p-6">
          <h2 className="text-cyan-300 text-sm font-semibold tracking-widest">TOP-5</h2>
          <ul className="mt-4 space-y-2 text-sm">
            {top5.length === 0 && <li className="text-slate-500">—</li>}
            {top5.map(([lbl, conf], i) => (
              <li key={i} className="flex items-center gap-3">
                <span className="w-10 text-cyan-200 font-medium">{lbl}</span>
                <div className="flex-1 h-1.5 rounded-full bg-edge overflow-hidden">
                  <div className="h-full bg-cyan-500" style={{ width: `${Math.round(conf * 100)}%` }} />
                </div>
                <span className="w-12 text-right text-slate-400 text-xs">{(conf * 100).toFixed(0)}%</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-2xl bg-panel/70 border border-edge p-6">
          <h2 className="text-cyan-300 text-sm font-semibold tracking-widest">STATUS</h2>
          <p className="mt-3 text-sm text-slate-300">{status}</p>
        </div>
      </div>
    </div>
  );
}

function drawHand(ctx, landmarks, w, h) {
  ctx.strokeStyle = "rgba(34, 211, 238, 0.75)";
  ctx.lineWidth = 2;
  ctx.beginPath();
  for (const [a, b] of HAND_CONNECTIONS) {
    const p1 = landmarks[a], p2 = landmarks[b];
    ctx.moveTo(p1.x * w, p1.y * h);
    ctx.lineTo(p2.x * w, p2.y * h);
  }
  ctx.stroke();
  ctx.fillStyle = "rgba(110, 231, 255, 0.95)";
  for (const lm of landmarks) {
    ctx.beginPath();
    ctx.arc(lm.x * w, lm.y * h, 3.5, 0, Math.PI * 2);
    ctx.fill();
  }
}
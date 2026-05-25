import { useState } from "react";
import SignToSpeech from "./views/SignToSpeech";
import SpeechToSign from "./views/SpeechToSign";
import About from "./views/About";
import HealthBadge from "./components/HealthBadge";
import ToastHost from "./components/ToastHost";

const TABS = [
  { id: "s2s", label: "Sign → Speech" },
  { id: "sp2s", label: "Speech → Sign" },
  { id: "about", label: "About" },
];

export default function App() {
  const [tab, setTab] = useState("s2s");

  return (
    <div className="min-h-screen flex flex-col">
      <ToastHost />
      <header className="px-8 py-5 flex items-center justify-between border-b border-edge/60 gap-4 flex-wrap">
        <div>
          <h1 className="text-2xl font-semibold text-cyan-300 tracking-tight">
            Sign<span className="text-cyan-100">Bridge</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Bidirectional Real-Time Sign Language Translation
          </p>
        </div>
        <div className="flex items-center gap-3">
          <HealthBadge />
          <nav className="flex gap-2">
            {TABS.map((t) => (
              <button
                key={t.id}
                onClick={() => setTab(t.id)}
                className={
                  "px-4 py-2 rounded-lg text-sm font-medium transition " +
                  (tab === t.id
                    ? "bg-cyan-500/10 text-cyan-300 border border-cyan-500/40"
                    : "text-slate-300 hover:text-cyan-200 border border-transparent hover:border-edge")
                }
              >
                {t.label}
              </button>
            ))}
          </nav>
        </div>
      </header>

      <main className="flex-1 px-8 py-6">
        {tab === "s2s" && <SignToSpeech />}
        {tab === "sp2s" && <SpeechToSign />}
        {tab === "about" && <About />}
      </main>

      <footer className="px-8 py-4 text-xs text-slate-500 border-t border-edge/60">
        © 2026 SignBridge Project Team · Open-source (MIT) · All inference runs locally.
      </footer>
    </div>
  );
}
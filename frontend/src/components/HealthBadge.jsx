import { useEffect, useState } from "react";

export default function HealthBadge() {
  const [ok, setOk] = useState(null);

  useEffect(() => {
    let alive = true;
    const check = async () => {
      try {
        const r = await fetch("/api/health", { cache: "no-store" });
        if (alive) setOk(r.ok);
      } catch {
        if (alive) setOk(false);
      }
    };
    check();
    const id = setInterval(check, 5000);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, []);

  const label =
    ok === null ? "Connecting..." : ok ? "Backend online" : "Backend offline";
  const dot =
    ok === null
      ? "bg-slate-500"
      : ok
      ? "bg-emerald-400 animate-pulse"
      : "bg-rose-400";

  return (
    <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-edge bg-ink/40 text-xs">
      <span className={"inline-block w-2 h-2 rounded-full " + dot} />
      <span className="text-slate-400">{label}</span>
    </div>
  );
}
import { useEffect, useState } from "react";
import { subscribeToasts } from "../lib/toast";

const STYLES = {
  error: "bg-rose-900/70 border-rose-500/50 text-rose-100",
  success: "bg-emerald-900/70 border-emerald-500/50 text-emerald-100",
  info: "bg-slate-900/70 border-edge text-slate-100",
};

export default function ToastHost() {
  const [items, setItems] = useState([]);
  useEffect(
    () =>
      subscribeToasts((evt) => {
        if (evt.kind === "add") setItems((p) => [...p, evt.item]);
        else if (evt.kind === "remove")
          setItems((p) => p.filter((x) => x.id !== evt.id));
      }),
    []
  );
  return (
    <div className="fixed top-4 right-4 z-50 space-y-2 max-w-sm pointer-events-none">
      {items.map((t) => (
        <div
          key={t.id}
          className={
            "pointer-events-auto px-4 py-3 rounded-lg border text-sm shadow-xl backdrop-blur transition " +
            (STYLES[t.type] || STYLES.info)
          }
        >
          {t.message}
        </div>
      ))}
    </div>
  );
}
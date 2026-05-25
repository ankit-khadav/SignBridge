const LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("");

export default function AlphabetGrid() {
  return (
    <div className="mt-6">
      <h3 className="text-cyan-300 text-xs font-semibold tracking-widest mb-3">
        ALPHABET REFERENCE
      </h3>
      <div className="grid grid-cols-6 sm:grid-cols-9 gap-2">
        {LETTERS.map((l) => (
          <div
            key={l}
            className="relative aspect-square rounded-lg overflow-hidden bg-ink/60 border border-edge flex flex-col group hover:border-cyan-500/50 transition"
          >
            <div className="relative flex-1">
              <img
                src={`/api/signs/${l}`}
                alt={`ASL sign for letter ${l}`}
                className="absolute inset-0 w-full h-full object-cover"
                loading="lazy"
                onError={(e) => { e.currentTarget.style.opacity = 0.2; }}
              />
              <span className="absolute top-1 left-1 px-1.5 py-0.5 rounded text-[11px] font-bold text-cyan-100 bg-ink/85 border border-cyan-500/40 leading-none">
                {l}
              </span>
            </div>
            <div className="text-sm font-semibold text-center text-cyan-200 py-1 bg-ink/80 border-t border-edge tracking-wider">
              {l}
            </div>
          </div>
        ))}
      </div>
      <p className="text-[11px] text-slate-500 mt-2">
        Reference shapes for the 26 ASL alphabet letters. Mirror them with your right hand facing the camera.
      </p>
    </div>
  );
}
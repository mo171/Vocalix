export default function DetailedBreakdown({ words }) {
  return (
    <div
      className="p-5 rounded-2xl"
      style={{ background: '#ffffff', boxShadow: '0 2px 12px 0 rgba(74,64,224,0.06)', border: '1px solid rgba(166,173,193,0.12)' }}
    >
      <p className="text-[10px] font-bold uppercase tracking-widest mb-4" style={{ color: '#4a40e0' }}>
        Detailed Breakdown
      </p>

      <div className="flex flex-col gap-3">
        {words.map((w, i) => (
          <div
            key={i}
            className="flex items-center justify-between px-4 py-3 rounded-xl"
            style={{ background: '#f8f9ff' }}
          >
            <div className="flex items-center gap-3">
              <div
                className="w-8 h-8 rounded-lg flex items-center justify-center"
                style={{ background: '#edf0ff' }}
              >
                <svg width="14" height="14" viewBox="0 0 24 24" fill="#4a40e0">
                  <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z" />
                </svg>
              </div>
              <span className="text-sm font-semibold" style={{ color: '#282f3f' }}>{w.word}</span>
            </div>

            {/* Score badge */}
            <div className="flex items-center gap-2">
              <div className="w-24 h-1.5 rounded-full" style={{ background: '#e1e8ff' }}>
                <div
                  className="h-1.5 rounded-full"
                  style={{ width: `${w.score}%`, background: w.score >= 85 ? '#22c55e' : '#4a40e0' }}
                />
              </div>
              <span
                className="text-xs font-bold px-2 py-0.5 rounded-full"
                style={{ background: '#e8e7ff', color: '#4a40e0' }}
              >
                {w.score}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
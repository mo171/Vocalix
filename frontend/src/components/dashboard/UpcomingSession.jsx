export default function UpcomingSession({ title = 'Mock IELTS Speaking Interview', scheduleLabel = 'Tomorrow, 10:30 AM' }) {
  return (
    <div
      className="flex flex-col items-start justify-between gap-4 rounded-3xl p-5 transition-transform duration-200 hover:-translate-y-0.5 md:flex-row md:items-center md:p-6"
      style={{ background: 'linear-gradient(135deg, #4a40e0 0%, #6448b2 100%)' }}
    >
      <div className="flex flex-col gap-2">
        <span
          className="text-[10px] font-bold uppercase tracking-widest"
          style={{ color: 'rgba(255,255,255,0.65)' }}
        >
          Upcoming High-Impact Session
        </span>
        <h2
          className="font-display text-[33px] font-extrabold leading-[1.05] text-white md:text-2xl"
          style={{ letterSpacing: '-0.02em' }}
        >
          {title}
        </h2>
        <div className="flex items-center gap-2 mt-1">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="rgba(255,255,255,0.70)">
            <path d="M19 3h-1V1h-2v2H8V1H6v2H5c-1.11 0-1.99.9-1.99 2L3 19c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm0 16H5V8h14v11zM7 10h5v5H7z" />
          </svg>
          <span className="text-sm font-semibold" style={{ color: 'rgba(255,255,255,0.85)' }}>
            {scheduleLabel}
          </span>
        </div>
      </div>

      <button
        className="w-full shrink-0 rounded-xl border-2 border-white/35 bg-white/20 px-5 py-3 text-sm font-bold text-white backdrop-blur-md transition-all duration-200 hover:-translate-y-0.5 hover:bg-white hover:text-[#4a40e0] hover:shadow-[0_10px_24px_rgba(20,24,58,0.24)] active:translate-y-0 active:scale-95 sm:w-auto md:px-6"
      >
        JOIN SESSION
      </button>
    </div>
  )
}
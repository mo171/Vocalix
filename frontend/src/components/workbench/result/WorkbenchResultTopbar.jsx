export default function WorkbenchResultTopbar({ sessionId, recordedAt }) {
  return (
    <header
      className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 px-4 sm:px-6 py-3 sm:py-4 bg-white border-b flex-shrink-0"
      style={{ borderColor: 'rgba(166,173,193,0.15)' }}
    >
      <div>
        <h1 className="font-display font-extrabold text-xl sm:text-2xl" style={{ color: '#282f3f', letterSpacing: '-0.02em' }}>
          AudioWorkbench Result
        </h1>
        <p className="text-xs sm:text-sm mt-0.5" style={{ color: '#a6adc1' }}>
          Session ID: #{sessionId} • Recorded {recordedAt}
        </p>
      </div>
      <div className="flex w-full sm:w-auto items-center gap-2 sm:gap-3">
        <button
          className="flex-1 sm:flex-none text-xs sm:text-sm font-semibold px-3 sm:px-4 py-2.5 rounded-xl border transition-all hover:opacity-80"
          style={{ background: 'white', color: '#282f3f', border: '1.5px solid rgba(166,173,193,0.30)', borderRadius: '10px' }}
        >
          Share Results
        </button>
        <button
          className="flex-1 sm:flex-none text-xs sm:text-sm font-bold text-white px-3 sm:px-5 py-2.5 rounded-xl transition-all hover:opacity-90"
          style={{ background: '#4a40e0', borderRadius: '10px' }}
        >
          Download Audio
        </button>
      </div>
    </header>
  )
}
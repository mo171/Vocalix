import Link from 'next/link'

const sessions = [
  {
    date: 'Oct 24, 2023',
    duration: '12 min session',
    durationColor: '#4a40e0',
    durationBg: '#e8e7ff',
    topic: 'Business Fluency Module',
    pronunciation: 72,
    fluency: 65,
  },
  {
    date: 'Oct 17, 2023',
    duration: '15 min session',
    durationColor: '#983772',
    durationBg: '#fde8f4',
    topic: 'Casual Opening Phrases',
    pronunciation: 68,
    fluency: 59,
  },
  {
    date: 'Oct 10, 2023',
    duration: '10 min session',
    durationColor: '#545b6d',
    durationBg: '#edf0ff',
    topic: 'Institutional Vocabulary',
    pronunciation: 61,
    fluency: 52,
  },
]

export default function SessionHistory() {
  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <h3
          className="font-display font-bold text-base"
          style={{ color: '#282f3f' }}
        >
          Session History
        </h3>
        <Link
          href="#"
          className="text-xs font-semibold hover:underline"
          style={{ color: '#4a40e0' }}
        >
          Download All Data
        </Link>
      </div>

      <div className="flex flex-col gap-3">
        {sessions.map((s, i) => (
          <div
            key={i}
            className="flex flex-col gap-3 rounded-xl p-3.5 transition-transform duration-200 hover:-translate-y-0.5 sm:flex-row sm:items-center"
            style={{ background: '#ffffff', boxShadow: '0 1px 8px 0 rgba(74,64,224,0.05)' }}
          >
            {/* Icon */}
            <div
              className="w-9 h-9 rounded-xl flex items-center justify-center shrink-0"
              style={{ background: '#edf0ff' }}
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="#4a40e0">
                <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.91-3c-.49 0-.9.36-.98.85C16.52 14.2 14.47 16 12 16s-4.52-1.8-4.93-4.15c-.08-.49-.49-.85-.98-.85-.61 0-1.09.54-1 1.14.49 3 2.89 5.35 5.91 5.78V20c0 .55.45 1 1 1s1-.45 1-1v-2.08c3.02-.43 5.42-2.78 5.91-5.78.1-.6-.39-1.14-1-1.14z" />
              </svg>
            </div>

            {/* Date + topic */}
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-sm font-semibold" style={{ color: '#282f3f' }}>{s.date}</span>
                <span
                  className="text-[10px] font-bold px-2 py-0.5 rounded-full"
                  style={{ background: s.durationBg, color: s.durationColor }}
                >
                  {s.duration}
                </span>
              </div>
              <p className="text-xs mt-0.5" style={{ color: '#a6adc1' }}>{s.topic}</p>
            </div>

            {/* Scores */}
            <div className="hidden shrink-0 items-center gap-4 md:flex">
              <div className="text-center">
                <p className="text-[10px] font-bold uppercase tracking-widest" style={{ color: '#a6adc1' }}>
                  Pronunciation
                </p>
                <p className="text-sm font-bold" style={{ color: '#282f3f' }}>{s.pronunciation}%</p>
              </div>
              <div className="text-center">
                <p className="text-[10px] font-bold uppercase tracking-widest" style={{ color: '#a6adc1' }}>
                  Fluency
                </p>
                <p className="text-sm font-bold" style={{ color: '#282f3f' }}>{s.fluency}%</p>
              </div>
            </div>

            {/* View Report */}
            <button
              className="w-full shrink-0 rounded-lg px-3 py-2 text-xs font-bold transition-all duration-200 hover:-translate-y-px hover:opacity-80 sm:w-auto"
              style={{ background: '#edf0ff', color: '#4a40e0' }}
            >
              View<br />Report
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}
import { useEffect, useState } from 'react'

function formatElapsed(seconds) {
  const minutes = Math.floor(seconds / 60).toString().padStart(2, '0')
  const remainingSeconds = (seconds % 60).toString().padStart(2, '0')
  return `${minutes}:${remainingSeconds}`
}

export default function SessionTopbar({ title, elapsed, accentColor }) {
  const [elapsedSeconds, setElapsedSeconds] = useState(0)

  useEffect(() => {
    const timer = setInterval(() => {
      setElapsedSeconds((value) => value + 1)
    }, 1000)

    return () => clearInterval(timer)
  }, [])

  const elapsedLabel = elapsed || formatElapsed(elapsedSeconds)

  return (
    <div
      className="flex shrink-0 items-center justify-between px-3 py-3 sm:px-5 sm:py-3.5"
      style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}
    >
      {/* Left */}
      <div className="flex min-w-0 items-center gap-2 sm:gap-3">
        <span className="truncate text-xs font-semibold sm:text-sm" style={{ color: '#e2e8f0' }}>
          {title}
        </span>
        <div className="flex items-center gap-1.5">
          <span
            className="w-2 h-2 rounded-full"
            style={{ background: '#ef4444', boxShadow: '0 0 6px 0 rgba(239,68,68,0.7)' }}
          />
          <span className="text-[10px] font-bold uppercase tracking-widest sm:text-xs" style={{ color: '#ef4444' }}>
            Live
          </span>
          <span className="ml-1 text-[10px] font-mono sm:text-xs" style={{ color: '#94a3b8' }}>
            {elapsedLabel}
          </span>
        </div>
      </div>

      {/* Right */}
      <div className="flex items-center gap-1.5 sm:gap-2">
        {/* Info */}
        <button
          className="flex h-7 w-7 items-center justify-center rounded-full transition-colors sm:h-8 sm:w-8"
          style={{ background: 'rgba(255,255,255,0.07)' }}
          onMouseEnter={e => e.currentTarget.style.background = 'rgba(255,255,255,0.12)'}
          onMouseLeave={e => e.currentTarget.style.background = 'rgba(255,255,255,0.07)'}
        >
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" strokeWidth="2">
            <circle cx="12" cy="12" r="10" />
            <line x1="12" y1="8" x2="12" y2="12" />
            <line x1="12" y1="16" x2="12.01" y2="16" />
          </svg>
        </button>

        {/* Participants */}
        <button
          className="flex h-7 w-7 items-center justify-center rounded-full transition-colors sm:h-8 sm:w-8"
          style={{ background: 'rgba(255,255,255,0.07)' }}
          onMouseEnter={e => e.currentTarget.style.background = 'rgba(255,255,255,0.12)'}
          onMouseLeave={e => e.currentTarget.style.background = 'rgba(255,255,255,0.07)'}
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="#94a3b8">
            <path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z" />
          </svg>
        </button>
      </div>
    </div>
  )
}
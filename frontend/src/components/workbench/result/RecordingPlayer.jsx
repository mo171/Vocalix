'use client'

import { useState } from 'react'

const waveHeights = [4, 10, 18, 8, 22, 14, 28, 10, 20, 6, 16, 24, 12, 20, 8, 14, 22, 16, 10, 18, 6, 24, 14, 8, 20, 12, 18, 10, 22, 8]

export default function RecordingPlayer() {
  const [playing, setPlaying] = useState(false)

  return (
    <div
      className="p-5 rounded-2xl"
      style={{ background: '#ffffff', boxShadow: '0 2px 12px 0 rgba(74,64,224,0.06)', border: '1px solid rgba(166,173,193,0.12)' }}
    >
      <p className="text-[10px] font-bold uppercase tracking-widest mb-4" style={{ color: '#4a40e0' }}>
        Your Recording
      </p>

      <div className="flex items-center gap-3 sm:gap-4">
        {/* Play button */}
        <button
          onClick={() => setPlaying(p => !p)}
          className="w-11 h-11 sm:w-12 sm:h-12 rounded-full flex items-center justify-center shrink-0 transition-all hover:opacity-90 active:scale-95"
          style={{ background: '#4a40e0', boxShadow: '0 4px 16px 0 rgba(74,64,224,0.30)' }}
        >
          {playing ? (
            <svg width="16" height="16" viewBox="0 0 24 24" fill="white">
              <rect x="6" y="4" width="4" height="16" rx="1" />
              <rect x="14" y="4" width="4" height="16" rx="1" />
            </svg>
          ) : (
            <svg width="16" height="16" viewBox="0 0 24 24" fill="white">
              <polygon points="5,3 19,12 5,21" />
            </svg>
          )}
        </button>

        <div className="flex-1 min-w-0 flex flex-col gap-1.5">
          {/* Waveform */}
          <div className="flex items-center gap-0.75 w-full overflow-hidden">
            {waveHeights.map((h, i) => (
              <div
                key={i}
                className="rounded-full shrink-0"
                style={{
                  width: '4px',
                  height: `${h}px`,
                  background: playing && i < 12 ? '#4a40e0' : '#d9e2fd',
                  transition: 'background 0.3s',
                }}
              />
            ))}
          </div>

          {/* Time */}
          <span className="text-xs sm:text-sm font-mono self-end leading-none" style={{ color: '#545b6d' }}>
            0:04 / 0:12
          </span>
        </div>
      </div>
    </div>
  )
}
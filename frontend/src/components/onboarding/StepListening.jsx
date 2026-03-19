'use client'

import { useState, useRef } from 'react'

const options = ['The project', 'The meeting', 'The report', 'The event']

export default function StepListening({ answer, onAnswer }) {
  const [playing, setPlaying] = useState(false)
  const audioRef = useRef(null)

  const togglePlay = () => setPlaying((p) => !p)

  return (
    <div className="flex flex-col gap-5 md:gap-6">
      <div className="space-y-1">
        <p className="text-xs font-semibold uppercase tracking-widest" style={{ color: '#4a40e0' }}>
          Step 3 of 3
        </p>
        <h1 className="font-display font-extrabold text-3xl md:text-4xl" style={{ color: '#282f3f', letterSpacing: '-0.02em' }}>
          Check your listening skills
        </h1>
        <p className="text-sm leading-relaxed md:text-base" style={{ color: '#545b6d' }}>
          Listen carefully and answer the question.
        </p>
      </div>

      <div className="grid grid-cols-1 items-start gap-5 md:grid-cols-2 md:gap-6">

        {/* ── Left: Audio player ── */}
        <div className="flex flex-col gap-4">
          {/* Player card */}
          <div
            className="rounded-2xl p-5 md:p-6"
            style={{ background: '#ffffff', boxShadow: '0 2px 16px 0 rgba(74,64,224,0.06)' }}
          >
            <div className="flex items-center justify-between mb-4">
              <span className="text-[10px] font-bold uppercase tracking-widest" style={{ color: '#4a40e0' }}>
                Audio Module
              </span>
              <span className="text-xs font-medium" style={{ color: '#545b6d' }}>0:45</span>
            </div>

            <div className="flex items-center gap-4">
              {/* Play button */}
              <button
                onClick={togglePlay}
                className="flex h-11 w-11 flex-shrink-0 items-center justify-center rounded-full transition-all hover:opacity-90 active:scale-95 md:h-12 md:w-12"
                style={{ background: '#4a40e0' }}
              >
                {playing ? (
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
                    <rect x="6" y="4" width="4" height="16" rx="1" />
                    <rect x="14" y="4" width="4" height="16" rx="1" />
                  </svg>
                ) : (
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
                    <polygon points="5,3 19,12 5,21" />
                  </svg>
                )}
              </button>

              {/* Waveform */}
              <div className="flex h-10 flex-1 items-center gap-[3px] overflow-hidden">
                {[3, 8, 14, 20, 16, 24, 18, 12, 20, 16, 10, 18, 22, 14, 8, 16, 20, 12, 18, 10, 6, 14, 18, 10].map((h, i) => (
                  <div
                    key={i}
                    className="rounded-full flex-shrink-0"
                    style={{
                      width: '3px',
                      height: `${h}px`,
                      background: playing && i < 10 ? '#4a40e0' : '#d9e2fd',
                    }}
                  />
                ))}
              </div>
            </div>

            {/* Controls */}
            <div className="mt-4 flex items-center justify-between gap-3">
              <span className="flex items-center gap-1.5 text-[11px] leading-snug md:text-xs" style={{ color: '#545b6d' }}>
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
                  <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
                </svg>
                Adjust volume for best results
              </span>
              <button className="flex items-center gap-1 text-[11px] font-medium md:text-xs" style={{ color: '#4a40e0' }}>
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M1 4v6h6M23 20v-6h-6" />
                  <path d="M3.51 9a9 9 0 0114.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0020.49 15" />
                </svg>
                Replay
              </button>
            </div>
          </div>

          {/* Hint card */}
          <div
            className="p-4 rounded-xl flex items-start gap-3"
            style={{ background: '#fde8f4' }}
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="#983772" className="flex-shrink-0 mt-0.5">
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-6h2v6zm0-8h-2V7h2v2z" />
            </svg>
            <p className="text-xs leading-relaxed" style={{ color: '#983772' }}>
              Focus on keyword frequency and transition phrases like "However" or "Therefore".
            </p>
          </div>
        </div>

        {/* ── Right: Question + options ── */}
        <div className="flex flex-col gap-3.5 md:gap-4">
          <p className="text-base font-semibold md:text-lg" style={{ color: '#282f3f' }}>
            What was postponed?
          </p>

          <div className="flex flex-col gap-3">
            {options.map((opt) => {
              const selected = answer === opt
              return (
                <button
                  key={opt}
                  onClick={() => onAnswer(opt)}
                  className="flex items-center justify-between rounded-xl px-4 py-3.5 text-left text-sm font-medium transition-all md:px-5 md:py-4"
                  style={{
                    background: selected ? '#edf0ff' : '#ffffff',
                    color: '#282f3f',
                    border: selected ? '2px solid #4a40e0' : '2px solid transparent',
                    boxShadow: '0 1px 8px 0 rgba(74,64,224,0.05)',
                  }}
                >
                  {opt}
                  {/* Radio indicator */}
                  <span
                    className="w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 border-2 transition-all"
                    style={{
                      borderColor: selected ? '#4a40e0' : '#d9e2fd',
                      background: selected ? '#4a40e0' : 'transparent',
                    }}
                  >
                    {selected && (
                      <svg width="12" height="12" viewBox="0 0 12 12" fill="white">
                        <path d="M2 6l3 3 5-5" stroke="white" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
                      </svg>
                    )}
                  </span>
                </button>
              )
            })}
          </div>
        </div>

      </div>
    </div>
  )
}
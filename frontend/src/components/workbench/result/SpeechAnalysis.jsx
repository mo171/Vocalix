'use client'

import { useState } from 'react'

export default function SpeechAnalysis({ words, incorrectWord }) {
  const [showPopup, setShowPopup] = useState(false)

  return (
    <div
      className="p-5 rounded-2xl relative"
      style={{ background: '#ffffff', boxShadow: '0 2px 12px 0 rgba(74,64,224,0.06)', border: '1px solid rgba(166,173,193,0.12)' }}
    >
      <p className="text-[10px] font-bold uppercase tracking-widest mb-5" style={{ color: '#4a40e0' }}>
        Your Speech Analysis
      </p>

      {/* Word row */}
      <div className="flex items-end gap-4 flex-wrap px-2">
        {words.map((w, i) => (
          <div key={i} className="flex flex-col items-center gap-1.5 relative">
            {/* Score icon */}
            <div className="flex items-center justify-center">
              {w.score === 'good' ? (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="#22c55e">
                  <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 14.5v-9l6 4.5-6 4.5z" />
                  <circle cx="12" cy="12" r="10" fill="none" stroke="#22c55e" strokeWidth="1.5" />
                  <path d="M9 12l2 2 4-4" stroke="#22c55e" strokeWidth="2" strokeLinecap="round" fill="none" />
                  <circle cx="12" cy="12" r="10" fill="#dcfce7" />
                  <path d="M8 12l3 3 5-5" stroke="#22c55e" strokeWidth="2" strokeLinecap="round" fill="none" />
                </svg>
              ) : (
                <svg width="18" height="18" viewBox="0 0 24 24">
                  <circle cx="12" cy="12" r="10" fill="#fee2e2" />
                  <path d="M8 8l8 8M16 8l-8 8" stroke="#ef4444" strokeWidth="2" strokeLinecap="round" />
                </svg>
              )}
            </div>

            {/* Word */}
            <button
              onClick={() => w.score === 'bad' && setShowPopup((prev) => !prev)}
              onMouseEnter={() => w.score === 'bad' && setShowPopup(true)}
              onMouseLeave={() => w.score === 'bad' && setShowPopup(false)}
              onFocus={() => w.score === 'bad' && setShowPopup(true)}
              onBlur={() => w.score === 'bad' && setShowPopup(false)}
              className="font-display font-bold text-lg sm:text-xl transition-all"
              style={{
                color: w.score === 'bad' ? '#ef4444' : '#282f3f',
                textDecoration: w.score === 'bad' ? 'underline' : 'none',
                textDecorationColor: '#ef4444',
                textUnderlineOffset: '3px',
                cursor: w.score === 'bad' ? 'pointer' : 'default',
              }}
            >
              {w.word}
            </button>
          </div>
        ))}
      </div>

      {/* Incorrect pronunciation popup */}
      {showPopup && incorrectWord && (
        <div
          className="absolute z-20 p-4 sm:p-5 rounded-2xl flex flex-col gap-4 w-[min(92vw,240px)] left-1/2 -translate-x-1/2"
          style={{
            top: '115px',
            background: '#ffffff',
            boxShadow: '0 8px 40px 0 rgba(74,64,224,0.18)',
            border: '1px solid rgba(166,173,193,0.18)',
          }}
        >
          <div className="flex items-center justify-between">
            <span className="text-sm font-bold" style={{ color: '#ef4444' }}>
              {incorrectWord.label}
            </span>
            <button
              onClick={() => setShowPopup(false)}
              className="w-7 h-7 rounded-lg flex items-center justify-center transition-colors hover:opacity-70"
              style={{ background: '#edf0ff', color: '#4a40e0' }}
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
                <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
              </svg>
            </button>
          </div>

          {/* Phonemes */}
          <div
            className="flex items-center justify-between px-4 py-3 rounded-xl"
            style={{ background: '#f8f9ff', border: '1px solid rgba(166,173,193,0.15)' }}
          >
            <span className="font-display font-bold text-xl" style={{ color: '#282f3f' }}>
              {incorrectWord.phonemes}
            </span>
            <span className="text-[10px] font-bold uppercase tracking-widest" style={{ color: '#a6adc1' }}>
              Phonemes
            </span>
          </div>

          {/* Tip */}
          <p className="text-xs leading-relaxed" style={{ color: '#545b6d' }}>
            {incorrectWord.tip}
          </p>

          {/* Practice button */}
          <button
            className="w-full py-3 rounded-xl text-sm font-bold text-white transition-all hover:opacity-90"
            style={{ background: '#4a40e0' }}
          >
            Practice Correct Sound
          </button>
        </div>
      )}
    </div>
  )
}
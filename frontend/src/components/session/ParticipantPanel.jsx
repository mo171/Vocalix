'use client'

import { memo } from 'react'
import { useEffect, useRef } from 'react'

function WaveformBars({ speaking, color }) {
  const barsRef = useRef([])
  const frameRef = useRef(null)

  const baseHeights = [6, 14, 22, 16, 28, 18, 10, 20, 12]

  useEffect(() => {
    let t = 0
    const animate = () => {
      t += 0.08
      barsRef.current.forEach((bar, i) => {
        if (!bar) return
        const h = speaking
          ? baseHeights[i] + Math.sin(t + i * 0.8) * baseHeights[i] * 0.6
          : baseHeights[i] * 0.3
        bar.style.height = `${Math.max(4, h)}px`
      })
      frameRef.current = requestAnimationFrame(animate)
    }
    frameRef.current = requestAnimationFrame(animate)
    return () => cancelAnimationFrame(frameRef.current)
  }, [speaking])

  return (
    <div className="flex h-9 items-end gap-0.75">
      {baseHeights.map((_, i) => (
        <div
          key={i}
          ref={el => barsRef.current[i] = el}
          style={{
            width: '3px',
            height: '4px',
            borderRadius: '9999px',
            background: color,
            transition: 'height 0.08s ease',
          }}
        />
      ))}
    </div>
  )
}

function ParticipantPanel({
  label,
  isUser,
  speaking,
  micOn = true,
  agentImage,
  accentColor,
}) {
  return (
    <div
      className="relative flex min-h-65 flex-1 flex-col overflow-hidden rounded-2xl md:min-h-0"
      style={{
        background: isUser ? '#161b27' : '#12141f',
        border: isUser
          ? '1px solid rgba(255,255,255,0.06)'
          : `1.5px solid ${accentColor}55`,
        boxShadow: isUser
          ? 'none'
          : `0 0 0 1px ${accentColor}22, inset 0 0 40px 0 ${accentColor}08`,
      }}
    >
      {/* Label top-left */}
      <div className="absolute top-3 left-3 z-10 flex items-center gap-2">
        <span
          className="text-xs font-semibold px-2.5 py-1 rounded-md"
          style={{ background: 'rgba(0,0,0,0.45)', color: '#e2e8f0', backdropFilter: 'blur(8px)' }}
        >
          {label}
        </span>
        {!isUser && (
          <span
            className="w-2 h-2 rounded-full"
            style={{ background: '#22c55e', boxShadow: '0 0 6px 0 rgba(34,197,94,0.7)' }}
          />
        )}
      </div>

      {/* Mic icon top-right (user panel only) */}
      {isUser && (
        <div className="absolute top-3 right-3 z-10">
          <div
            className="w-7 h-7 rounded-lg flex items-center justify-center"
            style={{ background: 'rgba(0,0,0,0.45)', backdropFilter: 'blur(8px)' }}
          >
            <svg width="13" height="13" viewBox="0 0 24 24" fill={micOn ? '#94a3b8' : '#ef4444'}>
              {micOn ? (
                <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.91-3c-.49 0-.9.36-.98.85C16.52 14.2 14.47 16 12 16s-4.52-1.8-4.93-4.15c-.08-.49-.49-.85-.98-.85-.61 0-1.09.54-1 1.14.49 3 2.89 5.35 5.91 5.78V20c0 .55.45 1 1 1s1-.45 1-1v-2.08c3.02-.43 5.42-2.78 5.91-5.78.1-.6-.39-1.14-1-1.14z" />
              ) : (
                <path d="M19 11h-1.7c0 .74-.16 1.43-.43 2.05l1.23 1.23c.56-.98.9-2.09.9-3.28zm-4.02.17c0-.06.02-.11.02-.17V5c0-1.66-1.34-3-3-3S9 3.34 9 5v.18l5.98 5.99zM4.27 3L3 4.27l6.01 6.01V11c0 1.66 1.33 3 2.99 3 .22 0 .44-.03.65-.08l1.66 1.66c-.71.33-1.5.52-2.31.52-2.76 0-5.3-2.1-5.3-5.1H5c0 3.41 2.72 6.23 6 6.72V21h2v-3.28c.91-.13 1.77-.45 2.54-.9L19.73 21 21 19.73 4.27 3z" />
              )}
            </svg>
          </div>
        </div>
      )}

      {/* Center content */}
      <div className="flex flex-1 flex-col items-center justify-center gap-4 px-4">
        {isUser ? (
          /* User avatar placeholder */
          <div
            className="w-20 h-20 rounded-full flex items-center justify-center"
            style={{ background: 'rgba(74,64,224,0.18)' }}
          >
            <svg width="36" height="36" viewBox="0 0 24 24" fill="rgba(148,163,184,0.60)">
              <path d="M12 12c2.21 0 4-1.79 4-4S14.21 4 12 4 8 5.79 8 8s1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" />
            </svg>
          </div>
        ) : (
          /* Agent image */
          agentImage ? (
            <div
              className="h-28 w-28 overflow-hidden rounded-2xl sm:h-32 sm:w-32"
              style={{
                boxShadow: `0 0 0 2px ${accentColor}40, 0 8px 32px 0 rgba(0,0,0,0.4)`,
              }}
            >
              <img src={agentImage} alt={label} className="w-full h-full object-cover" />
            </div>
          ) : (
            /* Fallback AI avatar */
            <div
              className="flex h-28 w-28 items-center justify-center rounded-2xl sm:h-32 sm:w-32"
              style={{ background: `${accentColor}22`, border: `1.5px solid ${accentColor}40` }}
            >
              <svg width="48" height="48" viewBox="0 0 24 24" fill={accentColor} opacity="0.7">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 3c1.66 0 3 1.34 3 3s-1.34 3-3 3-3-1.34-3-3 1.34-3 3-3zm0 14.2c-2.5 0-4.71-1.28-6-3.22.03-1.99 4-3.08 6-3.08 1.99 0 5.97 1.09 6 3.08-1.29 1.94-3.5 3.22-6 3.22z" />
              </svg>
            </div>
          )
        )}
      </div>

      {/* Waveform bottom */}
        <div className="flex h-14 items-end justify-center pb-4">
        <WaveformBars
          speaking={speaking}
          color={isUser ? 'rgba(148,163,184,0.50)' : accentColor}
        />
      </div>
    </div>
  )
}

export default memo(ParticipantPanel)
'use client'

import { useEffect, useRef } from 'react'

export default function AITutorIllustration() {
  const barsRef = useRef([])

  useEffect(() => {
    const heights = [8, 18, 28, 14, 36, 24, 40, 18, 30, 12, 22]
    let frame
    let t = 0

    const animate = () => {
      t += 0.06
      barsRef.current.forEach((bar, i) => {
        if (!bar) return
        const base = heights[i]
        const animated = base + Math.sin(t + i * 0.7) * (base * 0.5)
        bar.style.height = `${Math.max(6, animated)}px`
      })
      frame = requestAnimationFrame(animate)
    }

    frame = requestAnimationFrame(animate)
    return () => cancelAnimationFrame(frame)
  }, [])

  return (
    <div
      className="relative select-none"
      style={{
        width: '420px',
        height: '460px',
        maxWidth: '100%',
      }}
    >
      {/* Main card */}
      <div
        className="absolute inset-0 overflow-hidden"
        style={{
          borderRadius: '24px',
          background: 'linear-gradient(160deg, #1a1a4e 0%, #232060 40%, #2d1b6e 100%)',
          boxShadow: '0 24px 80px 0 rgba(74,64,224,0.22), 0 4px 24px 0 rgba(0,0,0,0.18)',
        }}
      >
        {/* Radial glow — warm purple on upper right */}
        <div
          className="absolute"
          style={{
            top: '-60px',
            right: '-40px',
            width: '300px',
            height: '300px',
            borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(120,80,220,0.45) 0%, transparent 70%)',
            pointerEvents: 'none',
          }}
        />

        {/* Warm skin-tone glow around face area */}
        <div
          className="absolute"
          style={{
            top: '60px',
            left: '50%',
            transform: 'translateX(-50%)',
            width: '200px',
            height: '200px',
            borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(220,140,100,0.18) 0%, transparent 70%)',
            pointerEvents: 'none',
          }}
        />

        {/* ── SVG Avatar ── */}
        <svg
          viewBox="0 0 420 400"
          xmlns="http://www.w3.org/2000/svg"
          className="absolute"
          style={{ top: 0, left: 0, width: '100%', height: '88%' }}
        >
          {/* Long hair — back layer */}
          <ellipse cx="210" cy="145" rx="72" ry="85" fill="#1a0e07" />
          {/* Left hair flow */}
          <path d="M145 140 Q130 200 138 280 Q145 310 158 330 Q148 300 150 260 Q148 210 158 170 Z" fill="#1a0e07" />
          {/* Right hair flow */}
          <path d="M275 140 Q290 200 282 280 Q275 310 262 330 Q272 300 270 260 Q272 210 262 170 Z" fill="#1a0e07" />

          {/* Neck */}
          <rect x="192" y="218" width="36" height="38" rx="10" fill="#c8845a" />

          {/* Face */}
          <ellipse cx="210" cy="165" rx="62" ry="70" fill="#d4906a" />

          {/* Face shading — subtle darker on sides */}
          <ellipse cx="158" cy="170" rx="22" ry="40" fill="#b87252" opacity="0.35" />
          <ellipse cx="262" cy="170" rx="22" ry="40" fill="#b87252" opacity="0.35" />

          {/* Eyebrows */}
          <path d="M178 138 Q188 133 200 136" stroke="#3d2010" strokeWidth="3" strokeLinecap="round" fill="none" />
          <path d="M220 136 Q232 133 242 138" stroke="#3d2010" strokeWidth="3" strokeLinecap="round" fill="none" />

          {/* Eyes */}
          <ellipse cx="188" cy="152" rx="11" ry="9" fill="#fff" />
          <ellipse cx="232" cy="152" rx="11" ry="9" fill="#fff" />
          {/* Irises */}
          <ellipse cx="190" cy="154" rx="7" ry="7" fill="#3d2010" />
          <ellipse cx="234" cy="154" rx="7" ry="7" fill="#3d2010" />
          {/* Pupils */}
          <ellipse cx="191" cy="155" rx="3.5" ry="3.5" fill="#0d0804" />
          <ellipse cx="235" cy="155" rx="3.5" ry="3.5" fill="#0d0804" />
          {/* Eye shine */}
          <ellipse cx="193" cy="152" rx="1.5" ry="1.5" fill="white" opacity="0.9" />
          <ellipse cx="237" cy="152" rx="1.5" ry="1.5" fill="white" opacity="0.9" />

          {/* Nose */}
          <path d="M205 165 Q202 178 198 183 Q205 187 222 183 Q218 178 215 165" fill="#b87252" opacity="0.5" />

          {/* Lips — slightly open (speaking) */}
          <path d="M196 198 Q210 205 224 198" stroke="#a0503a" strokeWidth="2.5" strokeLinecap="round" fill="none" />
          <ellipse cx="210" cy="200" rx="12" ry="5" fill="#c0604a" opacity="0.8" />

          {/* Cheeks blush */}
          <ellipse cx="172" cy="180" rx="14" ry="9" fill="#e8807a" opacity="0.22" />
          <ellipse cx="248" cy="180" rx="14" ry="9" fill="#e8807a" opacity="0.22" />

          {/* Hair — front top */}
          <path d="M148 128 Q155 90 210 84 Q265 90 272 128 Q260 110 210 108 Q160 110 148 128 Z" fill="#1a0e07" />

          {/* Shirt / body — blue-purple blazer */}
          <path
            d="M120 390 L120 295 Q125 265 160 252 L190 244 L210 258 L230 244 L260 252 Q295 265 300 295 L300 390 Z"
            fill="#3a5fb0"
          />
          {/* Blazer lapels */}
          <path d="M190 244 L210 290 L195 260 Z" fill="#2d4f96" />
          <path d="M230 244 L210 290 L225 260 Z" fill="#2d4f96" />

          {/* Shirt collar (light teal underneath) */}
          <path d="M196 248 L210 275 L224 248 Q210 245 196 248Z" fill="#7ab8c8" opacity="0.7" />

          {/* ID badge on blazer */}
          <rect x="198" y="292" width="24" height="14" rx="3" fill="#e8eeff" opacity="0.85" />
          <rect x="201" y="295" width="14" height="2" rx="1" fill="#8899cc" />
          <rect x="201" y="299" width="10" height="2" rx="1" fill="#8899cc" />

          {/* Right hand gesture — touching chest */}
          <ellipse cx="240" cy="330" rx="26" ry="18" fill="#c8845a" opacity="0.95" transform="rotate(-25, 240, 330)" />
          <ellipse cx="248" cy="315" rx="8" ry="14" fill="#c8845a" transform="rotate(-10,248,315)" />
          <ellipse cx="258" cy="318" rx="7" ry="13" fill="#c8845a" transform="rotate(-5,258,318)" />
          <ellipse cx="263" cy="327" rx="6" ry="11" fill="#c8845a" transform="rotate(5,263,327)" />
        </svg>

        {/* ── Waveform bar ── */}
        <div
          className="absolute bottom-0 inset-x-0 flex items-center justify-center gap-[6px] px-10"
          style={{
            height: '80px',
            background: 'rgba(10, 8, 40, 0.82)',
            backdropFilter: 'blur(8px)',
          }}
        >
          {[8, 18, 28, 14, 36, 24, 40, 18, 30, 12, 22].map((h, i) => (
            <div
              key={i}
              ref={(el) => (barsRef.current[i] = el)}
              style={{
                width: '5px',
                height: `${h}px`,
                borderRadius: '9999px',
                background: i === 4 || i === 6
                  ? 'white'
                  : 'rgba(255,255,255,0.55)',
                transition: 'height 0.1s ease',
              }}
            />
          ))}
        </div>
      </div>
    </div>
  )
}
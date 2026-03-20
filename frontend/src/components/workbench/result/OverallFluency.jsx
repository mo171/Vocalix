'use client'

export default function OverallFluency({ score, label }) {
  const radius = 44
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (score / 100) * circumference

  return (
    <div
      className="rounded-2xl p-6 flex flex-col items-center gap-4 text-center"
      style={{
        background: 'linear-gradient(135deg, #4a40e0 0%, #6448b2 100%)',
        boxShadow: '0 8px 32px 0 rgba(74,64,224,0.25)',
      }}
    >
      <p className="text-[10px] font-bold uppercase tracking-widest" style={{ color: 'rgba(255,255,255,0.65)' }}>
        Overall Fluency
      </p>

      {/* Circular progress */}
      <div className="relative w-28 h-28 flex items-center justify-center">
        <svg width="112" height="112" className="absolute -rotate-90">
          {/* Track */}
          <circle
            cx="56" cy="56" r={radius}
            fill="none"
            stroke="rgba(255,255,255,0.15)"
            strokeWidth="8"
          />
          {/* Progress */}
          <circle
            cx="56" cy="56" r={radius}
            fill="none"
            stroke="#fd8bca"
            strokeWidth="8"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            style={{ transition: 'stroke-dashoffset 1s ease' }}
          />
        </svg>
        <div className="text-center">
          <span className="font-display font-extrabold text-4xl text-white">{score}</span>
          <span className="block text-xs font-medium" style={{ color: 'rgba(255,255,255,0.60)' }}>/ 100</span>
        </div>
      </div>

      <p className="text-sm leading-relaxed font-medium text-white max-w-[180px]">
        {label}
      </p>
    </div>
  )
}
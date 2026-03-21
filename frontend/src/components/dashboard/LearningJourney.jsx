import Link from 'next/link'

function buildSteps(totalSessions) {
  const index = Math.min(3, Math.floor((totalSessions || 0) / 3))
  const labels = [
    'Pronunciation\nBasics',
    'Fluency\nImprovement',
    'Confidence\nBuilding',
    'Advanced\nSpeaking',
  ]

  return labels.map((label, i) => ({
    label,
    done: i < index,
    current: i === index,
  }))
}

export default function LearningJourney({ totalSessions = 0 }) {
  const steps = buildSteps(totalSessions)

  return (
    <div
      className="rounded-2xl p-5 transition-transform duration-200 hover:-translate-y-0.5 md:p-6"
      style={{ background: '#ffffff', boxShadow: '0 2px 12px 0 rgba(74,64,224,0.06)' }}
    >
      <div className="mb-5 flex items-center justify-between gap-3">
        <h3 className="font-display font-bold text-base" style={{ color: '#282f3f' }}>
          Your Learning Journey
        </h3>
        <Link href="/progress" className="shrink-0 text-xs font-semibold hover:underline" style={{ color: '#4a40e0' }}>
          View Full Roadmap →
        </Link>
      </div>

      <div className="relative overflow-x-auto pb-1">
        <div className="relative flex min-w-130 items-start justify-between pr-2 md:min-w-0 md:pr-0">
        {/* Connecting line */}
        <div
          className="absolute top-5 left-0 right-0 h-0.5"
          style={{ background: '#e1e8ff', zIndex: 0 }}
        />
        {/* Progress line (fills first segment) */}
        <div
          className="absolute top-5 left-0 h-0.5"
          style={{ width: '33%', background: '#4a40e0', zIndex: 1 }}
        />

        {steps.map((step, i) => (
          <div key={i} className="relative z-10 flex flex-1 flex-col items-center gap-2">
            {/* Circle */}
            <div
              className="w-10 h-10 rounded-full flex items-center justify-center"
              style={{
                background: step.done
                  ? '#4a40e0'
                  : step.current
                  ? '#ffffff'
                  : '#f5f6ff',
                border: step.current
                  ? '2.5px solid #4a40e0'
                  : step.done
                  ? 'none'
                  : '2px solid #d9e2fd',
              }}
            >
              {step.done ? (
                <svg width="16" height="16" viewBox="0 0 24 24" fill="white">
                  <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z" />
                </svg>
              ) : step.current ? (
                <svg width="16" height="16" viewBox="0 0 24 24" fill="#4a40e0">
                  <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-7 3c1.93 0 3.5 1.57 3.5 3.5S13.93 13 12 13s-3.5-1.57-3.5-3.5S10.07 6 12 6zm7 13H5v-.23c0-.62.28-1.2.76-1.58C7.47 15.82 9.64 15 12 15s4.53.82 6.24 2.19c.48.38.76.97.76 1.58V19z" />
                </svg>
              ) : (
                <svg width="16" height="16" viewBox="0 0 24 24" fill="#d9e2fd">
                  <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" />
                </svg>
              )}
            </div>

            {/* Current badge */}
            {step.current && (
              <span
                className="absolute -top-5 text-[9px] font-bold uppercase tracking-widest px-2 py-0.5 rounded-full"
                style={{ background: '#4a40e0', color: 'white' }}
              >
                Current
              </span>
            )}

            {/* Label */}
            <p
              className="text-[11px] text-center leading-snug whitespace-pre-line"
              style={{
                color: step.current ? '#4a40e0' : step.done ? '#282f3f' : '#a6adc1',
                fontWeight: step.current ? 600 : 400,
              }}
            >
              {step.label}
            </p>
          </div>
        ))}
        </div>
      </div>
    </div>
  )
}
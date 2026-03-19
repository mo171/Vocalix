export default function TranscriptPill({ transcript }) {
  const { original, corrected, tag } = transcript

  return (
    <div
      className="flex w-full max-w-xl flex-wrap items-start gap-2.5 rounded-2xl px-3 py-2.5 sm:flex-nowrap sm:items-center sm:gap-3 sm:px-4 sm:py-3"
      style={{
        background: 'rgba(22,27,39,0.95)',
        border: '1px solid rgba(255,255,255,0.08)',
        backdropFilter: 'blur(16px)',
        boxShadow: '0 8px 32px 0 rgba(0,0,0,0.4)',
      }}
    >
      {/* Edit icon */}
      <div
        className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg"
        style={{ background: 'rgba(74,64,224,0.25)' }}
      >
        <svg width="13" height="13" viewBox="0 0 24 24" fill="#a78bfa">
          <path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04c.39-.39.39-1.02 0-1.41l-2.34-2.34c-.39-.39-1.02-.39-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z" />
        </svg>
      </div>

      {/* Text */}
      <div className="flex-1 min-w-0">
        {/* Original with arrow */}
        <div className="mb-0.5 flex items-center gap-1.5 text-[11px] sm:text-xs">
          <span style={{ color: '#64748b' }}>{original}</span>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="#4a5568">
            <path d="M12 4l-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z" />
          </svg>
        </div>
        {/* Corrected */}
        <div className="flex items-center gap-1.5">
          <p className="text-[13px] font-semibold sm:text-sm" style={{ color: '#e2e8f0' }}>
            {corrected.split(' ').map((word, i) => {
              const isHighlighted = ['went', 'has', 'were', 'was', 'had'].includes(word.toLowerCase().replace(/[^a-z]/g, ''))
              return (
                <span
                  key={i}
                  style={{
                    color: isHighlighted ? '#4ade80' : '#e2e8f0',
                    fontWeight: isHighlighted ? 700 : 500,
                  }}
                >
                  {word}{' '}
                </span>
              )
            })}
          </p>
          <span style={{ color: '#22c55e', fontSize: '14px' }}>●</span>
        </div>
      </div>

      {/* Grammar tag */}
      {tag && (
        <div className="shrink-0 text-left sm:text-right">
          <p className="text-[10px] font-bold uppercase tracking-widest" style={{ color: '#64748b' }}>
            Grammar
          </p>
          <p className="text-xs font-medium" style={{ color: '#94a3b8' }}>{tag}</p>
        </div>
      )}
    </div>
  )
}
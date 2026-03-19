export default function ReportHeader({ report }) {
  return (
    <div className="flex flex-col gap-4">
      {/* AI Generated badge */}
      <div className="flex items-center gap-1.5">
        <svg width="13" height="13" viewBox="0 0 24 24" fill="#4a40e0">
          <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 14.5v-9l6 4.5-6 4.5z" />
        </svg>
        <span
          className="text-[10px] font-bold uppercase tracking-widest"
          style={{ color: '#4a40e0' }}
        >
          AI Generated Insights
        </span>
      </div>

      {/* Title */}
      <h1
        className="font-display font-extrabold"
        style={{
          fontSize: 'clamp(1.8rem, 4vw, 2.4rem)',
          color: '#282f3f',
          letterSpacing: '-0.03em',
          lineHeight: 1.1,
        }}
      >
        English Tutor Session Report
      </h1>

      {/* Meta row */}
      <div className="flex items-center gap-5 flex-wrap">
        <MetaItem icon="calendar" text={report.date} />
        <MetaItem icon="clock" text={report.duration} />
        <MetaItem icon="person" text={report.tutor} />
      </div>

      {/* Divider */}
      <div className="w-full h-px" style={{ background: 'rgba(166,173,193,0.18)' }} />
    </div>
  )
}

function MetaItem({ icon, text }) {
  const icons = {
    calendar: (
      <svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor">
        <path d="M19 3h-1V1h-2v2H8V1H6v2H5c-1.11 0-1.99.9-1.99 2L3 19c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm0 16H5V8h14v11zM7 10h5v5H7z" />
      </svg>
    ),
    clock: (
      <svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor">
        <path d="M11.99 2C6.47 2 2 6.48 2 12s4.47 10 9.99 10C17.52 22 22 17.52 22 12S17.52 2 11.99 2zM12 20c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm.5-13H11v6l5.25 3.15.75-1.23-4.5-2.67V7z" />
      </svg>
    ),
    person: (
      <svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor">
        <path d="M12 12c2.21 0 4-1.79 4-4S14.21 4 12 4 8 5.79 8 8s1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" />
      </svg>
    ),
  }

  return (
    <div className="flex items-center gap-1.5" style={{ color: '#a6adc1' }}>
      {icons[icon]}
      <span className="text-xs font-medium">{text}</span>
    </div>
  )
}
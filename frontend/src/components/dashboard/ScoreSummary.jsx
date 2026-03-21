export default function ScoreSummary({ profile = {} }) {
  const scores = [
    { label: 'PRONUNCIATION', score: Math.round(profile.avg_pronunciation || 0), total: 100, color: '#4a40e0' },
    { label: 'FLUENCY', score: Math.round(profile.avg_fluency || 0), total: 100, color: '#4a40e0' },
    { label: 'GRAMMAR', score: Math.round(profile.avg_grammar || 0), total: 100, color: '#4a40e0' },
    { label: 'VOCABULARY', score: Math.round(profile.avg_vocabulary || 0), total: 100, color: '#4a40e0' },
  ]

  return (
    <div
      className="flex flex-col gap-4 rounded-2xl p-5 transition-transform duration-200 hover:-translate-y-0.5"
      style={{ background: '#ffffff', boxShadow: '0 2px 12px 0 rgba(74,64,224,0.06)' }}
    >
      <h3 className="font-display font-bold text-sm" style={{ color: '#282f3f' }}>
        Score Summary
      </h3>

      <div className="flex flex-col gap-4">
        {scores.map((s) => (
          <div key={s.label} className="flex flex-col gap-1.5">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-bold uppercase tracking-widest" style={{ color: '#a6adc1' }}>
                {s.label}
              </span>
              <span className="text-xs font-bold" style={{ color: '#282f3f' }}>
                {s.score}/{s.total}
              </span>
            </div>
            {/* Progress bar */}
            <div className="w-full h-1.5 rounded-full" style={{ background: '#edf0ff' }}>
              <div
                className="h-1.5 rounded-full transition-all duration-700"
                style={{ width: `${s.score}%`, background: s.color }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
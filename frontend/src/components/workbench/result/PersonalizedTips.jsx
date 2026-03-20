const iconMap = {
  person: (
    <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 12c2.21 0 4-1.79 4-4S14.21 4 12 4 8 5.79 8 8s1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" />
    </svg>
  ),
  mic: (
    <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z" />
    </svg>
  ),
}

export default function PersonalizedTips({ tips }) {
  return (
    <div
      className="rounded-2xl p-5 flex flex-col gap-4"
      style={{ background: '#ffffff', boxShadow: '0 2px 12px 0 rgba(74,64,224,0.06)', border: '1px solid rgba(166,173,193,0.12)' }}
    >
      <p className="text-[10px] font-bold uppercase tracking-widest" style={{ color: '#a6adc1' }}>
        Personalized Tips
      </p>

      <div className="flex flex-col gap-3">
        {tips.map((tip, i) => (
          <div key={i} className="flex items-start gap-3">
            <div
              className="w-8 h-8 rounded-xl flex items-center justify-center flex-shrink-0"
              style={{ background: tip.bg, color: tip.color }}
            >
              {iconMap[tip.icon]}
            </div>
            <div>
              <p className="text-sm font-bold" style={{ color: '#282f3f' }}>{tip.title}</p>
              <p className="text-xs mt-0.5 leading-snug" style={{ color: '#a6adc1' }}>{tip.desc}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
const history = [
  {
    icon: '✅',
    iconBg: '#d3f4e8',
    title: 'IELTS Intro Session',
    subtitle: 'Oct 25 • Band Score: 7.5',
    action: 'Review',
    actionColor: '#4a40e0',
  },
  {
    icon: '😊',
    iconBg: '#fef3c7',
    title: 'Vocabulary Drill',
    subtitle: 'Oct 22 • AI Analysis Pending',
    action: 'View',
    actionColor: '#4a40e0',
  },
]

export default function RecentHistory() {
  return (
    <div className="flex flex-col gap-3">
      <h3
        className="font-display font-bold text-base flex items-center gap-2"
        style={{ color: '#282f3f' }}
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="#4a40e0">
          <path d="M11.99 2C6.47 2 2 6.48 2 12s4.47 10 9.99 10C17.52 22 22 17.52 22 12S17.52 2 11.99 2zM12 20c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm.5-13H11v6l5.25 3.15.75-1.23-4.5-2.67V7z" />
        </svg>
        Recent Performance History
      </h3>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {history.map((h) => (
          <div
            key={h.title}
            className="flex items-center justify-between rounded-xl p-4 transition-transform duration-200 hover:-translate-y-0.5"
            style={{ background: '#ffffff', boxShadow: '0 1px 8px 0 rgba(74,64,224,0.05)' }}
          >
            <div className="flex items-center gap-3">
              <div
                className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-lg"
                style={{ background: h.iconBg }}
              >
                {h.icon}
              </div>
              <div>
                <p className="text-sm font-semibold" style={{ color: '#282f3f' }}>{h.title}</p>
                <p className="text-xs" style={{ color: '#a6adc1' }}>{h.subtitle}</p>
              </div>
            </div>
            <button className="text-xs font-bold hover:underline" style={{ color: h.actionColor }}>
              {h.action}
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}
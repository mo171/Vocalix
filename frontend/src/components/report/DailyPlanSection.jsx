const taskIcons = {
  shadow: (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.91-3c-.49 0-.9.36-.98.85C16.52 14.2 14.47 16 12 16s-4.52-1.8-4.93-4.15c-.08-.49-.49-.85-.98-.85-.61 0-1.09.54-1 1.14.49 3 2.89 5.35 5.91 5.78V20c0 .55.45 1 1 1s1-.45 1-1v-2.08c3.02-.43 5.42-2.78 5.91-5.78.1-.6-.39-1.14-1-1.14z" />
    </svg>
  ),
  journal: (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
      <path d="M14 2H6c-1.1 0-1.99.9-1.99 2L4 20c0 1.1.89 2 1.99 2H18c1.1 0 2-.9 2-2V8l-6-6zm2 16H8v-2h8v2zm0-4H8v-2h8v2zm-3-5V3.5L18.5 9H13z" />
    </svg>
  ),
  drill: (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 3v10.55c-.59-.34-1.27-.55-2-.55-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4V7h4V3h-6z" />
    </svg>
  ),
}

export default function DailyPlanSection({ tasks }) {
  return (
    <div className="flex flex-col gap-4">
      <div>
        <h2
          className="font-display font-bold text-lg"
          style={{ color: '#282f3f', letterSpacing: '-0.01em' }}
        >
          Your Daily Practice Plan
        </h2>
        <p className="text-xs mt-1" style={{ color: '#a6adc1' }}>
          These tasks are personalized based on your conversation.
        </p>
      </div>

      <div className="flex flex-col gap-3">
        {tasks.map((task, i) => (
          <div
            key={i}
            className="flex items-start gap-4 rounded-xl p-4 transition-transform duration-200 hover:-translate-y-px hover:shadow-[0_10px_20px_rgba(74,64,224,0.08)]"
            style={{
              background: '#f8f9ff',
              border: '1px solid rgba(166,173,193,0.18)',
            }}
          >
            {/* Icon */}
            <div
              className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl"
              style={{ background: task.bg, color: task.color }}
            >
              {taskIcons[task.icon]}
            </div>

            {/* Text */}
            <div className="flex-1 min-w-0">
              <p
                className="text-sm font-semibold"
                style={{ color: '#282f3f' }}
              >
                {task.title}
              </p>
              <p
                className="text-xs mt-1 leading-relaxed"
                style={{ color: '#a6adc1' }}
              >
                {task.desc}
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
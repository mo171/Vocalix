import { InlineLoader } from '@/components/shared/Loaders'

export default function TodaysTasks({ tasks = [], onCompleteTask, completingTaskId = null, xpReward = null }) {
  const mappedTasks = tasks.map((task) => ({
    id: task.id,
    icon: '🎯',
    iconBg: '#e8e7ff',
    title: task.title,
    desc: task.description,
    time: task.category?.toUpperCase() || 'TASK',
    xp: `+${task.xp_reward || 0} XP`,
    timeColor: '#4a40e0',
    timeBg: '#e8e7ff',
  }))

  return (
    <div className="flex flex-col gap-3">
      <h3
        className="font-display font-bold text-base flex items-center gap-2"
        style={{ color: '#282f3f' }}
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="#4a40e0">
          <path d="M19 3h-4.18C14.4 1.84 13.3 1 12 1c-1.3 0-2.4.84-2.82 2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-7 0c.55 0 1 .45 1 1s-.45 1-1 1-1-.45-1-1 .45-1 1-1zm2 14H7v-2h7v2zm3-4H7v-2h10v2zm0-4H7V7h10v2z" />
        </svg>
        Today's Tasks
      </h3>

      {xpReward ? (
        <div className="inline-flex items-center rounded-full bg-[#d3f4e8] px-3 py-1 text-xs font-bold text-[#1e7d5a]">
          +{xpReward} XP earned
        </div>
      ) : null}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {mappedTasks.length === 0 ? (
          <div
            className="rounded-xl p-4 text-sm"
            style={{ background: '#ffffff', boxShadow: '0 1px 8px 0 rgba(74,64,224,0.05)', color: '#545b6d' }}
          >
            No tasks for today yet.
          </div>
        ) : mappedTasks.map((t, idx) => (
          <div
            key={t.id ?? `${t.title}-${idx}`}
            onClick={() => onCompleteTask?.(t.id)}
            className="flex flex-col gap-3 p-4 rounded-xl cursor-pointer transition-all hover:-translate-y-0.5"
            style={{ background: '#ffffff', boxShadow: '0 1px 8px 0 rgba(74,64,224,0.05)' }}
          >
            <div className="flex items-start gap-3">
              <div
                className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-base"
                style={{ background: t.iconBg }}
              >
                {t.icon}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-semibold" style={{ color: '#282f3f' }}>{t.title}</p>
                <p className="text-xs mt-0.5 leading-snug" style={{ color: '#a6adc1' }}>{t.desc}</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <span
                className="text-[10px] font-bold px-2.5 py-1 rounded-full"
                style={{ background: t.timeBg, color: t.timeColor }}
              >
                {t.time}
              </span>
              <span
                className="text-[10px] font-bold px-2.5 py-1 rounded-full"
                style={{ background: '#f5f6ff', color: '#545b6d' }}
              >
                {t.xp}
              </span>
              {completingTaskId === t.id ? <InlineLoader /> : null}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
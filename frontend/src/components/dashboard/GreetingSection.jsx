export default function GreetingSection({ fullName = 'Learner', proficiencyLevel = 'Developing Fluency' }) {
  return (
    <div className="flex flex-col gap-2">
      {/* Badge */}
      <span
        className="inline-flex items-center gap-1.5 self-start text-[11px] font-bold uppercase tracking-widest px-3 py-1 rounded-full"
        style={{ background: '#e8e7ff', color: '#4a40e0' }}
      >
        <span className="w-1.5 h-1.5 rounded-full bg-current" />
        {proficiencyLevel}
      </span>

      <h1
        className="font-display font-extrabold text-3xl md:text-4xl flex items-center gap-2"
        style={{ color: '#282f3f', letterSpacing: '-0.02em' }}
      >
        Good Evening, {fullName}
        <span>👋</span>
      </h1>

      <p className="text-sm" style={{ color: '#545b6d' }}>
        Your pronunciation has improved by{' '}
        <span className="font-bold" style={{ color: '#4a40e0' }}>12%</span>{' '}
        this week. Ready to tackle today's confidence building exercise?
      </p>
    </div>
  )
}
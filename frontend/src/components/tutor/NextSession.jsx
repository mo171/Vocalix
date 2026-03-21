import { ButtonLoader } from '@/components/shared/Loaders'

export default function NextSession({ onJoinSession, joining = false }) {
  return (
    <div
      className="flex flex-col gap-4 rounded-[20px] p-4 transition-transform duration-200 hover:-translate-y-0.5 sm:p-5 md:p-6"
      style={{ background: '#ffffff', boxShadow: '0 2px 12px 0 rgba(74,64,224,0.06)' }}
    >
      {/* Upcoming event label */}
      <div className="flex items-center gap-1.5">
        <span
          className="w-1.5 h-1.5 rounded-full"
          style={{ background: '#4a40e0' }}
        />
        <span
          className="text-[10px] font-bold uppercase tracking-widest"
          style={{ color: '#545b6d' }}
        >
          Upcoming Event
        </span>
      </div>

      {/* Session title + date */}
      <div>
        <h2
          className="font-display text-[30px] font-bold leading-none sm:text-[34px] md:text-[38px]"
          style={{ color: '#282f3f', letterSpacing: '-0.01em' }}
        >
          Your Next Session
        </h2>
        <p
          className="mt-1 font-display text-[34px] font-extrabold leading-none sm:text-[38px] md:text-[44px]"
          style={{ color: '#4a40e0', letterSpacing: '-0.02em' }}
        >
          Saturday, 7:00 PM
        </p>
      </div>

      {/* Availability badge */}
      <div
        className="flex items-center gap-2 px-4 py-2.5 rounded-xl self-start"
        style={{ background: '#f5f6ff', border: '1px solid rgba(166,173,193,0.20)' }}
      >
        <svg width="14" height="14" viewBox="0 0 24 24" fill="#4a40e0">
          <path d="M19 3h-1V1h-2v2H8V1H6v2H5c-1.11 0-1.99.9-1.99 2L3 19c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm0 16H5V8h14v11zM7 10h5v5H7z" />
        </svg>
        <span className="text-[13px] font-medium" style={{ color: '#5c6681' }}>
          Available on scheduled day
        </span>
      </div>

      {/* Info text */}
      <p className="text-[11px] leading-relaxed" style={{ color: '#9ba4bd' }}>
        Session unlocks for 24 hours on your scheduled day. Our AI tutor will evaluate
        your speaking patterns and provide real-time feedback during this intensive module.
      </p>

      {/* Action buttons */}
      <div className="mt-1 flex flex-col items-stretch gap-2.5 sm:flex-row sm:flex-wrap sm:items-center sm:gap-3">
        <button
          onClick={onJoinSession}
          disabled={joining}
          className="rounded-xl px-5 py-2.5 text-sm font-semibold transition-all duration-200 hover:-translate-y-px sm:w-auto"
          style={{
            background: '#eceff8',
            color: '#adb4c8',
            border: '1.5px solid rgba(166,173,193,0.20)',
          }}
        >
          <span className="inline-flex items-center gap-2">
            {joining ? <ButtonLoader className="border-t-[#adb4c8]" /> : null}
            Join Session
          </span>
        </button>
        <button
          className="rounded-xl px-2 py-2 text-left text-sm font-semibold transition-all duration-200 hover:-translate-y-px hover:opacity-80"
          style={{ background: 'transparent', color: '#4a40e0' }}
        >
          Reschedule Session
        </button>
      </div>
    </div>
  )
}
import Link from 'next/link'

export default function ExtraPracticeCard() {
  return (
    <div
      className="flex flex-col gap-4 rounded-2xl p-5 transition-transform duration-200 hover:-translate-y-0.5"
      style={{
        background: 'linear-gradient(135deg, #4a40e0 0%, #6448b2 100%)',
        boxShadow: '0 8px 32px 0 rgba(74,64,224,0.25)',
      }}
    >
      {/* Flash icon */}
      <div
        className="w-10 h-10 rounded-xl flex items-center justify-center"
        style={{ background: 'rgba(255,255,255,0.18)' }}
      >
        <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
          <path d="M7 2v11h3v9l7-12h-4l4-8z" />
        </svg>
      </div>

      {/* Text */}
      <div className="flex flex-col gap-1.5">
        <h3
          className="font-display text-[30px] font-extrabold leading-[1.05] text-white sm:text-[34px] md:text-[36px]"
          style={{ letterSpacing: '-0.02em' }}
        >
          Want extra practice?
        </h3>
        <p className="text-[12px] leading-relaxed" style={{ color: 'rgba(255,255,255,0.72)' }}>
          Don't wait for your scheduled session. Jump into a friendly conversation to refine your skills right now.
        </p>
      </div>

      {/* CTA */}
      <Link href="/tutor/session/new">
        <button
          className="w-full rounded-xl py-3 text-sm font-bold transition-all duration-200 hover:-translate-y-px hover:opacity-90 active:scale-95"
          style={{
            background: '#ffffff',
            color: '#4a40e0',
          }}
        >
          Start Friendly Conversation
        </button>
      </Link>
    </div>
  )
}
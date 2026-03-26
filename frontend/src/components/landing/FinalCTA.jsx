import Link from 'next/link'
import { Button } from '@/components/ui/button'

export default function FinalCTA() {
  return (
    <section className="landing-soft-section pb-20 pt-8 md:px-6 md:pb-24">
      <div className="landing-shell max-md:w-[calc(100%-32px)]">
        <div
          className="relative overflow-hidden rounded-[56px] px-2 py-10 text-center md:rounded-[56px] md:px-0 md:py-16"
          style={{
            background: 'linear-gradient(125deg, #4d44e8 0%, #5a48b7 54%, #7347bb 100%)',
          }}
        >
          {/* Confetti shapes (static for now) */}
          <div className="pointer-events-none absolute inset-0 z-0">
            {/* Add more confetti as needed for realism */}
            <span className="absolute left-1/4 top-8 block h-2 w-2 rounded bg-[#f4a43d] opacity-80" />
            <span className="absolute right-1/3 top-16 block h-2 w-2 rounded bg-[#5fd1b7] opacity-80" />
            <span className="absolute left-1/2 top-1/4 block h-2 w-2 rounded bg-[#e86d7b] opacity-80" />
            <span className="absolute right-1/4 top-1/2 block h-2 w-2 rounded bg-[#b7a6f7] opacity-80" />
            <span className="absolute left-1/3 bottom-8 block h-2 w-2 rounded bg-[#f4a43d] opacity-80" />
            <span className="absolute right-1/2 bottom-12 block h-2 w-2 rounded bg-[#5fd1b7] opacity-80" />
            {/* ...more confetti dots for realism... */}
          </div>

          {/* Floating gamepad icon */}
          <div className="relative z-10 flex justify-center">
            <span style={{fontSize:56, marginBottom:16, animation:'floatShape 3s ease-in-out infinite', display:'inline-block'}} role="img" aria-label="gamepad">🎮</span>
          </div>

          <h2 className="landing-display relative z-10 mx-auto max-w-[900px] text-[48px] font-extrabold leading-[1.08] tracking-[-0.03em] text-white md:text-[64px]">
            Your English Quest Begins Today
          </h2>
          <p className="relative z-10 mx-auto mb-8 mt-4 max-w-[700px] text-[20px] leading-[1.55] text-white/90 md:mb-10 md:text-[24px]">
            Join 10,000+ learners who turned fluency from a dream into a daily game — and won.
          </p>

          {/* CTA Buttons */}
          <div className="relative z-10 mx-auto mb-8 flex max-w-[700px] flex-wrap justify-center gap-4">
            <Link href="/signup" className="w-full md:w-auto">
              <Button variant="landingWhite" size="landing" className="w-full md:min-w-[260px] rounded-full px-8 py-4 text-[20px] font-extrabold flex items-center gap-2 shadow-lg">
                <span className="text-[22px]">🎮</span>
                <span className="ml-1 mr-2">Start Free Quest</span>
                <span className="ml-2 text-[22px]">→</span>
              </Button>
            </Link>
            <Link href="/signup?plan=pro" className="w-full md:w-auto">
              <Button variant="landingOutline" size="landing" className="w-full md:min-w-[260px] rounded-full px-8 py-4 text-[20px] font-extrabold flex items-center gap-2 border-white/60 text-white shadow-lg">
                <span className="text-[22px]">⚡</span>
                <span className="ml-1">Upgrade to Pro</span>
              </Button>
            </Link>
          </div>

          {/* Achievement badges */}
          <div className="relative z-10 mx-auto flex max-w-[900px] flex-wrap justify-center gap-4">
            <span className="ach-badge flex items-center gap-2 rounded-full border border-white/30 bg-white/10 px-5 py-2 text-[16px] font-semibold text-white shadow-sm">
              <span className="text-[20px]">🔥</span> No. 1 Streak Today: 312 Days
            </span>
            <span className="ach-badge flex items-center gap-2 rounded-full border border-white/30 bg-white/10 px-5 py-2 text-[16px] font-semibold text-white shadow-sm">
              <span className="text-[20px]">🏆</span> Top League: Diamond
            </span>
            <span className="ach-badge flex items-center gap-2 rounded-full border border-white/30 bg-white/10 px-5 py-2 text-[16px] font-semibold text-white shadow-sm">
              <span className="text-[20px]">⚡</span> XP Earned Today: 48,000
            </span>
          </div>
        </div>
      </div>
    </section>
  )
}
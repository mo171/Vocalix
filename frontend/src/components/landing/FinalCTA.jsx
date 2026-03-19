import Link from 'next/link'
import { Button } from '@/components/ui/button'

export default function FinalCTA() {
  return (
    <section className="landing-soft-section pb-20 pt-8 md:px-6 md:pb-24">
      <div className="landing-shell max-md:w-[calc(100%-32px)]">
        <div
          className="relative overflow-hidden rounded-[36px] px-5 py-14 text-center md:rounded-[52px] md:px-16 md:py-20"
          style={{
            background: 'linear-gradient(105deg, #4d44e8 0%, #5a48b7 100%)',
          }}
        >
          <div className="absolute -left-20 -top-16 h-72 w-72 rounded-full bg-white/10 blur-2xl" />
          <div className="absolute -right-20 -bottom-24 h-72 w-72 rounded-full bg-white/10 blur-2xl" />

          <h2 className="relative mx-auto max-w-[840px] font-display text-[38px] font-extrabold leading-[1.08] tracking-[-0.03em] text-white md:text-[64px]">
            Start your journey to confident English today.
          </h2>
          <p className="relative mx-auto mb-8 mt-4 max-w-[840px] text-[16px] leading-[1.55] text-white/80 md:mb-10 md:text-[24px]">
            Join 10,000+ learners who are conquering their fear of speaking.
          </p>

          <div className="relative mx-auto flex max-w-[760px] flex-wrap justify-center gap-3 rounded-[18px] border border-white/8 bg-white/10 px-4 py-5 backdrop-blur-sm md:gap-4 md:rounded-[22px] md:px-8 md:py-8">
            <Link href="/signup" className="w-full md:w-auto">
              <Button variant="landingWhite" size="landing" className="w-full md:min-w-[216px]">Start Free</Button>
            </Link>
            <Link href="/signup?plan=pro" className="w-full md:w-auto">
              <Button variant="landingOutline" size="landing" className="w-full md:min-w-[254px]">Upgrade to Pro</Button>
            </Link>
          </div>
        </div>
      </div>
    </section>
  )
}
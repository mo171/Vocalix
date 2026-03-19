import Link from 'next/link'
import { Button } from '@/components/ui/button'

export default function FinalCTA() {
  return (
    <section className="landing-soft-section px-6 pb-20 pt-8 md:pb-24">
      <div className="landing-shell">
        <div
          className="relative overflow-hidden rounded-[52px] px-6 py-20 text-center md:px-16"
          style={{
            background: 'linear-gradient(105deg, #4d44e8 0%, #5a48b7 100%)',
          }}
        >
          <div className="absolute -left-20 -top-16 h-72 w-72 rounded-full bg-white/10 blur-2xl" />
          <div className="absolute -right-20 -bottom-24 h-72 w-72 rounded-full bg-white/10 blur-2xl" />

          <h2 className="relative mx-auto max-w-[840px] font-display text-[52px] font-extrabold leading-[1.05] tracking-[-0.03em] text-white md:text-[64px]">
            Start your journey to confident English today.
          </h2>
          <p className="relative mx-auto mb-10 mt-4 max-w-[840px] text-[16px] leading-[1.45] text-white/75 md:text-[24px]">
            Join 10,000+ learners who are conquering their fear of speaking.
          </p>

          <div className="relative mx-auto flex max-w-[760px] flex-wrap justify-center gap-4 rounded-[22px] border border-white/8 bg-white/10 px-8 py-8 backdrop-blur-sm">
            <Link href="/signup">
              <Button variant="landingWhite" size="landing" className="min-w-[216px]">Start Free</Button>
            </Link>
            <Link href="/signup?plan=pro">
              <Button variant="landingOutline" size="landing" className="min-w-[254px]">Upgrade to Pro</Button>
            </Link>
          </div>
        </div>
      </div>
    </section>
  )
}
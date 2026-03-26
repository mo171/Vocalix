import HeroLeftContent from '@/components/landing/HeroLeftContent'
import HeroLeagueCard from '@/components/landing/HeroLeagueCard'

export default function HeroSection() {
  return (
    <section className="landing-soft-section relative overflow-hidden pb-14 pt-[110px] md:min-h-[calc(100vh-68px)] md:pb-20 md:pt-[124px]">
      <div className="landing-game-bg" aria-hidden="true">
        <div className="landing-grid-overlay" />
        <div className="landing-floating-shape landing-parallax-layer" />
        <div className="landing-floating-shape" />
        <div className="landing-floating-shape landing-parallax-layer" />
        <div className="landing-floating-shape" />
      </div>

      <div className="landing-shell relative z-10">
        <div className="grid items-center gap-12 md:grid-cols-[1fr_0.9fr]">
          <HeroLeftContent />

          <div className="relative hidden justify-center md:flex md:justify-end">
            <div className="landing-float-badge absolute -left-3 top-8 hidden px-4 py-2 text-[12px] font-bold text-[#354368] md:block">
              +50 XP earned
            </div>
            <div className="landing-float-badge absolute -bottom-4 right-0 hidden px-4 py-2 text-[12px] font-bold text-[#354368] md:block" style={{ animationDelay: '0.9s' }}>
              47-day streak
            </div>
            <HeroLeagueCard />
          </div>
        </div>
      </div>

      <div className="landing-hero-separator" aria-hidden="true" />
    </section>
  )
}
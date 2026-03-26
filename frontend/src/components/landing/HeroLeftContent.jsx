import { memo } from 'react'
import Link from 'next/link'
import { ArrowRight, Play } from 'lucide-react'
import { Button } from '@/components/ui/button'

const stats = [
  { icon: '🔥', value: '47', label: 'Day Streak', mobileLabel: 'Streak' },
  { icon: '⚡', value: '3,240', label: 'XP Earned', mobileLabel: 'XP' },
  { icon: '🏆', value: 'Level 12', label: 'Conversationalist', mobileLabel: 'Conversationalist' },
]

function HeroLeftContent() {
  return (
    <div className="flex flex-col items-center gap-8 text-center md:items-start md:text-left">
      <div className="inline-flex w-fit items-center gap-2 rounded-full border-2 border-[#b8beea] bg-[#e7e9ff] px-4 py-2 text-[12px] font-black uppercase tracking-[0.1em] text-[#4d44e8]">
        <span className="h-2.5 w-2.5 rounded-full bg-[#9dd7bc]" />
        10,000+ Players Levelling Up
      </div>

      <h1 className="landing-display text-[48px] leading-[1.02] font-extrabold tracking-[-0.03em] text-[#232c44] md:text-[62px]">
        Level Up Your
        <br />
        English
        <br />
        <span className="bg-[linear-gradient(135deg,#4d44e8_0%,#973772_100%)] bg-clip-text text-transparent">One Quest at a Time</span>
      </h1>

      <p className="mx-auto max-w-[620px] text-[17px] leading-[1.52] font-semibold text-[#5f6e8e] md:mx-0 md:text-[18px]">
        The AI-powered English game that rewards your progress, unlocks new skills, and turns fluency into a daily adventure.
      </p>

      <div className="grid w-full grid-cols-3 gap-2 md:flex md:w-auto md:flex-wrap md:gap-3">
        {stats.map((item, index) => (
          <div
            key={item.label}
            className={`landing-stat-chip landing-hover-chip flex items-center gap-1.5 rounded-[12px] border-2 border-[#d4daee] px-2 py-2 md:gap-3 md:rounded-[16px] md:px-4 md:py-2.5 ${
              index === 2 ? 'hidden md:flex' : ''
            }`}
          >
            <span className="text-[16px] md:text-[20px]">{item.icon}</span>
            <div>
              <p className="text-[16px] font-black leading-none text-[#2f3856] md:text-[32px]">{item.value}</p>
              <p className="text-[9px] font-bold uppercase tracking-[0.04em] text-[#7884a1] md:text-[12px] md:tracking-[0.05em]">
                <span className="md:hidden">{item.mobileLabel}</span>
                <span className="hidden md:inline">{item.label}</span>
              </p>
            </div>
          </div>
        ))}
      </div>

      <div className="flex flex-wrap justify-center gap-4 pt-1 md:justify-start">
        <Link href="/signup">
          <Button variant="landingPrimary" size="landing" className="landing-hover-button landing-btn-primary-ref min-w-[268px] rounded-[20px] px-8 py-4 text-[18px] font-extrabold">
            🎮 Start Your Quest
            <ArrowRight size={20} />
          </Button>
        </Link>
        <Link href="#demo">
          <Button variant="landingLight" size="landing" className="landing-hover-button landing-btn-secondary-ref min-w-[206px] rounded-[20px] bg-white px-8 py-4 text-[18px] font-extrabold text-[#4d44e8]">
            <Play size={18} fill="currentColor" />
            Watch Demo
          </Button>
        </Link>
      </div>
    </div>
  )
}

export default memo(HeroLeftContent)

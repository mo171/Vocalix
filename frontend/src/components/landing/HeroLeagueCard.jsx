import { memo } from 'react'
import HeroLeagueSkillItem from '@/components/landing/HeroLeagueSkillItem'

const skills = [
  { icon: '🎤', label: 'Speaking', level: 'Lvl 9 · Expert', progress: '74%', tone: 'speaking' },
  { icon: '👂', label: 'Listening', level: 'Lvl 7 · Advanced', progress: '58%', tone: 'listening' },
  { icon: '🗣️', label: 'Pronunciation', level: 'Lvl 8 · Expert', progress: '68%', tone: 'pronunciation' },
  { icon: '✍️', label: 'Grammar', level: 'Lvl 5 · Intermediate', progress: '46%', tone: 'grammar' },
]

function HeroLeagueCard() {
  return (
    <div className="landing-card-motion landing-hover-float relative w-full max-w-[560px] rounded-[32px] border border-[#cfd6ee] bg-[#f8f9ff] px-6 py-6 shadow-[0_20px_60px_rgba(74,64,224,0.15),0_0_0_3px_rgba(74,64,224,0.08)]">
      <div className="mb-5 flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="relative flex h-12 w-12 items-center justify-center rounded-[14px] bg-[linear-gradient(135deg,#5f5ae9_0%,#4a40e0_100%)] text-[23px]">
            🧑
            <span className="absolute -bottom-1 -right-1 rounded-full bg-[#f5a623] px-1.5 text-[9px] font-black text-white">12</span>
          </div>
          <div>
            <p className="text-[30px] font-extrabold tracking-[-0.01em] text-[#2f3856] md:text-[32px]">Arjun K.</p>
            <p className="text-[16px] font-bold text-[#65708d] md:text-[18px]">Conversationalist · League A</p>
          </div>
        </div>
        <div className="rounded-[14px] border-2 border-[#f0a72f] bg-[#fff4df] px-4 py-2">
          <div className="flex items-center gap-2 text-[#e68f11]">
            <span className="text-[18px]">🔥</span>
            <p className="text-[30px] font-black leading-none md:text-[32px]">47</p>
          </div>
          <p className="mt-1 text-center text-[12px] font-extrabold uppercase tracking-[0.04em] text-[#9f7534]">Streak</p>
        </div>
      </div>

      <div className="mb-3 flex items-center justify-between gap-3">
        <p className="text-[13px] font-black uppercase tracking-[0.05em] text-[#606c8a] md:text-[15px]">⚡ XP Progress to Level 13</p>
        <p className="text-[28px] font-black text-[#4d44e8] md:text-[30px]">3,240 / 5,000</p>
      </div>

      <div className="mb-5 h-4 rounded-full bg-[#c8d2eb]">
        <div className="h-full w-[64%] rounded-full bg-[linear-gradient(90deg,#8f95ff_0%,#4d44e8_100%)]" />
      </div>

      <div className="grid grid-cols-2 gap-3">
        {skills.map((item) => (
          <HeroLeagueSkillItem
            key={item.label}
            icon={item.icon}
            label={item.label}
            level={item.level}
            progress={item.progress}
            tone={item.tone}
          />
        ))}
      </div>

      <div className="relative mt-4 flex items-center justify-between gap-4 rounded-[20px] border-2 border-dashed border-[#d0d7ef] bg-[#f4f7ff] px-4 py-3">
        <div className="flex items-center gap-3">
          <span className="text-[22px]">🗺️</span>
          <div>
            <p className="text-[12px] font-extrabold uppercase tracking-[0.04em] text-[#626e8d]">Daily Quest</p>
            <p className="text-[22px] font-bold leading-tight text-[#3f4a67] md:text-[24px]">Complete a 5-min AI conversation</p>
          </div>
        </div>
        <div className="rounded-full bg-[#f8da77] px-4 py-2 text-[14px] font-extrabold text-[#9e6d17] md:text-[15px]">⭐ +80 XP</div>
        <span className="absolute -right-1 -top-1 text-[22px] text-[#f1ca87]">✨</span>
      </div>
    </div>
  )
}

export default memo(HeroLeagueCard)

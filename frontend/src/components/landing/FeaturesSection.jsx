'use client'

import { useRef } from 'react'
import { Mic2, MessageCircle, AudioWaveform, GraduationCap, ChevronLeft, ChevronRight } from 'lucide-react'

const features = [
  {
    icon: <Mic2 size={22} className="text-white" />,
    iconBg: 'bg-primary',
    title: 'AI English Tutor',
    desc: 'Personalized 1-on-1 lessons that adapt to your level, interests, and learning speed.',
  },
  {
    icon: <MessageCircle size={22} className="text-white" />,
    iconBg: 'bg-secondary',
    title: 'Friendly AI Companion',
    desc: 'Casual, no-pressure conversations anytime. Talk about your day, hobbies, or dreams.',
  },
  {
    icon: <AudioWaveform size={22} className="text-white" />,
    iconBg: 'bg-tertiary',
    title: 'Audio Workbench',
    desc: 'Record, analyze, and refine your accent with visual waveforms and AI-detected nuances.',
  },
  {
    icon: <GraduationCap size={22} className="text-white" />,
    iconBg: 'bg-primary',
    title: 'IELTS Preparation',
    desc: 'Mock speaking tests with real-time AI feedback to help you hit your target band score.',
  },
]

export default function FeaturesSection() {
  const scrollRef = useRef(null)

  const scroll = (dir) => {
    if (!scrollRef.current) return
    scrollRef.current.scrollBy({ left: dir * 300, behavior: 'smooth' })
  }

  return (
    <section id="features" className="landing-soft-section px-6 py-24 md:py-28">
      <div className="landing-shell overflow-hidden">
        <div className="mb-10 flex flex-wrap items-end justify-between gap-6">
          <div className="max-w-[720px]">
            <h2 className="mb-4 font-display text-[44px] font-extrabold leading-[1.08] tracking-[-0.03em] text-[#1f2a44] md:text-[52px]">
              Powerful Features Designed for Real Fluency
            </h2>
            <p className="max-w-[610px] text-[17px] leading-[1.55] text-[#4f5f82] md:text-[18px]">
              We don't just teach you words; we teach you how to use them with confidence in real-world scenarios.
            </p>
          </div>
          <div className="flex gap-3 pb-1">
            <button
              onClick={() => scroll(-1)}
              className="flex h-[52px] w-[52px] items-center justify-center rounded-full border border-[#cad3ef] bg-transparent transition-colors hover:bg-[#e8edff]"
              aria-label="Scroll left"
            >
              <ChevronLeft size={24} className="text-[#1f2a44]" />
            </button>
            <button
              onClick={() => scroll(1)}
              className="flex h-[52px] w-[52px] items-center justify-center rounded-full border border-[#cad3ef] bg-transparent transition-colors hover:bg-[#e8edff]"
              aria-label="Scroll right"
            >
              <ChevronRight size={24} className="text-[#1f2a44]" />
            </button>
          </div>
        </div>

        <div
          ref={scrollRef}
          className="flex gap-6 overflow-x-auto pb-3 snap-x snap-mandatory scrollbar-hide"
          style={{ scrollbarWidth: 'none' }}
        >
          {features.map((f, i) => (
            <div
              key={f.title}
              className={`min-h-[358px] min-w-[330px] snap-start rounded-[28px] p-8 shadow-[0_2px_12px_rgba(31,42,68,0.03)] ${
                i % 2 === 0 ? 'bg-[#dfe6fb]' : 'bg-white'
              }`}
            >
              <div className={`flex h-[58px] w-[58px] items-center justify-center rounded-[18px] ${f.iconBg}`}>
                {f.icon}
              </div>
              <div className="pt-6">
                <h3 className="mb-4 font-display text-[35px] font-semibold text-[#1f2a44] md:text-[34px]">{f.title}</h3>
                <p className="text-[16px] leading-[1.6] text-[#4f5f82] md:text-[17px]">{f.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
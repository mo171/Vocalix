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
    <section id="features" className="landing-soft-section py-24 md:px-6 md:py-28">
      <div className="landing-shell max-md:w-[calc(100%-32px)] overflow-hidden">
        <div className="mb-10 flex flex-wrap items-end justify-center gap-6 md:justify-between">
          <div className="mb-14 text-center">
          <h2 className="font-display text-[44px] font-extrabold tracking-[-0.03em] text-[#1f2a44] md:text-[52px]">
            Features
          </h2>
          <div className="landing-kicker-line mt-4" />
        </div>
          <div className="hidden gap-3 pb-1 md:flex">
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
          className="grid grid-cols-1 gap-6 md:flex md:overflow-x-auto md:pb-3 md:snap-x md:snap-mandatory md:scrollbar-hide"
          style={{ scrollbarWidth: 'none' }}
        >
          {features.map((f, i) => (
            <div
              key={f.title}
              className={`min-h-[320px] w-full rounded-[28px] p-6 shadow-[0_2px_12px_rgba(31,42,68,0.03)] md:min-h-[358px] md:min-w-[330px] md:w-auto md:snap-start md:p-8 ${
                i % 2 === 0 ? 'bg-[#dfe6fb]' : 'bg-white'
              }`}
            >
              <div className={`flex h-[58px] w-[58px] items-center justify-center rounded-[18px] ${f.iconBg}`}>
                {f.icon}
              </div>
              <div className="pt-6">
                <h3 className="mb-4 font-display text-[30px] font-semibold leading-tight text-[#1f2a44] md:text-[34px]">{f.title}</h3>
                <p className="text-[16px] leading-[1.6] text-[#4f5f82] md:text-[17px]">{f.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
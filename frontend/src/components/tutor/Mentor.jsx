import Image from 'next/image'

const tags = [
  { label: 'Pronunciation', color: '#4a40e0', bg: '#e8e7ff' },
  { label: 'Business English', color: '#545b6d', bg: '#edf0ff' },
  { label: 'Confidence Building', color: '#983772', bg: '#fde8f4' },
  { label: 'Adaptive Learning', color: '#545b6d', bg: '#edf0ff' },
]

export default function Mentor() {
  return (
    <div
      className="flex flex-col items-center gap-6 rounded-[20px] p-5 transition-transform duration-200 hover:-translate-y-0.5 sm:flex-row md:p-6"
      style={{ background: '#ffffff', boxShadow: '0 2px 12px 0 rgba(74,64,224,0.06)' }}
    >
      {/* Avatar */}
      <div className="relative shrink-0">
        <div
          className="relative h-28 w-28 overflow-hidden rounded-full border-[6px]"
          style={{
            borderColor: '#e3e6f6',
            boxShadow: '0 10px 24px rgba(74,64,224,0.12)',
          }}
        >
          <Image
            src="/image.png"
            alt="Mentor Aria"
            fill
            className="object-cover"
            sizes="112px"
          />
        </div>
        {/* Online dot */}
        <span
          className="absolute bottom-1 right-1 w-4 h-4 rounded-full border-2 border-white"
          style={{ background: '#22c55e' }}
        />
        {/* Label */}
        <p
          className="text-center text-[10px] font-bold uppercase tracking-widest mt-2"
          style={{ color: '#a6adc1' }}
        >
          Mentor Aria
        </p>
      </div>

      {/* Content */}
      <div className="flex flex-1 flex-col gap-3">
        <div>
          <p
            className="text-[10px] font-bold uppercase tracking-widest mb-1"
            style={{ color: '#a6adc1' }}
          >
            Your Personal Mentor
          </p>
          <h2
            className="font-display text-[36px] font-extrabold leading-none sm:text-[40px] md:text-[46px]"
            style={{ color: '#282f3f', letterSpacing: '-0.02em' }}
          >
            Meet Aria
          </h2>
        </div>

        <p className="text-[13px] leading-relaxed sm:text-[14px]" style={{ color: '#545b6d' }}>
          Aria is your patient and supportive AI mentor. She focuses on natural conversation flow and
          real-world English applications, ensuring you feel confident in any setting.
        </p>

        {/* Tags */}
        <div className="flex flex-wrap gap-2">
          {tags.map((t) => (
            <span
              key={t.label}
              className="rounded-full px-2.5 py-1 text-[10px] font-semibold transition-transform duration-200 hover:-translate-y-px"
              style={{ background: t.bg, color: t.color }}
            >
              {t.label}
            </span>
          ))}
        </div>
      </div>

      {/* Quote bubble */}
      <div
        className="hidden max-w-48 self-start rounded-2xl p-4 lg:flex lg:flex-col lg:justify-center"
        style={{
          background: '#edf0ff',
          border: '1px solid rgba(74,64,224,0.10)',
        }}
      >
        <p
          className="text-xs leading-relaxed italic"
          style={{ color: '#4a40e0' }}
        >
          "You're making great progress! Let's focus on those 'th' sounds today."
        </p>
      </div>
    </div>
  )
}
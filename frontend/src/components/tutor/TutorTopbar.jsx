export default function TutorTopbar() {
  return (
    <header
      className="flex shrink-0 items-start justify-between border-b bg-white px-4 py-3 sm:px-6 sm:py-5"
      style={{ borderColor: 'rgba(166,173,193,0.15)' }}
    >
      <div>
        <h1
          className="font-display text-[34px] font-extrabold leading-none tracking-[-0.03em] sm:text-[40px] md:text-[46px]"
          style={{ color: '#282f3f', letterSpacing: '-0.02em' }}
        >
          English Tutor
        </h1>
        <p className="mt-1 max-w-[420px] text-[13px] leading-relaxed sm:text-[14px]" style={{ color: '#66708a' }}>
          Your structured weekly session to improve fluency and confidence.
        </p>
      </div>

      {/* Avatar */}
      <div
        className="mt-1 flex h-9 w-9 items-center justify-center rounded-full border text-xs font-bold text-[#8c96af] transition-transform duration-200 hover:scale-105"
        style={{ background: 'linear-gradient(135deg, #4a40e0, #6448b2)' }}
      >
        <span className="rounded-full bg-[#f0f1f9] px-1.5 py-0.5">P</span>
      </div>
    </header>
  )
}
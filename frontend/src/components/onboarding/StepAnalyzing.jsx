'use client'

import { useEffect, useState } from 'react'

export default function StepAnalyzing() {
  const [tick, setTick] = useState(0)

  useEffect(() => {
    const interval = setInterval(() => setTick((t) => t + 1), 600)
    return () => clearInterval(interval)
  }, [])

  // Bar heights animate by cycling through preset height sets
  const barSets = [
    [21, 30, 22, 38, 31, 42],
    [30, 22, 34, 27, 36, 31],
    [24, 34, 21, 36, 28, 40],
    [29, 26, 36, 24, 38, 32],
  ]
  const bars = barSets[tick % barSets.length]

  return (
    <div className="flex min-h-screen w-full flex-col bg-[#f2f3fb] text-[#232b40]">
      <header className="flex items-center justify-between border-b border-[#d5d7e6] bg-[#f4f5fc] px-4 py-3 shadow-[0_1px_0_rgba(127,136,166,0.1)] md:px-6 md:py-4">
        <span className="font-display text-[30px] font-extrabold leading-none tracking-[-0.03em] text-[#4a43dc] sm:text-[34px] md:text-[40px]">
          Vocalyx
        </span>
        <button className="flex h-8 w-8 items-center justify-center rounded-full text-[#2f3443]">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 12c2.55 0 4.62-2.07 4.62-4.62S14.55 2.76 12 2.76 7.38 4.83 7.38 7.38 9.45 12 12 12zm0 2.31c-3.09 0-9.24 1.55-9.24 4.62v2.31h18.48v-2.31c0-3.07-6.15-4.62-9.24-4.62z" />
          </svg>
        </button>
      </header>

      <main className="relative flex flex-1 items-center justify-center overflow-hidden px-4 pb-36 pt-8 sm:px-6 md:pb-44 md:pt-12">
        <div className="pointer-events-none absolute left-1/2 top-[42%] h-[340px] w-[340px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-[radial-gradient(circle,rgba(145,130,255,0.28)_0%,rgba(196,186,255,0.12)_42%,rgba(242,243,251,0)_76%)] sm:h-[430px] sm:w-[430px] md:h-[520px] md:w-[520px]" />

        <section className="relative z-10 mx-auto w-full max-w-[680px] text-center">
          <div className="mb-6 flex h-9 items-end justify-center gap-1.5 sm:mb-8 sm:h-10 sm:gap-2 md:mb-9 md:h-11">
            {bars.map((h, i) => (
              <div
                key={i}
                style={{
                  height: `${h}px`,
                  transition: 'height 0.52s cubic-bezier(0.4,0,0.2,1)',
                }}
                className={`w-2 rounded-full sm:w-2.5 ${
                  i === 3 ? 'bg-[#a14d9f]' : i === bars.length - 1 ? 'bg-[#c6c1ff]' : 'bg-[#5b55e8]'
                }`}
              />
            ))}
          </div>

          <h1 className="font-display text-[42px] font-extrabold leading-[0.98] tracking-[-0.04em] text-[#273148] sm:text-[52px] md:text-[64px] md:leading-[0.95] md:tracking-[-0.045em]">
            Analyzing your
            <br />
            responses...
          </h1>
          <p className="mx-auto mt-4 max-w-[560px] text-[16px] leading-[1.55] text-[#5f667f] sm:mt-5 sm:text-[18px] md:text-[39px] md:leading-[1.35]">
            Our AI is currently evaluating your pronunciation, fluency, and vocabulary variety to build your personalized plan.
          </p>

          <div className="mx-auto mt-10 grid max-w-[900px] grid-cols-1 gap-3.5 sm:mt-12 sm:gap-4 md:mt-16 md:grid-cols-2">
            <article className="flex items-start gap-3 rounded-2xl border border-[#ece8ff] bg-white p-3.5 text-left shadow-[0_10px_28px_rgba(97,92,160,0.08)] sm:p-4">
              <div className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#f0ecff] sm:h-10 sm:w-10">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="#5d55e8">
                  <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.91-3c-.49 0-.9.36-.98.85C16.52 14.2 14.47 16 12 16s-4.52-1.8-4.93-4.15c-.08-.49-.49-.85-.98-.85-.61 0-1.09.54-1 1.14.49 3 2.89 5.35 5.91 5.78V20c0 .55.45 1 1 1s1-.45 1-1v-2.08c3.02-.43 5.42-2.78 5.91-5.78.1-.6-.39-1.14-1-1.14z" />
                </svg>
              </div>
              <div>
                <p className="text-[18px] font-bold leading-tight text-[#5c56df] sm:text-[20px] md:text-[28px]">Acoustic Analysis</p>
                <p className="mt-1 text-[14px] leading-[1.45] text-[#747c95] sm:text-[15px] md:text-[26px] md:leading-[1.35]">
                  Processing speech rhythm and tone modulation.
                </p>
              </div>
            </article>

            <article className="flex items-start gap-3 rounded-2xl border border-[#ece8ff] bg-white p-3.5 text-left shadow-[0_10px_28px_rgba(97,92,160,0.08)] sm:p-4">
              <div className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#f0ecff] sm:h-10 sm:w-10">
                <svg width="17" height="17" viewBox="0 0 24 24" fill="#5d55e8">
                  <path d="M8.4 16.6L3.8 12l4.6-4.6L7 6l-6 6 6 6 1.4-1.4zm7.2 0l4.6-4.6-4.6-4.6L17 6l6 6-6 6-1.4-1.4z" />
                </svg>
              </div>
              <div>
                <p className="text-[18px] font-bold leading-tight text-[#5c56df] sm:text-[20px] md:text-[28px]">Linguistic Mapping</p>
                <p className="mt-1 text-[14px] leading-[1.45] text-[#747c95] sm:text-[15px] md:text-[26px] md:leading-[1.35]">
                  Cross-referencing syntax and lexical complexity.
                </p>
              </div>
            </article>
          </div>

          <div className="mt-9 flex justify-center sm:mt-12 md:mt-14">
            <span className="inline-flex items-center gap-2 rounded-full border border-[#d9dcec] bg-[#eceff8] px-4 py-2 text-[11px] font-semibold uppercase tracking-[0.14em] text-[#7c839a] sm:gap-2.5 sm:px-6 sm:py-2.5 sm:text-[12px] md:text-[20px] md:tracking-[0.18em]">
              <span className="h-2 w-2 rounded-full bg-[#8f87ff] sm:h-2.5 sm:w-2.5" />
              Step 3 of 4: Deep Insights
            </span>
          </div>
        </section>
      </main>

      <footer className="fixed inset-x-0 bottom-0 z-20 rounded-t-[22px] border-t border-[#e6e8f2] bg-white px-4 pb-4 pt-3 shadow-[0_-8px_30px_rgba(96,104,140,0.08)] sm:px-5 sm:pb-5 sm:pt-4 md:rounded-t-[26px] md:px-7 md:pb-6 md:pt-5">
        <div className="mx-auto grid w-full max-w-[980px] grid-cols-3 items-center gap-2 sm:gap-3 md:flex md:justify-between md:gap-4">
          <button className="flex items-center justify-center gap-1.5 text-center text-[11px] font-semibold uppercase tracking-[0.1em] text-[#737a92] sm:gap-2 sm:text-[12px] md:min-w-[155px] md:justify-start md:gap-2.5 md:text-left md:text-[22px] md:tracking-[0.12em]">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
              <path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z" />
            </svg>
            Back
          </button>

          <button className="flex items-center justify-center gap-1.5 text-[11px] font-semibold uppercase tracking-[0.1em] text-[#7f869d] sm:gap-2 sm:text-[12px] md:text-[22px] md:tracking-[0.12em]">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
              <path d="M17 3H5c-1.11 0-2 .9-2 2v14c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V7l-4-4zm-5 16c-1.66 0-3-1.34-3-3s1.34-3 3-3 3 1.34 3 3-1.34 3-3 3zm3-10H5V5h10v4z" />
            </svg>
            Save Progress
          </button>

          <button className="flex h-11 items-center justify-center gap-1.5 rounded-xl bg-[#a099ff] px-4 text-[12px] font-semibold uppercase tracking-[0.1em] text-white shadow-[0_10px_30px_rgba(108,98,246,0.35)] sm:h-12 sm:gap-2 sm:px-5 sm:text-[13px] md:h-16 md:min-w-[155px] md:rounded-[18px] md:px-7 md:text-[24px] md:tracking-[0.12em]">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 4l-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z" />
            </svg>
            Next
          </button>
        </div>
      </footer>
    </div>
  )
}
'use client'

import Link from 'next/link'
import { ArrowLeft, ArrowRight, Save } from 'lucide-react'
import { ButtonLoader } from '@/components/shared/Loaders'

const stepLabels = ['Speaking Proficiency', '66% Complete', '100% Complete']
const nextLabels = ['NEXT: GRAMMAR TEST', 'NEXT: LISTENING TEST', 'FINISH ASSESSMENT']

export default function OnboardingShell({ step, totalSteps, onBack, onNext, children, nextDisabled = false, nextLoading = false }) {
  const progress = (step / totalSteps) * 100
  const nextMobileLabels = ['GRAMMAR', 'LISTENING', 'FINISH']

  return (
    <div className="min-h-screen flex flex-col" style={{ background: '#f5f6ff' }}>

      {/* ── Top Bar ── */}
      <header className="flex items-center justify-between border-b bg-white px-4 py-3 md:px-6 md:py-4" style={{ borderColor: 'rgba(166,173,193,0.20)' }}>
        <span className="font-display font-extrabold text-xl tracking-tight" style={{ color: '#4a40e0' }}>
          Vocalyx
        </span>
        <button className="w-9 h-9 rounded-full flex items-center justify-center" style={{ background: '#edf0ff' }}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="#4a40e0">
            <path d="M12 12c2.7 0 4.8-2.1 4.8-4.8S14.7 2.4 12 2.4 7.2 4.5 7.2 7.2 9.3 12 12 12zm0 2.4c-3.2 0-9.6 1.6-9.6 4.8v2.4h19.2v-2.4c0-3.2-6.4-4.8-9.6-4.8z" />
          </svg>
        </button>
      </header>

      {/* ── Progress Bar ── */}
      <div className="mx-auto w-full max-w-3xl px-4 pb-0 pt-4 md:px-6 md:pt-5">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-semibold uppercase tracking-widest" style={{ color: '#4a40e0' }}>
            Step {step} of {totalSteps}
          </span>
          <span className="text-[11px] font-medium md:text-xs" style={{ color: '#545b6d' }}>
            {stepLabels[step - 1]}
          </span>
        </div>
        <div className="w-full h-1.5 rounded-full" style={{ background: '#e1e8ff' }}>
          <div
            className="h-1.5 rounded-full transition-all duration-500"
            style={{ width: `${progress}%`, background: '#4a40e0' }}
          />
        </div>
      </div>

      {/* ── Step Content ── */}
      <main className="mx-auto w-full max-w-3xl flex-1 overflow-y-auto px-4 py-6 md:px-6 md:py-8">
        {children}
      </main>

      {/* ── Bottom Bar ── */}
      <footer
        className="flex items-center justify-between gap-2 border-t bg-white px-4 py-3 md:px-6 md:py-4"
        style={{ borderColor: 'rgba(166,173,193,0.20)' }}
      >
        <button
          onClick={onBack}
          className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-[0.14em] transition-opacity hover:opacity-70 md:gap-2 md:text-sm md:tracking-widest"
          style={{ color: '#282f3f' }}
        >
          <ArrowLeft size={14} className="md:h-4 md:w-4" />
          Back
        </button>

        <button className="flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-widest md:gap-2 md:text-sm md:normal-case md:tracking-normal" style={{ color: '#545b6d' }}>
          <Save size={14} className="md:h-3.75 md:w-3.75" />
          <span className="hidden md:inline">Save Progress</span>
          <span className="md:hidden">Save</span>
        </button>

        <button
          onClick={onNext}
          disabled={nextDisabled || nextLoading}
          className="flex items-center gap-1.5 rounded-xl px-3 py-2 text-[11px] font-bold uppercase tracking-[0.08em] text-white transition-all hover:opacity-90 active:scale-95 md:gap-2 md:px-6 md:py-2.5 md:text-sm md:normal-case md:tracking-normal"
          style={{ background: '#4a40e0', borderRadius: '10px' }}
        >
          {nextLoading && <ButtonLoader />}
          <span className="hidden md:inline">{nextLabels[step - 1]}</span>
          <span className="md:hidden">{nextMobileLabels[step - 1]}</span>
          <ArrowRight size={14} className="md:h-3.75 md:w-3.75" />
        </button>
      </footer>
    </div>
  )
}
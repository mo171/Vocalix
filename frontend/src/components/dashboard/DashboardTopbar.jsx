import Link from 'next/link'
import { ChevronDown } from 'lucide-react'

export default function DashboardTopbar() {
  return (
    <header
      className="flex shrink-0 items-center justify-between border-b bg-white px-4 py-3 sm:px-6"
      style={{ borderColor: 'rgba(166,173,193,0.15)' }}
    >
      {/* Left: Meeting History */}
      <div className="flex min-w-0 items-center gap-1.5">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="#545b6d">
          <path d="M11.99 2C6.47 2 2 6.48 2 12s4.47 10 9.99 10C17.52 22 22 17.52 22 12S17.52 2 11.99 2zM12 20c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm.5-13H11v6l5.25 3.15.75-1.23-4.5-2.67V7z" />
        </svg>
        <span className="text-sm font-semibold" style={{ color: '#282f3f' }}>Meeting History</span>
        <ChevronDown size={14} style={{ color: '#545b6d' }} />

        <span className="ml-2 hidden text-sm md:ml-4 md:inline" style={{ color: '#545b6d' }}>
          Quick Re-watch:{' '}
          <Link href="#" className="font-medium transition-colors hover:underline" style={{ color: '#4a40e0' }}>
            Pronunciation Basics Recap
          </Link>
        </span>
      </div>

      {/* Right: User */}
      <div className="flex items-center gap-2 sm:gap-3">
        <div className="hidden text-right sm:block">
          <p className="text-sm font-semibold leading-tight" style={{ color: '#282f3f' }}>Priya Sharma</p>
          <p className="text-[10px] font-semibold uppercase tracking-widest" style={{ color: '#a6adc1' }}>
            Pro Learner
          </p>
        </div>
        <div
          className="flex h-9 w-9 items-center justify-center rounded-full text-sm font-bold text-white shadow-[0_6px_14px_rgba(74,64,224,0.25)] transition-transform duration-200 hover:scale-105"
          style={{ background: 'linear-gradient(135deg, #4a40e0, #6448b2)' }}
        >
          P
        </div>
      </div>
    </header>
  )
}
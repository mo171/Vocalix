'use client'

import { useState } from 'react'
import Link from 'next/link'
import { Menu, X } from 'lucide-react'
import { Button } from '@/components/ui/button'

const navLinks = [
  { label: 'Features', href: '#features' },
  { label: 'Learning Path', href: '#learning-path' },
  { label: 'Hall of Fame', href: '#testimonials' },
  { label: 'Pricing', href: '#pricing' },
]

export default function Navbar() {
  const [open, setOpen] = useState(false)

  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-[#d9def1] bg-[#f4f6ff]/95 backdrop-blur-sm">
      <div className="landing-shell flex h-[68px] items-center justify-between gap-6">
        <Link href="/" className="flex items-center gap-3 text-[34px] font-extrabold tracking-[-0.03em] text-[#4d44e8]">
          <span className="inline-flex h-11 w-11 items-center justify-center rounded-[13px] bg-[linear-gradient(135deg,#4d44e8_0%,#5e56ef_100%)] text-[18px] text-white shadow-[0_6px_16px_rgba(74,64,224,0.32)]">
            🎮
          </span>
          <span className="landing-display leading-none">Vocalyx</span>
          <span className="-ml-2 -mt-4 text-[14px] text-[#f4a43d]">⭐</span>
        </Link>

        <nav className="hidden items-center gap-11 md:flex">
          {navLinks.map((link) => (
            <Link
              key={link.label}
              href={link.href}
              className="text-[17px] font-bold leading-none text-[#5d6780] transition-colors hover:text-[#4d44e8]"
            >
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="hidden items-center gap-4 md:flex">
          <div className="flex items-center gap-2 rounded-full border-2 border-[#d6ddf8] bg-[#eff2ff] px-3 py-1.5 shadow-[0_3px_10px_rgba(74,64,224,0.08)]">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-[linear-gradient(135deg,#7c7af4_0%,#4d44e8_100%)] text-[13px] text-white">
              🧑
            </div>
            <div className="leading-none">
              <p className="text-[10px] font-extrabold uppercase tracking-[0.08em] text-[#7d87a1]">Your XP</p>
              <div className="mt-1 h-1.5 w-[52px] overflow-hidden rounded-full bg-[#d6ddf8]">
                <div className="h-full w-[42%] rounded-full bg-[linear-gradient(90deg,#22c55e_0%,#16a34a_100%)]" />
              </div>
            </div>
          </div>

          <Button variant="landingPrimary" size="landing-sm" className="h-12 min-w-[190px] rounded-full px-7 text-[17px] font-bold tracking-[-0.01em]">
            ▶ Play Now
          </Button>
        </div>

        <button className="rounded-lg border border-[#dde3f8] bg-white p-2 text-[#5f6987] md:hidden" onClick={() => setOpen(!open)} aria-label="Toggle menu">
          {open ? <X size={20} /> : <Menu size={20} />}
        </button>
      </div>

      {open && (
        <div className="border-t border-[#e8ecf8] bg-[#f8f9fd] px-6 py-5 md:hidden">
          <div className="mx-auto flex w-full max-w-[1240px] flex-col gap-4">
            <div className="mb-2 flex items-center justify-between rounded-2xl border border-[#dde4f8] bg-white px-4 py-3">
              <p className="text-[12px] font-bold uppercase tracking-[0.08em] text-[#7180a2]">Current XP</p>
              <p className="text-[14px] font-bold text-[#32439a]">2,340</p>
            </div>
            {navLinks.map((link) => (
              <Link key={link.label} href={link.href} className="text-[15px] font-semibold text-[#64718f]" onClick={() => setOpen(false)}>
                {link.label}
              </Link>
            ))}
            <div className="mt-2 flex flex-col gap-3 border-t border-[#e8ecf8] pt-3">
              <Button variant="landingPrimary" size="landing-sm" className="w-full">▶ Play Now</Button>
            </div>
          </div>
        </div>
      )}
    </header>
  )
}
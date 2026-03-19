'use client'

import { useState } from 'react'
import Link from 'next/link'
import { Menu, X } from 'lucide-react'
import { Button } from '@/components/ui/button'

const navLinks = [
  { label: 'Features', href: '#features' },
  { label: 'Testimonials', href: '#testimonials' },
  { label: 'Pricing', href: '#pricing' },
  { label: 'Demo', href: '#' },
]

export default function Navbar() {
  const [open, setOpen] = useState(false)

  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-[#e8ecf8] bg-[#f8f9fd]/95 backdrop-blur-md">
      <div className="landing-shell flex h-[72px] items-center justify-between gap-6">
        <Link href="/" className="font-display text-[34px] font-extrabold tracking-[-0.03em] text-[#4d44e8]">
          Vocalyx
        </Link>

        <nav className="hidden items-center gap-11 md:flex">
          {navLinks.map((link) => (
            <Link
              key={link.label}
              href={link.href}
              className="text-[17px] font-semibold text-[#64718f] transition-colors hover:text-[#4d44e8]"
            >
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="hidden items-center gap-5 md:flex">
          <button className="text-[17px] font-semibold text-[#4d44e8] transition-opacity hover:opacity-80">
            Login
          </button>
          <Button variant="landingPrimary" size="landing-sm" className="min-w-[228px]">Start Speaking Now</Button>
        </div>

        <button className="p-2 text-[#5f6987] md:hidden" onClick={() => setOpen(!open)} aria-label="Toggle menu">
          {open ? <X size={20} /> : <Menu size={20} />}
        </button>
      </div>

      {open && (
        <div className="border-t border-[#e8ecf8] bg-[#f8f9fd] px-6 py-5 md:hidden">
          <div className="mx-auto flex w-full max-w-[1240px] flex-col gap-4">
          {navLinks.map((link) => (
            <Link key={link.label} href={link.href} className="text-[15px] font-semibold text-[#64718f]" onClick={() => setOpen(false)}>
              {link.label}
            </Link>
          ))}
          <div className="mt-2 flex flex-col gap-3 border-t border-[#e8ecf8] pt-3">
            <button className="text-left text-[15px] font-semibold text-[#4d44e8]">Login</button>
            <Button variant="landingPrimary" size="landing-sm" className="w-full">Start Speaking Now</Button>
          </div>
          </div>
        </div>
      )}
    </header>
  )
}
import Link from 'next/link'
import { Globe, Share2 } from 'lucide-react'

const links = ['About', 'Pricing', 'Contact Us', 'Privacy Policy', 'Terms of Service']

export default function Footer() {
  return (
    <footer className="bg-[#f8f9fd] px-6 py-12">
      <div className="landing-shell flex flex-col gap-8 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="landing-display mb-2 text-[38px] font-extrabold tracking-[-0.02em] text-[#32439a] md:text-[36px]">Vocalyx</p>
          <p className="text-[16px] uppercase tracking-[0.03em] text-[#657594]">© 2024 Vocalyx AI. Master English fluency.</p>
          <div className="landing-divider-gradient mt-4 max-w-[280px]" />
        </div>

        <nav className="flex flex-wrap gap-x-8 gap-y-3">
          {links.map((l) => (
            <Link key={l} href="#" className="text-[15px] font-medium uppercase tracking-[0.09em] text-[#8491ac] transition-colors hover:text-[#4d44e8]">
              {l}
            </Link>
          ))}
        </nav>

        <div className="flex items-center gap-4">
          {[Share2, Globe].map((Icon, i) => (
            <Link
              key={i}
              href="#"
              className="flex h-12 w-12 items-center justify-center rounded-full bg-[#e9edfa] text-[#4d44e8] transition-colors hover:bg-[#dde4fb] md:h-10 md:w-10"
            >
              <Icon size={18} />
            </Link>
          ))}
        </div>
      </div>
    </footer>
  )
}
import Link from 'next/link'
import { ArrowRight } from 'lucide-react'
import { Button } from '@/components/ui/button'

const bullets = [
  'Real-time voice conversations',
  'Instant feedback on pronunciation & grammar',
  'Personalized learning paths',
]

export default function HeroSection() {
  return (
    <section className="landing-soft-section overflow-hidden pb-14 pt-[124px] md:pb-20 md:pt-[148px]">
      <div className="landing-shell">
        <div className="grid items-center gap-14 md:grid-cols-[1fr_0.86fr]">
          <div className="flex flex-col gap-8">
            <h1 className="font-display text-[48px] leading-[1.04] font-extrabold tracking-[-0.045em] text-[#232c44] lg:text-[62px]">
              Speak English <span className="text-[#4d44e8]">Confidently</span> -<br />
              Without Fear or
              <br />
              Judgment
            </h1>

            <p className="max-w-[610px] text-[17px] leading-[1.52] text-[#5f6e8e] md:text-[18px]">
              The AI-powered tutor that listens, understands, and guides you to fluency through natural conversation.
            </p>

            <ul className="flex flex-col gap-[18px]">
              {bullets.map((b) => (
                <li key={b} className="flex items-center gap-4">
                  <span
                    className="flex-shrink-0 flex items-center justify-center"
                    style={{
                      width: '26px',
                      height: '26px',
                      borderRadius: '50%',
                      border: '2px solid #c8d1f0',
                      background: '#eef2ff',
                    }}
                  >
                    <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
                      <path d="M2 6l2.4 2.3L9.7 3" stroke="#4d44e8" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
                    </svg>
                  </span>
                  <span className="text-[16px] leading-tight text-[#1f2a44] md:text-[17px]">{b}</span>
                </li>
              ))}
            </ul>

            <div className="flex flex-wrap gap-4 pt-1">
              <Link href="/signup">
                <Button variant="landingPrimary" size="landing" className="min-w-[300px]">
                  Start Speaking Now
                  <ArrowRight size={18} />
                </Button>
              </Link>
              <Link href="#demo">
                <Button variant="landingLight" size="landing" className="min-w-[174px]">Try Demo</Button>
              </Link>
            </div>
          </div>

          <div className="flex justify-center md:justify-end">
            <img
              src="https://lh3.googleusercontent.com/aida-public/AB6AXuAaOkE_OMFZANwLFaWFEKBnlq4CPPt3PZ8TK_PuuiUBPjEtOuEGKtS4izPU1us_HYT7vomUGYP9hstJvqba7CWNMgL0XEIc-6aZHR0Z89b8iQyqrK2MbbinZsjbUVHz6-44Eu2xZ337i53EdUfyi7J2fqSsH_z36gzKODfbJxMtbjT7k8FoH7iVZH-NnV1mS6PhUe6V8jWGgqnS3pwZCiTQsDhI12Vcj-zn7LgA67gafnQi2RFTSjhyRIlnL_TpbvheLZNbKr6ZFP0"
              alt="AI English Tutor"
              className="h-auto w-full max-w-[650px] rounded-[28px] object-cover"
            />
          </div>
        </div>
      </div>
    </section>
  )
}
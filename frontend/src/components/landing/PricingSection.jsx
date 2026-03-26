import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { CheckCircle2 } from 'lucide-react'

const plans = [
  {
    name: 'Free Plan',
    price: '$0',
    period: '/month',
    badge: null,
    features: [
      '2 Voice sessions per day',
      'Limited Workbench access',
      'No IELTS module',
    ],
    cta: 'Get Started',
    ctaHref: '/signup',
    highlight: false,
  },
  {
    name: 'Pro Plan',
    price: '$1.99',
    period: '/month',
    badge: 'MOST POPULAR',
    features: [
      'Unlimited Voice sessions',
      'Weekly personalized tutor',
      'Full Workbench functionality',
      'IELTS Exam prep module',
    ],
    cta: 'Upgrade to Pro',
    ctaHref: '/signup?plan=pro',
    highlight: true,
  },
]

export default function PricingSection() {
  return (
    <section id="pricing" className="landing-soft-section py-24 md:px-6 md:py-28">
      <div className="landing-shell max-md:w-[calc(100%-32px)]">
        <div className="mb-14 text-center">
          <div className="landing-section-tag mx-auto w-fit">Choose your plan</div>
          <h2 className="landing-display mt-4 text-[44px] font-extrabold tracking-[-0.03em] text-[#1f2a44] md:text-[52px]">
            Pick Your Adventure Mode
          </h2>
          <p className="mx-auto mt-3 max-w-[660px] text-[16px] text-[#5d6c8f] md:text-[17px]">
            Both paths lead to fluency. Pro just gets you there faster.
          </p>
        </div>

        <div className="mx-auto grid max-w-[920px] grid-cols-1 items-stretch gap-8 md:grid-cols-2">
          {plans.map((plan) => (
            <div
              key={plan.name}
              className={`relative flex flex-col gap-7 rounded-[34px] p-7 transition-shadow md:gap-8 md:rounded-[42px] md:p-10
                ${plan.highlight
                  ? 'bg-white shadow-[inset_0_0_0_4px_#4d44e8]'
                  : 'bg-[#e3e8fa] border border-[#d8def3]'
                }`}
            >
              {plan.badge && (
                <div className="absolute right-5 top-5">
                  <span className="inline-flex rotate-[8deg] rounded-full bg-[linear-gradient(90deg,#f4a43d_0%,#ffd37a_100%)] px-4 py-1.5 text-[11px] font-extrabold uppercase tracking-[0.08em] text-[#744706]">
                    {plan.badge}
                  </span>
                </div>
              )}

              <div>
                <p className="mb-4 landing-display text-[32px] font-bold leading-tight text-[#1f2a44] md:text-[34px]">
                  {plan.highlight ? 'Pro Mode' : 'Free Mode'}
                </p>
                <p className="mb-4 text-[14px] font-semibold text-[#5d6b8d]">
                  {plan.highlight
                    ? 'Unlock every training track and speed up your progress.'
                    : 'Start your quest with no credit card required.'}
                </p>
                <div className="flex items-end gap-2">
                  <span className="landing-display text-[58px] font-extrabold leading-none tracking-[-0.03em] text-[#1f2a44] md:text-[56px]">{plan.price}</span>
                  <span className="pb-2 text-[16px] text-[#4f5f82]">{plan.period}</span>
                </div>
              </div>

              <ul className="flex flex-1 flex-col gap-5">
                {plan.features.map((f) => (
                  <li key={f} className={`flex items-start gap-3.5 text-[17px] ${f.startsWith('No ') ? 'text-[#95a3c3]' : 'text-[#2a3550]'}`}>
                    <CheckCircle2 size={19} className={`${f.startsWith('No ') ? 'text-[#9ba9c8]' : 'text-[#4d44e8]'} mt-1 shrink-0`} />
                    <span>{f}</span>
                  </li>
                ))}
              </ul>

              <Link href={plan.ctaHref} className="mt-1">
                <Button
                  variant={plan.highlight ? 'landingPrimary' : 'landingLight'}
                  size="landing-sm"
                  className={`w-full ${
                    plan.highlight
                      ? 'shadow-[0_10px_22px_rgba(74,64,224,0.22)]'
                      : 'text-[#1f2a44]'
                  }`}
                >
                  {plan.cta}
                </Button>
              </Link>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
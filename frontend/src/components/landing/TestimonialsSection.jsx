import { Star } from 'lucide-react'

const testimonials = [
  {
    name: 'Arjun K.',
    role: 'Job Seeker',
    quote:
      '"I was always scared to speak English in interviews, but Vocalyx made it feel natural and stress-free. My confidence has skyrocketed."',
    avatar:
      'https://images.unsplash.com/photo-1607746882042-944635dfe10e?auto=format&fit=crop&w=120&q=80',
  },
  {
    name: 'Priya M.',
    role: 'College Student',
    quote:
      '"The real-time feedback is a game changer. It feels like having a friendly tutor in my pocket 24/7."',
    avatar:
      'https://images.unsplash.com/photo-1544723795-3fb6469f5b39?auto=format&fit=crop&w=120&q=80',
  },
  {
    name: 'Sanjay V.',
    role: 'Sales Executive',
    quote:
      '"Vocalyx helped me lose my stutter and hesitation. Now I lead presentations in English without any anxiety."',
    avatar:
      'https://images.unsplash.com/photo-1566492031773-4f4e44671857?auto=format&fit=crop&w=120&q=80',
  },
]

export default function TestimonialsSection() {
  return (
    <section id="testimonials" className="landing-soft-section py-24 md:px-6 md:py-28">
      <div className="landing-shell">
        <div className="mb-14 text-center">
          <h2 className="font-display text-[44px] font-extrabold tracking-[-0.03em] text-[#1f2a44] md:text-[52px]">
            What Our Users Say
          </h2>
          <div className="landing-kicker-line mt-4" />
        </div>

        <div className="grid grid-cols-1 gap-8 md:grid-cols-3">
          {testimonials.map((t) => (
            <div
              key={t.name}
              className="landing-card flex min-h-[410px] flex-col gap-7 p-9"
            >
              <div className="flex items-center gap-4">
                <img
                  src={t.avatar}
                  alt={t.name}
                  className="h-16 w-16 rounded-full border-2 border-[#d6def8] object-cover"
                />
                <div>
                  <p className="font-display text-[28px] font-semibold leading-tight text-[#1f2a44]">{t.name}</p>
                  <p className="text-[15px] text-[#4b5877]">{t.role}</p>
                </div>
              </div>

              <p className="text-[17px] leading-[1.6] text-[#1f2a44] italic">{t.quote}</p>

              <div className="mt-auto flex gap-1">
                {Array.from({ length: 5 }).map((_, i) => (
                  <Star key={i} size={15} className="fill-[#8f2b72] text-[#8f2b72]" />
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
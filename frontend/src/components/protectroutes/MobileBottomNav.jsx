'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { BarChart3, GraduationCap, Headphones, LayoutGrid, MessageCircleMore, UserRound } from 'lucide-react'

const items = [
  { label: 'Home', href: '/dashboard', Icon: LayoutGrid },
  { label: 'Tutor', href: '/tutor', Icon: GraduationCap },
  { label: 'Chat', href: '/chat', Icon: MessageCircleMore },
  { label: 'IELTS', href: '/ielts', Icon: Headphones },
  { label: 'Progress', href: '/progress', Icon: BarChart3 },
  { label: 'Profile', href: '/profile', Icon: UserRound },
]

export default function MobileBottomNav() {
  const pathname = usePathname()

  return (
    <nav
      className="fixed inset-x-0 bottom-0 z-40 border-t bg-white/95 px-2.5 pb-[max(env(safe-area-inset-bottom),0.5rem)] pt-2 backdrop-blur md:hidden"
      style={{ borderColor: 'rgba(166,173,193,0.2)' }}
    >
      <div className="mx-auto grid max-w-140 grid-cols-6 gap-1">
        {items.map((item) => {
          const chatRoute = item.href.startsWith('/chat/')
          const active =
            (chatRoute && pathname.startsWith('/chat/')) ||
            pathname === item.href ||
            pathname.includes(`${item.href}/`) ||
            pathname.includes(item.href)

          return (
            <Link
              key={item.href}
              href={item.href}
              className="flex flex-col items-center justify-center gap-1 rounded-xl py-2 text-[10px] font-semibold transition-all"
              style={{
                color: active ? '#4a40e0' : '#7b839b',
                background: active ? '#edf0ff' : 'transparent',
              }}
            >
              <item.Icon size={16} />
              <span className="leading-none">{item.label}</span>
            </Link>
          )
        })}
      </div>
    </nav>
  )
}

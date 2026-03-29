'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'

const navItems = [
  {
    label: 'Dashboard',
    href: '/dashboard',
    icon: (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
        <path d="M3 13h8V3H3v10zm0 8h8v-6H3v6zm10 0h8V11h-8v10zm0-18v6h8V3h-8z" />
      </svg>
    ),
  },
  {
    label: 'English Tutor',
    href: '/tutor',
    icon: (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
        <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-2 12H6v-2h12v2zm0-3H6V9h12v2zm0-3H6V6h12v2z" />
      </svg>
    ),
  },
  {
    label: 'Friendly Chat',
    href: '/chat',
    icon: (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
        <path d="M12 2C6.48 2 2 6.48 2 12c0 1.85.5 3.58 1.37 5.07L2 22l4.93-1.37C8.42 21.5 10.15 22 12 22c5.52 0 10-4.48 10-10S17.52 2 12 2zm1 14H7v-2h6v2zm4-4H7v-2h10v2zm0-4H7V6h10v2z" />
      </svg>
    ),
  },
  {
    label: 'Audio Workbench',
    href: '/workbench',
    icon: (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
        <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm-1 1.93c-3.94-.49-7-3.85-7-7.93H2c0 4.42 3.72 8.07 8 8.56V20H8v2h8v-2h-2v-1.51c.95-.11 1.87-.36 2.75-.73" />
      </svg>
    ),
  },
  {
    label: 'IELTS Module',
    href: '/ielts',
    icon: (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
        <path d="M5 13.18v4L12 21l7-3.82v-4L12 17l-7-3.82zM12 3L1 9l11 6 9-4.91V17h2V9L12 3z" />
      </svg>
    ),
  },
  {
    label: 'Learning Path',
    href: '/lms',
    icon: (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
        <path d="M12 3L1 9l4 2.18v6L12 21l7-3.82v-6l2-1.09V17h2V9L12 3zm6.82 6L12 12.72 5.18 9 12 5.28 18.82 9zM17 15.99l-5 2.73-5-2.73v-3.72L12 15l5-2.73v3.72z" />
      </svg>
    ),
  },
  {
    label: 'Progress',
    href: '/progress',
    icon: (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
        <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-7 3c1.93 0 3.5 1.57 3.5 3.5S13.93 13 12 13s-3.5-1.57-3.5-3.5S10.07 6 12 6zm7 13H5v-.23c0-.62.28-1.2.76-1.58C7.47 15.82 9.64 15 12 15s4.53.82 6.24 2.19c.48.38.76.97.76 1.58V19z" />
      </svg>
    ),
  },
  {
    label: 'Profile',
    href: '/profile',
    icon: (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
        <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" />
      </svg>
    ),
  },
]

export default function DashboardSidebar() {
  const pathname = usePathname()

  return (
    <aside
      className="hidden min-h-full w-50 shrink-0 flex-col md:flex"
      style={{
        background: '#eff1fb',
        borderRight: '1px solid rgba(166,173,193,0.15)',
      }}
    >
      {/* Brand */}
      <div className="px-5 py-5 border-b" style={{ borderColor: 'rgba(166,173,193,0.15)' }}>
        <p className="font-display font-extrabold text-base leading-tight" style={{ color: '#4a40e0' }}>
          Vocalyx AI
        </p>
        <p className="text-[10px] font-semibold uppercase tracking-widest mt-0.5" style={{ color: '#a6adc1' }}>
          Fluency Engine
        </p>
      </div>

      {/* Nav */}
      <nav className="flex flex-1 flex-col gap-1 px-3 py-4">
        {navItems.map((item) => {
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
              className="group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200 hover:-translate-y-px"
              style={{
                background: active ? '#edf0ff' : 'transparent',
                color: active ? '#4a40e0' : '#545b6d',
                fontWeight: active ? 600 : 500,
              }}
            >
              <span
                className="absolute -left-3 h-6 w-1 rounded-r-full transition-all"
                style={{ background: active ? '#4a40e0' : 'transparent' }}
              />
              <span style={{ color: active ? '#4a40e0' : '#a6adc1' }}>{item.icon}</span>
              {item.label}
            </Link>
          )
        })}
      </nav>

      {/* Start Practice CTA */}
      <div className="p-4 border-t" style={{ borderColor: 'rgba(166,173,193,0.15)' }}>
        <button
          className="w-full rounded-xl py-3 text-sm font-bold text-white transition-all duration-200 hover:-translate-y-px hover:opacity-90 active:scale-95"
          style={{ background: '#4a40e0' }}
        >
          Start Practice
        </button>
      </div>
    </aside>
  )
}
import { Manrope, Inter, Baloo_2 } from 'next/font/google'
import Providers from '@/components/shared/Providers'
import './globals.css'

const manrope = Manrope({
  subsets: ['latin'],
  variable: '--font-manrope',
  display: 'swap',
  weight: ['300', '400', '500', '600', '700', '800'],
})

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
  display: 'swap',
  weight: ['300', '400', '500', '600'],
})

const baloo = Baloo_2({
  subsets: ['latin'],
  variable: '--font-baloo',
  display: 'swap',
  weight: ['600', '700', '800'],
})

export const metadata = {
  title: 'Vocalyx — Speak English Confidently',
  description:
    'AI-powered English fluency platform. Real-time voice coaching, pronunciation feedback, and personalized learning paths.',
  keywords: ['English fluency', 'pronunciation', 'AI tutor', 'IELTS', 'speaking practice'],
}

export default function RootLayout({ children }) {
  return (
    <html lang="en" className={`${manrope.variable} ${inter.variable} ${baloo.variable}`} suppressHydrationWarning>
      <body className="min-h-screen bg-surface antialiased">
        <Providers>
          {children}
        </Providers>
      </body>
    </html>
  )
}
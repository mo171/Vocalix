import { Manrope, Inter } from 'next/font/google'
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

export const metadata = {
  title: 'Vocalyx — Speak English Confidently',
  description:
    'AI-powered English fluency platform. Real-time voice coaching, pronunciation feedback, and personalized learning paths.',
  keywords: ['English fluency', 'pronunciation', 'AI tutor', 'IELTS', 'speaking practice'],
}

export default function RootLayout({ children }) {
  return (
    <html lang="en" className={`${manrope.variable} ${inter.variable}`} suppressHydrationWarning>
      <body className="min-h-screen bg-surface antialiased">
        <Providers>
          {children}
        </Providers>
      </body>
    </html>
  )
}
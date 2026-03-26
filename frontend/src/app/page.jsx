import Navbar from '@/components/landing/Navbar'
import HeroSection from '@/components/landing/HeroSection'
import TestimonialsSection from '@/components/landing/TestimonialsSection'
import FeaturesSection from '@/components/landing/FeaturesSection'
import PricingSection from '@/components/landing/PricingSection'
import FinalCTA from '@/components/landing/FinalCTA'
import Footer from '@/components/landing/Footer'

export default function LandingPage() {
  return (
    <main className="min-h-screen bg-surface overflow-x-hidden">
      <Navbar />
      <HeroSection />
      <div id="learning-path" className="relative -top-24" aria-hidden="true" />
      <TestimonialsSection />
      <FeaturesSection />
      <PricingSection />
      <FinalCTA />
      <Footer />
    </main>
  )
}
'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import OnboardingShell from '@/components/onboarding/OnboardingShell'
import StepSpeaking from '@/components/onboarding/StepSpeaking'
import StepGrammar from '@/components/onboarding/StepGrammar'
import StepListening from '@/components/onboarding/StepListening'
import StepAnalyzing from '@/components/onboarding/StepAnalyzing'

const TOTAL_STEPS = 3

export default function OnboardingPage() {
  const router = useRouter()
  const [step, setStep] = useState(1)
  const [answers, setAnswers] = useState({ speaking: null, grammar: {}, listening: null })
  const [analyzing, setAnalyzing] = useState(false)

  const goNext = () => {
    if (step < TOTAL_STEPS) {
      setStep((s) => s + 1)
    } else {
      setAnalyzing(true)
      // Simulate backend call then redirect
      setTimeout(() => router.push('/dashboard'), 4000)
    }
  }

  const goBack = () => {
    if (step > 1) setStep((s) => s - 1)
  }

  if (analyzing) return <StepAnalyzing />

  return (
    <OnboardingShell step={step} totalSteps={TOTAL_STEPS} onBack={goBack} onNext={goNext} answers={answers}>
      {step === 1 && (
        <StepSpeaking onRecorded={(blob) => setAnswers((a) => ({ ...a, speaking: blob }))} />
      )}
      {step === 2 && (
        <StepGrammar
          answers={answers.grammar}
          onAnswer={(qId, val) => setAnswers((a) => ({ ...a, grammar: { ...a.grammar, [qId]: val } }))}
        />
      )}
      {step === 3 && (
        <StepListening
          answer={answers.listening}
          onAnswer={(val) => setAnswers((a) => ({ ...a, listening: val }))}
        />
      )}
    </OnboardingShell>
  )
}
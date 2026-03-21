'use client'

import { useEffect, useMemo, useState } from 'react'
import { useRouter } from 'next/navigation'
import { useMutation } from '@tanstack/react-query'
import OnboardingShell from '@/components/onboarding/OnboardingShell'
import StepSpeaking from '@/components/onboarding/StepSpeaking'
import StepGrammar from '@/components/onboarding/StepGrammar'
import StepListening from '@/components/onboarding/StepListening'
import StepAnalyzing from '@/components/onboarding/StepAnalyzing'
import { useAuth } from '@/store/authStore'
import { apiPost } from '@/lib/api'
import { supabase } from '@/lib/supabase'

const TOTAL_STEPS = 3

function getGrammarPayload(answers) {
  return {
    q1: answers?.q1 || 'went',
    q2: answers?.q2 || 'had',
    q3: answers?.q3 || 'has',
  }
}

export default function OnboardingPage() {
  const router = useRouter()
  const { user } = useAuth()
  const [step, setStep] = useState(1)
  const [answers, setAnswers] = useState({ speaking: null, speakingDurationMs: 0, grammar: {}, listening: null })
  const [analyzing, setAnalyzing] = useState(false)
  const [submitError, setSubmitError] = useState('')

  const canGoNext = useMemo(() => {
    if (step === 1) return false
    if (step === 2) return ['q1', 'q2', 'q3'].every((qId) => Boolean(answers.grammar[qId]))
    if (step === 3) return Boolean(answers.listening)
    return true
  }, [step, answers])

  useEffect(() => {
    const loadStart = async () => {
      if (!user?.id) return
      try {
        const res = await apiPost('/onboarding/start', { user_id: user.id })
        if (res?.already_completed) {
          router.push('/dashboard')
          return
        }

        const stepMap = {
          speaking: 1,
          grammar: 2,
          listening: 3,
          complete: 4,
        }
        setStep(stepMap[res?.current_step] || 1)
      } catch (error) {
        setSubmitError(error.message || 'Failed to load onboarding state')
      }
    }

    loadStart()
  }, [router, user?.id])

  const speakingMutation = useMutation({
    mutationFn: async ({ blob, durationMs }) => {
      if (!user?.id) throw new Error('User is not authenticated')

      const path = `${user.id}/onboarding/speaking.webm`
      const upload = await supabase.storage
        .from('audio-recordings')
        .upload(path, blob, { contentType: 'audio/webm', upsert: true })

      if (upload.error) throw upload.error

      const signed = await supabase.storage
        .from('audio-recordings')
        .createSignedUrl(path, 60 * 60)

      if (signed.error || !signed.data?.signedUrl) {
        throw signed.error || new Error('Unable to generate signed URL')
      }

      return apiPost('/onboarding/submit/speaking', {
        user_id: user.id,
        audio_url: signed.data.signedUrl,
        duration_ms: Math.max(1, Number(durationMs || 0)),
      })
    },
    onSuccess: () => {
      setStep(2)
      setSubmitError('')
    },
    onError: (error) => {
      setSubmitError(error.message || 'Failed to submit speaking step')
    },
  })

  const grammarMutation = useMutation({
    mutationFn: async () => {
      if (!user?.id) throw new Error('User is not authenticated')
      return apiPost('/onboarding/submit/grammar', {
        user_id: user.id,
        answers: getGrammarPayload(answers.grammar),
      })
    },
    onSuccess: () => {
      setStep(3)
      setSubmitError('')
    },
    onError: (error) => {
      setSubmitError(error.message || 'Failed to submit grammar step')
    },
  })

  const listeningMutation = useMutation({
    mutationFn: async () => {
      if (!user?.id) throw new Error('User is not authenticated')
      return apiPost('/onboarding/submit/listening', {
        user_id: user.id,
        answer: answers.listening,
      })
    },
    onSuccess: () => {
      setStep(4)
      setAnalyzing(true)
      setSubmitError('')
    },
    onError: (error) => {
      setSubmitError(error.message || 'Failed to submit listening step')
    },
  })

  const completeMutation = useMutation({
    mutationFn: async () => {
      if (!user?.id) throw new Error('User is not authenticated')
      return apiPost('/onboarding/complete', { user_id: user.id })
    },
    onSuccess: () => {
      router.push('/dashboard')
    },
    onError: (error) => {
      setSubmitError(error.message || 'Failed to complete onboarding')
      setAnalyzing(false)
      setStep(3)
    },
  })

  useEffect(() => {
    if (step === 4 && !completeMutation.isPending && !completeMutation.isSuccess) {
      completeMutation.mutate()
    }
  }, [completeMutation, step])

  const goNext = () => {
    if (step === 2) {
      grammarMutation.mutate()
      return
    }

    if (step === 3) {
      listeningMutation.mutate()
    }
  }

  const goBack = () => {
    if (step > 1) setStep((s) => s - 1)
  }

  if (analyzing || step === 4 || completeMutation.isPending) return <StepAnalyzing />

  return (
    <OnboardingShell
      step={step}
      totalSteps={TOTAL_STEPS}
      onBack={goBack}
      onNext={goNext}
      answers={answers}
      nextDisabled={!canGoNext || grammarMutation.isPending || listeningMutation.isPending}
      nextLoading={grammarMutation.isPending || listeningMutation.isPending}
    >
      {submitError && (
        <div className="mb-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          {submitError}
        </div>
      )}
      {step === 1 && (
        <StepSpeaking
          onRecorded={(blob, durationMs) => {
            setAnswers((a) => ({ ...a, speaking: blob, speakingDurationMs: durationMs }))
            if (blob) {
              speakingMutation.mutate({ blob, durationMs })
            }
          }}
        />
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
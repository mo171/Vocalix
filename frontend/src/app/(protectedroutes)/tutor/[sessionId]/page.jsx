'use client'

import { useRouter, useParams } from 'next/navigation'
import { useEffect, useRef, useState } from 'react'
import Vapi from '@vapi-ai/web'
import VoiceSession from '@/components/session/VoiceSession'
import { useAuth } from '@/store/authStore'
import { apiPost } from '@/lib/api'

const TUTOR_ASSISTANT_ID = process.env.NEXT_PUBLIC_VAPI_TUTOR_ASSISTANT_ID
const VAPI_PUBLIC_KEY = process.env.NEXT_PUBLIC_VAPI_PUBLIC_KEY
const CONNECT_TIMEOUT_MS = 20000

const QUICK_TOPICS = [
  'Grammar',
  'Spoken English',
  'Vocabulary',
  'Pronunciation',
  'Fluency',
]

function parseAgendaTopics(freeText, selected) {
  const fromText = (freeText || '')
    .split(/[,|]/)
    .map((part) => part.trim())
    .filter(Boolean)

  const merged = [...selected, ...fromText]
  const unique = []
  for (const topic of merged) {
    const normalized = topic.toLowerCase()
    if (!unique.some((t) => t.toLowerCase() === normalized)) {
      unique.push(topic)
    }
  }

  return unique.slice(0, 5)
}

function TutorSessionInner({ sessionId, user }) {
  const router = useRouter()
  const vapiRef = useRef(null)
  const mountedRef = useRef(false)
  const routerRef = useRef(router)
  const timeoutRef = useRef(null)
  const transcriptTimeoutRef = useRef(null)
  const activeCallRef = useRef(false)
  const latestCallIdRef = useRef(null)
  const hasNavigatedRef = useRef(false)
  const agendaTopicsRef = useRef([])

  const [sessionReady, setSessionReady] = useState(false)
  const [connectionError, setConnectionError] = useState(null)
  const [agentSpeaking, setAgentSpeaking] = useState(false)
  const [userSpeaking, setUserSpeaking] = useState(false)
  const [transcript, setTranscript] = useState(null)
  const [vapiCallId, setVapiCallId] = useState(null)
  const [agendaText, setAgendaText] = useState('')
  const [selectedTopics, setSelectedTopics] = useState([])
  const [agendaTopics, setAgendaTopics] = useState([])
  const [agendaReady, setAgendaReady] = useState(false)
  const [agendaError, setAgendaError] = useState(null)

  const toggleTopic = (topic) => {
    setSelectedTopics((prev) =>
      prev.includes(topic) ? prev.filter((t) => t !== topic) : [...prev, topic]
    )
  }

  const submitAgenda = () => {
    const topics = parseAgendaTopics(agendaText, selectedTopics)
    if (!topics.length) {
      setAgendaError('Please select or type at least one agenda topic before starting.')
      return
    }
    setAgendaError(null)
    agendaTopicsRef.current = topics
    setAgendaTopics(topics)
    setAgendaReady(true)
  }

  const safeSetState = (setter) => {
    if (!mountedRef.current) return
    setter()
  }

  const clearConnectTimeout = () => {
    if (timeoutRef.current) {
      clearTimeout(timeoutRef.current)
      timeoutRef.current = null
    }
  }

  const clearTranscriptTimeout = () => {
    if (transcriptTimeoutRef.current) {
      clearTimeout(transcriptTimeoutRef.current)
      transcriptTimeoutRef.current = null
    }
  }

  const navigateToReport = (callId) => {
    if (hasNavigatedRef.current) return
    hasNavigatedRef.current = true

    if (callId) {
      routerRef.current.push(`/tutor/report/${sessionId}?call_id=${encodeURIComponent(callId)}`)
      return
    }

    routerRef.current.push(`/tutor/report/${sessionId}`)
  }

  useEffect(() => {
    routerRef.current = router
  }, [router])

  useEffect(() => {
    const topics = agendaTopicsRef.current
    if (!agendaReady || !topics.length) return

    mountedRef.current = true
    let cancelled = false
    hasNavigatedRef.current = false
    activeCallRef.current = false
    safeSetState(() => setConnectionError(null))

    const startConnectTimeout = (vapi) => {
      clearConnectTimeout()
      timeoutRef.current = setTimeout(() => {
        if (cancelled || activeCallRef.current) return
        safeSetState(() => {
          setConnectionError('Connection timed out. Please retry the session.')
          setSessionReady(false)
        })
        try {
          void vapi.stop?.()
        } catch {}
      }, CONNECT_TIMEOUT_MS)
    }

    const vapi = new Vapi(VAPI_PUBLIC_KEY)
    vapiRef.current = vapi

    const onError = (error) => {
      console.error('❌ [VAPI][Tutor] error', error)
      if (cancelled) return
      clearConnectTimeout()
      safeSetState(() => setConnectionError(error?.message || 'Voice connection error.'))
    }

    const onCallStart = (payload) => {
      console.log('📞 [VAPI][Tutor] call-start payload', payload)
      clearConnectTimeout()
      activeCallRef.current = true
      const callId = payload?.call?.id || payload?.id || null
      if (callId) {
        latestCallIdRef.current = callId
        setVapiCallId(callId)
        console.info('✅ [VAPI][Tutor] call started', { callId, sessionId })
        void apiPost('/sessions/agenda/precall', {
          user_id: user.id,
          selected_topics: topics,
          vapi_call_id: callId,
        }).catch((error) => {
          console.warn('⚠️ [Tutor] failed to attach agenda to active call', error)
        })
      }
      safeSetState(() => setSessionReady(true))
    }

    const onCallEnd = (payload) => {
      console.log('🛑 [VAPI][Tutor] call-end payload', payload)
      clearConnectTimeout()
      activeCallRef.current = false

      const endingCallId = payload?.call?.id || payload?.id || latestCallIdRef.current || null
      console.info('ℹ️ [VAPI][Tutor] redirecting to report', {
        routeSessionId: sessionId,
        vapiCallId: endingCallId,
      })
      safeSetState(() => setSessionReady(false))
      navigateToReport(endingCallId)
    }

    const onSpeechStart = () => safeSetState(() => setAgentSpeaking(true))
    const onSpeechEnd = () => safeSetState(() => setAgentSpeaking(false))

    const onMessage = (msg) => {
      console.log('📨 [VAPI][Tutor] message payload', msg)
      if (msg?.type === 'transcript' && msg?.role === 'user') {
        safeSetState(() => setUserSpeaking(msg.transcriptType === 'partial'))
      }
      if (msg?.type === 'status-update') {
        const callId = msg?.call?.id || msg?.callId || null
        if (callId) {
          latestCallIdRef.current = callId
          setVapiCallId(callId)
          console.info('ℹ️ [VAPI][Tutor] status update', { callId, status: msg?.status })
        }
      }
      if (msg?.type === 'correction' && msg?.correction) {
        safeSetState(() => {
          setTranscript({
            original: msg.original || '',
            corrected: msg.correction,
            tag: 'Grammar',
          })
        })

        clearTranscriptTimeout()
        transcriptTimeoutRef.current = setTimeout(() => {
          safeSetState(() => setTranscript(null))
        }, 6000)
      }
    }

    vapi.on('error', onError)
    vapi.on('call-start', onCallStart)
    vapi.on('call-end', onCallEnd)
    vapi.on('speech-start', onSpeechStart)
    vapi.on('speech-end', onSpeechEnd)
    vapi.on('message', onMessage)

    ;(async () => {
      try {
        await apiPost('/sessions/agenda/precall', {
          user_id: user.id,
          selected_topics: topics,
        })

        await navigator.mediaDevices.getUserMedia({ audio: true })
        if (cancelled) return
        startConnectTimeout(vapi)
        await vapi.start(TUTOR_ASSISTANT_ID, {
          metadata: {
            user_id: user.id,
            session_type: 'tutor',
            route_session_id: sessionId,
            selected_topics: topics,
          },
        })
      } catch (err) {
        console.error('❌ [VAPI][Tutor] mic or start error', err)
        clearConnectTimeout()
        if (!cancelled) {
          safeSetState(() => setConnectionError(err?.message || 'Microphone or call setup failed.'))
        }
      }
    })()

    return () => {
      cancelled = true
      mountedRef.current = false
      activeCallRef.current = false
      clearConnectTimeout()
      clearTranscriptTimeout()

      try {
        vapi.off?.('error', onError)
        vapi.off?.('call-start', onCallStart)
        vapi.off?.('call-end', onCallEnd)
        vapi.off?.('speech-start', onSpeechStart)
        vapi.off?.('speech-end', onSpeechEnd)
        vapi.off?.('message', onMessage)
      } catch {}

      try {
        vapi.removeAllListeners?.()
      } catch {}

      void vapi.stop?.()
      vapiRef.current = null
    }
  }, [agendaReady, sessionId, user.id])

  const handleEnd = () => {
    clearConnectTimeout()
    clearTranscriptTimeout()
    activeCallRef.current = false

    try {
      vapiRef.current?.end?.()
    } catch (e) {
      console.error(e)
      void vapiRef.current?.stop?.()
    }
    setSessionReady(false)
    routerRef.current.push('/tutor')
  }

  if (connectionError) {
    return (
      <div
        className="flex h-screen flex-col items-center justify-center gap-4 px-6 text-center"
        style={{ background: '#0f1117', color: '#f1f5f9' }}
      >
        <p className="max-w-md text-sm text-red-300">{connectionError}</p>
        <button
          type="button"
          onClick={() => router.push('/tutor')}
          className="rounded-xl bg-white/10 px-4 py-2 text-sm font-semibold text-white hover:bg-white/20"
        >
          Back to tutor
        </button>
      </div>
    )
  }

  if (!sessionReady) {
    if (!agendaReady) {
      return (
        <div
          className="flex h-screen items-center justify-center px-4"
          style={{ background: '#0f1117', color: '#e2e8f0' }}
        >
          <div
            className="w-full max-w-2xl rounded-2xl border p-6 sm:p-8"
            style={{ borderColor: 'rgba(148,163,184,0.25)', background: 'rgba(15,17,23,0.92)' }}
          >
            <h1 className="text-2xl font-bold" style={{ color: '#f8fafc' }}>
              Set Today&apos;s Agenda
            </h1>
            <p className="mt-2 text-sm" style={{ color: '#94a3b8' }}>
              Choose or type what you want to learn in this session. Aria will start directly from this agenda.
            </p>

            <div className="mt-5 flex flex-wrap gap-2">
              {QUICK_TOPICS.map((topic) => {
                const active = selectedTopics.includes(topic)
                return (
                  <button
                    key={topic}
                    type="button"
                    onClick={() => toggleTopic(topic)}
                    className="rounded-full border px-3 py-1.5 text-sm font-semibold transition"
                    style={{
                      borderColor: active ? '#4a40e0' : 'rgba(148,163,184,0.35)',
                      background: active ? 'rgba(74,64,224,0.2)' : 'transparent',
                      color: active ? '#c7d2fe' : '#cbd5e1',
                    }}
                  >
                    {topic}
                  </button>
                )
              })}
            </div>

            <label className="mt-5 block text-xs font-semibold uppercase tracking-wider" style={{ color: '#94a3b8' }}>
              Or type specific agenda
            </label>
            <textarea
              value={agendaText}
              onChange={(e) => setAgendaText(e.target.value)}
              placeholder="Example: business speaking, tenses, vocabulary for meetings"
              className="mt-2 min-h-24 w-full rounded-xl border px-3 py-2 text-sm outline-none"
              style={{
                borderColor: 'rgba(148,163,184,0.35)',
                background: 'rgba(2,6,23,0.5)',
                color: '#e2e8f0',
              }}
            />

            {agendaError ? (
              <p className="mt-3 text-sm" style={{ color: '#fca5a5' }}>
                {agendaError}
              </p>
            ) : null}

            <div className="mt-6 flex items-center justify-between gap-3">
              <button
                type="button"
                onClick={() => router.push('/tutor')}
                className="rounded-xl border px-4 py-2 text-sm font-semibold"
                style={{ borderColor: 'rgba(148,163,184,0.35)', color: '#cbd5e1' }}
              >
                Back
              </button>
              <button
                type="button"
                onClick={submitAgenda}
                className="rounded-xl px-5 py-2 text-sm font-semibold"
                style={{ background: '#4a40e0', color: '#f8fafc' }}
              >
                Start Session
              </button>
            </div>
          </div>
        </div>
      )
    }

    return (
      <div
        className="flex h-screen flex-col items-center justify-center gap-3"
        style={{ background: '#0f1117', color: '#e2e8f0' }}
      >
        <div
          className="h-10 w-10 animate-spin rounded-full border-2 border-indigo-400 border-t-transparent"
          aria-hidden
        />
        <p className="text-sm font-medium">Connecting to Aria…</p>
        <p className="max-w-xs text-center text-xs" style={{ color: '#94a3b8' }}>
          Allow the microphone when prompted. The room opens when the call is live.
        </p>
      </div>
    )
  }

  return (
    <VoiceSession
      sessionId={sessionId}
      sessionTitle="English Tutor Session"
      agentName="Aria (AI Tutor)"
      agentImage="/image.png"
      accentColor="#4a40e0"
      transcript={transcript}
      connected={sessionReady}
      agentSpeaking={agentSpeaking}
      userSpeaking={userSpeaking}
      onEnd={handleEnd}
    />
  )
}

export default function TutorVoiceSessionPage() {
  const { sessionId: rawSessionId } = useParams()
  const sessionId = typeof rawSessionId === 'string' ? rawSessionId : rawSessionId?.[0]
  const router = useRouter()
  const { user } = useAuth()

  if (!sessionId) {
    return null
  }

  if (!user?.id) {
    return (
      <div
        className="flex h-screen flex-col items-center justify-center gap-4 px-6 text-center"
        style={{ background: '#0f1117', color: '#f1f5f9' }}
      >
        <p className="text-sm text-slate-300">Sign in to start a tutor session.</p>
        <button
          type="button"
          onClick={() => router.push('/tutor')}
          className="rounded-xl bg-white/10 px-4 py-2 text-sm font-semibold text-white hover:bg-white/20"
        >
          Back to tutor
        </button>
      </div>
    )
  }

  if (!TUTOR_ASSISTANT_ID || !VAPI_PUBLIC_KEY) {
    return (
      <div
        className="flex h-screen flex-col items-center justify-center gap-4 px-6 text-center"
        style={{ background: '#0f1117', color: '#f1f5f9' }}
      >
        <p className="max-w-md text-sm text-amber-200">
          Tutor assistant is not configured. Set NEXT_PUBLIC_VAPI_TUTOR_ASSISTANT_ID and
          NEXT_PUBLIC_VAPI_PUBLIC_KEY.
        </p>
        <button
          type="button"
          onClick={() => router.push('/tutor')}
          className="rounded-xl bg-white/10 px-4 py-2 text-sm font-semibold text-white hover:bg-white/20"
        >
          Back to tutor
        </button>
      </div>
    )
  }

  return <TutorSessionInner sessionId={sessionId} user={user} />
}

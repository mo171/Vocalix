'use client'

import { useRouter, useParams } from 'next/navigation'
import { useEffect, useRef, useState } from 'react'
import Vapi from '@vapi-ai/web'
import VoiceSession from '@/components/session/VoiceSession'
import { useAuth } from '@/store/authStore'

const CHAT_ASSISTANT_ID =
  process.env.NEXT_PUBLIC_VAPI_CHAT_ASSISTANT_ID ||
  process.env.NEXT_PUBLIC_VAPI_FRIENDLY_ASSISTANT_ID
const VAPI_PUBLIC_KEY = process.env.NEXT_PUBLIC_VAPI_PUBLIC_KEY
const CONNECT_TIMEOUT_MS = 20000

const CALL_STATES = {
  idle: 'idle',
  requestingMic: 'requesting_mic',
  connecting: 'connecting',
  active: 'active',
  ending: 'ending',
  ended: 'ended',
  error: 'error',
}

function ChatSessionInner({ sessionId, user }) {
  const router = useRouter()
  const vapiRef = useRef(null)
  const mountedRef = useRef(false)
  const timeoutRef = useRef(null)
  const hasNavigatedRef = useRef(false)
  const isEndingRef = useRef(false)

  const [callState, setCallState] = useState(CALL_STATES.idle)
  const [connectionError, setConnectionError] = useState(null)
  const [agentSpeaking, setAgentSpeaking] = useState(false)
  const [userSpeaking, setUserSpeaking] = useState(false)
  const [transcript, setTranscript] = useState(null)
  const [vapiCallId, setVapiCallId] = useState(null)
  const [retryTick, setRetryTick] = useState(0)

  const clearConnectTimeout = () => {
    if (timeoutRef.current) {
      clearTimeout(timeoutRef.current)
      timeoutRef.current = null
    }
  }

  const safeSetState = (setter) => {
    if (!mountedRef.current) return
    setter()
  }

  const transitionTo = (nextState) => {
    safeSetState(() => setCallState(nextState))
  }

  const navigateToDashboard = () => {
    if (hasNavigatedRef.current) return
    hasNavigatedRef.current = true
    router.push('/dashboard')
  }

  const handleRetry = () => {
    setConnectionError(null)
    setRetryTick((x) => x + 1)
  }

  useEffect(() => {
    mountedRef.current = true
    hasNavigatedRef.current = false
    isEndingRef.current = false

    let cancelled = false
    transitionTo(CALL_STATES.idle)
    setConnectionError(null)
    setAgentSpeaking(false)
    setUserSpeaking(false)
    setTranscript(null)
    setVapiCallId(null)

    const vapi = new Vapi(VAPI_PUBLIC_KEY)
    vapiRef.current = vapi

    const startConnectTimeout = () => {
      clearConnectTimeout()
      timeoutRef.current = setTimeout(() => {
        if (!mountedRef.current || cancelled) return
        if (callState === CALL_STATES.active || callState === CALL_STATES.ended) return
        setConnectionError('Connection timed out. Please retry the call.')
        transitionTo(CALL_STATES.error)
        try {
          void vapi.stop?.()
        } catch {}
      }, CONNECT_TIMEOUT_MS)
    }

    const onError = (error) => {
      console.error('❌ [VAPI][Chat] error', error)
      if (!cancelled) {
        clearConnectTimeout()
        setConnectionError(error?.message || 'Voice connection error.')
        transitionTo(CALL_STATES.error)
      }
    }

    const onCallStart = (payload) => {
      console.log('📞 [VAPI][Chat] call-start payload', payload)
      clearConnectTimeout()
      const callId = payload?.call?.id || payload?.id || null
      if (callId) {
        setVapiCallId(callId)
        console.info('✅ [VAPI][Chat] call started', { callId, sessionId })
      }
      if (!cancelled) transitionTo(CALL_STATES.active)
    }

    const onCallEnd = (payload) => {
      console.log('🛑 [VAPI][Chat] call-end payload', payload)
      clearConnectTimeout()
      transitionTo(CALL_STATES.ended)
      setAgentSpeaking(false)
      setUserSpeaking(false)
      navigateToDashboard()
    }

    const onSpeechStart = () => setAgentSpeaking(true)
    const onSpeechEnd = () => setAgentSpeaking(false)

    const onMessage = (msg) => {
      console.log('📨 [VAPI][Chat] message payload', msg)
      if (msg?.type === 'transcript' && msg?.role === 'user') {
        setUserSpeaking(msg.transcriptType === 'partial')
      }
      if (msg?.type === 'status-update') {
        const callId = msg?.call?.id || msg?.callId || null
        const status = msg?.status
        if (callId) {
          setVapiCallId(callId)
          console.info('ℹ️ [VAPI][Chat] status update', { callId, status })
        }
        if (status === 'in-progress' && callState !== CALL_STATES.active) {
          clearConnectTimeout()
          transitionTo(CALL_STATES.active)
        }
      }
      if (msg?.type === 'correction' && msg?.correction) {
        setTranscript({
          original: msg.original || '',
          corrected: msg.correction,
          tag: 'Grammar',
        })
        setTimeout(() => setTranscript(null), 6000)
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
        transitionTo(CALL_STATES.requestingMic)
        await navigator.mediaDevices.getUserMedia({ audio: true })
        if (cancelled) return
        transitionTo(CALL_STATES.connecting)
        startConnectTimeout()
        await vapi.start(CHAT_ASSISTANT_ID, {
          metadata: {
            user_id: user.id,
            session_type: 'friendly',
            route_session_id: sessionId,
          },
        })
      } catch (err) {
        console.error('❌ [VAPI][Chat] mic or start error', err)
        if (!cancelled) {
          clearConnectTimeout()
          setConnectionError(err?.message || 'Microphone or call setup failed.')
          transitionTo(CALL_STATES.error)
        }
      }
    })()

    return () => {
      cancelled = true
      mountedRef.current = false
      clearConnectTimeout()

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

      try {
        void vapi.stop?.()
      } catch {}

      vapiRef.current = null
    }
  }, [sessionId, user.id, router, retryTick])

  const handleEnd = async () => {
    if (isEndingRef.current) return
    isEndingRef.current = true
    transitionTo(CALL_STATES.ending)
    clearConnectTimeout()

    try {
      if (typeof vapiRef.current?.end === 'function') {
        await Promise.race([
          Promise.resolve(vapiRef.current.end()),
          new Promise((_, reject) => {
            setTimeout(() => reject(new Error('end timeout')), 3000)
          }),
        ])
      } else {
        await Promise.resolve(vapiRef.current?.stop?.())
      }
    } catch (e) {
      console.error(e)
      try {
        await Promise.resolve(vapiRef.current?.stop?.())
      } catch (stopError) {
        console.error(stopError)
      }
    }

    setAgentSpeaking(false)
    setUserSpeaking(false)
    transitionTo(CALL_STATES.ended)
    navigateToDashboard()
  }

  if (connectionError || callState === CALL_STATES.error) {
    return (
      <div
        className="flex h-screen flex-col items-center justify-center gap-4 px-6 text-center"
        style={{ background: '#0f1117', color: '#f1f5f9' }}
      >
        <p className="max-w-md text-sm text-red-300">{connectionError}</p>
        <div className="flex gap-3">
          <button
            type="button"
            onClick={handleRetry}
            className="rounded-xl bg-blue-500/80 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-500"
          >
            Retry
          </button>
          <button
            type="button"
            onClick={() => router.push('/dashboard')}
            className="rounded-xl bg-white/10 px-4 py-2 text-sm font-semibold text-white hover:bg-white/20"
          >
            Back to dashboard
          </button>
        </div>
      </div>
    )
  }

  if (callState !== CALL_STATES.active) {
    return (
      <div
        className="flex h-screen flex-col items-center justify-center gap-3"
        style={{ background: '#0f1117', color: '#e2e8f0' }}
      >
        <div
          className="h-10 w-10 animate-spin rounded-full border-2 border-indigo-400 border-t-transparent"
          aria-hidden
        />
        <p className="text-sm font-medium">
          {callState === CALL_STATES.requestingMic
            ? 'Requesting microphone access...'
            : callState === CALL_STATES.ending
              ? 'Ending call...'
              : 'Connecting to your chat partner…'}
        </p>
        <p className="max-w-xs text-center text-xs" style={{ color: '#94a3b8' }}>
          {callState === CALL_STATES.requestingMic
            ? 'Allow microphone access to continue.'
            : 'Allow the microphone when prompted. You will join the room when the call is live.'}
        </p>
        <p className="text-[11px]" style={{ color: '#64748b' }}>
          Call ID: {vapiCallId || 'pending'}
        </p>
      </div>
    )
  }

  return (
    <VoiceSession
      sessionId={sessionId}
      sessionTitle="Friendly English Chat"
      agentName="Aria (Chat Buddy)"
      agentImage="/image.png"
      accentColor="#2d7ef7"
      transcript={transcript}
      connected={callState === CALL_STATES.active}
      agentSpeaking={agentSpeaking}
      userSpeaking={userSpeaking}
      onEnd={handleEnd}
    />
  )
}

export default function ChatVoiceSessionPage() {
  const { sessionId: rawSessionId } = useParams()
  const sessionId = typeof rawSessionId === 'string' ? rawSessionId : rawSessionId?.[0]
  const router = useRouter()
  const { user } = useAuth()

  useEffect(() => {
    if (sessionId === 'new') {
      router.replace(`/chat/${crypto.randomUUID()}`)
    }
  }, [sessionId, router])

  if (!sessionId || sessionId === 'new') {
    return (
      <div
        className="flex h-screen items-center justify-center text-sm"
        style={{ background: '#0f1117', color: '#a6adc1' }}
      >
        Starting chat…
      </div>
    )
  }

  if (!user?.id) {
    return (
      <div
        className="flex h-screen flex-col items-center justify-center gap-4 px-6 text-center"
        style={{ background: '#0f1117', color: '#f1f5f9' }}
      >
        <p className="text-sm text-slate-300">Sign in to start a chat session.</p>
        <button
          type="button"
          onClick={() => router.push('/dashboard')}
          className="rounded-xl bg-white/10 px-4 py-2 text-sm font-semibold text-white hover:bg-white/20"
        >
          Back to dashboard
        </button>
      </div>
    )
  }

  if (!CHAT_ASSISTANT_ID || !VAPI_PUBLIC_KEY) {
    return (
      <div
        className="flex h-screen flex-col items-center justify-center gap-4 px-6 text-center"
        style={{ background: '#0f1117', color: '#f1f5f9' }}
      >
        <p className="max-w-md text-sm text-amber-200">
          Chat assistant is not configured. Set NEXT_PUBLIC_VAPI_CHAT_ASSISTANT_ID or
          NEXT_PUBLIC_VAPI_FRIENDLY_ASSISTANT_ID and NEXT_PUBLIC_VAPI_PUBLIC_KEY.
        </p>
        <button
          type="button"
          onClick={() => router.push('/dashboard')}
          className="rounded-xl bg-white/10 px-4 py-2 text-sm font-semibold text-white hover:bg-white/20"
        >
          Back to dashboard
        </button>
      </div>
    )
  }

  return <ChatSessionInner sessionId={sessionId} user={user} />
}

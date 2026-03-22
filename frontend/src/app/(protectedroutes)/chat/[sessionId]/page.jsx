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

function ChatSessionInner({ sessionId, user }) {
  const router = useRouter()
  const vapiRef = useRef(null)

  const [sessionReady, setSessionReady] = useState(false)
  const [connectionError, setConnectionError] = useState(null)
  const [agentSpeaking, setAgentSpeaking] = useState(false)
  const [userSpeaking, setUserSpeaking] = useState(false)
  const [transcript, setTranscript] = useState(null)
  const [, setVapiCallId] = useState(null)

  useEffect(() => {
    let cancelled = false

    const vapi = new Vapi(VAPI_PUBLIC_KEY)
    vapiRef.current = vapi

    const onError = (error) => {
      console.error('❌ [VAPI][Chat] error', error)
      if (!cancelled) setConnectionError(error?.message || 'Voice connection error.')
    }
    const onCallStart = (payload) => {
      console.log('📞 [VAPI][Chat] call-start payload', payload)
      const callId = payload?.call?.id || payload?.id || null
      if (callId) {
        setVapiCallId(callId)
        console.info('✅ [VAPI][Chat] call started', { callId, sessionId })
      }
      if (!cancelled) setSessionReady(true)
    }
    const onCallEnd = (payload) => {
      console.log('🛑 [VAPI][Chat] call-end payload', payload)
      setSessionReady(false)
      router.push('/chat/new')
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
        if (callId) {
          setVapiCallId(callId)
          console.info('ℹ️ [VAPI][Chat] status update', { callId, status: msg?.status })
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
        await navigator.mediaDevices.getUserMedia({ audio: true })
        if (cancelled) return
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
          setConnectionError(err?.message || 'Microphone or call setup failed.')
        }
      }
    })()

    return () => {
      cancelled = true
      try {
        vapi.removeAllListeners?.()
      } catch {}
      void vapi.stop?.()
      vapiRef.current = null
    }
  }, [sessionId, user.id, router])

  const handleEnd = () => {
    try {
      vapiRef.current?.end?.()
    } catch (e) {
      console.error(e)
      void vapiRef.current?.stop?.()
    }
    setSessionReady(false)
    router.push('/chat/new')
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
          onClick={() => router.push('/chat/new')}
          className="rounded-xl bg-white/10 px-4 py-2 text-sm font-semibold text-white hover:bg-white/20"
        >
          Back to chat
        </button>
      </div>
    )
  }

  if (!sessionReady) {
    return (
      <div
        className="flex h-screen flex-col items-center justify-center gap-3"
        style={{ background: '#0f1117', color: '#e2e8f0' }}
      >
        <div
          className="h-10 w-10 animate-spin rounded-full border-2 border-indigo-400 border-t-transparent"
          aria-hidden
        />
        <p className="text-sm font-medium">Connecting to your chat partner…</p>
        <p className="max-w-xs text-center text-xs" style={{ color: '#94a3b8' }}>
          Allow the microphone when prompted. You will join the room when the call is live.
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
      connected={sessionReady}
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
          onClick={() => router.push('/chat/new')}
          className="rounded-xl bg-white/10 px-4 py-2 text-sm font-semibold text-white hover:bg-white/20"
        >
          Back to chat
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
          onClick={() => router.push('/chat/new')}
          className="rounded-xl bg-white/10 px-4 py-2 text-sm font-semibold text-white hover:bg-white/20"
        >
          Back to chat
        </button>
      </div>
    )
  }

  return <ChatSessionInner sessionId={sessionId} user={user} />
}

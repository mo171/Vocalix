'use client'

import { use } from 'react'
import { useRouter } from 'next/navigation'
import { useEffect, useRef, useState } from 'react'
import Vapi from '@vapi-ai/web'
import VoiceSession from '@/components/session/VoiceSession'
import { useAuth } from '@/store/authStore'

const TUTOR_ASSISTANT_ID = process.env.NEXT_PUBLIC_VAPI_TUTOR_ASSISTANT_ID
const VAPI_PUBLIC_KEY = process.env.NEXT_PUBLIC_VAPI_PUBLIC_KEY

export default function TutorSessionPage({ params }) {
  const { sessionId } = use(params)
  const router = useRouter()
  const { user } = useAuth()
  const vapiRef = useRef(null)

  const [connected, setConnected] = useState(false)
  const [agentSpeaking, setAgentSpeaking] = useState(false)
  const [userSpeaking, setUserSpeaking] = useState(false)
  const [transcript, setTranscript] = useState(null)

  useEffect(() => {
    if (!user?.id || !TUTOR_ASSISTANT_ID || !VAPI_PUBLIC_KEY) return

    const vapi = new Vapi(VAPI_PUBLIC_KEY)
    vapiRef.current = vapi

    const init = async () => {
      try {
        // Request mic permission before opening the VAPI call.
        await navigator.mediaDevices.getUserMedia({ audio: true })

        await vapi.start(TUTOR_ASSISTANT_ID, {
          metadata: {
            user_id: user.id,
            session_type: 'tutor',
            route_session_id: sessionId,
          },
        })
      } catch (err) {
        console.error('Mic or VAPI error:', err)
      }
    }

    const onError = (error) => {
      console.error('VAPI error:', error)
    }
    const onCallStart = () => {
      console.log('VAPI call started successfully')
      console.log('Connected to Aria')
      setConnected(true)
    }
    const onCallEnd = () => {
      console.log('VAPI call ended')
      setConnected(false)
      router.push(`/tutor/report/${sessionId}`)
    }
    const onSpeechStart = () => setAgentSpeaking(true)
    const onSpeechEnd = () => setAgentSpeaking(false)
    const onMessage = (msg) => {
      if (msg?.type === 'transcript' && msg?.role === 'user') {
        setUserSpeaking(msg.transcriptType === 'partial')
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
    init()

    return () => {
      try {
        vapi.stop()
      } catch {}

      if (typeof vapi.removeAllListeners === 'function') {
        vapi.removeAllListeners()
      }
    }
  }, [router, sessionId, user?.id])

  const handleEnd = () => {
    try {
      vapiRef.current?.stop()
    } catch {}
    setConnected(false)
    router.push('/tutor')
  }

  return (
    <VoiceSession
      sessionId={sessionId}
      sessionTitle="English Tutor Session"
      agentName="Aria (AI Tutor)"
      agentImage="/image.png"
      accentColor="#4a40e0"
      transcript={transcript}
      connected={connected}
      agentSpeaking={agentSpeaking}
      userSpeaking={userSpeaking}
      onEnd={handleEnd}
    />
  )
}
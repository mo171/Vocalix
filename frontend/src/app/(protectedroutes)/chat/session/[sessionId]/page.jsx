'use client'

import { use } from 'react'
import { useRouter } from 'next/navigation'
import VoiceSession from '@/components/session/VoiceSession'

const MOCK_TRANSCRIPT = {
  original: 'I am speaking with confidence today.',
  corrected: 'I am speaking confidently today.',
  tag: 'Natural phrasing',
}

export default function FriendlyChatSessionPage({ params }) {
  const { sessionId } = use(params)
  const router = useRouter()

  return (
    <VoiceSession
      sessionId={sessionId}
      sessionTitle="Friendly Chat Session"
      agentName="Buddy (Friendly)"
      agentImage="/image.png"
      accentColor="#22c55e"
      transcript={MOCK_TRANSCRIPT}
      agentSpeaking={true}
      userSpeaking={false}
      onEnd={() => router.push('/chat/session/new')}
    />
  )
}

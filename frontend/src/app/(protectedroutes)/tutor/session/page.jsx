'use client'

import { useRouter } from 'next/navigation'
import VoiceSession from '@/components/session/VoiceSession'

// Mock — replace with real LiveKit/backend data
const MOCK_TRANSCRIPT = {
  original: '"She go to market"',
  corrected: '"She went to the market"',
  tag: 'Past tense',
}

export default function TutorSessionPage() {
  const router = useRouter()

  return (
    <VoiceSession
      sessionTitle="English Tutor Session"
      agentName="Aria (AI Tutor)"
      agentImage="/image.png"
      accentColor="#4a40e0"
      transcript={MOCK_TRANSCRIPT}
      agentSpeaking={true}
      userSpeaking={false}
      onEnd={() => router.push('/tutor')}
    />
  )
}
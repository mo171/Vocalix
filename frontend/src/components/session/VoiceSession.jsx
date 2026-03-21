'use client'

import { useState, useEffect, useRef } from 'react'
import SessionTopbar from './SessionTopbar'
import ParticipantPanel from './ParticipantPanel'
import TranscriptPill from './TranscriptPill'
import SessionControls from './SessionControls'

/**
 * VoiceSession — reusable core session UI
 *
 * Props:
 *  agentName     string   e.g. "Aria (AI Tutor)" | "Buddy (Friendly Chat)"
 *  agentImage    string   URL to agent avatar image (optional)
 *  sessionTitle  string   e.g. "English Tutor Session" | "Friendly Chat"
 *  accentColor   string   hex  e.g. "#4a40e0" (border glow on agent panel)
 *  onEnd         fn       called when user ends session
 *  transcript    { original, corrected, tag } | null   live correction object
 *  agentSpeaking bool     whether agent audio is active
 *  userSpeaking  bool     whether user audio is active
 */
export default function VoiceSession({
  sessionId = null,
  agentName = 'Aria (AI Tutor)',
  agentImage = null,
  sessionTitle = 'English Tutor Session',
  accentColor = '#4a40e0',
  onEnd,
  transcript = null,
  agentSpeaking = false,
  userSpeaking = false,
}) {
  const [elapsed, setElapsed] = useState(0)
  const [micOn, setMicOn] = useState(true)
  const [camOn, setCamOn] = useState(false)
  const timerRef = useRef(null)

  useEffect(() => {
    timerRef.current = setInterval(() => setElapsed((e) => e + 1), 1000)
    return () => clearInterval(timerRef.current)
  }, [])

  const formatTime = (s) => {
    const m = Math.floor(s / 60).toString().padStart(2, '0')
    const sec = (s % 60).toString().padStart(2, '0')
    return `${m}:${sec}`
  }

  return (
    <div
      className="flex flex-col w-full h-screen overflow-hidden select-none"
      style={{ background: '#0f1117' }}
    >
      {/* ── Top bar ── */}
      <SessionTopbar
        title={sessionId ? `${sessionTitle} • ${sessionId}` : sessionTitle}
        elapsed={formatTime(elapsed)}
        accentColor={accentColor}
      />

      {/* ── Video panels ── */}
      <div className="grid min-h-0 flex-1 grid-cols-1 gap-3 overflow-y-auto px-3 pb-2 pt-3 sm:px-4 md:grid-cols-2">
        {/* You */}
        <ParticipantPanel
          label="You"
          isUser
          speaking={userSpeaking}
          micOn={micOn}
          accentColor={accentColor}
        />
        {/* Agent */}
        <ParticipantPanel
          label={agentName}
          isUser={false}
          speaking={agentSpeaking}
          agentImage={agentImage}
          accentColor={accentColor}
        />
      </div>

      {/* ── Transcript pill ── */}
      <div className="flex min-h-14 items-center justify-center px-3 py-1 sm:px-4">
        {transcript && <TranscriptPill transcript={transcript} />}
      </div>

      {/* ── Controls ── */}
      <SessionControls
        micOn={micOn}
        camOn={camOn}
        onToggleMic={() => setMicOn((v) => !v)}
        onToggleCam={() => setCamOn((v) => !v)}
        onEnd={onEnd}
      />
    </div>
  )
}
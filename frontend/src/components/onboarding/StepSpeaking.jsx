'use client'

import { useState, useRef } from 'react'

export default function StepSpeaking({ onRecorded }) {
  const [status, setStatus] = useState('idle') // idle | recording | stopped
  const mediaRef = useRef(null)
  const chunksRef = useRef([])
  const startedAtRef = useRef(null)

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const mr = new MediaRecorder(stream)
      chunksRef.current = []
      startedAtRef.current = Date.now()
      mr.ondataavailable = (e) => chunksRef.current.push(e.data)
      mr.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: 'audio/webm' })
        const durationMs = startedAtRef.current ? Date.now() - startedAtRef.current : 0
        onRecorded(blob, durationMs)
      }
      mr.start()
      mediaRef.current = mr
      setStatus('recording')
    } catch {
      alert('Microphone access denied.')
    }
  }

  const stopRecording = () => {
    mediaRef.current?.stop()
    setStatus('stopped')
  }

  const reRecord = () => {
    setStatus('idle')
    onRecorded(null, 0)
  }

  return (
    <div className="flex flex-col items-center gap-5 text-center md:gap-6">

      {/* Heading */}
      <div className="mt-2 space-y-2.5 md:mt-4 md:space-y-3">
        <h1 className="font-display font-extrabold text-3xl md:text-4xl" style={{ color: '#282f3f', letterSpacing: '-0.02em' }}>
          Let's understand your speaking level
        </h1>
        <p className="mx-auto max-w-md text-sm leading-relaxed md:text-base" style={{ color: '#545b6d' }}>
          Read the paragraph below aloud. Your AI tutor will analyze your pronunciation and pace.
        </p>
      </div>

      {/* Paragraph card */}
      <div
        className="w-full max-w-xl rounded-2xl p-5 text-left md:p-8"
        style={{ background: '#ffffff', boxShadow: '0 2px 16px 0 rgba(74,64,224,0.06)' }}
      >
        <p className="text-[15px] leading-relaxed italic md:text-lg" style={{ color: '#282f3f', fontFamily: 'Inter, sans-serif' }}>
          "Technology has become an essential part of our daily lives. From communication to education, it has
          transformed the way we interact and learn..."
        </p>
      </div>

      {/* Mic button */}
      <div className="relative mt-1 flex items-center justify-center md:mt-2">
        {/* Pulse ring when recording */}
        {status === 'recording' && (
          <>
            <div className="absolute h-20 w-20 rounded-full animate-ping md:h-24 md:w-24"
              style={{ background: 'rgba(74,64,224,0.15)' }} />
            <div className="absolute h-16 w-16 rounded-full md:h-20 md:w-20"
              style={{ background: 'rgba(74,64,224,0.12)' }} />
          </>
        )}
        {/* Outer ring always visible */}
        <div
          className="flex h-14 w-14 items-center justify-center rounded-full md:h-16 md:w-16"
          style={{ background: status === 'recording' ? '#4a40e0' : 'rgba(74,64,224,0.15)' }}
        >
          <div
            className="flex h-12 w-12 items-center justify-center rounded-full md:h-14 md:w-14"
            style={{ background: '#4a40e0' }}
          >
            <svg width="22" height="22" viewBox="0 0 24 24" fill="white">
              <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.91-3c-.49 0-.9.36-.98.85C16.52 14.2 14.47 16 12 16s-4.52-1.8-4.93-4.15c-.08-.49-.49-.85-.98-.85-.61 0-1.09.54-1 1.14.49 3 2.89 5.35 5.91 5.78V20c0 .55.45 1 1 1s1-.45 1-1v-2.08c3.02-.43 5.42-2.78 5.91-5.78.1-.6-.39-1.14-1-1.14z" />
            </svg>
          </div>
        </div>
      </div>

      {/* Control buttons */}
      <div className="mt-1 flex w-full max-w-xl flex-col items-stretch gap-2.5 sm:flex-row sm:items-center sm:justify-center sm:gap-3">
        <button
          onClick={startRecording}
          disabled={status === 'recording'}
          className="flex w-full items-center justify-center gap-2 rounded-xl px-5 py-3 text-sm font-bold text-white transition-all hover:opacity-90 active:scale-95 disabled:opacity-50 sm:w-auto sm:px-6"
          style={{ background: '#4a40e0', borderRadius: '10px' }}
        >
          <svg width="14" height="14" viewBox="0 0 16 16" fill="white">
            <polygon points="4,2 14,8 4,14" />
          </svg>
          Start Recording
        </button>

        <button
          onClick={stopRecording}
          disabled={status !== 'recording'}
          className="flex w-full items-center justify-center gap-2 rounded-xl border px-5 py-3 text-sm font-semibold transition-all hover:opacity-80 active:scale-95 disabled:opacity-40 sm:w-auto sm:px-6"
          style={{ background: 'white', color: '#282f3f', borderColor: 'rgba(166,173,193,0.40)', borderRadius: '10px' }}
        >
          <svg width="12" height="12" viewBox="0 0 12 12" fill="currentColor">
            <rect x="1" y="1" width="10" height="10" rx="1" />
          </svg>
          Stop
        </button>

        <button
          onClick={reRecord}
          disabled={status === 'idle'}
          className="flex w-full items-center justify-center gap-2 rounded-xl border px-5 py-3 text-sm font-semibold transition-all hover:opacity-80 active:scale-95 disabled:opacity-40 sm:w-auto sm:px-6"
          style={{ background: 'white', color: '#282f3f', borderColor: 'rgba(166,173,193,0.40)', borderRadius: '10px' }}
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M1 4v6h6M23 20v-6h-6" />
            <path d="M3.51 9a9 9 0 0114.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0020.49 15" />
          </svg>
          Re-record
        </button>
      </div>

      <p className="flex items-center gap-1.5 text-center text-xs" style={{ color: '#545b6d' }}>
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <circle cx="12" cy="12" r="10" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" />
        </svg>
        Speak naturally. Don't worry about mistakes.
      </p>
    </div>
  )
}
'use client'

import { useState, useRef } from 'react'
import { useRouter } from 'next/navigation'
import { supabase } from '@/lib/supabase'
import { useWorkbench } from '@/hooks/useWorkbench'
import { useAuth } from '@/store/authStore'
import { AnalyzingLoader, ButtonLoader } from '@/components/shared/Loaders'

const tasks = [
  {
    id: 1,
    category: 'Pronunciation',
    categoryColor: '#4a40e0',
    categoryBg: '#e8e7ff',
    sentence: 'The weather is very pleasant today.',
    difficulty: 'Medium',
    focus: "'th' and 'v' sounds",
    xp: 30,
  },
  {
    id: 2,
    category: 'Fluency',
    categoryColor: '#983772',
    categoryBg: '#fde8f4',
    sentence: 'She went to the market yesterday morning.',
    difficulty: 'Easy',
    focus: 'Past tense clarity',
    xp: 20,
  },
  {
    id: 3,
    category: 'Confidence',
    categoryColor: '#1e7d5a',
    categoryBg: '#d3f4e8',
    sentence: 'I would like to express my opinion about this topic.',
    difficulty: 'Hard',
    focus: 'Sentence flow & intonation',
    xp: 50,
  },
]

export default function WorkbenchPage() {
  const router = useRouter()
  const { user } = useAuth()
  const { analyzeRecording, isAnalyzing } = useWorkbench()
  const [selected, setSelected] = useState(null)
  const [recording, setRecording] = useState(false)
  const [recorded, setRecorded] = useState(false)
  const [recordingBlob, setRecordingBlob] = useState(null)
  const [recordingDurationMs, setRecordingDurationMs] = useState(0)
  const [submitError, setSubmitError] = useState('')
  const [countdown, setCountdown] = useState(3)
  const [counting, setCounting] = useState(false)
  const mediaRef = useRef(null)
  const chunksRef = useRef([])
  const startedAtRef = useRef(null)
  

  const startCountdown = () => {
    if (!selected) return
    setCounting(true)
    let c = 3
    setCountdown(3)
    const interval = setInterval(() => {
      c -= 1
      setCountdown(c)
      if (c === 0) {
        clearInterval(interval)
        setCounting(false)
        startRecording()
      }
    }, 1000)
  }

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const mr = new MediaRecorder(stream)
      chunksRef.current = []
      startedAtRef.current = Date.now()
      mr.ondataavailable = (e) => chunksRef.current.push(e.data)
      mr.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: 'audio/webm' })
        setRecordingBlob(blob)
        setRecordingDurationMs(startedAtRef.current ? Date.now() - startedAtRef.current : 0)
        setRecorded(true)
      }
      mr.start()
      mediaRef.current = mr
      setRecording(true)
    } catch { alert('Microphone access required.') }
  }

  const stopRecording = () => {
    mediaRef.current?.stop()
    setRecording(false)
  }

  const submitRecording = async () => {
    if (!selected || !recordingBlob || !user?.id) return

    try {
      setSubmitError('')

      const filePath = `${user.id}/workbench/${crypto.randomUUID()}.webm`
      const upload = await supabase.storage
        .from('audio-recordings')
        .upload(filePath, recordingBlob, { contentType: 'audio/webm', upsert: false })

      if (upload.error) throw upload.error

      const signed = await supabase.storage
        .from('audio-recordings')
        .createSignedUrl(filePath, 60 * 60)

      if (signed.error || !signed.data?.signedUrl) {
        throw signed.error || new Error('Unable to generate signed URL')
      }

      const selectedTask = tasks.find((t) => t.id === selected)
      const result = await analyzeRecording({
        target_sentence: selectedTask?.sentence,
        audio_url: signed.data.signedUrl,
        duration_ms: Math.max(1, Math.round(recordingDurationMs)),
      })

      router.push(`/workbench/task/result/${result.recording_id}`)
    } catch (error) {
      setSubmitError(error.message || 'Failed to analyze recording')
    }
  }

  return (
    <div className="flex flex-col min-h-screen">
      {/* Topbar */}
      <header
        className="flex items-start sm:items-center justify-between px-4 sm:px-6 py-3 sm:py-4 bg-white border-b gap-3"
        style={{ borderColor: 'rgba(166,173,193,0.15)' }}
      >
        <div>
          <h1 className="font-display font-extrabold text-xl sm:text-2xl" style={{ color: '#282f3f', letterSpacing: '-0.02em' }}>
            Audio Workbench
          </h1>
          <p className="text-xs sm:text-sm mt-0.5" style={{ color: '#545b6d' }}>
            Select a task, record your voice, and get instant AI feedback.
          </p>
        </div>
        <div
          className="w-8 h-8 sm:w-9 sm:h-9 rounded-full flex items-center justify-center text-white text-xs sm:text-sm font-bold"
          style={{ background: 'linear-gradient(135deg, #4a40e0, #6448b2)' }}
        >
          P
        </div>
      </header>

      <main className="flex-1 p-4 sm:p-6 flex flex-col gap-5 sm:gap-6 max-w-3xl mx-auto w-full">

        {/* Step 1 — Select task */}
        <div>
          <p className="text-xs font-bold uppercase tracking-widest mb-3" style={{ color: '#a6adc1' }}>
            Step 1 — Choose your task
          </p>
          <div className="flex flex-col gap-3">
            {tasks.map((task) => (
              <button
                key={task.id}
                onClick={() => { setSelected(task.id); setRecorded(false) }}
                className="flex items-start gap-3 sm:gap-4 p-4 sm:p-5 rounded-2xl text-left transition-all w-full"
                style={{
                  background: selected === task.id ? '#ffffff' : '#ffffff',
                  border: selected === task.id
                    ? '2px solid #4a40e0'
                    : '1.5px solid rgba(166,173,193,0.20)',
                  boxShadow: selected === task.id
                    ? '0 4px 20px 0 rgba(74,64,224,0.12)'
                    : '0 1px 6px 0 rgba(74,64,224,0.04)',
                }}
              >
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-2 flex-wrap">
                    <span
                      className="text-[10px] font-bold uppercase tracking-widest px-2.5 py-1 rounded-full"
                      style={{ background: task.categoryBg, color: task.categoryColor }}
                    >
                      {task.category}
                    </span>
                    <span
                      className="text-[10px] font-medium px-2 py-0.5 rounded-full"
                      style={{ background: '#f5f6ff', color: '#a6adc1' }}
                    >
                      {task.difficulty}
                    </span>
                    <span className="text-[10px] font-bold" style={{ color: '#22c55e' }}>
                      +{task.xp} XP
                    </span>
                  </div>
                  <p className="text-sm sm:text-base font-semibold italic mb-1" style={{ color: '#282f3f' }}>
                    "{task.sentence}"
                  </p>
                  <p className="text-xs" style={{ color: '#a6adc1' }}>
                    Focus: {task.focus}
                  </p>
                </div>
                {selected === task.id && (
                  <div
                    className="w-5 h-5 rounded-full flex items-center justify-center mt-1"
                    style={{ background: '#4a40e0' }}
                  >
                    <svg width="10" height="10" viewBox="0 0 12 12" fill="white">
                      <path d="M2 6l3 3 5-5" stroke="white" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" fill="none" />
                    </svg>
                  </div>
                )}
              </button>
            ))}
          </div>
        </div>

        {/* Step 2 — Record */}
        {selected && (
          <div
            className="p-4 sm:p-6 rounded-2xl flex flex-col gap-4"
            style={{ background: '#ffffff', border: '1.5px solid rgba(166,173,193,0.20)', boxShadow: '0 2px 12px 0 rgba(74,64,224,0.06)' }}
          >
            <p className="text-xs font-bold uppercase tracking-widest" style={{ color: '#a6adc1' }}>
              Step 2 — Record your voice
            </p>

            {/* Sentence to read */}
            <div className="p-4 rounded-xl" style={{ background: '#f8f9ff' }}>
              <p className="text-base sm:text-lg font-semibold italic text-center" style={{ color: '#282f3f' }}>
                "{tasks.find(t => t.id === selected)?.sentence}"
              </p>
            </div>

            {/* Countdown overlay */}
            {counting && (
              <div className="flex items-center justify-center py-4">
                <div
                  className="w-20 h-20 rounded-full flex items-center justify-center"
                  style={{ background: '#e8e7ff', border: '3px solid #4a40e0' }}
                >
                  <span className="font-display font-extrabold text-4xl" style={{ color: '#4a40e0' }}>
                    {countdown}
                  </span>
                </div>
              </div>
            )}

            {submitError ? (
              <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
                {submitError}
              </div>
            ) : null}

            {isAnalyzing ? (
              <AnalyzingLoader />
            ) : null}

            {/* Controls */}
            {!counting && !isAnalyzing && (
              <div className="flex items-center gap-3 flex-wrap">
                {!recording && !recorded && (
                  <button
                    onClick={startCountdown}
                    className="flex items-center gap-2 text-sm font-bold text-white px-6 py-3 rounded-xl transition-all hover:opacity-90 active:scale-95"
                    style={{ background: '#4a40e0', borderRadius: '10px' }}
                  >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="white">
                      <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm0 0" />
                      <circle cx="12" cy="11" r="6" stroke="white" strokeWidth="2" fill="none" />
                    </svg>
                    Start Recording
                  </button>
                )}
                {recording && (
                  <>
                    <div className="flex items-center gap-2">
                      <span className="w-2.5 h-2.5 rounded-full bg-red-500 animate-pulse" />
                      <span className="text-sm font-semibold" style={{ color: '#ef4444' }}>Recording...</span>
                    </div>
                    <button
                      onClick={stopRecording}
                      className="flex items-center gap-2 text-sm font-bold px-6 py-3 rounded-xl border transition-all hover:opacity-80"
                      style={{ background: 'white', color: '#282f3f', border: '1.5px solid rgba(166,173,193,0.35)', borderRadius: '10px' }}
                    >
                      <svg width="12" height="12" viewBox="0 0 12 12" fill="#282f3f">
                        <rect x="1" y="1" width="10" height="10" rx="2" />
                      </svg>
                      Stop
                    </button>
                  </>
                )}
                {recorded && !recording && (
                  <>
                    <div className="flex items-center gap-1.5">
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="#22c55e">
                        <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z" />
                      </svg>
                      <span className="text-sm font-medium" style={{ color: '#22c55e' }}>Recorded</span>
                    </div>
                    <button
                      onClick={() => { setRecorded(false) }}
                      className="text-sm font-medium px-4 py-2 rounded-xl transition-all hover:opacity-80"
                      style={{ background: '#f5f6ff', color: '#545b6d' }}
                    >
                      Re-record
                    </button>
                    <button
                      onClick={submitRecording}
                      className="text-sm font-bold text-white px-6 py-3 rounded-xl transition-all hover:opacity-90 active:scale-95 flex items-center gap-2"
                      style={{ background: '#4a40e0', borderRadius: '10px' }}
                    >
                      {isAnalyzing ? <ButtonLoader /> : null}
                      Analyze Now
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="white">
                        <path d="M12 4l-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z" />
                      </svg>
                    </button>
                  </>
                )}
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  )
}
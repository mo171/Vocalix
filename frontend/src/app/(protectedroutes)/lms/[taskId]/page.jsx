'use client'

import { useState, useMemo, useRef } from 'react'
import { useRouter, useParams } from 'next/navigation'
import Link from 'next/link'
import { beginner_plan } from '../(data)/Beginner'
import { intermediate_plan } from '../(data)/Intermedaite'
import { advanced_plan } from '../(data)/Advance'

// ─── Icons ────────────────────────────────────────────────────────────────────
function MicIcon({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 2a3 3 0 0 1 3 3v7a3 3 0 0 1-6 0V5a3 3 0 0 1 3-3z" />
      <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
      <line x1="12" y1="19" x2="12" y2="22" />
      <line x1="8" y1="22" x2="16" y2="22" />
    </svg>
  )
}

function BookIcon({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" />
      <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" />
    </svg>
  )
}

function PencilIcon({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7" />
      <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z" />
    </svg>
  )
}

function HeadphonesIcon({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M3 18v-6a9 9 0 0 1 18 0v6" />
      <path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z" />
    </svg>
  )
}

function CheckIcon({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="20 6 9 17 4 12" />
    </svg>
  )
}

function ZapIcon({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="currentColor">
      <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
    </svg>
  )
}

// ─── Quiz Mock Data ───────────────────────────────────────────────────────────
const MOCK_QUIZZES = {
  speaking: {
    title: "Pronunciation Practice",
    questions: [
      { id: 1, type: "speaking", prompt: "Pronounce clearly: 'The quick brown fox jumps over the lazy dog.'", target: "The quick brown fox jumps over the lazy dog." },
      { id: 2, type: "speaking", prompt: "Repeat correctly: 'Excellent English speakers practice every day.'", target: "Excellent English speakers practice every day." },
      { id: 3, type: "speaking", prompt: "Speak fluently: 'She sells seashells by the seashore.'", target: "She sells seashells by the seashore." },
    ]
  },
  listening: {
    title: "Comprehension Check",
    questions: [
      { id: 1, type: "choice", prompt: "Which word has the same vowel sound as 'Play'?", options: ["Stay", "Flat", "Star", "Back"], correct: 0 },
      { id: 2, type: "choice", prompt: "Identify the stressed syllable in 'Computer':", options: ["COM-puter", "com-PU-ter", "compu-TER"], correct: 1 },
      { id: 3, type: "choice", prompt: "What is the implied meaning of 'It's raining cats and dogs'?", options: ["Animals are falling", "It's raining heavily", "It's a sunny day", "There are many pets"], correct: 1 },
    ]
  },
  reading: {
    title: "Vocabulary Quiz",
    questions: [
      { id: 1, type: "choice", prompt: "What is a synonym for 'Vibrant'?", options: ["Dull", "Energetic", "Quiet", "Sad"], correct: 1 },
      { id: 2, type: "choice", prompt: "Complete the sentence: 'She ___ to the store yesterday.'", options: ["go", "goes", "went", "going"], correct: 2 },
      { id: 3, type: "choice", prompt: "Which word represents a positive emotion?", options: ["Anxious", "Frustrated", "Joyful", "Tired"], correct: 2 },
    ]
  },
  writing: {
    title: "Sentence Builder",
    questions: [
      { id: 1, type: "text", prompt: "Type a sentence about your day using the word 'productive'.", placeholder: "e.g. I had a very productive afternoon studying English..." },
      { id: 2, type: "choice", prompt: "Which word is an adjective?", options: ["Quickly", "Quick", "Run", "Happiness"], correct: 1 },
      { id: 3, type: "text", prompt: "Write a short sentence using the past tense of 'see'.", placeholder: "e.g. I saw a beautiful bird today." },
    ]
  }
}

const SKILL_CONFIG = {
  speaking: { Icon: MicIcon, color: '#7c3aed', bg: '#ede9fe', label: 'Speaking' },
  reading: { Icon: BookIcon, color: '#0369a1', bg: '#e0f2fe', label: 'Reading' },
  writing: { Icon: PencilIcon, color: '#b45309', bg: '#fef3c7', label: 'Writing' },
  listening: { Icon: HeadphonesIcon, color: '#047857', bg: '#d1fae5', label: 'Listening' },
}

export default function LmsTaskPage() {
  const router = useRouter()
  const params = useParams()
  const taskId = params?.taskId

  // Find the lesson across all plans
  const lesson = useMemo(() => {
    if (!taskId) return null;
    const allPlans = [beginner_plan, intermediate_plan, advanced_plan]
    for (const plan of allPlans) {
      if (!plan || !plan.sections) continue;
      for (const section of plan.sections) {
        if (!section.lessons) continue;
        const found = section.lessons.find(l => l.id === taskId)
        if (found) return found;
      }
    }
    return null;
  }, [taskId]);

  const [step, setStep] = useState(0)
  const [complete, setComplete] = useState(false)
  const [selectedAnswer, setSelectedAnswer] = useState(null)
  const [isEvaluated, setIsEvaluated] = useState(false)
  
  // Audio state
  const [isRecording, setIsRecording] = useState(false)
  const [transcript, setTranscript] = useState("")
  const recognitionRef = useRef(null)

  if (!lesson) {
    return (
      <div className="flex items-center justify-center min-h-[calc(100vh-64px)] bg-[#f5f6ff] text-on-surface">
        <div className="text-xl font-bold font-display opacity-50">Task Not Found</div>
      </div>
    )
  }

  // Derive dynamic accent colors from the taskId scheme
  const levelChar = typeof taskId === 'string' ? taskId.charAt(0).toLowerCase() : 'b'
  let accentColor = '#8b5cf6'
  let gradient = 'linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%)'

  if (levelChar === 'i') {
    accentColor = '#7c3aed'
    gradient = 'linear-gradient(135deg, #7c3aed 0%, #4a40e0 100%)'
  } else if (levelChar === 'a') {
    accentColor = '#f59e0b'
    gradient = 'linear-gradient(135deg, #f59e0b 0%, #ef4444 100%)'
  }

  const quiz = MOCK_QUIZZES[lesson.type] || MOCK_QUIZZES.speaking
  const currentQuestion = quiz.questions[step]
  const isLast = step === quiz.questions.length - 1

  const handleNext = () => {
    if (isLast) {
      setComplete(true)
      if (lesson) lesson.completed = true; // Fix unlocking logic
    } else {
      setStep(s => s + 1)
      setSelectedAnswer(null)
      setIsEvaluated(false)
      setTranscript("")
      setIsRecording(false)
      if (recognitionRef.current) recognitionRef.current.stop()
    }
  }

  const handleMicClick = () => {
    if (isRecording) {
      if (recognitionRef.current) recognitionRef.current.stop()
      return
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) {
      alert("Speech recognition is not supported in this browser. Please use Chrome.")
      return
    }

    const recognition = new SpeechRecognition()
    recognitionRef.current = recognition
    recognition.continuous = false
    recognition.interimResults = true

    recognition.onstart = () => {
      setIsRecording(true)
      setTranscript("")
    }

    recognition.onresult = (event) => {
      let currentTranscript = ''
      for (let i = event.resultIndex; i < event.results.length; ++i) {
        currentTranscript += event.results[i][0].transcript
      }
      setTranscript(currentTranscript)
      setSelectedAnswer(currentTranscript) // Ensures they gave an answer
    }

    recognition.onerror = (event) => {
      console.error(event.error)
      setIsRecording(false)
    }

    recognition.onend = () => {
      setIsRecording(false)
    }

    recognition.start()
  }

  const handleConfirm = () => {
    if (currentQuestion.type === 'choice') {
      setIsEvaluated(true)
      const isCorrect = selectedAnswer === currentQuestion.correct
      if (isCorrect) {
        // Proceed directly to the next question after a short delay to show the green highlight
        setTimeout(() => {
          handleNext()
        }, 1000)
      }
    } else {
      handleNext()
    }
  }

  const Config = SKILL_CONFIG[lesson.type] || SKILL_CONFIG.speaking

  return (
    <div className="flex flex-col min-h-screen overflow-y-auto" style={{ background: '#f5f6ff' }}>
      <div className="flex-1 w-full max-w-3xl mx-auto px-4 py-8 sm:px-8 flex flex-col justify-center pb-24 min-h-[calc(100vh-80px)]">

        {/* Navigation back */}
        <div className="mb-6 relative z-10 pl-2">
          <Link href="/lms" className="inline-flex items-center gap-2 text-sm font-black tracking-wide opacity-80 hover:opacity-100 transition-opacity hover:-translate-x-1 duration-200" style={{ color: accentColor }}>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
              <line x1="19" y1="12" x2="5" y2="12" /><polyline points="12 19 5 12 12 5" />
            </svg>
            BACK TO ROADMAP
          </Link>
        </div>

        {!complete ? (
          /* ── Task Container (Compact Modal/Test View) ── */
          <div className="bg-white rounded-[40px] shadow-[0_30px_60px_-15px_rgba(0,0,0,0.08)] border border-white/50 overflow-hidden animate-in zoom-in-95 duration-700 flex flex-col relative mb-10 w-full mx-auto max-w-2xl text-center">

            {/* ── Top Header Section (Gradient) ── */}
            <div
              className="px-6 py-10 md:py-12 text-center text-white relative overflow-hidden"
              style={{ background: gradient }}
            >
              {/* Decorative blur elements for glassmorphism */}
              <div className="absolute -left-20 -top-20 w-80 h-80 bg-white/10 rounded-full blur-[80px] pointer-events-none" />
              <div className="absolute -right-10 -bottom-20 w-64 h-64 bg-white/20 rounded-full blur-[60px] pointer-events-none" />

              <div className="relative z-10 max-w-2xl mx-auto flex flex-col items-center">
                {/* Interactive Icon Orb */}
                <div className="inline-flex items-center justify-center h-20 w-20 rounded-full bg-white/15 backdrop-blur-xl shadow-2xl border border-white/20 mb-6 transform -rotate-3 hover:rotate-6 transition-transform duration-500">
                  <Config.Icon className="h-10 w-10 text-white" />
                </div>

                {/* Progress Badge */}
                <div className="inline-block px-4 py-1.5 rounded-full bg-black/10 backdrop-blur-md text-xs font-black uppercase tracking-[0.2em] mb-4 border border-white/10 shadow-inner text-white/90">
                  {quiz.title} <span className="mx-2 opacity-50">·</span> Step {step + 1} of {quiz.questions.length}
                </div>

                {/* Premium Typography for Prompt */}
                <h2 className="text-2xl md:text-4xl font-black font-display leading-[1.2] tracking-tight drop-shadow-md px-4 mt-2">
                  {currentQuestion.prompt}
                </h2>
              </div>
            </div>

            {/* ── Progress Bar precisely on the seam ── */}
            <div className="h-1.5 w-full bg-black/5 relative z-20">
              <div className="absolute inset-0 bg-black/5" />
              <div className="h-full bg-white transition-all duration-700 ease-out shadow-[0_0_15px_rgba(255,255,255,0.9)] relative" style={{ width: `${((step) / quiz.questions.length) * 100}%` }} />
            </div>

            {/* ── Bottom Interaction Section ── */}
            <div className="px-6 py-8 md:py-10 bg-white flex flex-col items-center w-full relative z-10 text-center">
              <div className="max-w-[500px] w-full mx-auto">

                {/* 1. Choice Interaction */}
                {currentQuestion.type === 'choice' && (
                  <div className="grid gap-3 w-full">
                    {currentQuestion.options.map((opt, i) => {
                      const isSelected = selectedAnswer === i;
                      const isCorrectChoice = i === currentQuestion.correct;

                      let stateStyles = ''

                      // Normal state
                      if (!isEvaluated) {
                        stateStyles = isSelected
                          ? `border-transparent shadow-md transform -translate-y-1 bg-surface-lowest`
                          : 'border-surface-low hover:border-transparent hover:shadow-[0_10px_20px_-10px_rgba(0,0,0,0.06)] hover:-translate-y-0.5 bg-white'
                      } else {
                        // Evaluated state
                        if (isCorrectChoice) {
                          stateStyles = 'bg-emerald-50 border-emerald-400 shadow-lg shadow-emerald-100 transform -translate-y-1 z-10 scale-100 opacity-100'
                        } else if (isSelected && !isCorrectChoice) {
                          stateStyles = 'bg-red-50 border-red-400 opacity-90'
                        } else {
                          stateStyles = 'bg-white border-surface-low opacity-40 scale-[0.98]'
                        }
                      }

                      return (
                        <button
                          key={i}
                          onClick={() => {
                            if (!isEvaluated) setSelectedAnswer(i)
                          }}
                          disabled={isEvaluated}
                          className={`flex items-center w-full p-4 md:p-5 rounded-full border-[2px] transition-all duration-300 text-left group ${stateStyles}`}
                          style={!isEvaluated && isSelected ? { borderColor: accentColor } : {}}
                        >
                          <div
                            className={`flex items-center justify-center h-10 w-10 shrink-0 rounded-full mr-5 font-black text-sm transition-colors duration-300 ${!isEvaluated && isSelected ? 'text-white' : 'bg-surface-lowest border border-border text-on-surface-variant group-hover:bg-indigo-50 group-hover:border-transparent group-hover:text-indigo-600'
                              }`}
                            style={
                              !isEvaluated && isSelected ? { background: accentColor, boxShadow: `0 8px 20px -5px ${accentColor}60`, border: 'none' }
                                : isEvaluated && isCorrectChoice ? { background: '#10b981', color: 'white', border: 'none' }
                                  : isEvaluated && isSelected && !isCorrectChoice ? { background: '#ef4444', color: 'white', border: 'none' }
                                    : {}
                            }
                          >
                            {String.fromCharCode(65 + i)}
                          </div>
                          <span className={`font-black text-[17px] ${isEvaluated && isCorrectChoice ? 'text-emerald-700' :
                            isEvaluated && isSelected && !isCorrectChoice ? 'text-red-700' :
                              isSelected ? 'text-on-surface' : 'text-on-surface-variant group-hover:text-on-surface'
                            }`}>
                            {opt}
                          </span>

                          {/* Correct / Wrong Indicator Icons */}
                          {isEvaluated && isCorrectChoice && (
                            <div className="ml-auto flex items-center justify-center h-7 w-7 rounded-full bg-emerald-500 text-white shadow-sm animate-in zoom-in duration-300">
                              <CheckIcon className="h-3.5 w-3.5" />
                            </div>
                          )}
                          {isEvaluated && isSelected && !isCorrectChoice && (
                            <div className="ml-auto flex items-center justify-center h-7 w-7 rounded-full bg-red-500 text-white shadow-sm animate-in zoom-in duration-300">
                              <svg className="h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
                            </div>
                          )}
                        </button>
                      )
                    })}
                  </div>
                )}

                {/* 2. Speaking Interaction */}
                {currentQuestion.type === 'speaking' && (
                  <div className="flex flex-col items-center justify-center py-6 w-full animate-in zoom-in-95 duration-500">
                    <div className="relative flex items-center justify-center mb-6 mt-4">
                      {/* Pulse Rings */}
                      {isRecording && (
                        <>
                          <div className="absolute inset-0 rounded-full animate-ping opacity-20" style={{ background: accentColor, animationDuration: '1s' }} />
                          <div className="absolute inset-[-30px] rounded-full animate-ping opacity-10" style={{ background: accentColor, animationDuration: '1.5s', animationDelay: '0.2s' }} />
                        </>
                      )}

                      {/* Core Mic Button */}
                      <button 
                        onClick={handleMicClick}
                        className={`relative z-10 h-32 w-32 rounded-full flex items-center justify-center shadow-2xl hover:scale-105 active:scale-95 transition-all duration-300 outline-none ${isRecording ? 'opacity-90' : ''}`}
                        style={{ 
                          background: isRecording ? '#ef4444' : 'white', 
                          color: isRecording ? 'white' : accentColor, 
                          boxShadow: `0 20px 50px -10px ${isRecording ? '#ef4444' : accentColor}50` 
                        }}>
                        <MicIcon className="h-12 w-12" />
                      </button>
                    </div>
                    <p className={`text-sm font-black uppercase tracking-[0.25em] drop-shadow-sm transition-colors ${isRecording ? 'animate-pulse text-red-500' : ''}`} style={{ color: isRecording ? '#ef4444' : accentColor }}>
                      {isRecording ? 'Listening...' : 'Tap to start speaking'}
                    </p>
                    
                    {/* Transcript display */}
                    <div className="mt-6 min-h-[60px] w-full max-w-md bg-surface-lowest rounded-[24px] p-5 border border-border/60 shadow-inner text-center">
                        <p className={`text-[17px] font-bold ${transcript ? 'text-on-surface' : 'text-on-surface-variant/50 italic opacity-70'}`}>
                            {transcript || 'Your real-time speech will appear here...'}
                        </p>
                    </div>
                  </div>
                )}

                {/* 3. Text/Writing Interaction */}
                {currentQuestion.type === 'text' && (
                  <div className="w-full relative group animate-in slide-in-from-bottom-4 duration-500">
                    {/* Focus glow effect */}
                    <div className="absolute -inset-1.5 rounded-[36px] opacity-0 group-focus-within:opacity-100 blur-lg transition-all duration-700" style={{ background: gradient }} />
                    <div className="relative bg-white rounded-[32px] p-2">
                      <textarea
                        className="w-full p-6 bg-surface-lowest border-2 border-border/60 shadow-inner rounded-[24px] focus:border-transparent focus:outline-none font-bold text-on-surface text-lg resize-none min-h-[140px] transition-all placeholder:text-on-surface-variant/50 placeholder:font-medium"
                        placeholder={currentQuestion.placeholder}
                        value={selectedAnswer || ''}
                        onChange={(e) => setSelectedAnswer(e.target.value)}
                      />
                    </div>
                  </div>
                )}

                {/* ── Action Button ── */}
                <div className="mt-8 flex justify-center border-t border-border/50 pt-8">
                  {isEvaluated && selectedAnswer !== currentQuestion.correct ? (
                    <button
                      onClick={handleNext}
                      className="group flex w-full items-center justify-center gap-2 rounded-full px-10 py-4 font-black text-white text-[17px] shadow-xl hover:-translate-y-1 active:translate-y-0.5 focus:outline-none transition-all duration-300"
                      style={{
                        background: gradient,
                        boxShadow: `0 20px 40px -10px ${accentColor}70`,
                      }}
                    >
                      {isLast ? 'Check & Finish 🎉' : 'Next Question →'}
                    </button>
                  ) : (
                    <button
                      onClick={handleConfirm}
                      disabled={
                        (currentQuestion.type === 'choice' && selectedAnswer === null) || 
                        (currentQuestion.type === 'speaking' && !transcript) || 
                        (currentQuestion.type === 'text' && !selectedAnswer) || 
                        (isEvaluated && selectedAnswer === currentQuestion.correct)
                      }
                      className="group flex w-full items-center justify-center gap-2 rounded-full px-10 py-4 font-black text-white text-[17px] shadow-xl hover:-translate-y-1 active:translate-y-0.5 focus:outline-none transition-all duration-300 disabled:opacity-50 disabled:hover:translate-y-0 disabled:cursor-not-allowed"
                      style={{
                        background: isEvaluated && selectedAnswer === currentQuestion.correct ? '#10b981' : gradient,
                        boxShadow: isEvaluated && selectedAnswer === currentQuestion.correct ? `0 20px 40px -10px rgba(16,185,129,0.5)` : `0 20px 40px -10px ${accentColor}70`,
                      }}
                    >
                      {isEvaluated && selectedAnswer === currentQuestion.correct
                        ? 'Correct! ✓'
                        : (isLast ? 'Check & Finish 🎉' : 'Confirm Answer')}
                    </button>
                  )}
                </div>
              </div>
            </div>
          </div>
        ) : (
          /* ── Complete / Mastered Screen ── */
          <div className="px-8 py-20 text-center bg-white rounded-[40px] shadow-2xl overflow-hidden animate-in zoom-in-95 duration-700 relative flex flex-col items-center justify-center min-h-[500px] w-full max-w-2xl mx-auto">
            {/* Background tint */}
            <div className="absolute inset-0 opacity-[0.03]" style={{ background: gradient }} />

            <div className="relative z-10 flex flex-col items-center max-w-lg mx-auto">
              {/* Mastery Badge */}
              <div className="inline-flex h-32 w-32 items-center justify-center rounded-[36px] text-white shadow-2xl mb-10 transform hover:rotate-6 transition-transform duration-500" style={{ background: gradient, boxShadow: `0 30px 60px -15px ${accentColor}80` }}>
                <CheckIcon className="h-14 w-14" />
              </div>

              <h2 className="text-4xl md:text-5xl font-black font-display text-on-surface mb-4 leading-tight tracking-tight">Lesson Mastered!</h2>
              <p className="text-on-surface-variant font-bold text-base md:text-lg mb-10 leading-relaxed max-w-sm">
                You've successfully completed <span className="text-on-surface">"{lesson.title}"</span>.
              </p>

              {/* XP Reward Card */}
              <div className="flex items-center gap-4 bg-white px-8 py-5 rounded-[28px] border-2 border-surface-low shadow-sm mb-12 hover:scale-105 transition-transform duration-300">
                <ZapIcon className="h-8 w-8 text-yellow-500 drop-shadow-md" />
                <div className="text-left">
                  <span className="block text-2xl font-black font-display text-on-surface leading-none mb-1">+{lesson.xp} XP</span>
                  <span className="text-[10px] font-black uppercase tracking-[0.2em] text-on-surface-variant">Earned Today</span>
                </div>
              </div>

              <Link
                href="/lms"
                className="w-full md:min-w-[280px] py-5 rounded-full text-white font-black text-lg shadow-xl hover:-translate-y-1 active:translate-y-0.5 transition-all text-center flex items-center justify-center gap-3"
                style={{
                  background: gradient,
                  boxShadow: `0 20px 40px -10px ${accentColor}60`,
                }}
              >
                Return to Roadmap
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" className="opacity-80">
                  <line x1="5" y1="12" x2="19" y2="12" /><polyline points="12 5 19 12 12 19" />
                </svg>
              </Link>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

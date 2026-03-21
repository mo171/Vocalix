"use client"

import { use } from 'react'
import WorkbenchResultTopbar from '@/components/workbench/result/WorkbenchResultTopbar'
import RecordingPlayer from '@/components/workbench/result/RecordingPlayer'
import SpeechAnalysis from '@/components/workbench/result/SpeechAnalysis'
import DetailedBreakdown from '@/components/workbench/result/DetailedBreakdown'
import OverallFluency from '@/components/workbench/result/OverallFluency'
import PersonalizedTips from '@/components/workbench/result/PersonalizedTips'
import ActionButtons from '@/components/workbench/result/ActionButtons'
import { AnalyzingLoader, SectionLoader } from '@/components/shared/Loaders'
import { useWorkbench } from '@/hooks/useWorkbench'

const FALLBACK_TIPS = [
  {
    icon: 'person',
    color: '#983772',
    bg: '#fde8f4',
    title: 'Articulation Drill',
    desc: 'Repeat the sentence with slower pace and clearer consonants.',
  },
  {
    icon: 'mic',
    color: '#4a40e0',
    bg: '#e8e7ff',
    title: 'Pacing Control',
    desc: 'Pause slightly between phrase chunks to improve clarity.',
  },
]

function formatRecordedAt(value) {
  if (!value) return 'just now'
  return new Date(value).toLocaleString()
}

function buildResultViewModel(result, recordingId) {
  const wordScores = result?.word_scores || []

  const words = wordScores.map((item) => ({
    word: item.word,
    score: item.status === 'correct' ? 'good' : 'bad',
  }))

  const firstIncorrect = wordScores.find((item) => item.status !== 'correct')
  const incorrectWord = firstIncorrect
    ? {
        word: firstIncorrect.word,
        phonemes: firstIncorrect.phonemes || '-',
        label: 'Pronunciation Improvement',
        tip: firstIncorrect.tip || 'Try this word again with slower articulation.',
      }
    : null

  const detailed = wordScores.map((item) => ({
    word: item.word,
    score: Math.round(item.score || 0),
  }))

  const dynamicTips = wordScores
    .filter((item) => item.status !== 'correct')
    .slice(0, 3)
    .map((item, index) => ({
      icon: index % 2 === 0 ? 'person' : 'mic',
      color: index % 2 === 0 ? '#983772' : '#4a40e0',
      bg: index % 2 === 0 ? '#fde8f4' : '#e8e7ff',
      title: `Practice "${item.word}"`,
      desc: item.tip || `Repeat the word ${item.word} with slower articulation.`,
    }))

  return {
    sessionId: result?.recording_id || recordingId,
    recordedAt: formatRecordedAt(result?.created_at),
    words,
    incorrectWord,
    detailed,
    overallScore: Math.round(result?.overall_score || 0),
    overallLabel:
      (result?.overall_score || 0) >= 75
        ? 'Great effort. Keep practicing to make this consistency natural.'
        : 'You are improving. Focus on difficult words and try another recording.',
    tips: dynamicTips.length ? dynamicTips : FALLBACK_TIPS,
    audioUrl: result?.audio_url || null,
    transcript: result?.transcript || '',
  }
}

export default function WorkbenchResultPage({ params }) {
  const { recordingId } = use(params)
  const { result, isFetchingResult, isAnalyzing, isError, error } = useWorkbench(recordingId)

  if (isError) {
    return (
      <div className="min-h-screen bg-surface px-4 py-10">
        <div className="mx-auto max-w-2xl rounded-2xl border border-red-200 bg-white p-6 text-sm text-red-600">
          Failed to load workbench result: {error?.message || 'Unknown error'}
        </div>
      </div>
    )
  }

  if (isFetchingResult || isAnalyzing || (result && result.status !== 'processed')) {
    return (
      <div className="min-h-screen bg-surface px-4 py-10">
        <div className="mx-auto max-w-xl">
          <AnalyzingLoader />
        </div>
      </div>
    )
  }

  if (!result) {
    return (
      <div className="min-h-screen bg-surface px-4 py-10">
        <SectionLoader />
      </div>
    )
  }

  const mapped = buildResultViewModel(result, recordingId)

  return (
    <div className="flex flex-col min-h-screen">
      <WorkbenchResultTopbar
        sessionId={mapped.sessionId}
        recordedAt={mapped.recordedAt}
      />
      <main className="flex-1 p-4 sm:p-6 grid grid-cols-1 lg:grid-cols-[1fr_280px] gap-4 sm:gap-5 items-start max-w-6xl mx-auto w-full">

        {/* ── Left column ── */}
        <div className="flex flex-col gap-4">
          <RecordingPlayer audioUrl={mapped.audioUrl} transcript={mapped.transcript} />
          <SpeechAnalysis words={mapped.words} incorrectWord={mapped.incorrectWord} />
          <DetailedBreakdown words={mapped.detailed} />
        </div>

        {/* ── Right column ── */}
        <div className="flex flex-col gap-4">
          <OverallFluency score={mapped.overallScore} label={mapped.overallLabel} />
          <PersonalizedTips tips={mapped.tips} />
          <ActionButtons />
        </div>

      </main>
    </div>
  )
}
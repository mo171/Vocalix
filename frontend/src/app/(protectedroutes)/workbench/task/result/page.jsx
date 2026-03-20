import WorkbenchResultTopbar from '@/components/workbench/result/WorkbenchResultTopbar'
import RecordingPlayer from '@/components/workbench/result/RecordingPlayer'
import SpeechAnalysis from '@/components/workbench/result/SpeechAnalysis'
import DetailedBreakdown from '@/components/workbench/result/DetailedBreakdown'
import OverallFluency from '@/components/workbench/result/OverallFluency'
import PersonalizedTips from '@/components/workbench/result/PersonalizedTips'
import ActionButtons from '@/components/workbench/result/ActionButtons'

// Mock — replace with real fetch
const mockResult = {
  sessionId: 'VOC-49201',
  recordedAt: '2 mins ago',
  words: [
    { word: 'The', score: 'good' },
    { word: 'weather', score: 'bad' },
    { word: 'is', score: 'good' },
    { word: 'very', score: 'good' },
    { word: 'pleasant', score: 'good' },
    { word: 'today', score: 'good' },
  ],
  incorrectWord: {
    word: 'weather',
    phonemes: '/ð/  /ə/',
    label: 'Incorrect pronunciation',
    tip: 'Focus on the "th" sound. Ensure your tongue makes contact with your upper teeth.',
  },
  detailed: [
    { word: 'The', score: 90 },
    { word: 'pleasant', score: 88 },
  ],
  overallScore: 68,
  overallLabel: "Great effort! You're making solid progress. Keep focusing on clarity.",
  tips: [
    {
      icon: 'person',
      color: '#983772',
      bg: '#fde8f4',
      title: 'Practice "th" sound',
      desc: "The word 'weather' needs sharper dental articulation.",
    },
    {
      icon: 'mic',
      color: '#4a40e0',
      bg: '#e8e7ff',
      title: 'Slow down for clarity',
      desc: 'Your pacing is slightly rushed in the mid-sentence transition.',
    },
  ],
}

export default function WorkbenchResultPage() {
  return (
    <div className="flex flex-col min-h-screen">
      <WorkbenchResultTopbar
        sessionId={mockResult.sessionId}
        recordedAt={mockResult.recordedAt}
      />
      <main className="flex-1 p-4 sm:p-6 grid grid-cols-1 lg:grid-cols-[1fr_280px] gap-4 sm:gap-5 items-start max-w-6xl mx-auto w-full">

        {/* ── Left column ── */}
        <div className="flex flex-col gap-4">
          <RecordingPlayer />
          <SpeechAnalysis words={mockResult.words} incorrectWord={mockResult.incorrectWord} />
          <DetailedBreakdown words={mockResult.detailed} />
        </div>

        {/* ── Right column ── */}
        <div className="flex flex-col gap-4">
          <OverallFluency score={mockResult.overallScore} label={mockResult.overallLabel} />
          <PersonalizedTips tips={mockResult.tips} />
          <ActionButtons />
        </div>

      </main>
    </div>
  )
}
"use client"

import { use, useEffect } from 'react'
import { useSearchParams } from 'next/navigation'
import ReportTopbar from '@/components/report/ReportTopbar'
import ReportDocument from '@/components/report/ReportDocument'
import DashboardSidebar from '@/components/protectroutes/SideBar'
import MobileBottomNav from '@/components/protectroutes/MobileBottomNav'
import { AnalyzingLoader, SectionLoader } from '@/components/shared/Loaders'
import { useSessionReport } from '@/hooks/useSessionReport'

const DEFAULT_DAILY_TASKS = [
  {
    icon: 'shadow',
    color: '#4a40e0',
    bg: '#e8e7ff',
    title: '5-Minute Shadowing',
    desc: 'Repeat after one model sentence and mirror rhythm and intonation.',
  },
  {
    icon: 'journal',
    color: '#545b6d',
    bg: '#edf0ff',
    title: 'Grammar Journal',
    desc: 'Write 3 short statements with corrected tense usage.',
  },
  {
    icon: 'drill',
    color: '#983772',
    bg: '#fde8f4',
    title: 'Pronunciation Drill',
    desc: 'Practice weak sounds from your report for 5 minutes.',
  },
]

function formatDate(value) {
  if (!value) return 'Today'
  return new Date(value).toLocaleDateString()
}

function mapReport(raw, sessionId) {
  const improvementPlan = raw?.improvement_plan || {}
  const weakest = raw?.weakest_dimension

  const dailyTasks = Array.isArray(improvementPlan.daily_tasks)
    ? improvementPlan.daily_tasks.map((task, index) => ({
        icon: index % 3 === 0 ? 'shadow' : index % 3 === 1 ? 'journal' : 'drill',
        color: index % 3 === 0 ? '#4a40e0' : index % 3 === 1 ? '#545b6d' : '#983772',
        bg: index % 3 === 0 ? '#e8e7ff' : index % 3 === 1 ? '#edf0ff' : '#fde8f4',
        title: task.title || `Daily Task ${index + 1}`,
        desc: task.description || task || 'Keep practicing today.',
      }))
    : DEFAULT_DAILY_TASKS

  return {
    sessionId,
    date: formatDate(raw?.created_at),
    duration: raw?.duration || 'Session summary',
    tutor: 'English Tutor',
    overview: `${raw?.summary || raw?.agent_feedback || 'Your report is ready.'}${
      weakest ? ` <br/><br/><strong>Focus Area:</strong> ${weakest}.` : ''
    }`,
    phrases: raw?.improvement_phrases || [],
    vocabulary: (raw?.vocabulary_suggestions || []).map((text) => ({
      commonUsage: text,
      elevatedAlternatives: [],
    })),
    dailyTasks,
  }
}

export default function TutorReportPage({ params }) {
  const { sessionId } = use(params)
  const searchParams = useSearchParams()
  const vapiCallId = searchParams.get('call_id')
  const { report, resolvedSessionId, isLoading, isGenerating, isError, error } = useSessionReport(sessionId, vapiCallId)

  useEffect(() => {
    console.info('[REPORT_UI] page state', {
      sessionId,
      vapiCallId,
      resolvedSessionId,
      isLoading,
      isGenerating,
      isError,
      hasReport: Boolean(report),
      error: error?.message,
    })
  }, [sessionId, vapiCallId, resolvedSessionId, isLoading, isGenerating, isError, report, error])

  if (isGenerating) {
    return (
      <div className="min-h-screen bg-surface px-4 py-10">
        <div className="mx-auto max-w-xl">
          <AnalyzingLoader />
          <p className="mt-3 text-center text-sm text-[#545b6d]">Generating your report...</p>
        </div>
      </div>
    )
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-surface px-4 py-10">
        <SectionLoader />
      </div>
    )
  }

  if (isError) {
    return (
      <div className="min-h-screen bg-surface px-4 py-10">
        <div className="mx-auto max-w-2xl rounded-2xl border border-red-200 bg-white p-6 text-sm text-red-600">
          Failed to load session report: {error?.message || 'Unknown error'}
        </div>
      </div>
    )
  }

  const mappedReport = mapReport(report, sessionId)

  return (
    <div className="flex min-h-screen" style={{ background: '#f5f6ff' }}>
      <DashboardSidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <ReportTopbar />
        <main className="flex-1 overflow-y-auto px-4 py-4 pb-28 sm:px-6 sm:py-6 sm:pb-28 lg:pb-6">
          <div className="animate-in fade-in slide-in-from-bottom-1 duration-500">
            <ReportDocument report={mappedReport} />
          </div>
        </main>
      </div>
      <MobileBottomNav />
    </div>
  )
}
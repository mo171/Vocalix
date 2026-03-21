"use client"

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import DashboardTopbar from '@/components/dashboard/DashboardTopbar'
import GreetingSection from '@/components/dashboard/GreetingSection'
import UpcomingSession from '@/components/dashboard/UpcomingSession'
import LearningJourney from '@/components/dashboard/LearningJourney'
import RecentHistory from '@/components/dashboard/RecentHistory'
import TodaysTasks from '@/components/dashboard/TodaysTasks'
import PerformanceChart from '@/components/dashboard/PerformanceChart'
import ScoreSummary from '@/components/dashboard/ScoreSummary'
import { PageLoader, SkeletonCard } from '@/components/shared/Loaders'
import { useDashboard } from '@/hooks/useDashboard'
import { useRealtimeDashboard } from '@/hooks/useRealtimeDashboard'
import { useTasks } from '@/hooks/useTasks'
import { useUser } from '@/hooks/useUser'

export default function DashboardPage() {
  const router = useRouter()
  const { user, loading: userLoading, synced } = useUser()
  const { data, isLoading, isError, error } = useDashboard()
  const { completeTask, completing, xpReward } = useTasks()
  const [completingTaskId, setCompletingTaskId] = useState(null)

  useRealtimeDashboard()

  const handleCompleteTask = async (taskId) => {
    if (!taskId) return
    setCompletingTaskId(taskId)
    try {
      await completeTask(taskId)
    } finally {
      setCompletingTaskId(null)
    }
  }

  if (userLoading || !synced) {
    return <PageLoader />
  }

  if (isError) {
    return (
      <main className="p-6">
        <div className="rounded-2xl border border-red-200 bg-white p-5 text-sm text-red-600">
          Failed to load dashboard: {error?.message || 'Unknown error'}
        </div>
      </main>
    )
  }

  const dashboardUser = data?.user || {}
  const profile = data?.profile || {}
  const tasks = data?.tasks || []
  const recentSessions = data?.recent_sessions || []
  const weeklyPerformance = data?.weekly_performance || []

  return (
    <>
      <DashboardTopbar />
      <main className="flex-1 overflow-y-auto p-4 pb-24 sm:p-5 sm:pb-24 lg:p-6 lg:pb-6">
        <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-[1fr_280px]">

          {/* ── Left column ── */}
          <div className="min-w-0 space-y-6 animate-in fade-in slide-in-from-bottom-1 duration-500">
            {isLoading ? <SkeletonCard /> : (
              <GreetingSection
                fullName={dashboardUser.full_name || user?.email?.split('@')[0] || 'Learner'}
                proficiencyLevel={dashboardUser.proficiency_level || 'Developing Fluency'}
              />
            )}
            {isLoading ? <SkeletonCard /> : <UpcomingSession />}
            {isLoading ? <SkeletonCard /> : <LearningJourney totalSessions={profile.total_sessions || 0} />}
            {isLoading ? <SkeletonCard /> : (
              <RecentHistory
                sessions={recentSessions}
                onViewSession={(sessionId) => router.push(`/tutor/report/${sessionId}`)}
              />
            )}
            {isLoading ? <SkeletonCard /> : (
              <TodaysTasks
                tasks={tasks}
                onCompleteTask={handleCompleteTask}
                completingTaskId={completing ? completingTaskId : null}
                xpReward={xpReward}
              />
            )}
          </div>

          {/* ── Right column ── */}
          <div className="flex flex-col gap-5 animate-in fade-in slide-in-from-bottom-2 duration-500 lg:sticky lg:top-5">
            {isLoading ? <SkeletonCard /> : <PerformanceChart weeklyPerformance={weeklyPerformance} />}
            {isLoading ? <SkeletonCard /> : <ScoreSummary profile={profile} />}
          </div>
        </div>
      </main>
    </>
  )
}
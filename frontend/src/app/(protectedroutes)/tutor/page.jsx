"use client"

import { useRouter } from 'next/navigation'
import { useMutation } from '@tanstack/react-query'
import DashboardSidebar from '@/components/protectroutes/SideBar'
import MobileBottomNav from '@/components/protectroutes/MobileBottomNav'
import TutorTopbar from '@/components/tutor/TutorTopbar'
import NextSession from '@/components/tutor/NextSession'
import ImprovementInsights from '@/components/tutor/ImprovementInsights'
import Mentor from '@/components/tutor/Mentor'
import SessionHistory from '@/components/tutor/SessionHistory'
import ExtraPracticeCard from '@/components/tutor/ExtraPracticeCard'
import { useDashboard } from '@/hooks/useDashboard'
import { useUser } from '@/hooks/useUser'

export default function TutorPage() {
  const router = useRouter()
  const { user } = useUser()
  const { data } = useDashboard()

  const startSessionMutation = useMutation({
    mutationFn: async () => {
      if (!user?.id) throw new Error('User is not authenticated')
      return crypto.randomUUID()
    },
    onSuccess: (localSessionId) => {
      router.push(`/tutor/session/${localSessionId}`)
    },
  })

  return (
    <div className="flex min-h-screen" style={{ background: '#f5f6ff' }}>
      <DashboardSidebar />

      <div className="flex-1 flex flex-col min-w-0">
        <TutorTopbar />

        <main className="flex-1 overflow-y-auto p-4 pb-28 sm:p-5 sm:pb-28 lg:p-6 lg:pb-6">
          <div className="flex flex-col gap-5">

            {/* ── Row 1: Next Session + Improvement Insights ── */}
            <div className="grid grid-cols-1 gap-5 xl:grid-cols-[1fr_280px]">
              <NextSession
                onJoinSession={() => startSessionMutation.mutate()}
                joining={startSessionMutation.isPending}
              />
              <ImprovementInsights />
            </div>

            {/* ── Row 2: Meet Aria ── */}
            <Mentor />

            {/* ── Row 3: Session History + Extra Practice ── */}
            <div className="grid grid-cols-1 items-start gap-5 xl:grid-cols-[1fr_220px]">
              <SessionHistory
                sessions={data?.recent_sessions || []}
                onViewReport={(sessionId) => router.push(`/tutor/report/${sessionId}`)}
              />
              <ExtraPracticeCard />
            </div>

          </div>
        </main>
      </div>

      <MobileBottomNav />
    </div>
  )
}
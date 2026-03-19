import DashboardTopbar from '@/components/dashboard/DashboardTopbar'
import GreetingSection from '@/components/dashboard/GreetingSection'
import UpcomingSession from '@/components/dashboard/UpcomingSession'
import LearningJourney from '@/components/dashboard/LearningJourney'
import RecentHistory from '@/components/dashboard/RecentHistory'
import TodaysTasks from '@/components/dashboard/TodaysTasks'
import PerformanceChart from '@/components/dashboard/PerformanceChart'
import ScoreSummary from '@/components/dashboard/ScoreSummary'

export default function DashboardPage() {
  return (
    <>
      <DashboardTopbar />
      <main className="flex-1 overflow-y-auto p-4 pb-24 sm:p-5 sm:pb-24 lg:p-6 lg:pb-6">
        <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-[1fr_280px]">

          {/* ── Left column ── */}
          <div className="min-w-0 space-y-6 animate-in fade-in slide-in-from-bottom-1 duration-500">
            <GreetingSection />
            <UpcomingSession />
            <LearningJourney />
            <RecentHistory />
            <TodaysTasks />
          </div>

          {/* ── Right column ── */}
          <div className="flex flex-col gap-5 animate-in fade-in slide-in-from-bottom-2 duration-500 lg:sticky lg:top-5">
            <PerformanceChart />
            <ScoreSummary />
          </div>
        </div>
      </main>
    </>
  )
}
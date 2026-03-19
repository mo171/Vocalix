import ReportHeader from './ReportHeader'
import OverviewSection from './OverviewSection'
import PhrasesSection from './PhrasesSection'
import VocabularySection from './VocabularySection'
import DailyPlanSection from './DailyPlanSection'
import ReportFooter from './ReportFooter'

export default function ReportDocument({ report }) {
  return (
    <div className="mx-auto w-full max-w-[1040px]">
      {/* Document paper card */}
      <div
        className="overflow-hidden rounded-2xl transition-transform duration-300 hover:-translate-y-0.5"
        style={{
          background: '#ffffff',
          boxShadow: '0 2px 8px 0 rgba(74,64,224,0.06), 0 0 0 1px rgba(166,173,193,0.12)',
        }}
      >
        {/* Inner content with subtle left rule line — notepad feel */}
        <div className="relative">

          {/* Subtle top color band */}
          <div
            className="h-1 w-full"
            style={{ background: 'linear-gradient(90deg, #4a40e0, #6448b2)' }}
          />

          <div className="flex flex-col gap-8 px-5 py-6 sm:px-7 sm:py-7 md:px-10 md:py-8">
            <ReportHeader report={report} />
            <OverviewSection overview={report.overview} />
            <PhrasesSection phrases={report.phrases} />
            <VocabularySection vocabulary={report.vocabulary} />
            <DailyPlanSection tasks={report.dailyTasks} />
          </div>

          <ReportFooter />
        </div>
      </div>
    </div>
  )
}
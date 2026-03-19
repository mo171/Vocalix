
import ReportTopbar from '@/components/report/ReportTopbar'
import ReportDocument from '@/components/report/ReportDocument'
import DashboardSidebar from '@/components/protectroutes/SideBar'
import MobileBottomNav from '@/components/protectroutes/MobileBottomNav'

// Mock data — replace with real fetch by sessionId
const mockReport = {
  sessionId: '001',
  date: 'Oct 24, 2023',
  duration: '12 min',
  tutor: 'English Tutor',
  overview: `In this session, you showed <strong>strong confidence</strong> while expressing your thoughts. However, there were noticeable issues with verb tense consistency and pronunciation of certain sounds such as 'th' and 'v'. Your fluency is improving, but pauses and filler words are still present.`,
  phrases: [
    '"I would like to express my opinion about..."',
    '"In my perspective, this is important because..."',
    '"One key reason for this is..."',
  ],
  vocabulary: [
    {
      commonUsage: 'very good',
      elevatedAlternatives: ['excellent', 'remarkable'],
    },
    {
      commonUsage: 'big',
      elevatedAlternatives: ['significant', 'substantial'],
    },
  ],
  dailyTasks: [
    {
      icon: 'shadow',
      color: '#4a40e0',
      bg: '#e8e7ff',
      title: '5-Minute Shadowing',
      desc: "Repeat after the 'Phrases to Practice' audio clips to improve rhythm and intonation.",
    },
    {
      icon: 'journal',
      color: '#545b6d',
      bg: '#edf0ff',
      title: 'Journal Correction',
      desc: "Write 3 sentences using the word 'substantial' and check for verb tense consistency.",
    },
    {
      icon: 'drill',
      color: '#983772',
      bg: '#fde8f4',
      title: 'Pronunciation Drills',
      desc: "Practice the 'th' sound using the 'Thin Thing' audio workbench exercise.",
    },
  ],
}

export default function TutorReportPage({ params }) {
  return (
    <div className="flex min-h-screen" style={{ background: '#f5f6ff' }}>
      <DashboardSidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <ReportTopbar />
        <main className="flex-1 overflow-y-auto px-4 py-4 pb-28 sm:px-6 sm:py-6 sm:pb-28 lg:pb-6">
          <div className="animate-in fade-in slide-in-from-bottom-1 duration-500">
            <ReportDocument report={mockReport} />
          </div>
        </main>
      </div>
      <MobileBottomNav />
    </div>
  )
}
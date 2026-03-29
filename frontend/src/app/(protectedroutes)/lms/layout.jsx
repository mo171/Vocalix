import DashboardSidebar from '@/components/protectroutes/SideBar'
import MobileBottomNav from '@/components/protectroutes/MobileBottomNav'
import FloatingChatButton from '@/components/dashboard/FloatingChatButton'

export default function LmsLayout({ children }) {
  return (
    <div className="flex min-h-screen" style={{ background: '#f5f6ff' }}>
      <DashboardSidebar />
      <div className="flex min-w-0 flex-1 flex-col overflow-hidden">
        {children}
      </div>
      <MobileBottomNav />
      <FloatingChatButton />
    </div>
  )
}

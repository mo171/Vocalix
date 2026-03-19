import DashboardSidebar from '@/components/protectroutes/SideBar'
import FloatingChatButton from '@/components/dashboard/FloatingChatButton'
import MobileBottomNav from '@/components/protectroutes/MobileBottomNav'

export default function DashboardLayout({ children }) {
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
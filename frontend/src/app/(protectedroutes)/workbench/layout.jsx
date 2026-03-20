
import DashboardSidebar from '@/components/protectroutes/SideBar'
import MobileBottomNav from '@/components/protectroutes/MobileBottomNav'

export default function WorkbenchLayout({ children }) {
  return (
    <div className="flex min-h-screen" style={{ background: '#f5f6ff' }}>
      <DashboardSidebar />
      <div className="flex-1 flex flex-col min-w-0 pb-24 md:pb-0">
        {children}
      </div>
      <MobileBottomNav />
    </div>
  )
}
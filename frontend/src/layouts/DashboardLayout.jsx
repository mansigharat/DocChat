import { Menu, MessageSquare, BookOpen } from 'lucide-react';
import Sidebar from '../components/Sidebar';

export default function DashboardLayout({
  activeNav,
  onSelectNav,
  user,
  onLogout,
  isSidebarOpen,
  onOpenSidebar,
  onCloseSidebar,
  mobileTab,
  onChangeMobileTab,
  middlePanel,
  rightPanel,
}) {
  return (
    <div className="docchat-ambient-glow h-screen w-screen overflow-hidden flex flex-col lg:flex-row">
      {/* Left Panel: Sidebar */}
      <Sidebar
        activeNav={activeNav}
        onSelectNav={onSelectNav}
        user={user}
        onLogout={onLogout}
        isOpen={isSidebarOpen}
        onClose={onCloseSidebar}
      />

      {/* Main Content Area */}
      <div className="relative z-10 flex flex-1 flex-col min-w-0 h-full overflow-hidden">
        {/* Mobile / Tablet Top Header */}
        <header className="flex items-center justify-between border-b border-[#DDE2DC] bg-white px-4 py-2.5 lg:hidden">
          <button
            type="button"
            onClick={onOpenSidebar}
            aria-label="Open navigation menu"
            className="rounded-lg p-2 text-[#172326] hover:bg-[#FCEFC7] focus:outline-none focus:ring-2 focus:ring-[#14343B]/25"
          >
            <Menu className="h-5 w-5" />
          </button>

          {/* Mobile View Switcher */}
          <div className="flex items-center rounded-xl border border-[#DDE2DC] bg-[#F5F6F2] p-0.5">
            <button
              type="button"
              onClick={() => onChangeMobileTab('documents')}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                mobileTab === 'documents'
                  ? 'bg-[#F2B21B] text-[#172326] shadow-2xs'
                  : 'text-[#53666A] hover:text-[#172326]'
              }`}
            >
              <BookOpen className="h-3.5 w-3.5" />
              <span>Knowledge Base</span>
            </button>
            <button
              type="button"
              onClick={() => onChangeMobileTab('chat')}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                mobileTab === 'chat'
                  ? 'bg-[#F2B21B] text-[#172326] shadow-2xs'
                  : 'text-[#53666A] hover:text-[#172326]'
              }`}
            >
              <MessageSquare className="h-3.5 w-3.5" />
              <span>AI Assistant</span>
            </button>
          </div>

          <div className="w-9" aria-hidden="true" />
        </header>

        {/* Two-Column Workspace (Middle + Right) */}
        <main className="flex flex-1 min-h-0 gap-4 p-3 sm:p-4 lg:p-5 overflow-hidden">
          {/* Middle Panel: Knowledge Base / Documents / Settings */}
          <div
            className={`flex-col min-h-0 min-w-0 lg:flex lg:w-[46%] xl:w-[44%] ${
              mobileTab === 'documents' ? 'flex w-full' : 'hidden'
            }`}
          >
            {middlePanel}
          </div>

          {/* Right Panel: AI Assistant */}
          <div
            className={`flex-col min-h-0 min-w-0 lg:flex lg:flex-1 ${
              mobileTab === 'chat' ? 'flex w-full' : 'hidden'
            }`}
          >
            {rightPanel}
          </div>
        </main>
      </div>
    </div>
  );
}

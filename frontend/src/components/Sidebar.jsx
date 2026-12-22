import {
  BookOpen,
  FileText,
  FolderOpen,
  Home,
  LogOut,
  Settings,
  X,
} from 'lucide-react';

const NAV_ITEMS = [
  { id: 'dashboard', label: 'Dashboard', icon: Home },
  { id: 'knowledge-base', label: 'Knowledge Base', icon: BookOpen },
  { id: 'documents', label: 'My Documents', icon: FolderOpen },
  { id: 'settings', label: 'Settings', icon: Settings },
];

export default function Sidebar({
  activeNav,
  onSelectNav,
  user,
  onLogout,
  isOpen,
  onClose,
}) {
  const initial = (user?.username?.[0] || 'U').toUpperCase();

  return (
    <>
      {/* Mobile backdrop */}
      {isOpen ? (
        <div
          className="fixed inset-0 z-30 bg-[#172326]/35 backdrop-blur-[1px] lg:hidden"
          onClick={onClose}
          aria-hidden="true"
        />
      ) : null}

      <aside
        aria-label="Primary navigation"
        className={`fixed inset-y-0 left-0 z-40 flex w-60 shrink-0 flex-col border-r border-[#14343B] bg-[#14343B] text-white transition-transform duration-200 ease-out lg:static lg:translate-x-0 ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        {/* Brand Logo */}
        <div className="flex h-16 items-center justify-between border-b border-white/12 px-5">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-[#F2B21B] text-[#172326] shadow-xs">
              <FileText className="h-4 w-4" />
            </div>
            <div>
              <span className="text-[15px] font-semibold tracking-tight text-white">
                DocChat
              </span>
              <span className="ml-1.5 rounded-md bg-[#FCEFC7] px-1.5 py-0.5 text-[10px] font-semibold text-[#172326]">
                RAG
              </span>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            aria-label="Close navigation menu"
            className="rounded-lg p-1.5 text-white hover:bg-white/12 focus:outline-none focus:ring-2 focus:ring-[#F2B21B] lg:hidden"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* User Profile Card */}
        <div className="px-3.5 pt-4 pb-2">
          <div className="flex items-center gap-3 rounded-xl border border-white/15 bg-white/8 px-3 py-2.5">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[#FCEFC7] text-xs font-semibold text-[#172326]">
              {initial}
            </div>
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-medium text-white">
                {user?.username || 'Workspace User'}
              </p>
              <p className="truncate text-xs text-white/75">
                {user?.email || 'Personal Knowledge Base'}
              </p>
            </div>
          </div>
        </div>

        {/* Navigation Links */}
        <nav className="flex-1 space-y-1 px-3 py-3">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = activeNav === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => {
                  onSelectNav(item.id);
                  onClose?.();
                }}
                aria-current={isActive ? 'page' : undefined}
                className={`flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition cursor-pointer focus:outline-none focus:ring-2 focus:ring-[#F2B21B] ${
                  isActive
                    ? 'bg-[#F2B21B] text-[#172326]'
                    : 'text-white hover:bg-white/12'
                }`}
              >
                <Icon
                  className={`h-4 w-4 shrink-0 ${
                    isActive ? 'text-[#172326]' : 'text-white'
                  }`}
                />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        {/* Logout Footer */}
        <div className="border-t border-white/12 p-3">
          <button
            type="button"
            onClick={onLogout}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-white hover:bg-white/12 focus:outline-none focus:ring-2 focus:ring-[#F2B21B] transition cursor-pointer"
          >
            <LogOut className="h-4 w-4 shrink-0 text-white" />
            <span>Logout</span>
          </button>
        </div>
      </aside>
    </>
  );
}

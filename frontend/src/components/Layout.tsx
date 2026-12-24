import type { ReactNode } from 'react'
import {
  Activity,
  Bot,
  Download,
  FileText,
  FlaskConical,
  GitCommit,
  History,
  LayoutDashboard,
  List,
  MessageSquare,
  Mic,
  Network,
  Plug,
  Rocket,
  Settings,
  Shield,
  type LucideIcon,
} from 'lucide-react'

const navigation: Array<{ id: string; label: string; icon: LucideIcon }> = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'agents', label: 'Agent Control', icon: Bot },
  { id: 'tasks', label: 'Task Manager', icon: List },
  { id: 'providers', label: 'Provider Manager', icon: Plug },
  { id: 'quota', label: 'Quota Monitor', icon: Activity },
  { id: 'approvals', label: 'Human Intervention', icon: MessageSquare },
  { id: 'architecture', label: 'Project Architecture', icon: Network },
  { id: 'activity', label: 'Code Activity', icon: GitCommit },
  { id: 'tests', label: 'Test Center', icon: FlaskConical },
  { id: 'security', label: 'Security Center', icon: Shield },
  { id: 'deployment', label: 'Deployment Center', icon: Rocket },
  { id: 'reports', label: 'Reports', icon: FileText },
  { id: 'versions', label: 'Version History', icon: History },
  { id: 'tts', label: 'TTS Studio', icon: Mic },
  { id: 'downloads', label: 'Downloads', icon: Download },
  { id: 'settings', label: 'Settings', icon: Settings },
]

interface LayoutProps {
  active: string
  onNavigate: (id: string) => void
  children: ReactNode
}

export function Layout({ active, onNavigate, children }: LayoutProps) {
  return (
    <div className="min-h-screen lg:flex">
      <aside className="bg-slate-950 text-white lg:min-h-screen lg:w-72 lg:shrink-0">
        <div className="p-6">
          <p className="text-xs font-semibold uppercase tracking-widest text-cyan-300">Autonomous factory</p>
          <h1 className="mt-2 text-2xl font-bold">TELUGUVOICE-X</h1>
          <p className="mt-1 text-sm text-slate-400">Control center</p>
        </div>
        <nav className="flex gap-1 overflow-x-auto px-3 pb-4 lg:block lg:space-y-1 lg:overflow-visible">
          {navigation.map(item => {
            const Icon = item.icon
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onNavigate(item.id)}
                className={`flex shrink-0 items-center gap-3 rounded-lg px-3 py-2 text-left text-sm lg:w-full ${
                  active === item.id ? 'bg-cyan-500 text-slate-950' : 'text-slate-300 hover:bg-slate-800'
                }`}
              >
                <Icon size={17} />
                {item.label}
              </button>
            )
          })}
        </nav>
        <div className="m-6 rounded-xl border border-emerald-800 bg-emerald-950 p-4">
          <p className="text-sm font-semibold text-emerald-300">ZERO-BILLING ENFORCED</p>
          <p className="mt-1 text-xs text-emerald-200">Paid fallback and automatic purchases are blocked in code.</p>
        </div>
      </aside>
      <main className="min-w-0 flex-1 p-6 lg:p-10">{children}</main>
    </div>
  )
}

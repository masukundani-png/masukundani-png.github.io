import { useState } from 'react'
import { NavLink, Route, Routes, useLocation } from 'react-router-dom'
import {
  Users, LayoutDashboard, CalendarDays, Clock3, FolderLock, BriefcaseBusiness,
  ChartNoAxesCombined, Settings, Menu, Bell, Search, Building2, ShieldCheck
} from 'lucide-react'
import { isSupabaseConfigured } from './lib/supabase'

const navigation = [
  { label: 'Dashboard', path: '/', icon: LayoutDashboard },
  { label: 'Employees', path: '/employees', icon: Users },
  { label: 'Leave management', path: '/leave', icon: CalendarDays },
  { label: 'Attendance', path: '/attendance', icon: Clock3 },
  { label: 'Documents', path: '/documents', icon: FolderLock },
  { label: 'Recruitment', path: '/recruitment', icon: BriefcaseBusiness },
  { label: 'Performance', path: '/performance', icon: ChartNoAxesCombined },
  { label: 'Reports', path: '/reports', icon: ChartNoAxesCombined },
  { label: 'Settings', path: '/settings', icon: Settings },
]

function Placeholder({ title, description }: { title: string; description: string }) {
  return <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
    <div className="mb-3 inline-flex rounded-xl bg-sky-50 p-3 text-sky-700"><Building2 size={24}/></div>
    <h2 className="text-xl font-semibold text-slate-900">{title}</h2>
    <p className="mt-2 max-w-xl text-sm leading-6 text-slate-500">{description}</p>
    <p className="mt-5 rounded-lg bg-slate-50 p-3 text-xs text-slate-500">Module foundation is present. Follow docs/CLAUDE_CODE_MASTER_BRIEF.md to implement the complete database-backed workflow.</p>
  </div>
}

function Dashboard() {
  const metrics = [
    ['Employees', '—', 'Active employee records'],
    ['On leave today', '—', 'Based on approved leave'],
    ['Pending approvals', '—', 'Requests awaiting action'],
    ['Departments', '—', 'Organisation structure'],
  ]
  return <>
    <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
      <div><p className="mb-2 text-sm text-slate-500">People operations</p><h1 className="text-3xl font-semibold tracking-tight text-slate-900">Dashboard</h1><p className="mt-2 text-sm text-slate-500">A clear view of your organisation's workforce.</p></div>
      <button className="rounded-lg bg-navy px-4 py-2.5 text-sm font-medium text-white hover:bg-slate-700">+ Add employee</button>
    </div>
    {!isSupabaseConfigured && <div className="mb-6 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900"><strong>Supabase is not connected.</strong> Add your project URL and anon key to .env.local. Metrics are intentionally blank until connected to live data.</div>}
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {metrics.map(([label, value, note]) => <div key={label} className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"><p className="text-sm text-slate-500">{label}</p><p className="mt-4 text-3xl font-semibold text-slate-900">{value}</p><p className="mt-1 text-xs text-slate-500">{note}</p></div>)}
    </div>
    <div className="mt-6 grid gap-6 xl:grid-cols-[1.4fr_1fr]">
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"><h2 className="font-semibold">Workforce activity</h2><div className="mt-5 grid min-h-48 place-items-center rounded-lg border border-dashed border-slate-200 p-6 text-center"><div><ChartNoAxesCombined className="mx-auto mb-3 text-slate-400" size={30}/><p className="font-medium text-slate-700">No live activity yet</p><p className="mt-1 text-sm text-slate-500">Connect the database and implement reporting queries to display activity.</p></div></div></div>
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"><h2 className="font-semibold">Platform foundations</h2><div className="mt-4 space-y-3 text-sm"><div className="flex items-center gap-2"><ShieldCheck className="text-emerald-600" size={17}/> Tenant-aware database model</div><div className="flex items-center gap-2"><ShieldCheck className="text-emerald-600" size={17}/> South African locale defaults</div><div className="flex items-center gap-2"><ShieldCheck className="text-emerald-600" size={17}/> Module implementation plan</div><div className="flex items-center gap-2"><ShieldCheck className="text-emerald-600" size={17}/> Security review checklist</div></div></div>
    </div>
  </>
}

export default function App() {
  const [mobileOpen, setMobileOpen] = useState(false)
  const location = useLocation()
  const current = navigation.find(n => n.path === location.pathname)?.label ?? 'PeopleHub'
  const descriptions: Record<string,string> = {
    Employees: 'Employee directory, personal and employment profiles, contracts, reporting lines and employment history.',
    'Leave management': 'Configurable leave policies, employee balances, leave applications, approvals and leave calendar.',
    Attendance: 'Clock-in and clock-out, timesheets, manager verification and attendance summaries.',
    Documents: 'Secure employee document records, contract files, expiry dates and access controls.',
    Recruitment: 'Vacancies, candidate records, CVs, interview stages and hiring decisions.',
    Performance: 'Performance cycles, objectives, self-assessments, manager feedback and review history.',
    Reports: 'Headcount, leave utilisation, attendance, recruitment and workforce reporting.',
    Settings: 'Organisation profile, users, roles, permissions, leave policies and subscription settings.',
  }
  return <div className="min-h-screen bg-slate-50 md:flex">
    <aside className={`${mobileOpen ? 'block' : 'hidden'} fixed inset-y-0 left-0 z-30 w-64 bg-navy p-5 text-white md:static md:block`}>
      <div className="mb-10 flex items-center gap-3"><div className="grid h-10 w-10 place-items-center rounded-xl bg-sky-500 font-bold">P</div><div><div className="font-semibold tracking-wide">PeopleHub</div><div className="text-xs text-slate-400">HR platform</div></div></div>
      <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">Workspace</p>
      <nav className="space-y-1">{navigation.map(({label,path,icon:Icon}) => <NavLink key={path} to={path} onClick={() => setMobileOpen(false)} className={({isActive}) => `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition ${isActive ? 'bg-sky-500/20 text-sky-300' : 'text-slate-300 hover:bg-white/5 hover:text-white'}`}><Icon size={18}/>{label}</NavLink>)}</nav>
      <div className="absolute bottom-5 left-5 right-5 rounded-xl border border-white/10 bg-white/5 p-3 text-xs text-slate-400"><div className="mb-1 font-medium text-white">South Africa</div>ZA · ZAR · Africa/Johannesburg</div>
    </aside>
    <main className="min-w-0 flex-1">
      <header className="flex h-16 items-center justify-between border-b border-slate-200 bg-white px-5 md:px-8">
        <div className="flex items-center gap-3"><button className="md:hidden" onClick={() => setMobileOpen(!mobileOpen)} aria-label="Toggle navigation"><Menu/></button><span className="text-sm text-slate-500">Workspace / <strong className="text-slate-800">{current}</strong></span></div>
        <div className="flex items-center gap-4"><button aria-label="Search" className="text-slate-500"><Search size={19}/></button><button aria-label="Notifications" className="text-slate-500"><Bell size={19}/></button><div className="grid h-9 w-9 place-items-center rounded-full bg-slate-200 text-sm font-semibold text-slate-700">HR</div></div>
      </header>
      <div className="mx-auto max-w-7xl p-5 md:p-8">
        <Routes>
          <Route path="/" element={<Dashboard/>}/>
          {navigation.filter(n => n.path !== '/').map(n => <Route key={n.path} path={n.path} element={<><div className="mb-7"><p className="mb-2 text-sm text-slate-500">PeopleHub workspace</p><h1 className="text-3xl font-semibold tracking-tight text-slate-900">{n.label}</h1></div><Placeholder title={`${n.label} module`} description={descriptions[n.label]}/></>}/>)}
        </Routes>
        <p className="mt-10 text-center text-xs text-slate-400">PeopleHub HR · Advanced developer starter · Not production-certified</p>
      </div>
    </main>
  </div>
}

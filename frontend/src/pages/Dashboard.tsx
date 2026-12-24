import { useEffect, useState, type FormEvent, type ReactNode } from 'react'
import { StatCard } from '../components/StatCard'
import { StatusBadge } from '../components/StatusBadge'
import type { AgentInfo, Approval, Commit, Downloads, Overview, ProviderStatus, Settings, Task } from '../types'

type Data = Record<string, any>

interface DashboardProps {
  active: string
  data: Data
  onCreateTask: (input: { task_id: string; agent_role: string; objective: string }) => Promise<void>
  onRetryTask: (taskId: string) => Promise<void>
  onCancelTask: (taskId: string) => Promise<void>
  onDecideApproval: (approvalId: string, decision: 'approved' | 'rejected') => Promise<void>
  onSaveSettings: (settings: Settings) => Promise<void>
  onSynthesize: (form: FormData) => Promise<Blob>
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <h2 className="text-lg font-semibold text-slate-950">{title}</h2>
      <div className="mt-4">{children}</div>
    </section>
  )
}

function Empty({ children }: { children: ReactNode }) {
  return <p className="rounded-xl bg-slate-50 p-4 text-sm text-slate-500">{children}</p>
}

function ProviderTable({ providers }: { providers: ProviderStatus[] }) {
  if (!providers.length) return <Empty>No providers registered.</Empty>
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="text-xs uppercase text-slate-400">
          <tr><th className="pb-2">Provider</th><th className="pb-2">Eligibility</th><th className="pb-2">Model</th><th className="pb-2">Usage</th><th className="pb-2">Limit</th></tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {providers.map(provider => (
            <tr key={provider.name}>
              <td className="py-3 font-medium">{provider.name}</td>
              <td className="py-3">{provider.free_eligible && provider.enabled ? 'Verified free' : 'Disabled'}</td>
              <td className="py-3">{provider.model || 'Not selected'}</td>
              <td className="py-3">{provider.quota.used}</td>
              <td className="py-3">{provider.quota.limit}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function CommitList({ commits }: { commits: Commit[] }) {
  if (!commits.length) return <Empty>No GitHub activity is available through the current connection.</Empty>
  return (
    <ul className="space-y-3">
      {commits.map(commit => (
        <li key={commit.sha} className="rounded-xl bg-slate-50 p-4">
          <p className="font-mono text-xs text-cyan-700">{commit.sha.slice(0, 10)}</p>
          <p className="mt-1 text-sm font-medium">{commit.commit.message.split('\n')[0]}</p>
          <p className="mt-1 text-xs text-slate-500">{commit.commit.author.name} · {commit.commit.author.date}</p>
        </li>
      ))}
    </ul>
  )
}

function OverviewPage({ overview }: { overview: Overview }) {
  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Total tasks" value={overview.total_tasks} />
        <StatCard label="Completion" value={`${overview.completion_percentage}%`} detail="Calculated from actual task states" />
        <StatCard label="Active agents" value={overview.active_agents} />
        <StatCard label="Pending approvals" value={overview.pending_approvals} />
      </div>
      <Section title="Provider health"><ProviderTable providers={overview.providers} /></Section>
    </div>
  )
}

function TasksPage({ tasks, onCreateTask, onRetryTask, onCancelTask }: { tasks: Task[]; onCreateTask: DashboardProps['onCreateTask']; onRetryTask: DashboardProps['onRetryTask']; onCancelTask: DashboardProps['onCancelTask'] }) {
  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const formElement = event.currentTarget
    const form = new FormData(formElement)
    await onCreateTask({ task_id: String(form.get('task_id')), agent_role: String(form.get('agent_role')), objective: String(form.get('objective')) })
    formElement.reset()
  }
  return (
    <div className="space-y-6">
      <Section title="Create task">
        <form onSubmit={submit} className="grid gap-3 md:grid-cols-3">
          <input name="task_id" required placeholder="task-id" className="rounded-lg border border-slate-300 p-2" />
          <select name="agent_role" className="rounded-lg border border-slate-300 p-2">
            {['architect', 'research', 'backend', 'frontend', 'tts', 'audio', 'qa', 'security', 'documentation', 'reviewer'].map(role => <option key={role}>{role}</option>)}
          </select>
          <input name="objective" required placeholder="Objective" className="rounded-lg border border-slate-300 p-2" />
          <button className="rounded-lg bg-slate-950 px-4 py-2 font-medium text-white md:col-span-3">Create task</button>
        </form>
      </Section>
      <Section title="Tasks">
        {tasks.length ? <ul className="space-y-3">{tasks.map(task => (
          <li key={task.task_id} className="rounded-xl border border-slate-200 p-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div><p className="font-mono text-sm font-semibold">{task.task_id}</p><p className="text-sm text-slate-600">{task.objective}</p></div>
              <StatusBadge status={task.status} />
            </div>
            <div className="mt-3 flex gap-2">
              <button type="button" onClick={() => onRetryTask(task.task_id)} className="rounded-lg bg-slate-100 px-3 py-1 text-xs font-medium">Retry</button>
              <button type="button" onClick={() => onCancelTask(task.task_id)} className="rounded-lg bg-red-50 px-3 py-1 text-xs font-medium text-red-700">Cancel</button>
            </div>
          </li>
        ))}</ul> : <Empty>No tasks have been created.</Empty>}
      </Section>
    </div>
  )
}

function ApprovalsPage({ approvals, onDecideApproval }: { approvals: Approval[]; onDecideApproval: DashboardProps['onDecideApproval'] }) {
  if (!approvals.length) return <Empty>No pending human decisions.</Empty>
  return <div className="space-y-4">{approvals.map(approval => (
    <article key={approval.approval_id} className="rounded-2xl border border-purple-200 bg-white p-5">
      <p className="font-mono text-xs text-slate-400">{approval.task_id}</p>
      <h3 className="mt-2 text-lg font-semibold">{approval.question}</h3>
      <p className="mt-2 text-sm text-slate-600">{approval.reason}</p>
      <p className="mt-2 text-sm"><strong>Recommendation:</strong> {approval.recommendation}</p>
      <p className="mt-1 text-sm"><strong>Safe default:</strong> {approval.default_safe_action}</p>
      <div className="mt-4 flex gap-2">
        <button type="button" onClick={() => onDecideApproval(approval.approval_id, 'approved')} className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white">Approve</button>
        <button type="button" onClick={() => onDecideApproval(approval.approval_id, 'rejected')} className="rounded-lg bg-red-600 px-4 py-2 text-sm font-medium text-white">Reject</button>
      </div>
    </article>
  ))}</div>
}

function SettingsPage({ settings, onSaveSettings }: { settings: Settings; onSaveSettings: DashboardProps['onSaveSettings'] }) {
  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    await onSaveSettings({
      max_concurrent_workers: Number(form.get('max_concurrent_workers')),
      max_retries: Number(form.get('max_retries')),
      request_throttling_ms: Number(form.get('request_throttling_ms')),
      require_approval: form.get('require_approval') === 'true',
    })
  }
  return (
    <Section title="Runtime settings">
      <form key={JSON.stringify(settings)} onSubmit={submit} className="grid max-w-xl gap-4">
        <label className="text-sm font-medium">Maximum concurrent workers<input name="max_concurrent_workers" type="number" min="1" max="8" defaultValue={settings.max_concurrent_workers} className="mt-1 w-full rounded-lg border border-slate-300 p-2" /></label>
        <label className="text-sm font-medium">Maximum retries<input name="max_retries" type="number" min="1" max="10" defaultValue={settings.max_retries} className="mt-1 w-full rounded-lg border border-slate-300 p-2" /></label>
        <label className="text-sm font-medium">Request throttling (ms)<input name="request_throttling_ms" type="number" min="0" defaultValue={settings.request_throttling_ms} className="mt-1 w-full rounded-lg border border-slate-300 p-2" /></label>
        <label className="flex items-center gap-2 text-sm font-medium"><input name="require_approval" type="checkbox" value="true" defaultChecked={settings.require_approval} /> Require approval for high-risk decisions</label>
        <button className="rounded-lg bg-slate-950 px-4 py-2 font-medium text-white">Save settings</button>
      </form>
      <p className="mt-4 text-xs text-slate-500">Zero-billing flags are not editable through this form.</p>
    </Section>
  )
}

function TtsPage({ adapters, onSynthesize }: { adapters: Array<Record<string, unknown>>; onSynthesize: DashboardProps['onSynthesize'] }) {
  const [audioUrl, setAudioUrl] = useState('')
  const [error, setError] = useState('')
  const [selectedName, setSelectedName] = useState('')
  useEffect(() => () => { if (audioUrl) URL.revokeObjectURL(audioUrl) }, [audioUrl])
  useEffect(() => {
    if (adapters.length && !adapters.some(adapter => adapter.name === selectedName)) {
      setSelectedName(String(adapters[0].name))
    }
  }, [adapters, selectedName])
  const selected = adapters.find(adapter => adapter.name === selectedName)
  const requiresReference = selected ? selected.requires_reference_audio !== false : true
  const voices = Array.isArray(selected?.voices) ? selected.voices as string[] : []
  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError('')
    try {
      const blob = await onSynthesize(new FormData(event.currentTarget))
      setAudioUrl(URL.createObjectURL(blob))
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Synthesis failed')
    }
  }
  return (
    <div className="space-y-6">
      <Section title="Registered adapters">
        {adapters.length ? <pre className="overflow-auto rounded-xl bg-slate-950 p-4 text-xs text-emerald-300">{JSON.stringify(adapters, null, 2)}</pre> : <Empty>No verified Telugu model is registered. Synthesis will return 503 until one is approved and tested.</Empty>}
      </Section>
      <Section title="Telugu synthesis">
        <form onSubmit={submit} className="grid max-w-2xl gap-4">
          <label className="text-sm font-medium">Adapter name
            <select name="adapter_name" value={selectedName} onChange={event => setSelectedName(event.target.value)} required disabled={!adapters.length} className="mt-1 w-full rounded-lg border border-slate-300 p-2">
              {adapters.map(adapter => <option key={String(adapter.name)} value={String(adapter.name)}>{String(adapter.name)}</option>)}
            </select>
          </label>
          <label className="text-sm font-medium">Telugu text<textarea name="text" required rows={4} placeholder="తెలుగు వచనం" className="mt-1 w-full rounded-lg border border-slate-300 p-2" /></label>
          {voices.length > 0 && <div className="grid gap-4 sm:grid-cols-2">
            <label className="text-sm font-medium">Voice<select name="voice" defaultValue={voices[0]} className="mt-1 w-full rounded-lg border border-slate-300 p-2">{voices.map(voice => <option key={voice} value={voice}>{voice}</option>)}</select></label>
            <label className="text-sm font-medium">Speed<input name="speed" type="number" min="0.25" max="4" step="0.05" defaultValue="1.0" className="mt-1 w-full rounded-lg border border-slate-300 p-2" /></label>
          </div>}
          <label className="text-sm font-medium">WAV reference {requiresReference ? '(required)' : '(optional for fixed-voice adapters)'}<input name="audio" type="file" accept=".wav" required={requiresReference} className="mt-1 w-full rounded-lg border border-slate-300 p-2" /></label>
          {requiresReference ? <label className="flex items-center gap-2 text-sm font-medium"><input name="consent" type="checkbox" value="true" required /> I have documented speaker consent</label> : <p className="text-xs text-slate-500">This fixed-voice adapter does not clone a speaker. Disclose that the output is synthetic speech.</p>}
          <button disabled={!adapters.length} className="rounded-lg bg-cyan-600 px-4 py-2 font-medium text-white disabled:opacity-50">Validate and synthesize</button>
        </form>
        {error && <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
        {audioUrl && <div className="mt-4"><audio controls src={audioUrl} className="w-full" /><a href={audioUrl} download="generated.wav" className="mt-2 inline-block text-sm font-medium text-cyan-700">Download generated audio</a></div>}
      </Section>
    </div>
  )
}

export function Dashboard({ active, data, onCreateTask, onRetryTask, onCancelTask, onDecideApproval, onSaveSettings, onSynthesize }: DashboardProps) {
  const overview = data.overview as Overview | undefined
  const tasks = (data.tasks || []) as Task[]
  const agents = (data.agents || []) as AgentInfo[]
  const providers = (data.providers?.providers || []) as ProviderStatus[]
  const approvals = (data.approvals || []) as Approval[]
  const commits = (data.activity || data.versions || []) as Commit[]
  const downloads = (data.downloads || { tag_name: null, assets: [] }) as Downloads
  let content: ReactNode
  switch (active) {
    case 'agents':
      content = <Section title="Logical agent roles">{agents.length ? <div className="grid gap-3 md:grid-cols-2">{agents.map(agent => <article key={agent.role} className="rounded-xl bg-slate-50 p-4"><div className="flex justify-between"><h3 className="font-semibold capitalize">{agent.role}</h3><StatusBadge status={agent.active_tasks.length ? 'running' : 'pending'} /></div><p className="mt-2 text-sm text-slate-600">Completed tasks: {agent.completed_tasks}</p><p className="mt-1 text-xs text-slate-500">Allowed paths: {agent.allowed_paths.join(', ') || 'read-only'}</p></article>)}</div> : <Empty>Agent roles are not loaded.</Empty>}</Section>
      break
    case 'tasks':
      content = <TasksPage tasks={tasks} onCreateTask={onCreateTask} onRetryTask={onRetryTask} onCancelTask={onCancelTask} />
      break
    case 'providers':
    case 'quota':
      content = <Section title={active === 'providers' ? 'Provider manager' : 'Quota monitor'}><ProviderTable providers={providers} /></Section>
      break
    case 'approvals':
      content = <ApprovalsPage approvals={approvals} onDecideApproval={onDecideApproval} />
      break
    case 'architecture':
      content = <Section title="Project architecture"><p className="text-sm">Repository: <strong>{data.architecture?.repository}</strong></p><p className="mt-2 text-sm">Source of truth: <a className="text-cyan-700 underline" href={data.architecture?.project_book}>{data.architecture?.project_book}</a></p><pre className="mt-4 overflow-auto rounded-xl bg-slate-950 p-4 text-xs text-emerald-300">{JSON.stringify(agents, null, 2)}</pre></Section>
      break
    case 'activity':
    case 'versions':
      content = <Section title={active === 'activity' ? 'Code activity' : 'Version history'}><CommitList commits={commits} /></Section>
      break
    case 'tests':
      content = <Section title="Test center"><pre className="overflow-auto rounded-xl bg-slate-950 p-4 text-xs text-emerald-300">{JSON.stringify(data.tests, null, 2)}</pre></Section>
      break
    case 'security':
      content = <Section title="Security center"><pre className="overflow-auto rounded-xl bg-slate-950 p-4 text-xs text-emerald-300">{JSON.stringify(data.security, null, 2)}</pre></Section>
      break
    case 'deployment':
      content = <Section title="Deployment center"><pre className="overflow-auto rounded-xl bg-slate-950 p-4 text-xs text-emerald-300">{JSON.stringify(data.deployment, null, 2)}</pre><p className="mt-3 text-sm text-slate-500">Managed Mistral deployment is unavailable on the current Free plan.</p></Section>
      break
    case 'reports':
      content = <Section title="Audit reports">{data.reports?.length ? <ul className="space-y-2">{data.reports.map((event: any, index: number) => <li key={index} className="rounded-lg bg-slate-50 p-3 font-mono text-xs">{JSON.stringify(event)}</li>)}</ul> : <Empty>No audit events recorded.</Empty>}</Section>
      break
    case 'tts':
      content = <TtsPage adapters={data.adapters || []} onSynthesize={onSynthesize} />
      break
    case 'downloads':
      content = (
        <Section title="One-click downloads">
          {downloads.tag_name && <p className="text-sm">Latest release: <strong>{downloads.tag_name}</strong></p>}
          {downloads.assets.length ? (
            <ul className="mt-4 space-y-3">
              {downloads.assets.map(asset => (
                <li key={asset.name} className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-slate-50 p-4">
                  <div>
                    <p className="font-mono text-sm font-semibold">{asset.name}</p>
                    <p className="text-xs text-slate-500">{asset.size} bytes</p>
                  </div>
                  <a href={asset.url} download={asset.name} className="rounded-lg bg-cyan-600 px-4 py-2 text-sm font-medium text-white">Download</a>
                </li>
              ))}
            </ul>
          ) : <Empty>No release assets have been published yet.</Empty>}
          <p className="mt-4 text-sm text-slate-500">Extract the ZIP archive, then run <code>python scripts/bootstrap.py</code>.</p>
        </Section>
      )
      break
    case 'settings':
      content = data.settings ? <SettingsPage settings={data.settings} onSaveSettings={onSaveSettings} /> : <Empty>Settings are not loaded.</Empty>
      break
    default:
      content = overview ? <OverviewPage overview={overview} /> : <Empty>Overview is not loaded.</Empty>
  }
  return <div className="mx-auto max-w-7xl space-y-6"><header><p className="text-sm font-medium text-cyan-700">TELUGUVOICE-X</p><h2 className="mt-1 text-3xl font-bold capitalize">{active.replaceAll('_', ' ')}</h2></header>{content}</div>
}

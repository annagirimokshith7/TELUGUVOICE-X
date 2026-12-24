import { useCallback, useEffect, useState } from 'react'
import { Layout } from './components/Layout'
import { Dashboard } from './pages/Dashboard'
import { api } from './services/api'
import type { Settings } from './types'

export default function App() {
  const [active, setActive] = useState('overview')
  const [data, setData] = useState<Record<string, any>>({})
  const [error, setError] = useState('')

  const load = useCallback(async () => {
    setError('')
    try {
      const [overview, tasks, agents, providers, approvals, architecture, security, settings, tests, deployment, reports, activity, versions, workflows, adapters, downloads] = await Promise.all([
        api.overview(),
        api.tasks(),
        api.agents(),
        api.providers(),
        api.approvals(),
        api.architecture(),
        api.security(),
        api.settings(),
        api.tests(),
        api.deployment(),
        api.reports(),
        api.activity().catch(() => []),
        api.versions().catch(() => []),
        api.workflows().catch(() => []),
        api.adapters(),
        api.downloads().catch(() => ({ tag_name: null, assets: [] })),
      ])
      setData({ overview, tasks, agents, providers, approvals, architecture, security, settings, tests, deployment, reports, activity, versions, workflows, adapters, downloads })
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Unable to load dashboard data')
    }
  }, [])

  useEffect(() => { void load() }, [load])

  const run = async (action: () => Promise<unknown>) => {
    setError('')
    try {
      await action()
      await load()
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Action failed')
    }
  }

  const synthesize = async (form: FormData) => {
    await api.validateText(String(form.get('text') || ''))
    form.set('consent', String(form.get('consent') === 'true'))
    return api.synthesize(form)
  }

  return (
    <Layout active={active} onNavigate={setActive}>
      {error && <div className="mb-4 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>}
      <Dashboard
        active={active}
        data={data}
        onCreateTask={input => run(() => api.createTask(input))}
        onRetryTask={taskId => run(() => api.retryTask(taskId))}
        onCancelTask={taskId => run(() => api.cancelTask(taskId))}
        onDecideApproval={(approvalId, decision) => run(() => api.decideApproval(approvalId, decision))}
        onSaveSettings={(settings: Settings) => run(() => api.updateSettings(settings))}
        onSynthesize={synthesize}
      />
    </Layout>
  )
}

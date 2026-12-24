import type { AgentInfo, Approval, Commit, Downloads, Overview, ProviderStatus, Settings, Task } from '../types'

const base = import.meta.env.VITE_API_URL || ''

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${base}/api${path}`, init)
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    throw new Error(body?.detail || `Request failed with status ${response.status}`)
  }
  return response.json() as Promise<T>
}

const json = (method: string, body: unknown): RequestInit => ({
  method,
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
})

export const api = {
  overview: () => request<Overview>('/overview'),
  tasks: () => request<Task[]>('/tasks'),
  createTask: (input: { task_id: string; agent_role: string; objective: string }) =>
    request<Task>('/tasks', json('POST', input)),
  retryTask: (taskId: string) => request<Task>(`/tasks/${taskId}/retry`, { method: 'POST' }),
  cancelTask: (taskId: string) => request<Task>(`/tasks/${taskId}/cancel`, { method: 'POST' }),
  agents: () => request<AgentInfo[]>('/agents'),
  providers: () => request<{ zero_billing: boolean; providers: ProviderStatus[] }>('/providers'),
  approvals: () => request<Approval[]>('/approvals'),
  decideApproval: (approvalId: string, decision: 'approved' | 'rejected') =>
    request<Approval>(`/approvals/${approvalId}/decision`, json('POST', { decision })),
  architecture: () => request<{ repository: string; agents: AgentInfo[]; project_book: string }>('/architecture'),
  security: () => request<Record<string, boolean>>('/security'),
  settings: () => request<Settings>('/settings'),
  updateSettings: (settings: Settings) => request<Settings>('/settings', json('PUT', settings)),
  tests: () => request<Record<string, unknown>>('/tests'),
  deployment: () => request<Record<string, unknown>>('/deployment'),
  reports: () => request<Array<Record<string, unknown>>>('/reports'),
  activity: () => request<Commit[]>('/activity'),
  versions: () => request<Commit[]>('/versions'),
  workflows: () => request<Array<Record<string, unknown>>>('/workflows'),
  downloads: () => request<Downloads>('/downloads'),
  validateText: (text: string) => request<{ valid: boolean; normalized: string }>('/tts/text/validate', json('POST', { text })),
  adapters: () => request<Array<Record<string, unknown>>>('/tts/adapters'),
  synthesize: (form: FormData) =>
    fetch(`${base}/api/tts/synthesize`, { method: 'POST', body: form }).then(async response => {
      if (!response.ok) {
        const body = await response.json().catch(() => null)
        throw new Error(body?.detail || `Synthesis failed with status ${response.status}`)
      }
      return response.blob()
    }),
}

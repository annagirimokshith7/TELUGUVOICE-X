export interface Task {
  task_id: string
  agent_role: string
  objective: string
  status: string
  attempts: number
  dependencies: string[]
}

export interface ProviderStatus {
  name: string
  enabled: boolean
  free_eligible: boolean
  model: string
  quota: {
    used: number
    limit: number | string
    cooldown_until: string | null
    last_error: string | null
  }
}

export interface Overview {
  tasks: Record<string, number>
  total_tasks: number
  completion_percentage: number
  active_agents: number
  pending_approvals: number
  providers: ProviderStatus[]
  last_commit_sha: string
}

export interface AgentInfo {
  role: string
  instruction: string
  allowed_paths: string[]
  active_tasks: string[]
  completed_tasks: number
}

export interface Approval {
  approval_id: string
  task_id: string
  question: string
  reason: string
  recommendation: string
  default_safe_action: string
}

export interface Settings {
  max_concurrent_workers: number
  max_retries: number
  request_throttling_ms: number
  require_approval: boolean
}

export interface Commit {
  sha: string
  commit: { message: string; author: { name: string; date: string } }
}

export interface DownloadAsset {
  name: string
  url: string
  size: number
}

export interface Downloads {
  tag_name: string | null
  assets: DownloadAsset[]
}

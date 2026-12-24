interface StatusBadgeProps {
  status: string
}

const styles: Record<string, string> = {
  completed: 'bg-emerald-100 text-emerald-800',
  failed: 'bg-red-100 text-red-800',
  blocked: 'bg-amber-100 text-amber-800',
  running: 'bg-blue-100 text-blue-800',
  pending: 'bg-slate-100 text-slate-700',
  awaiting_approval: 'bg-purple-100 text-purple-800',
}

export function StatusBadge({ status }: StatusBadgeProps) {
  return (
    <span className={`inline-flex rounded-full px-2.5 py-1 text-xs font-semibold ${styles[status] || styles.pending}`}>
      {status.replaceAll('_', ' ')}
    </span>
  )
}

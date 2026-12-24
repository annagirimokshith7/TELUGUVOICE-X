import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { StatusBadge } from './StatusBadge'

describe('StatusBadge', () => {
  it('formats task statuses for display', () => {
    render(<StatusBadge status="awaiting_approval" />)
    expect(screen.getByText('awaiting approval')).toBeInTheDocument()
  })
})

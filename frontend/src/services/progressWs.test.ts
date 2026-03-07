/**
 * FE-U3: WebSocket client — connect to /ws/progress with job_id; parse progress messages and update callback.
 * Frontend currently polls; this test documents the contract for a future WS client: parse job_id, percent, speed, eta, status.
 */
import { describe, it, expect } from 'vitest'

/** Progress message shape we expect from backend WS /ws/progress */
export interface ProgressMessage {
  job_id: string
  percent: number
  speed: number | null
  eta: number | null
  status: string
}

export function parseProgressMessage(data: string): ProgressMessage | null {
  try {
    const o = JSON.parse(data) as Record<string, unknown>
    if (typeof o.job_id !== 'string' || typeof o.percent !== 'number') return null
    return {
      job_id: o.job_id,
      percent: o.percent,
      speed: (o.speed as number) ?? null,
      eta: (o.eta as number) ?? null,
      status: (o.status as string) ?? 'downloading',
    }
  } catch {
    return null
  }
}

describe('parseProgressMessage (WS contract)', () => {
  it('parses valid progress message', () => {
    const msg = parseProgressMessage(
      JSON.stringify({
        job_id: 'uuid-1',
        percent: 50.5,
        speed: 1000000,
        eta: 30,
        status: 'downloading',
      })
    )
    expect(msg).not.toBeNull()
    expect(msg!.job_id).toBe('uuid-1')
    expect(msg!.percent).toBe(50.5)
    expect(msg!.status).toBe('downloading')
  })

  it('returns null for invalid JSON', () => {
    expect(parseProgressMessage('not json')).toBeNull()
  })

  it('returns null when job_id or percent missing', () => {
    expect(parseProgressMessage(JSON.stringify({ percent: 50 }))).toBeNull()
    expect(parseProgressMessage(JSON.stringify({ job_id: 'x' }))).toBeNull()
  })
})

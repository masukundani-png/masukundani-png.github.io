import { describe, expect, it } from 'vitest'
import { formatZAR } from './format'

describe('formatZAR', () => {
  it('formats South African rand', () => {
    expect(formatZAR(1200)).toContain('1')
    expect(formatZAR(1200)).toContain('200')
  })
})

import { describe, expect, it } from 'vitest'
import { employeeInputSchema, leaveRequestInputSchema } from './validation'

describe('employeeInputSchema', () => {
  it('requires employee number and names', () => {
    expect(employeeInputSchema.safeParse({ employee_number: 'E1', first_name: 'Ada', last_name: 'M' }).success).toBe(true)
    expect(employeeInputSchema.safeParse({ employee_number: '', first_name: '', last_name: '' }).success).toBe(false)
  })
})

describe('leaveRequestInputSchema', () => {
  it('rejects an end date before start date', () => {
    expect(leaveRequestInputSchema.safeParse({ leave_type_id:'00000000-0000-4000-8000-000000000001', start_date:'2026-05-02', end_date:'2026-05-01', days_requested:1 }).success).toBe(false)
  })
})

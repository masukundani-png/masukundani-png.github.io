import { z } from 'zod'

export const employeeInputSchema = z.object({
  employee_number: z.string().trim().min(1).max(40),
  first_name: z.string().trim().min(1).max(100),
  last_name: z.string().trim().min(1).max(100),
  work_email: z.string().email().optional().or(z.literal('')),
  phone: z.string().max(30).optional(),
  job_title: z.string().max(120).optional(),
  hire_date: z.string().optional(),
})

export const leaveRequestInputSchema = z.object({
  leave_type_id: z.string().uuid(),
  start_date: z.string(),
  end_date: z.string(),
  days_requested: z.number().positive(),
  reason: z.string().max(2000).optional(),
}).refine(v => v.end_date >= v.start_date, { message: 'End date must be on or after start date.' })

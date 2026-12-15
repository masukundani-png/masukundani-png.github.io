export type MembershipRole = 'owner' | 'hr_admin' | 'hr_manager' | 'department_manager' | 'employee'
export type EmploymentStatus = 'active' | 'on_leave' | 'terminated' | 'suspended'
export type LeaveStatus = 'pending' | 'approved' | 'rejected' | 'cancelled'
export type EmploymentType = 'permanent' | 'fixed_term' | 'temporary' | 'casual' | 'intern' | 'contractor'

export interface Employee {
  id: string
  organisation_id: string
  employee_number: string
  first_name: string
  last_name: string
  work_email: string | null
  phone: string | null
  department_id: string | null
  job_title: string | null
  employment_type: EmploymentType | null
  employment_status: EmploymentStatus
  hire_date: string | null
  manager_id: string | null
  created_at: string
  updated_at: string
}

export interface LeaveRequest {
  id: string
  organisation_id: string
  employee_id: string
  leave_type_id: string
  start_date: string
  end_date: string
  days_requested: number
  reason: string | null
  status: LeaveStatus
  submitted_at: string
}

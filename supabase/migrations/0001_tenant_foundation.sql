-- PeopleHub HR advanced schema foundation.
-- Apply only to a fresh development Supabase project after review.

create extension if not exists pgcrypto;

create table public.organisations (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  registration_number text,
  industry text,
  company_size text,
  country_code char(2) not null default 'ZA',
  timezone text not null default 'Africa/Johannesburg',
  status text not null default 'active' check (status in ('active','suspended','closed')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  full_name text,
  email text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.organisation_members (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  role text not null check (role in ('owner','hr_admin','hr_manager','department_manager','employee')),
  status text not null default 'active' check (status in ('invited','active','suspended')),
  created_at timestamptz not null default now(),
  unique (organisation_id,user_id),
  unique (organisation_id,id)
);

create table public.departments (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  parent_department_id uuid,
  name text not null,
  description text,
  created_at timestamptz not null default now(),
  unique (organisation_id,id),
  unique (organisation_id,name),
  foreign key (organisation_id,parent_department_id)
    references public.departments(organisation_id,id)
);

create table public.positions (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  department_id uuid,
  title text not null,
  grade text,
  active boolean not null default true,
  created_at timestamptz not null default now(),
  unique (organisation_id,id),
  foreign key (organisation_id,department_id)
    references public.departments(organisation_id,id)
);

create table public.employees (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  employee_number text not null,
  first_name text not null,
  last_name text not null,
  preferred_name text,
  work_email text,
  phone text,
  department_id uuid,
  position_id uuid,
  job_title text,
  employment_type text check (employment_type in ('permanent','fixed_term','temporary','casual','intern','contractor')),
  employment_status text not null default 'active' check (employment_status in ('active','on_leave','terminated','suspended')),
  hire_date date,
  termination_date date,
  manager_id uuid,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (organisation_id,id),
  unique (organisation_id,employee_number),
  foreign key (organisation_id,department_id) references public.departments(organisation_id,id),
  foreign key (organisation_id,position_id) references public.positions(organisation_id,id),
  foreign key (organisation_id,manager_id) references public.employees(organisation_id,id),
  check (termination_date is null or hire_date is null or termination_date >= hire_date)
);

create table public.employment_contracts (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  employee_id uuid not null,
  contract_type text not null,
  start_date date not null,
  end_date date,
  hours_per_week numeric(6,2),
  salary_amount numeric(14,2),
  salary_currency char(3) not null default 'ZAR',
  document_id uuid,
  status text not null default 'draft',
  created_at timestamptz not null default now(),
  foreign key (organisation_id,employee_id) references public.employees(organisation_id,id),
  unique (organisation_id,id)
);

create table public.employment_history (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  employee_id uuid not null,
  change_type text not null,
  effective_date date not null,
  previous_values jsonb not null default '{}'::jsonb,
  new_values jsonb not null default '{}'::jsonb,
  reason text,
  changed_by uuid references auth.users(id),
  created_at timestamptz not null default now(),
  foreign key (organisation_id,employee_id) references public.employees(organisation_id,id)
);

create table public.leave_types (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  name text not null,
  paid boolean not null default true,
  active boolean not null default true,
  created_at timestamptz not null default now(),
  unique (organisation_id,id),
  unique (organisation_id,name)
);

create table public.leave_policies (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  leave_type_id uuid not null,
  name text not null,
  eligibility_rules jsonb not null default '{}'::jsonb,
  accrual_method text not null default 'manual',
  created_at timestamptz not null default now(),
  unique (organisation_id,id),
  foreign key (organisation_id,leave_type_id) references public.leave_types(organisation_id,id)
);

create table public.leave_policy_versions (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  leave_policy_id uuid not null,
  version_number integer not null,
  effective_from date not null,
  effective_to date,
  rules jsonb not null,
  created_at timestamptz not null default now(),
  unique (organisation_id,id),
  unique (leave_policy_id,version_number),
  foreign key (organisation_id,leave_policy_id) references public.leave_policies(organisation_id,id),
  check (effective_to is null or effective_to >= effective_from)
);

create table public.leave_balances (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  employee_id uuid not null,
  leave_type_id uuid not null,
  cycle_start date not null,
  cycle_end date not null,
  opening_balance numeric(9,2) not null default 0,
  accrued numeric(9,2) not null default 0,
  used numeric(9,2) not null default 0,
  adjusted numeric(9,2) not null default 0,
  unique (organisation_id,employee_id,leave_type_id,cycle_start),
  foreign key (organisation_id,employee_id) references public.employees(organisation_id,id),
  foreign key (organisation_id,leave_type_id) references public.leave_types(organisation_id,id),
  check (cycle_end >= cycle_start)
);

create table public.leave_transactions (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  employee_id uuid not null,
  leave_type_id uuid not null,
  leave_request_id uuid,
  transaction_type text not null check (transaction_type in ('opening','accrual','usage','adjustment','reversal','expiry')),
  quantity numeric(9,2) not null,
  effective_date date not null,
  reason text,
  created_by uuid references auth.users(id),
  created_at timestamptz not null default now(),
  foreign key (organisation_id,employee_id) references public.employees(organisation_id,id),
  foreign key (organisation_id,leave_type_id) references public.leave_types(organisation_id,id)
);

create table public.leave_requests (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  employee_id uuid not null,
  leave_type_id uuid not null,
  start_date date not null,
  end_date date not null,
  days_requested numeric(9,2) not null check (days_requested > 0),
  reason text,
  status text not null default 'pending' check (status in ('pending','approved','rejected','cancelled')),
  submitted_at timestamptz not null default now(),
  decided_at timestamptz,
  decided_by uuid references auth.users(id),
  decision_comment text,
  created_at timestamptz not null default now(),
  unique (organisation_id,id),
  foreign key (organisation_id,employee_id) references public.employees(organisation_id,id),
  foreign key (organisation_id,leave_type_id) references public.leave_types(organisation_id,id),
  check (end_date >= start_date)
);

create table public.approval_steps (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  leave_request_id uuid not null,
  step_order integer not null,
  approver_user_id uuid references auth.users(id),
  status text not null default 'pending' check (status in ('pending','approved','rejected','skipped')),
  decision_comment text,
  decided_at timestamptz,
  created_at timestamptz not null default now(),
  unique (leave_request_id,step_order),
  foreign key (organisation_id,leave_request_id) references public.leave_requests(organisation_id,id)
);

create table public.work_schedules (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  name text not null,
  timezone text not null default 'Africa/Johannesburg',
  weekly_hours numeric(6,2),
  schedule_rules jsonb not null default '{}'::jsonb,
  active boolean not null default true,
  unique (organisation_id,id)
);

create table public.public_holidays (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid references public.organisations(id) on delete cascade,
  country_code char(2) not null default 'ZA',
  holiday_date date not null,
  name text not null,
  source_reference text,
  created_at timestamptz not null default now()
);

create table public.attendance_records (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  employee_id uuid not null,
  event_type text not null check (event_type in ('clock_in','clock_out','correction')),
  occurred_at timestamptz not null,
  source text not null default 'web',
  notes text,
  created_at timestamptz not null default now(),
  foreign key (organisation_id,employee_id) references public.employees(organisation_id,id)
);

create table public.timesheets (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  employee_id uuid not null,
  period_start date not null,
  period_end date not null,
  total_hours numeric(8,2) not null default 0,
  status text not null default 'draft' check (status in ('draft','submitted','approved','rejected')),
  submitted_at timestamptz,
  approved_by uuid references auth.users(id),
  approved_at timestamptz,
  foreign key (organisation_id,employee_id) references public.employees(organisation_id,id),
  check (period_end >= period_start)
);

create table public.employee_documents (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  employee_id uuid not null,
  document_type text not null,
  file_path text not null,
  file_name text not null,
  mime_type text,
  expires_on date,
  uploaded_by uuid references auth.users(id),
  created_at timestamptz not null default now(),
  unique (organisation_id,id),
  foreign key (organisation_id,employee_id) references public.employees(organisation_id,id)
);

create table public.document_versions (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  document_id uuid not null,
  file_path text not null,
  file_name text not null,
  uploaded_by uuid references auth.users(id),
  created_at timestamptz not null default now(),
  foreign key (organisation_id,document_id) references public.employee_documents(organisation_id,id)
);

create table public.vacancies (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  title text not null,
  department_id uuid,
  description text,
  employment_type text,
  status text not null default 'draft' check (status in ('draft','open','on_hold','closed')),
  closing_date date,
  created_at timestamptz not null default now(),
  unique (organisation_id,id),
  foreign key (organisation_id,department_id) references public.departments(organisation_id,id)
);

create table public.candidates (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  first_name text not null,
  last_name text not null,
  email text,
  phone text,
  cv_file_path text,
  consent_record jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  unique (organisation_id,id)
);

create table public.applications (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  vacancy_id uuid not null,
  candidate_id uuid not null,
  stage text not null default 'applied',
  status text not null default 'active',
  applied_at timestamptz not null default now(),
  foreign key (organisation_id,vacancy_id) references public.vacancies(organisation_id,id),
  foreign key (organisation_id,candidate_id) references public.candidates(organisation_id,id),
  unique (vacancy_id,candidate_id)
);

create table public.review_cycles (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  name text not null,
  start_date date not null,
  end_date date not null,
  status text not null default 'draft',
  created_at timestamptz not null default now(),
  unique (organisation_id,id),
  check (end_date >= start_date)
);

create table public.performance_goals (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  employee_id uuid not null,
  review_cycle_id uuid not null,
  title text not null,
  description text,
  target_value numeric,
  actual_value numeric,
  status text not null default 'in_progress',
  created_at timestamptz not null default now(),
  foreign key (organisation_id,employee_id) references public.employees(organisation_id,id),
  foreign key (organisation_id,review_cycle_id) references public.review_cycles(organisation_id,id)
);

create table public.performance_reviews (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  employee_id uuid not null,
  review_cycle_id uuid not null,
  reviewer_user_id uuid references auth.users(id),
  employee_comments text,
  manager_comments text,
  rating numeric(4,2),
  status text not null default 'draft',
  submitted_at timestamptz,
  created_at timestamptz not null default now(),
  foreign key (organisation_id,employee_id) references public.employees(organisation_id,id),
  foreign key (organisation_id,review_cycle_id) references public.review_cycles(organisation_id,id)
);

create table public.plans (
  id uuid primary key default gen_random_uuid(),
  code text not null unique,
  name text not null,
  monthly_price_cents integer not null,
  currency char(3) not null default 'ZAR',
  employee_limit integer,
  features jsonb not null default '{}'::jsonb,
  active boolean not null default true
);

create table public.subscriptions (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  plan_id uuid references public.plans(id),
  provider text,
  provider_customer_id text,
  provider_subscription_id text,
  status text not null default 'trialing',
  current_period_start timestamptz,
  current_period_end timestamptz,
  trial_ends_at timestamptz,
  created_at timestamptz not null default now(),
  unique (organisation_id,id)
);

create table public.billing_events (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid references public.organisations(id) on delete set null,
  provider text not null,
  provider_event_id text not null,
  event_type text not null,
  processed_at timestamptz,
  payload_metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  unique (provider,provider_event_id)
);

create table public.notifications (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  user_id uuid references auth.users(id) on delete cascade,
  channel text not null default 'in_app',
  title text not null,
  body text,
  read_at timestamptz,
  created_at timestamptz not null default now()
);

create table public.audit_logs (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  actor_user_id uuid,
  action text not null,
  entity_type text not null,
  entity_id uuid,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

-- Tenant-aware indexes
create index employees_org_status_idx on public.employees(organisation_id,employment_status);
create index employees_org_department_idx on public.employees(organisation_id,department_id);
create index leave_requests_org_status_idx on public.leave_requests(organisation_id,status);
create index leave_requests_org_dates_idx on public.leave_requests(organisation_id,start_date,end_date);
create index attendance_org_employee_time_idx on public.attendance_records(organisation_id,employee_id,occurred_at desc);
create index documents_org_employee_idx on public.employee_documents(organisation_id,employee_id);
create index notifications_user_unread_idx on public.notifications(user_id,read_at);
create index audit_logs_org_time_idx on public.audit_logs(organisation_id,created_at desc);

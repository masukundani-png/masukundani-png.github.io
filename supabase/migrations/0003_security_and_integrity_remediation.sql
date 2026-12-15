-- 0003_security_and_integrity_remediation.sql
-- Phase 0 security remediation. Apply to a disposable development database first.
-- Review this migration with a PostgreSQL/Supabase security engineer before production.

create extension if not exists btree_gist;

-- 1. Link employee records to authenticated identities.
alter table public.employees add column if not exists user_id uuid references auth.users(id) on delete set null;
create unique index if not exists employees_org_user_unique
  on public.employees(organisation_id, user_id) where user_id is not null;

-- 2. Department-manager scope is explicit; membership role alone grants no team access.
create table if not exists public.department_manager_assignments (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null references public.organisations(id) on delete cascade,
  department_id uuid not null,
  manager_user_id uuid not null references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  unique (organisation_id, department_id, manager_user_id),
  foreign key (organisation_id, department_id)
    references public.departments(organisation_id, id)
);
alter table public.department_manager_assignments enable row level security;

-- 3. Move compensation out of broadly-readable contract metadata.
create table if not exists public.employee_compensation (
  id uuid primary key default gen_random_uuid(),
  organisation_id uuid not null,
  employee_id uuid not null,
  effective_from date not null,
  effective_to date,
  amount numeric(14,2) not null,
  currency char(3) not null default 'ZAR',
  pay_frequency text not null default 'monthly',
  reason text,
  created_by uuid references auth.users(id),
  created_at timestamptz not null default now(),
  unique (organisation_id, id),
  foreign key (organisation_id, employee_id)
    references public.employees(organisation_id, id),
  check (effective_to is null or effective_to >= effective_from)
);

insert into public.employee_compensation
  (organisation_id, employee_id, effective_from, amount, currency, reason)
select organisation_id, employee_id, coalesce(start_date, current_date), salary_amount,
       coalesce(salary_currency, 'ZAR'), 'Migrated from employment_contracts during Phase 0'
from public.employment_contracts
where salary_amount is not null
on conflict do nothing;

alter table public.employment_contracts drop column if exists salary_amount;

-- 4. Retain audit history when an organisation is removed. In production, prefer
-- organisation deactivation/retention over deletion; this FK is a final safeguard.
alter table public.audit_logs alter column organisation_id set not null;
alter table public.audit_logs drop constraint if exists audit_logs_organisation_id_fkey;
alter table public.audit_logs add constraint audit_logs_organisation_id_fkey
  foreign key (organisation_id) references public.organisations(id) on delete restrict;

-- 5. Add missing referential integrity.
alter table public.leave_transactions
  drop constraint if exists leave_transactions_org_request_fk;
alter table public.leave_transactions
  add constraint leave_transactions_org_request_fk
  foreign key (organisation_id, leave_request_id)
  references public.leave_requests(organisation_id, id) on delete restrict;

alter table public.employment_contracts
  drop constraint if exists employment_contracts_org_document_fk;
alter table public.employment_contracts
  add constraint employment_contracts_org_document_fk
  foreign key (organisation_id, document_id)
  references public.employee_documents(organisation_id, id) on delete restrict;

-- Prevent overlapping active leave requests for the same employee.
alter table public.leave_requests
  drop constraint if exists leave_requests_no_active_overlap;
alter table public.leave_requests
  add constraint leave_requests_no_active_overlap
  exclude using gist (
    organisation_id with =,
    employee_id with =,
    daterange(start_date, end_date, '[]') with &&
  ) where (status in ('pending', 'approved'));

-- Prevent overlapping effective versions for the same policy.
alter table public.leave_policy_versions
  drop constraint if exists leave_policy_versions_no_overlap;
alter table public.leave_policy_versions
  add constraint leave_policy_versions_no_overlap
  exclude using gist (
    organisation_id with =,
    leave_policy_id with =,
    daterange(effective_from, coalesce(effective_to, 'infinity'::date), '[]') with &&
  );

create unique index if not exists timesheets_employee_period_unique
  on public.timesheets(organisation_id, employee_id, period_start, period_end);

-- 6. Updated-at maintenance.
create or replace function public.set_updated_at()
returns trigger language plpgsql set search_path = public as $$
begin
  new.updated_at := now();
  return new;
end;
$$;

do $$
declare t text;
begin
  foreach t in array array['organisations','profiles','employees'] loop
    execute format('drop trigger if exists %I on public.%I', t || '_set_updated_at', t);
    execute format('create trigger %I before update on public.%I for each row execute function public.set_updated_at()', t || '_set_updated_at', t);
  end loop;
end $$;

-- Append-only protection also applies to privileged service-role writes.
create or replace function public.prevent_immutable_record_mutation()
returns trigger language plpgsql set search_path = public as $$
begin
  raise exception 'Rows in % are append-only; insert a correcting/reversal row instead', TG_TABLE_NAME
    using errcode = '55000';
end;
$$;

do $$
declare t text;
begin
  foreach t in array array['employment_history','leave_transactions','audit_logs','employee_compensation'] loop
    execute format('drop trigger if exists %I on public.%I', t || '_append_only', t);
    execute format('create trigger %I before update or delete on public.%I for each row execute function public.prevent_immutable_record_mutation()', t || '_append_only', t);
  end loop;
end $$;

-- 7. Profile creation on Supabase Auth signup.
create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles(id, full_name, email)
  values (new.id, coalesce(new.raw_user_meta_data ->> 'full_name', ''), new.email)
  on conflict (id) do update set email = excluded.email;
  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
for each row execute function public.handle_new_user();

insert into public.profiles(id, full_name, email)
select id, coalesce(raw_user_meta_data ->> 'full_name',''), email from auth.users
on conflict (id) do update set email=excluded.email;

-- 8. Membership helpers. SECURITY DEFINER is narrowly scoped and has a fixed search_path.
create or replace function public.is_org_member(target_org uuid)
returns boolean language sql stable security definer set search_path = public, pg_temp as $$
  select exists (
    select 1 from public.organisation_members m
    where m.organisation_id = target_org and m.user_id = (select auth.uid()) and m.status = 'active'
  );
$$;

create or replace function public.has_org_role(target_org uuid, allowed_roles text[])
returns boolean language sql stable security definer set search_path = public, pg_temp as $$
  select exists (
    select 1 from public.organisation_members m
    where m.organisation_id = target_org and m.user_id = (select auth.uid())
      and m.status = 'active' and m.role = any(allowed_roles)
  );
$$;

create or replace function public.manager_of(target_org uuid, target_employee uuid)
returns boolean language sql stable security definer set search_path = public, pg_temp as $$
  select public.is_org_member(target_org) and (exists (
    select 1
    from public.employees target
    join public.employees manager
      on manager.organisation_id = target.organisation_id
     and manager.id = target.manager_id
    where target.organisation_id = target_org
      and target.id = target_employee
      and manager.user_id = (select auth.uid())
  ) or exists (
    select 1
    from public.employees target
    join public.department_manager_assignments dma
      on dma.organisation_id = target.organisation_id
     and dma.department_id = target.department_id
    where target.organisation_id = target_org
      and target.id = target_employee
      and dma.manager_user_id = (select auth.uid())
  ));
$$;

create or replace function public.can_view_employee(target_org uuid, target_employee uuid)
returns boolean language sql stable security definer set search_path = public, pg_temp as $$
  select public.is_org_member(target_org) and (
    public.has_org_role(target_org, array['owner','hr_admin','hr_manager'])
    or exists (
      select 1 from public.employees e
      where e.organisation_id = target_org and e.id = target_employee
        and e.user_id = (select auth.uid())
    )
    or public.manager_of(target_org, target_employee)
  );
$$;

create or replace function public.can_view_employee_private(target_org uuid, target_employee uuid)
returns boolean language sql stable security definer set search_path = public, pg_temp as $$
  select public.is_org_member(target_org) and (
    public.has_org_role(target_org, array['owner','hr_admin','hr_manager'])
    or exists (select 1 from public.employees e where e.organisation_id=target_org
      and e.id=target_employee and e.user_id=(select auth.uid()))
  );
$$;

create or replace function public.can_manage_employee(target_org uuid, target_employee uuid)
returns boolean language sql stable security definer set search_path = public, pg_temp as $$
  select public.is_org_member(target_org) and (
    public.has_org_role(target_org, array['owner','hr_admin','hr_manager'])
    or public.manager_of(target_org, target_employee)
  );
$$;

revoke all on function public.is_org_member(uuid) from public;
revoke all on function public.has_org_role(uuid,text[]) from public;
revoke all on function public.manager_of(uuid,uuid) from public;
revoke all on function public.can_view_employee(uuid,uuid) from public;
revoke all on function public.can_view_employee_private(uuid,uuid) from public;
revoke all on function public.can_manage_employee(uuid,uuid) from public;
grant execute on function public.is_org_member(uuid) to authenticated;
grant execute on function public.has_org_role(uuid,text[]) to authenticated;
grant execute on function public.manager_of(uuid,uuid) to authenticated;
grant execute on function public.can_view_employee(uuid,uuid) to authenticated;
grant execute on function public.can_view_employee_private(uuid,uuid) to authenticated;
grant execute on function public.can_manage_employee(uuid,uuid) to authenticated;

-- 9. Replace broad Phase 1 policies. Drop all policies on affected public tables first.
do $$
declare p record;
begin
  for p in
    select schemaname, tablename, policyname
    from pg_policies
    where schemaname = 'public'
      and tablename = any(array[
        'organisations','profiles','organisation_members','departments','positions','employees',
        'employment_contracts','employment_history','leave_types','leave_policies','leave_policy_versions',
        'leave_balances','leave_transactions','leave_requests','approval_steps','work_schedules',
        'public_holidays','attendance_records','timesheets','employee_documents','document_versions',
        'vacancies','candidates','applications','review_cycles','performance_goals','performance_reviews',
        'subscriptions','billing_events','notifications','audit_logs','department_manager_assignments',
        'employee_compensation'
      ])
  loop
    execute format('drop policy %I on %I.%I', p.policyname, p.schemaname, p.tablename);
  end loop;
end $$;

-- RLS on new tables.
alter table public.department_manager_assignments enable row level security;
alter table public.employee_compensation enable row level security;

-- Organisation and membership: reads only. Creation/invitation/role changes via trusted RPC/Edge Functions.
create policy organisations_member_read on public.organisations for select to authenticated
  using ((select public.is_org_member(id)));
create policy memberships_same_org_read on public.organisation_members for select to authenticated
  using ((select public.is_org_member(organisation_id)));

-- Profiles are private to their owner; do not expose all user profile data to a tenant.
create policy profiles_self_read on public.profiles for select to authenticated using (id = (select auth.uid()));
create policy profiles_self_update on public.profiles for update to authenticated
  using (id = (select auth.uid())) with check (id = (select auth.uid()));
revoke update on public.profiles from authenticated;
grant update (full_name) on public.profiles to authenticated;

create policy departments_member_read on public.departments for select to authenticated
  using ((select public.is_org_member(organisation_id)));
create policy departments_hr_manage on public.departments for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy positions_member_read on public.positions for select to authenticated
  using ((select public.is_org_member(organisation_id)));
create policy positions_hr_manage on public.positions for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));

-- Employee directory is scoped to HR, the employee, or their assigned manager.
create policy employees_scoped_read on public.employees for select to authenticated
  using ((select public.can_view_employee(organisation_id,id)));
create policy employees_hr_manage on public.employees for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));

-- Contracts: HR and employee self only. Salary is no longer in this table.
create policy contracts_hr_or_self_read on public.employment_contracts for select to authenticated
  using ((select public.can_view_employee_private(organisation_id,employee_id)));
create policy contracts_hr_manage on public.employment_contracts for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));

-- Employment history is read-scoped; immutable to clients. Writes are trusted server-side only.
create policy employment_history_scoped_read on public.employment_history for select to authenticated
  using ((select public.can_view_employee_private(organisation_id,employee_id)));

-- Compensation is limited to owner and HR admin, not general HR managers or employees.
create policy compensation_privileged_read on public.employee_compensation for select to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin'])));

-- Leave policy configuration visible to members; HR controls writes.
create policy leave_types_member_read on public.leave_types for select to authenticated
  using ((select public.is_org_member(organisation_id)));
create policy leave_types_hr_manage on public.leave_types for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy leave_policies_hr_read on public.leave_policies for select to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy leave_policies_hr_manage on public.leave_policies for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy leave_policy_versions_hr_read on public.leave_policy_versions for select to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy leave_policy_versions_hr_manage on public.leave_policy_versions for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));

-- Legacy balance table is deprecated and inaccessible to clients. Use ledger-derived view.
revoke all on public.leave_balances from anon, authenticated;
comment on table public.leave_balances is 'Deprecated cache from pre-Phase-0 schema. Leave transactions are authoritative; do not write new data here.';
-- Preserve each legacy balance as a one-time opening snapshot if no ledger entries exist.
insert into public.leave_transactions
  (organisation_id,employee_id,leave_type_id,transaction_type,quantity,effective_date,reason)
select b.organisation_id,b.employee_id,b.leave_type_id,'opening',
       (coalesce(b.opening_balance,0)+coalesce(b.accrued,0)-coalesce(b.used,0)+coalesce(b.adjusted,0)),
       b.cycle_start,'Opening snapshot migrated from legacy leave_balances'
from public.leave_balances b
where not exists (
  select 1 from public.leave_transactions t
  where t.organisation_id=b.organisation_id
    and t.employee_id=b.employee_id and t.leave_type_id=b.leave_type_id
);
create policy leave_transactions_scoped_read on public.leave_transactions for select to authenticated
  using ((select public.can_view_employee_private(organisation_id,employee_id)));
-- No client INSERT/UPDATE/DELETE policy for leave_transactions or employment_history.

create policy leave_requests_scoped_read on public.leave_requests for select to authenticated
  using ((select public.can_view_employee(organisation_id,employee_id)));
-- No direct client INSERT/UPDATE policy: submit requests through a validated server-side workflow.
-- Client updates are intentionally disabled. Decisions go through decide_leave_request().
create policy approval_steps_scoped_read on public.approval_steps for select to authenticated
  using (
    ((approver_user_id = (select auth.uid())) and (select public.is_org_member(organisation_id)))
    or (select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager']))
    or exists (select 1 from public.leave_requests lr
      where lr.organisation_id = approval_steps.organisation_id
        and lr.id = approval_steps.leave_request_id
        and (select public.can_view_employee(lr.organisation_id,lr.employee_id)))
  );

create policy work_schedules_member_read on public.work_schedules for select to authenticated
  using ((select public.is_org_member(organisation_id)));
create policy work_schedules_hr_manage on public.work_schedules for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy holidays_public_or_member_read on public.public_holidays for select to authenticated
  using (organisation_id is null or (select public.is_org_member(organisation_id)));
create policy holidays_hr_manage on public.public_holidays for all to authenticated
  using (organisation_id is not null and (select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check (organisation_id is not null and (select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));

create policy attendance_scoped_read on public.attendance_records for select to authenticated
  using ((select public.can_view_employee(organisation_id,employee_id)));
create policy attendance_hr_manage on public.attendance_records for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy timesheets_scoped_read on public.timesheets for select to authenticated
  using ((select public.can_view_employee(organisation_id,employee_id)));
create policy timesheets_hr_manage on public.timesheets for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));

create policy documents_scoped_read on public.employee_documents for select to authenticated
  using ((select public.can_view_employee_private(organisation_id,employee_id)));
create policy documents_hr_manage on public.employee_documents for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy document_versions_scoped_read on public.document_versions for select to authenticated
  using (exists (select 1 from public.employee_documents d
    where d.organisation_id = document_versions.organisation_id and d.id = document_versions.document_id
      and (select public.can_view_employee_private(d.organisation_id,d.employee_id))));

-- Recruitment data is HR-only.
create policy vacancies_hr_all on public.vacancies for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy candidates_hr_all on public.candidates for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy applications_hr_all on public.applications for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));

-- Performance: HR, employee self and assigned manager only.
create policy review_cycles_hr_read on public.review_cycles for select to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy review_cycles_hr_manage on public.review_cycles for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy performance_goals_scoped_read on public.performance_goals for select to authenticated
  using ((select public.can_view_employee(organisation_id,employee_id)));
create policy performance_goals_hr_manage on public.performance_goals for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy performance_reviews_scoped_read on public.performance_reviews for select to authenticated
  using ((select public.can_view_employee(organisation_id,employee_id)));
create policy performance_reviews_hr_manage on public.performance_reviews for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));

-- Subscription and billing visibility restricted to the organisation owner.
create policy subscriptions_owner_read on public.subscriptions for select to authenticated
  using ((select public.has_org_role(organisation_id,array['owner'])));
create policy billing_events_owner_read on public.billing_events for select to authenticated
  using (organisation_id is not null and (select public.has_org_role(organisation_id,array['owner'])));

-- Notifications are recipient-only.
create policy notifications_recipient_read on public.notifications for select to authenticated
  using (user_id = (select auth.uid()) and (select public.is_org_member(organisation_id)));
create policy notifications_recipient_update on public.notifications for update to authenticated
  using (user_id = (select auth.uid()) and (select public.is_org_member(organisation_id)))
  with check (user_id = (select auth.uid()) and (select public.is_org_member(organisation_id)));
revoke update on public.notifications from authenticated;
grant update (read_at) on public.notifications to authenticated;

-- Audit log read is restricted to owner/HR admin. No client writes or deletes.
create policy audit_privileged_read on public.audit_logs for select to authenticated
  using (organisation_id is not null and (select public.has_org_role(organisation_id,array['owner','hr_admin'])));

-- Department manager assignment visibility; writes are HR-only.
create policy department_assignments_self_or_hr_read on public.department_manager_assignments for select to authenticated
  using ((manager_user_id = (select auth.uid()) and (select public.is_org_member(organisation_id))) or (select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));
create policy department_assignments_hr_manage on public.department_manager_assignments for all to authenticated
  using ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])))
  with check ((select public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager'])));

-- No client policies for organisation INSERT/UPDATE/DELETE, membership writes,
-- employment_history writes, leave_transactions writes, compensation writes,
-- subscription writes, billing event writes or audit log writes.

-- 10. Tenant creation RPC: atomically creates organisation and owner membership.
create or replace function public.create_organisation(
  p_name text,
  p_registration_number text default null,
  p_industry text default null,
  p_company_size text default null
) returns uuid
language plpgsql security definer set search_path = public, auth, pg_temp as $$
declare new_org_id uuid;
begin
  if auth.uid() is null then raise exception 'Authentication required' using errcode = '28000'; end if;
  if p_name is null or length(trim(p_name)) < 2 or length(trim(p_name)) > 160 then
    raise exception 'Organisation name must be between 2 and 160 characters' using errcode = '22023';
  end if;
  insert into public.organisations(name, registration_number, industry, company_size)
  values (trim(p_name), nullif(trim(p_registration_number),''), nullif(trim(p_industry),''), nullif(trim(p_company_size),''))
  returning id into new_org_id;
  insert into public.organisation_members(organisation_id,user_id,role,status)
  values (new_org_id, auth.uid(), 'owner', 'active');
  return new_org_id;
end;
$$;
revoke all on function public.create_organisation(text,text,text,text) from public;
grant execute on function public.create_organisation(text,text,text,text) to authenticated;

-- 11. Leave decisions happen in a single transaction and cannot be self-approved.
create or replace function public.decide_leave_request(
  p_request_id uuid,
  p_decision text,
  p_comment text default null
) returns void
language plpgsql security definer set search_path = public, auth, pg_temp as $$
declare r public.leave_requests%rowtype;
        permitted boolean;
begin
  if auth.uid() is null then raise exception 'Authentication required' using errcode = '28000'; end if;
  if p_decision not in ('approved','rejected') then raise exception 'Invalid decision' using errcode = '22023'; end if;
  select * into r from public.leave_requests where id = p_request_id for update;
  if not found then raise exception 'Leave request not found' using errcode = 'P0002'; end if;
  if r.status <> 'pending' then raise exception 'Leave request is no longer pending' using errcode = '55000'; end if;
  if not public.is_org_member(r.organisation_id) then raise exception 'Not an active organisation member' using errcode = '42501'; end if;
  if exists (select 1 from public.employees e where e.organisation_id=r.organisation_id and e.id=r.employee_id and e.user_id=auth.uid()) then
    raise exception 'Employees cannot approve their own leave' using errcode = '42501';
  end if;
  select
    public.has_org_role(r.organisation_id,array['owner','hr_admin','hr_manager'])
    or exists (select 1 from public.approval_steps s where s.organisation_id=r.organisation_id
      and s.leave_request_id=r.id and s.approver_user_id=auth.uid() and s.status='pending')
  into permitted;
  if not coalesce(permitted,false) then raise exception 'Not authorised to decide this request' using errcode = '42501'; end if;

  update public.leave_requests
    set status=p_decision, decided_at=now(), decided_by=auth.uid(), decision_comment=p_comment
    where id=r.id;
  update public.approval_steps
    set status=p_decision, decided_at=now(), decision_comment=p_comment
    where organisation_id=r.organisation_id and leave_request_id=r.id
      and approver_user_id=auth.uid() and status='pending';
  if p_decision='approved' then
    insert into public.leave_transactions
      (organisation_id,employee_id,leave_type_id,leave_request_id,transaction_type,quantity,effective_date,reason,created_by)
    values (r.organisation_id,r.employee_id,r.leave_type_id,r.id,'usage',-r.days_requested,r.start_date,'Approved leave request',auth.uid());
  end if;
  insert into public.audit_logs(organisation_id,actor_user_id,action,entity_type,entity_id,metadata)
  values (r.organisation_id,auth.uid(),'leave_request_' || p_decision,'leave_request',r.id,
          jsonb_build_object('comment',p_comment,'days_requested',r.days_requested));
end;
$$;
revoke all on function public.decide_leave_request(uuid,text,text) from public;
grant execute on function public.decide_leave_request(uuid,text,text) to authenticated;

-- Ledger-derived balance view. Usage entries are negative; adjustments/accruals carry signed quantities.
create or replace view public.leave_balance_summary
with (security_invoker = true) as
select organisation_id, employee_id, leave_type_id,
       coalesce(sum(quantity),0)::numeric(9,2) as available_balance
from public.leave_transactions
group by organisation_id, employee_id, leave_type_id;
grant select on public.leave_balance_summary to authenticated;
comment on view public.leave_balance_summary is 'Authoritative leave balance derived from append-only leave_transactions.';

-- 12. Private employee document bucket and path-based access policies.
insert into storage.buckets(id,name,public,file_size_limit,allowed_mime_types)
values ('employee-documents','employee-documents',false,10485760,
        array['application/pdf','image/jpeg','image/png','application/msword',
              'application/vnd.openxmlformats-officedocument.wordprocessingml.document'])
on conflict (id) do update set public=false, file_size_limit=10485760,
  allowed_mime_types=excluded.allowed_mime_types;

create or replace function public.try_uuid(value text)
returns uuid language plpgsql immutable set search_path = pg_catalog as $$
begin return value::uuid; exception when others then return null; end;
$$;
revoke all on function public.try_uuid(text) from public;
grant execute on function public.try_uuid(text) to authenticated;

-- This project uses a dedicated storage schema for PeopleHub. Remove any earlier
-- broad storage.objects policies so they cannot OR-bypass these bucket restrictions.
do $$
declare p record;
begin
  for p in select policyname from pg_policies where schemaname='storage' and tablename='objects' loop
    execute format('drop policy %I on storage.objects', p.policyname);
  end loop;
end $$;

create policy employee_documents_storage_read on storage.objects for select to authenticated
using (
  bucket_id='employee-documents'
  and (select public.can_view_employee_private(
    public.try_uuid(split_part(name,'/',1)),
    public.try_uuid(split_part(name,'/',2))
  ))
);
create policy employee_documents_storage_insert on storage.objects for insert to authenticated
with check (
  bucket_id='employee-documents'
  and (select public.has_org_role(public.try_uuid(split_part(name,'/',1)),array['owner','hr_admin','hr_manager']))
  and public.try_uuid(split_part(name,'/',2)) is not null
  and exists (select 1 from public.employees e
    where e.organisation_id=public.try_uuid(split_part(name,'/',1))
      and e.id=public.try_uuid(split_part(name,'/',2)))
);
create policy employee_documents_storage_delete on storage.objects for delete to authenticated
using (
  bucket_id='employee-documents'
  and (select public.has_org_role(public.try_uuid(split_part(name,'/',1)),array['owner','hr_admin','hr_manager']))
);

-- Indexes for helper lookups and scoped policy predicates.
create index if not exists organisation_members_user_org_status_idx
  on public.organisation_members(user_id,organisation_id,status);
create index if not exists employees_org_user_idx on public.employees(organisation_id,user_id);
create index if not exists employees_org_manager_idx on public.employees(organisation_id,manager_id);
create index if not exists department_manager_assignments_lookup_idx
  on public.department_manager_assignments(organisation_id,manager_user_id,department_id);

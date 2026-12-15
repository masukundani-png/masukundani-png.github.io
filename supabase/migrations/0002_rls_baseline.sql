-- Baseline RLS policies. This is a starting point, not a substitute for
-- a complete role/permission and employee-self/manager-scope policy review.

create or replace function public.is_org_member(target_org uuid)
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.organisation_members m
    where m.organisation_id = target_org
      and m.user_id = auth.uid()
      and m.status = 'active'
  );
$$;

create or replace function public.has_org_role(target_org uuid, allowed_roles text[])
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.organisation_members m
    where m.organisation_id = target_org
      and m.user_id = auth.uid()
      and m.status = 'active'
      and m.role = any(allowed_roles)
  );
$$;

-- Prevent direct execution by anon; authenticated clients may call helpers
-- only as needed by policies. Review grants in the target Supabase project.
revoke all on function public.is_org_member(uuid) from public;
revoke all on function public.has_org_role(uuid,text[]) from public;
grant execute on function public.is_org_member(uuid) to authenticated;
grant execute on function public.has_org_role(uuid,text[]) to authenticated;

do $$
declare t text;
begin
  foreach t in array array[
    'organisations','profiles','organisation_members','departments','positions',
    'employees','employment_contracts','employment_history','leave_types',
    'leave_policies','leave_policy_versions','leave_balances','leave_transactions',
    'leave_requests','approval_steps','work_schedules','public_holidays',
    'attendance_records','timesheets','employee_documents','document_versions',
    'vacancies','candidates','applications','review_cycles','performance_goals',
    'performance_reviews','subscriptions','billing_events','notifications','audit_logs'
  ]
  loop
    execute format('alter table public.%I enable row level security', t);
  end loop;
end $$;

-- Profile: user sees and updates only their own profile.
create policy "profile_select_self" on public.profiles for select to authenticated using (id = auth.uid());
create policy "profile_update_self" on public.profiles for update to authenticated using (id = auth.uid()) with check (id = auth.uid());

-- Tenant tables: baseline member SELECT, HR writes. More granular policies
-- must be added before enabling full employee self-service/manager workflows.
create policy "organisations_member_select" on public.organisations for select to authenticated
using (public.is_org_member(id));

create policy "members_select_same_org" on public.organisation_members for select to authenticated
using (public.is_org_member(organisation_id));

create policy "departments_member_select" on public.departments for select to authenticated
using (public.is_org_member(organisation_id));
create policy "departments_hr_manage" on public.departments for all to authenticated
using (public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager']))
with check (public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager']));

create policy "positions_member_select" on public.positions for select to authenticated
using (public.is_org_member(organisation_id));
create policy "positions_hr_manage" on public.positions for all to authenticated
using (public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager']))
with check (public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager']));

create policy "employees_member_select" on public.employees for select to authenticated
using (public.is_org_member(organisation_id));
create policy "employees_hr_manage" on public.employees for all to authenticated
using (public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager']))
with check (public.has_org_role(organisation_id,array['owner','hr_admin','hr_manager']));

-- The remainder receive conservative HR-only access for now.
do $$
declare t text;
begin
  foreach t in array array[
    'employment_contracts','employment_history','leave_types','leave_policies',
    'leave_policy_versions','leave_balances','leave_transactions','leave_requests',
    'approval_steps','work_schedules','public_holidays','attendance_records','timesheets',
    'employee_documents','document_versions','vacancies','candidates','applications',
    'review_cycles','performance_goals','performance_reviews','subscriptions',
    'billing_events','notifications','audit_logs'
  ]
  loop
    execute format(
      'create policy %I on public.%I for select to authenticated using (public.is_org_member(organisation_id))',
      t || '_member_select', t
    );
  end loop;
end $$;

-- HR-only writes for core HR tables. Privileged workflows such as leave decisions,
-- balance posting, billing and audit writes should move to trusted Edge Functions.
do $$
declare t text;
begin
  foreach t in array array[
    'employment_contracts','employment_history','leave_types','leave_policies',
    'leave_policy_versions','leave_balances','leave_transactions','leave_requests',
    'approval_steps','work_schedules','public_holidays','attendance_records','timesheets',
    'employee_documents','document_versions','vacancies','candidates','applications',
    'review_cycles','performance_goals','performance_reviews'
  ]
  loop
    execute format(
      'create policy %I on public.%I for all to authenticated using (public.has_org_role(organisation_id,array[''owner'',''hr_admin'',''hr_manager''])) with check (public.has_org_role(organisation_id,array[''owner'',''hr_admin'',''hr_manager'']))',
      t || '_hr_manage', t
    );
  end loop;
end $$;

-- Audit logs intentionally have no client INSERT/UPDATE/DELETE policy.
-- Subscription and billing mutations must be server-side only.

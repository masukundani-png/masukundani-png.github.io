begin;
create extension if not exists pgtap with schema extensions;
select plan(15);

-- Deterministic test identities. Run only in a disposable Supabase test database.
insert into auth.users (id, aud, role, email, encrypted_password, email_confirmed_at,
  raw_app_meta_data, raw_user_meta_data, created_at, updated_at)
values
 ('10000000-0000-4000-8000-000000000001','authenticated','authenticated','employee-a@test.invalid','',now(),'{}','{}',now(),now()),
 ('10000000-0000-4000-8000-000000000002','authenticated','authenticated','employee-b@test.invalid','',now(),'{}','{}',now(),now()),
 ('20000000-0000-4000-8000-000000000001','authenticated','authenticated','employee-other@test.invalid','',now(),'{}','{}',now(),now())
on conflict (id) do nothing;

insert into public.organisations(id,name) values
 ('30000000-0000-4000-8000-000000000001','Tenant A'),
 ('30000000-0000-4000-8000-000000000002','Tenant B') on conflict do nothing;
insert into public.organisation_members(organisation_id,user_id,role,status) values
 ('30000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000001','employee','active'),
 ('30000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000002','employee','active'),
 ('30000000-0000-4000-8000-000000000002','20000000-0000-4000-8000-000000000001','employee','active')
on conflict do nothing;
insert into public.employees(id,organisation_id,employee_number,first_name,last_name,user_id)
values
 ('40000000-0000-4000-8000-000000000001','30000000-0000-4000-8000-000000000001','A-001','Employee','A','10000000-0000-4000-8000-000000000001'),
 ('40000000-0000-4000-8000-000000000002','30000000-0000-4000-8000-000000000001','A-002','Employee','B','10000000-0000-4000-8000-000000000002'),
 ('40000000-0000-4000-8000-000000000003','30000000-0000-4000-8000-000000000002','B-001','Other','Tenant','20000000-0000-4000-8000-000000000001')
on conflict do nothing;
insert into public.leave_types(id,organisation_id,name) values
 ('50000000-0000-4000-8000-000000000001','30000000-0000-4000-8000-000000000001','Annual leave') on conflict do nothing;
insert into public.leave_requests(id,organisation_id,employee_id,leave_type_id,start_date,end_date,days_requested)
values ('60000000-0000-4000-8000-000000000001','30000000-0000-4000-8000-000000000001',
 '40000000-0000-4000-8000-000000000002','50000000-0000-4000-8000-000000000001',current_date+10,current_date+11,2)
on conflict do nothing;
insert into public.notifications(id,organisation_id,user_id,title)
values ('70000000-0000-4000-8000-000000000001','30000000-0000-4000-8000-000000000001',
 '10000000-0000-4000-8000-000000000002','Private notification') on conflict do nothing;
insert into public.leave_requests(id,organisation_id,employee_id,leave_type_id,start_date,end_date,days_requested)
values ('60000000-0000-4000-8000-000000000002','30000000-0000-4000-8000-000000000001',
 '40000000-0000-4000-8000-000000000001','50000000-0000-4000-8000-000000000001',current_date+20,current_date+21,2)
on conflict do nothing;
insert into public.employee_compensation(organisation_id,employee_id,effective_from,amount)
values ('30000000-0000-4000-8000-000000000001','40000000-0000-4000-8000-000000000002',current_date,50000)
on conflict do nothing;
insert into public.employment_history(organisation_id,employee_id,change_type,effective_date)
values ('30000000-0000-4000-8000-000000000001','40000000-0000-4000-8000-000000000002','promotion',current_date)
on conflict do nothing;
insert into public.leave_transactions(organisation_id,employee_id,leave_type_id,leave_request_id,transaction_type,quantity,effective_date)
values ('30000000-0000-4000-8000-000000000001','40000000-0000-4000-8000-000000000002',
 '50000000-0000-4000-8000-000000000001','60000000-0000-4000-8000-000000000001','usage',-2,current_date+10)
on conflict do nothing;
insert into public.candidates(organisation_id,first_name,last_name,email)
values ('30000000-0000-4000-8000-000000000001','Test','Candidate','candidate@test.invalid');
insert into public.audit_logs(organisation_id,actor_user_id,action,entity_type)
values ('30000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000002','test','employee');

set local role authenticated;
select set_config('request.jwt.claim.sub','10000000-0000-4000-8000-000000000001',true);
select set_config('request.jwt.claims','{"sub":"10000000-0000-4000-8000-000000000001","role":"authenticated","aud":"authenticated"}',true);

select is((select count(*)::int from public.employees where id='40000000-0000-4000-8000-000000000001'),1,'Employee can read own employee row');
select is((select count(*)::int from public.employees where id='40000000-0000-4000-8000-000000000002'),0,'Employee cannot read colleague employee row');
select is((select count(*)::int from public.employees where id='40000000-0000-4000-8000-000000000003'),0,'Employee cannot read another tenant employee row');
select is((select count(*)::int from public.leave_requests where id='60000000-0000-4000-8000-000000000001'),0,'Employee cannot read colleague leave request');
select is((select count(*)::int from public.leave_requests where id='60000000-0000-4000-8000-000000000002'),1,'Employee can read own leave request');
select is((select count(*)::int from public.notifications),0,'Employee cannot read another user notification');
select is((select count(*)::int from public.audit_logs),0,'Employee cannot read audit logs');
select is((select count(*)::int from public.employee_compensation),0,'Employee cannot read compensation');
select is((select count(*)::int from public.candidates),0,'Employee cannot read candidate records');
select is((select count(*)::int from public.employment_history),0,'Employee cannot read colleague employment history');
select is((select count(*)::int from public.leave_transactions),0,'Employee cannot read colleague leave ledger');
select is((select count(*)::int from public.organisation_members where organisation_id='30000000-0000-4000-8000-000000000001'),2,'Member can see organisation membership list (not secrets)');

-- A plain employee cannot elevate their role through direct membership update.
update public.organisation_members set role='owner'
where organisation_id='30000000-0000-4000-8000-000000000001'
  and user_id='10000000-0000-4000-8000-000000000001';
reset role;
select is((select role from public.organisation_members
  where organisation_id='30000000-0000-4000-8000-000000000001'
    and user_id='10000000-0000-4000-8000-000000000001'),'employee','Employee cannot self-promote to owner');
select throws_ok(
  $$update public.leave_transactions set quantity=99 where organisation_id='30000000-0000-4000-8000-000000000001'$$,
  '55000', 'Rows in leave_transactions are append-only; insert a correcting/reversal row instead',
  'Leave ledger rejects updates even from privileged SQL'
);
select throws_ok(
  $$delete from public.audit_logs where organisation_id='30000000-0000-4000-8000-000000000001'$$,
  '55000', 'Rows in audit_logs are append-only; insert a correcting/reversal row instead',
  'Audit log rejects deletes'
);

select * from finish();
rollback;

-- Optional development-only seed. Do not run against production.
-- Create organisations/users via application flows; this seed intentionally
-- does not fabricate auth.users identities.
insert into public.plans (code,name,monthly_price_cents,currency,employee_limit,features)
values
 ('starter','Starter',29900,'ZAR',10,'{"employee_management":true,"leave_management":true,"basic_reports":true}'),
 ('growth','Growth',69900,'ZAR',30,'{"employee_management":true,"leave_management":true,"attendance":true,"documents":true,"recruitment":true,"performance":true}'),
 ('business','Business',149900,'ZAR',100,'{"employee_management":true,"leave_management":true,"attendance":true,"documents":true,"recruitment":true,"performance":true,"advanced_reports":true}')
on conflict (code) do nothing;

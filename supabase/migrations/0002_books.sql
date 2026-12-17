-- KME Accounting: the books for the company, saved as one document that only the Owner can change.
-- Everyone signed in can read it. A version number stops two saves from overwriting each other.

create table if not exists public.books_docs (
  id text primary key check (id = 'company'),
  data jsonb not null check (jsonb_typeof(data) = 'object'),
  version int not null default 1,
  updated_by uuid references public.profiles (id),
  updated_at timestamptz not null default now()
);

-- Annual totals that other KME apps (BI) read. Written by the Owner when the books are saved.
create table if not exists public.books_summary (
  id text primary key check (id = 'company'),
  data jsonb not null check (jsonb_typeof(data) = 'object'),
  updated_at timestamptz not null default now()
);

create or replace function public.books_docs_guard() returns trigger
language plpgsql as
$$
begin
  new.id := 'company'; new.updated_by := auth.uid(); new.updated_at := now();
  if length(new.data::text) > 3000000 then raise exception 'These books are too large to save.'; end if;
  if jsonb_typeof(new.data -> 'person') is distinct from 'object' or jsonb_typeof(new.data -> 'business') is distinct from 'object' or jsonb_typeof(new.data -> 'tax') is distinct from 'object' then
    raise exception 'These do not look like KME Accounting books.';
  end if;
  if tg_op = 'INSERT' then
    new.version := 1;
  else
    if new.version <> old.version + 1 then raise exception 'Someone else saved first. Reload to see their changes.'; end if;
  end if;
  return new;
end
$$;
drop trigger if exists books_docs_guard on public.books_docs;
create trigger books_docs_guard before insert or update on public.books_docs for each row execute function public.books_docs_guard();

create or replace function public.books_summary_guard() returns trigger
language plpgsql as
$$
begin
  new.id := 'company'; new.updated_at := now();
  return new;
end
$$;
drop trigger if exists books_summary_guard on public.books_summary;
create trigger books_summary_guard before insert or update on public.books_summary for each row execute function public.books_summary_guard();

do $$
declare t text;
begin
  foreach t in array array['books_docs', 'books_summary'] loop
    execute format('alter table public.%I enable row level security', t);
    execute format('drop policy if exists "staff read" on public.%I', t);
    execute format('create policy "staff read" on public.%I for select to authenticated using (public.is_staff())', t);
    execute format('drop policy if exists "owner adds" on public.%I', t);
    execute format('create policy "owner adds" on public.%I for insert to authenticated with check (public.is_owner())', t);
    execute format('drop policy if exists "owner edits" on public.%I', t);
    execute format('create policy "owner edits" on public.%I for update to authenticated using (public.is_owner()) with check (public.is_owner())', t);
    execute format('grant select, insert, update on public.%I to authenticated', t);
  end loop;
end $$;

do $$
begin
  if exists (select 1 from pg_publication where pubname = 'supabase_realtime') then
    alter publication supabase_realtime add table public.books_docs;
  end if;
exception when duplicate_object then null;
end $$;

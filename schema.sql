-- Run in Supabase SQL Editor. Email OTP auth must be enabled.
create table if not exists public.coreflow_records (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  kind text not null check (kind in ('checkin','zone','loop','decision','practice','journal')),
  payload jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);
create index if not exists coreflow_records_user_kind on public.coreflow_records(user_id,kind,created_at desc);
create table if not exists public.coreflow_feedback (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  rating integer not null check (rating between 1 and 5),
  helpful text not null default '',
  friction text not null default '',
  suggestion text not null default '',
  created_at timestamptz not null default now()
);
alter table public.coreflow_records enable row level security;
alter table public.coreflow_feedback enable row level security;
revoke all on public.coreflow_records, public.coreflow_feedback from anon;
grant select, insert, update, delete on public.coreflow_records to authenticated;
grant select, insert on public.coreflow_feedback to authenticated;
create policy "read own records" on public.coreflow_records for select to authenticated using ((select auth.uid()) = user_id);
create policy "insert own records" on public.coreflow_records for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "update own records" on public.coreflow_records for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "delete own records" on public.coreflow_records for delete to authenticated using ((select auth.uid()) = user_id);
create policy "read own feedback" on public.coreflow_feedback for select to authenticated using ((select auth.uid()) = user_id);
create policy "submit own feedback" on public.coreflow_feedback for insert to authenticated with check ((select auth.uid()) = user_id);
-- No public cross-user read access. Feedback is viewed by the project owner in Supabase dashboard.

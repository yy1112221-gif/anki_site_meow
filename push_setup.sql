-- MEOWCA! 웹 푸시 알림(12-05). Supabase → SQL Editor 에 붙여넣고 Run (1번만). mail_setup.sql 다음에.
-- 저장: 브라우저가 준 푸시 주소(endpoint·키) + 마지막 공부일·연속·출석 숫자. 이메일·단어장 없음
-- 발송은 mail-nudge 함수의 매일 19시 회차가 같이 함(쉬는 날 1·2·3·5·7·14·30일째). Secrets: VAPID_PUBLIC_KEY, VAPID_PRIVATE_KEY
create table if not exists public.push_sub (
  id bigint generated always as identity primary key,
  endpoint text not null unique, p256dh text not null, auth text not null,
  lang text not null default 'ko', tz text, tok uuid not null default gen_random_uuid(),
  last_study date, streak int default 0, days int default 0, next_d int, next_name text,
  sent_at timestamptz, sent_n int not null default 0, last_kind text,
  created_at timestamptz not null default now()
);
create unique index if not exists push_sub_tok on public.push_sub (tok);
alter table public.push_sub enable row level security;
revoke all on public.push_sub from anon, authenticated;
create or replace function public.push_ping(p_tok uuid, p_last date, p_streak int, p_days int, p_next_d int, p_next_name text)
returns void language sql security definer set search_path = public as $$
  update push_sub set last_study = greatest(coalesce(last_study, p_last), p_last), streak = least(greatest(p_streak, 0), 10000), days = least(greatest(p_days, 0), 10000),
    next_d = p_next_d, next_name = left(p_next_name, 60) where tok = p_tok;
$$;
create or replace function public.push_unsub(p_tok uuid)
returns boolean language plpgsql security definer set search_path = public as $$
declare n int; begin delete from push_sub where tok = p_tok; get diagnostics n = row_count; return n > 0; end; $$;
revoke all on function public.push_ping(uuid, date, int, int, int, text) from public;
revoke all on function public.push_unsub(uuid) from public;
grant execute on function public.push_ping(uuid, date, int, int, int, text) to anon;
grant execute on function public.push_unsub(uuid) to anon;
-- 보는 법: select count(*) from push_sub;  select kind, count(*), count(*) filter (where ok) from mail_log where kind like 'push_%' group by 1;
--         푸시 보고 온 방문: select p->>'cnt', count(distinct dev) from events where n='open' and p->>'src'='push' group by 1;

-- MEOWCA! 학습 알림 메일(수신 동의한 사람만). Supabase → SQL Editor 에 붙여넣고 Run (1번만)
-- 저장: 이메일 주소 + 마지막 공부일·연속·누적 출석 숫자(메일 문구용). 단어장·학습 내용은 받지 않음
-- 흐름: 앱 「받기」 → mail-nudge 함수(act=sub)가 행을 만들고 확인 메일 → 메일 「받을게」(mail.html?c=) → 매일 19시(한국·일본) 쉬는 사람에게만 한 통
create extension if not exists pgcrypto;
create table if not exists public.mail_sub (
  id bigint generated always as identity primary key,
  email text not null,
  lang text not null default 'ko',          -- ko / ja
  tz text,
  tok uuid not null default gen_random_uuid(),   -- 앱이 가진 관리용 열쇠(공부일 알림·끄기)
  utok uuid not null default gen_random_uuid(),  -- 메일 링크용 열쇠(확인·수신 거부)
  consent_ver text not null,                 -- 동의 문구 버전
  consent_at timestamptz not null default now(),
  confirmed_at timestamptz,                  -- 확인 메일 링크를 눌러야 발송 시작
  last_study date, streak int default 0, days int default 0, next_d int, next_name text,
  sent_at timestamptz, sent_n int not null default 0, last_kind text,
  unsub_at timestamptz,
  created_at timestamptz not null default now()
);
create unique index if not exists mail_sub_email on public.mail_sub (lower(email));
create unique index if not exists mail_sub_tok on public.mail_sub (tok);
create unique index if not exists mail_sub_utok on public.mail_sub (utok);
create table if not exists public.mail_log (id bigint generated always as identity primary key, at timestamptz not null default now(), sub_id bigint, kind text, ok boolean, err text);
alter table public.mail_sub enable row level security; alter table public.mail_log enable row level security;
revoke all on public.mail_sub from anon, authenticated; revoke all on public.mail_log from anon, authenticated;

-- 공부한 날 앱이 부름(관리 열쇠로만)
create or replace function public.mail_ping(p_tok uuid, p_last date, p_streak int, p_days int, p_next_d int, p_next_name text)
returns void language sql security definer set search_path = public as $$
  update mail_sub set last_study = greatest(coalesce(last_study, p_last), p_last), streak = least(greatest(p_streak, 0), 10000), days = least(greatest(p_days, 0), 10000),
    next_d = p_next_d, next_name = left(p_next_name, 60) where tok = p_tok and unsub_at is null;
$$;
-- 수신 거부: 앱(관리 열쇠) 또는 메일 링크(utok). 주소는 바로 지움(기록용 행만 남김)
create or replace function public.mail_unsub(p_tok uuid)
returns boolean language plpgsql security definer set search_path = public as $$
declare n int; begin
  update mail_sub set unsub_at = now(), email = 'deleted-' || id || '@invalid', confirmed_at = null where (tok = p_tok or utok = p_tok) and unsub_at is null;
  get diagnostics n = row_count; return n > 0; end; $$;
-- 확인 메일 링크
create or replace function public.mail_confirm(p_utok uuid)
returns boolean language plpgsql security definer set search_path = public as $$
declare n int; begin
  update mail_sub set confirmed_at = coalesce(confirmed_at, now()) where utok = p_utok and unsub_at is null;
  get diagnostics n = row_count; return n > 0; end; $$;
revoke all on function public.mail_ping(uuid, date, int, int, int, text) from public;
revoke all on function public.mail_unsub(uuid) from public;
revoke all on function public.mail_confirm(uuid) from public;
grant execute on function public.mail_ping(uuid, date, int, int, int, text) to anon;
grant execute on function public.mail_unsub(uuid) to anon;
grant execute on function public.mail_confirm(uuid) to anon;

-- 매일 저녁 7시(한국·일본 = UTC 10시)에 발송 함수 호출 — pg_cron·pg_net 확장(Database → Extensions에서 켬)
-- <CRON_KEY> 는 Edge Function Secrets 의 MAIL_CRON_KEY 와 같은 아무 긴 문자열
-- select cron.schedule('mail-nudge-daily', '0 10 * * *', $$
--   select net.http_post(url := 'https://cgupivfptuzqyadhqhiz.supabase.co/functions/v1/mail-nudge',
--     headers := '{"content-type":"application/json"}'::jsonb, body := '{"act":"daily","key":"<CRON_KEY>"}'::jsonb);
-- $$);

-- 보는 법 (SQL Editor):
-- 신청·확인·거부 수:   select count(*) filter (where unsub_at is null) on_, count(confirmed_at) confirmed, count(unsub_at) unsub from mail_sub;
-- 종류별 발송:         select kind, count(*), count(*) filter (where ok) from mail_log group by 1;
-- 메일 보고 돌아온 사람: select p->>'cnt' kind, count(distinct dev) from events where n='open' and p->>'src'='mail' group by 1;

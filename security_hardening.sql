-- MEOWCA 보안 보강 (11-29 보안 점검) — Supabase SQL Editor에 전체 붙여넣고 Run (여러 번 실행해도 안전)
-- 먼저 이 파일들이 실행돼 있어야 함: supabase_setup.sql · fb_admin_setup.sql · friends_setup.sql (nick_setup·pay_setup이 있으면 그대로 둠)
-- 무엇을 막나
--  ① 동기화 코드 맞히기(총당첨): 없는 코드를 찾는 요청이 한 IP에서 1시간에 200번을 넘으면 그 IP는 1시간 동안 조회가 막힘(정상 사용자는 첫 동기화 때 1번만 「없음」)
--  ② 운영자 암호 맞히기: 틀린 암호가 1시간에 10번이 넘으면 1시간 동안 운영자 함수(문의·결제·회원 이메일 목록) 전체가 잠김
--  ③ 친구에게 보이는 값: 학습 현황은 숫자 2개 + 언어 코드만, 털 이름은 정해진 글자만 저장(이상한 값을 넣어도 다른 사람 화면에 안 감)
-- 사용자 데이터(vocab_sync·fr_profile 등)는 지우거나 바꾸지 않는다. 새 표 sec_hit(시도 기록, 하루 지나면 지움)만 추가.

create table if not exists public.sec_hit (
  k  text not null,            -- 'sync' | 'admin'
  ip text not null,
  at timestamptz not null default now()
);
create index if not exists sec_hit_k_ip_at on public.sec_hit (k, ip, at);
alter table public.sec_hit enable row level security;
revoke all on public.sec_hit from anon, authenticated;

-- 요청 IP (Supabase API가 넘겨 주는 헤더, 없으면 'na')
create or replace function public.sec_ip() returns text language sql stable as $$
  select coalesce(nullif(split_part(coalesce(current_setting('request.headers', true)::json ->> 'x-forwarded-for', ''), ',', 1), ''), 'na');
$$;
revoke all on function public.sec_ip() from public;

-- ① 동기화 조회: 있으면 그대로, 없으면 「없음」 기록 · 한 IP 1시간 200번 넘으면 막음
create or replace function public.sync_get(p_id text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare r jsonb; v_ip text := sec_ip();
begin
  if (select count(*) from sec_hit where k = 'sync' and sec_hit.ip = v_ip and at > now() - interval '1 hour') >= 200 then
    raise exception 'too many tries';
  end if;
  select jsonb_build_object('data', data, 'updated_at', updated_at) into r from vocab_sync where id = p_id;
  if r is null then
    insert into sec_hit(k, ip) values ('sync', v_ip);
    delete from sec_hit where at < now() - interval '1 day';
  end if;
  return r;
end $$;

revoke all on function public.sync_get(text) from public;
grant execute on function public.sync_get(text) to anon;

-- ② 운영자 암호: 1시간에 틀린 시도 10번이 넘으면 전체 잠금(맞는 암호도 1시간 거절)
create or replace function public.fb_admin_ok(p_secret text) returns boolean
language plpgsql security definer set search_path = public as $$
declare ok boolean;
begin
  if (select count(*) from sec_hit where k = 'admin' and at > now() - interval '1 hour') >= 10 then return false; end if;
  select exists(select 1 from fb_admin where k = encode(sha256(convert_to(coalesce(p_secret, ''), 'UTF8')), 'hex')) into ok;
  if not ok then insert into sec_hit(k, ip) values ('admin', sec_ip()); end if;
  return ok;
end $$;
revoke all on function public.fb_admin_ok(text) from public;

-- ③ 친구 프로필: 공개 학습 현황은 {st, wk, lang}만, 털은 영문 소문자·숫자·_ 24자까지
create or replace function public.fr_clean_stats(p jsonb) returns jsonb language sql immutable as $$
  select case when p is null or jsonb_typeof(p) <> 'object' then null else jsonb_build_object(
    'st',   least(99999, greatest(0, coalesce(case when (p ->> 'st') ~ '^\d{1,6}$' then (p ->> 'st')::int end, 0))),
    'wk',   least(99999, greatest(0, coalesce(case when (p ->> 'wk') ~ '^\d{1,6}$' then (p ->> 'wk')::int end, 0))),
    'lang', case when (p ->> 'lang') ~ '^[a-z]{2}$' then p ->> 'lang' else '' end) end;
$$;
revoke all on function public.fr_clean_stats(jsonb) from public;

create or replace function public.fr_sync(p_key text, p_nick text, p_fur text, p_share_stats boolean, p_share_bday boolean, p_bday text, p_stats jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare o text := fr_owner(p_key); bd text := nullif(btrim(coalesce(p_bday, '')), ''); fu text := coalesce(p_fur, '');
begin
  if o is null then return jsonb_build_object('err', 'bad'); end if;
  if bd is not null and bd !~ '^(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$' then bd := null; end if;
  if fu !~ '^[a-z0-9_]{0,24}$' then fu := ''; end if;
  insert into fr_profile(owner, nick, fur, share_stats, share_bday, bday, stats, at)
  values (o, left(coalesce(p_nick, ''), 24), fu, coalesce(p_share_stats, false), coalesce(p_share_bday, false),
          case when p_share_bday then bd end, case when p_share_stats then fr_clean_stats(p_stats) end, now())
  on conflict (owner) do update set nick = excluded.nick, fur = excluded.fur, share_stats = excluded.share_stats, share_bday = excluded.share_bday,
          bday = excluded.bday, stats = excluded.stats, at = now();
  return jsonb_build_object('list', coalesce((
    select jsonb_agg(jsonb_build_object('id', f.owner, 'nick', f.nick, 'fur', f.fur,
             'stats', case when f.share_stats then fr_clean_stats(f.stats) end, 'bday', case when f.share_bday then f.bday end, 'since', l.created) order by l.created)
    from fr_link l join fr_profile f on f.owner = case when l.a = o then l.b else l.a end
    where (l.a = o or l.b = o) and l.status = 'ok'), '[]'::jsonb));
end $$;

-- 이미 저장된 친구 현황도 한 번 정리(학습 현황 숫자 외 값 제거, 이상한 털 이름 비움)
update public.fr_profile set stats = public.fr_clean_stats(stats) where stats is not null;
update public.fr_profile set fur = '' where fur !~ '^[a-z0-9_]{0,24}$';

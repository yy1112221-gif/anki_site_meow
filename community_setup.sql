-- MEOWCA! 단어 광장(커뮤니티): 내 단어 올리기 · 담기 · 좋아요/별로예요/틀렸어요 · 월·분기·연·GOAT 랭킹 · 배지 · 프로필
-- Supabase → SQL Editor → New query → 전체 붙여넣기 → Run (여러 번 실행해도 안전)
-- 주인 구분은 닉네임·친구와 같은 방식: 기기 데이터 안의 비밀키(nick.key)의 sha256 해시. 표는 직접 못 읽고 아래 함수로만.
--
-- ▶ 검수 후 공개로 바꾸기:   update public.com_setting set v = 'on'  where k = 'review';
--   (다시 바로 공개:          update public.com_setting set v = 'off' where k = 'review';)
--   검수 대기 글은 운영자 함수 com_admin_list / com_admin_set 으로 승인('published')·숨김('hidden').
-- ▶ 「틀렸어요」 몇 명이면 자동 숨김: update public.com_setting set v = '3' where k = 'hide_at';

create table if not exists public.com_setting (k text primary key, v text not null);
insert into public.com_setting(k, v) values ('review', 'off'), ('hide_at', '3') on conflict (k) do nothing;

create table if not exists public.com_profile (
  owner  text primary key,                    -- sha256(nick.key)
  nick   text not null default '',
  fur    text not null default '',
  bio    text not null default '',            -- 한마디(60자)
  badge  text not null default '',            -- 대표 배지 키(m2026-12 / q2026-4 / y2026 / goat)
  pins   bigint[] not null default '{}',      -- 자랑 단어(내 글 id) 최대 3개
  at     timestamptz not null default now()
);
create table if not exists public.com_post (
  id         bigserial primary key,
  owner      text not null,
  lang       text not null,                   -- 배우는 언어(단어의 언어)
  ui         text not null,                   -- 뜻을 쓴 언어(ko/ja/en)
  word       text not null,
  word_l     text not null,                   -- 중복 확인용(소문자·공백 정리)
  meaning    text not null default '',
  example    text not null default '',
  example_tr text not null default '',
  alts       text[] not null default '{}',    -- 이것도 정답(비슷한 정답) 최대 5개
  has_img    boolean not null default false,
  status     text not null default 'published',   -- published | pending | hidden | deleted
  reason     text not null default '',
  n_take     int not null default 0,
  n_like     int not null default 0,
  n_meh      int not null default 0,
  n_err      int not null default 0,
  created    timestamptz not null default now()
);
create unique index if not exists com_post_dup on public.com_post(owner, lang, word_l) where status <> 'deleted';
create index if not exists com_post_feed on public.com_post(lang, status, created desc);
create index if not exists com_post_owner on public.com_post(owner, created desc);
create table if not exists public.com_img (
  post_id bigint primary key references public.com_post(id) on delete cascade,
  data    text not null check (length(data) <= 200000)
);
create table if not exists public.com_take (
  post_id bigint not null references public.com_post(id) on delete cascade,
  owner   text not null,
  at      timestamptz not null default now(),
  primary key (post_id, owner)
);
create index if not exists com_take_owner on public.com_take(owner, at);
create index if not exists com_take_at on public.com_take(at);
create table if not exists public.com_vote (
  post_id bigint not null references public.com_post(id) on delete cascade,
  owner   text not null,
  kind    text not null check (kind in ('like', 'meh', 'err')),
  note    text not null default '',
  at      timestamptz not null default now(),
  primary key (post_id, owner, kind)
);
create index if not exists com_vote_at on public.com_vote(at);
create table if not exists public.com_badge (
  owner  text not null,
  period text not null,                       -- m2026-12 / q2026-4 / y2026
  rank   int not null,
  score  int not null,
  primary key (owner, period)
);
alter table public.com_setting enable row level security;
alter table public.com_profile enable row level security;
alter table public.com_post    enable row level security;
alter table public.com_img     enable row level security;
alter table public.com_take    enable row level security;
alter table public.com_vote    enable row level security;
alter table public.com_badge   enable row level security;
revoke all on public.com_setting, public.com_profile, public.com_post, public.com_img, public.com_take, public.com_vote, public.com_badge from anon, authenticated;
revoke all on sequence public.com_post_id_seq from anon, authenticated;

create or replace function public.com_owner(p_key text) returns text language sql immutable as $$
  select case when p_key is null or length(p_key) < 20 then null else encode(sha256(convert_to(p_key, 'UTF8')), 'hex') end $$;
create or replace function public.com_clip(p text, n int) returns text language sql immutable as $$
  select left(btrim(regexp_replace(coalesce(p, ''), '[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', 'g')), n) $$;
create or replace function public.com_set(p_k text) returns text language sql stable security definer set search_path = public as $$
  select v from com_setting where k = p_k $$;

-- 기간(한국 시간): m=이번 달 q=이번 분기 y=올해 all=전체. p_ago=1이면 바로 앞 기간
create or replace function public.com_window(p_period text, p_ago int default 0, out t0 timestamptz, out t1 timestamptz, out pkey text)
language plpgsql stable as $$
declare n timestamp := (now() at time zone 'Asia/Seoul'); s timestamp; e timestamp;
begin
  if p_period = 'm' then s := date_trunc('month', n) - make_interval(months => p_ago); e := s + interval '1 month'; pkey := 'm' || to_char(s, 'YYYY-MM');
  elsif p_period = 'q' then s := date_trunc('quarter', n) - make_interval(months => 3 * p_ago); e := s + interval '3 months'; pkey := 'q' || to_char(s, 'YYYY') || '-' || to_char(s, 'Q');
  elsif p_period = 'y' then s := date_trunc('year', n) - make_interval(years => p_ago); e := s + interval '1 year'; pkey := 'y' || to_char(s, 'YYYY');
  else t0 := '-infinity'; t1 := 'infinity'; pkey := 'goat'; return; end if;
  t0 := s at time zone 'Asia/Seoul'; t1 := e at time zone 'Asia/Seoul';
end $$;

-- 점수: 다른 사람이 담음 +1, 좋아요 +3, 별로예요 −1 (자기 반응·숨긴 글 제외)
create or replace function public.com_scores(p_t0 timestamptz, p_t1 timestamptz)
returns table(owner text, score int, takes int, likes int, mehs int) language sql stable security definer set search_path = public as $$
  with ev as (
    select p.owner, 1 as tk, 0 as lk, 0 as mh from com_take t join com_post p on p.id = t.post_id
      where t.owner <> p.owner and p.status = 'published' and t.at >= p_t0 and t.at < p_t1
    union all
    select p.owner, 0, (v.kind = 'like')::int, (v.kind = 'meh')::int from com_vote v join com_post p on p.id = v.post_id
      where v.kind in ('like', 'meh') and v.owner <> p.owner and p.status = 'published' and v.at >= p_t0 and v.at < p_t1)
  select owner, (sum(tk) + 3 * sum(lk) - sum(mh))::int, sum(tk)::int, sum(lk)::int, sum(mh)::int from ev group by owner $$;

-- 끝난 기간의 10위 안에 배지 남기기(처음 랭킹을 연 사람이 한 번 계산)
create or replace function public.com_award() returns void language plpgsql security definer set search_path = public as $$
declare p text; w record;
begin
  foreach p in array array['m', 'q', 'y'] loop
    select * into w from com_window(p, 1);
    if exists(select 1 from com_setting where k = 'aw:' || w.pkey) then continue; end if;
    insert into com_setting(k, v) values ('aw:' || w.pkey, now()::text) on conflict (k) do nothing;
    if not found then continue; end if;
    insert into com_badge(owner, period, rank, score)
      select s.owner, w.pkey, rank() over (order by s.score desc), s.score from com_scores(w.t0, w.t1) s where s.score > 0 order by s.score desc limit 10
      on conflict do nothing;
  end loop;
end $$;

create or replace function public.com_prof_touch(o text, p_nick text, p_fur text) returns void language sql security definer set search_path = public as $$
  insert into com_profile(owner, nick, fur) values (o, com_clip(p_nick, 24), com_clip(p_fur, 24))
  on conflict (owner) do update set nick = case when excluded.nick <> '' then excluded.nick else com_profile.nick end,
    fur = case when excluded.fur <> '' then excluded.fur else com_profile.fur end, at = now() $$;

-- 글 모양(목록·프로필 공통)
create or replace function public.com_card(p com_post, me text) returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('id', p.id, 'lang', p.lang, 'ui', p.ui, 'w', p.word, 'm', p.meaning, 'ex', p.example, 'tr', p.example_tr, 'alts', to_jsonb(p.alts),
    'img', p.has_img, 'st', p.status, 'at', p.created, 'take', p.n_take, 'like', p.n_like, 'meh', p.n_meh, 'err', p.n_err, 'mine', p.owner = me,
    'by', jsonb_build_object('id', p.owner, 'nick', coalesce(f.nick, ''), 'fur', coalesce(f.fur, ''), 'badge', coalesce(f.badge, '')),
    'taken', exists(select 1 from com_take t where t.post_id = p.id and t.owner = me),
    'my', coalesce((select jsonb_agg(v.kind) from com_vote v where v.post_id = p.id and v.owner = me), '[]'::jsonb))
  from (select 1) z left join com_profile f on f.owner = p.owner $$;

-- 올리기. 하루 30개, 같은 단어(같은 언어) 한 번. 검수 켜져 있으면 pending
create or replace function public.com_post_add(p_key text, p_nick text, p_fur text, p_lang text, p_ui text, p_word text, p_meaning text,
  p_example text, p_example_tr text, p_alts text[], p_img text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare o text := com_owner(p_key); w text := com_clip(p_word, 60); wl text; al text[]; st text; nid bigint; dup bigint;
begin
  if o is null then return jsonb_build_object('err', 'bad'); end if;
  if coalesce(p_lang, '') !~ '^[a-z]{2}$' or coalesce(p_ui, '') !~ '^(ko|ja|en)$' or w = '' then return jsonb_build_object('err', 'bad'); end if;
  if com_clip(p_meaning, 80) = '' and com_clip(p_example, 160) = '' then return jsonb_build_object('err', 'empty'); end if;
  if p_img is not null and p_img <> '' and (length(p_img) > 200000 or p_img !~ '^data:image/(webp|jpeg|png);base64,[A-Za-z0-9+/=]+$') then return jsonb_build_object('err', 'img'); end if;
  if (select count(*) from com_post where owner = o and created > now() - interval '1 day') >= 30 then return jsonb_build_object('err', 'limit'); end if;
  wl := lower(regexp_replace(w, '\s+', ' ', 'g'));
  select id into dup from com_post where owner = o and lang = p_lang and word_l = wl and status <> 'deleted';
  if dup is not null then return jsonb_build_object('err', 'dup', 'id', dup); end if;
  select coalesce(array_agg(distinct a), '{}') into al from (select com_clip(x, 60) a from unnest(coalesce(p_alts, '{}')) x limit 8) z where a <> '' and lower(a) <> wl;
  al := al[1:5];
  st := case when com_set('review') = 'on' then 'pending' else 'published' end;
  perform com_prof_touch(o, p_nick, p_fur);
  insert into com_post(owner, lang, ui, word, word_l, meaning, example, example_tr, alts, has_img, status)
    values (o, p_lang, p_ui, w, wl, com_clip(p_meaning, 80), com_clip(p_example, 160), com_clip(p_example_tr, 160), al, coalesce(p_img, '') <> '', st)
    returning id into nid;
  if coalesce(p_img, '') <> '' then insert into com_img(post_id, data) values (nid, p_img); end if;
  return jsonb_build_object('id', nid, 'st', st);
end $$;

-- 내 글 내리기
create or replace function public.com_post_del(p_key text, p_id bigint) returns text language plpgsql security definer set search_path = public as $$
declare o text := com_owner(p_key);
begin
  if o is null then return 'bad'; end if;
  update com_post set status = 'deleted' where id = p_id and owner = o and status <> 'deleted';
  delete from com_img where post_id = p_id and exists(select 1 from com_post where id = p_id and owner = o);
  update com_profile set pins = array_remove(pins, p_id) where owner = o;
  return 'ok';
end $$;

-- 목록: p_sort new | hot(지난 30일 점수) . p_mine=true면 내 글(검수 대기·숨김 포함). 20개씩, p_off로 다음 쪽
create or replace function public.com_feed(p_key text, p_lang text, p_sort text, p_q text, p_off int, p_mine boolean default false)
returns jsonb language plpgsql security definer set search_path = public as $$
declare me text := coalesce(com_owner(p_key), ''); q text := lower(com_clip(p_q, 40)); off int := greatest(0, least(coalesce(p_off, 0), 400));
begin
  return coalesce((select jsonb_agg(com_card(p, me) order by ord) from (
    select p, row_number() over (order by
        case when p_sort = 'hot' then coalesce((select 3 * count(*) filter (where v.kind = 'like') - count(*) filter (where v.kind = 'meh')
          from com_vote v where v.post_id = p.id and v.at > now() - interval '30 days'), 0)
          + coalesce((select count(*) from com_take t where t.post_id = p.id and t.at > now() - interval '30 days'), 0) else 0 end desc,
        p.created desc) ord
    from com_post p
    where p.lang = p_lang
      and (case when p_mine then p.owner = me and p.status <> 'deleted' else p.status = 'published' or (p.owner = me and p.status = 'pending') end)
      and (q = '' or p.word_l like '%' || q || '%' or lower(p.meaning) like '%' || q || '%')
    order by ord offset off limit 20) z), '[]'::jsonb);
end $$;

create or replace function public.com_img_get(p_id bigint) returns text language sql stable security definer set search_path = public as $$
  select i.data from com_img i join com_post p on p.id = i.post_id where i.post_id = p_id and p.status in ('published', 'pending') $$;

-- 담기(내 글은 안 셈). 하루 300개까지
create or replace function public.com_take_add(p_key text, p_id bigint, p_nick text, p_fur text) returns text language plpgsql security definer set search_path = public as $$
declare o text := com_owner(p_key); po text;
begin
  if o is null then return 'bad'; end if;
  select owner into po from com_post where id = p_id and status = 'published';
  if po is null then return 'none'; end if;
  if po = o then return 'self'; end if;
  if (select count(*) from com_take where owner = o and at > now() - interval '1 day') >= 300 then return 'limit'; end if;
  perform com_prof_touch(o, p_nick, p_fur);
  insert into com_take(post_id, owner) values (p_id, o) on conflict do nothing;
  if not found then return 'dup'; end if;
  update com_post set n_take = n_take + 1 where id = p_id;
  return 'ok';
end $$;

-- 반응: like / meh (둘 중 하나, none이면 지움) · err(틀렸어요 + 한 줄). 담은 사람만, 내 글엔 못 함.
-- 틀렸어요가 hide_at명 이상이면 자동 숨김(reason=reports)
create or replace function public.com_vote_set(p_key text, p_id bigint, p_kind text, p_note text) returns jsonb language plpgsql security definer set search_path = public as $$
declare o text := com_owner(p_key); p com_post%rowtype;
begin
  if o is null or p_kind not in ('like', 'meh', 'none', 'err', 'unerr') then return jsonb_build_object('err', 'bad'); end if;
  select * into p from com_post where id = p_id and status in ('published', 'pending');
  if not found then return jsonb_build_object('err', 'none'); end if;
  if p.owner = o then return jsonb_build_object('err', 'self'); end if;
  if not exists(select 1 from com_take where post_id = p_id and owner = o) then return jsonb_build_object('err', 'take'); end if;
  if p_kind in ('like', 'meh', 'none') then
    delete from com_vote where post_id = p_id and owner = o and kind in ('like', 'meh') and kind <> p_kind;
    if p_kind <> 'none' then insert into com_vote(post_id, owner, kind) values (p_id, o, p_kind) on conflict do nothing; end if;
  elsif p_kind = 'err' then
    insert into com_vote(post_id, owner, kind, note) values (p_id, o, 'err', com_clip(p_note, 80))
      on conflict (post_id, owner, kind) do update set note = excluded.note, at = now();
  else
    delete from com_vote where post_id = p_id and owner = o and kind = 'err';
  end if;
  update com_post set n_like = (select count(*) from com_vote where post_id = p_id and kind = 'like'),
    n_meh = (select count(*) from com_vote where post_id = p_id and kind = 'meh'),
    n_err = (select count(*) from com_vote where post_id = p_id and kind = 'err') where id = p_id returning * into p;
  if p.status = 'published' and p.n_err >= coalesce(nullif(com_set('hide_at'), '')::int, 3) then
    update com_post set status = 'hidden', reason = 'reports' where id = p_id returning * into p;
  end if;
  return jsonb_build_object('like', p.n_like, 'meh', p.n_meh, 'err', p.n_err, 'st', p.status,
    'my', coalesce((select jsonb_agg(kind) from com_vote where post_id = p_id and owner = o), '[]'::jsonb));
end $$;

-- 내 글에 달린 「틀렸어요」 한 줄들(고치라고 보여 줌)
create or replace function public.com_err_list(p_key text, p_id bigint) returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('note', v.note, 'at', v.at) order by v.at desc), '[]'::jsonb)
  from com_vote v join com_post p on p.id = v.post_id where v.post_id = p_id and v.kind = 'err' and p.owner = com_owner(p_key) $$;

-- 랭킹: p_period m | q | y | all. 상위 50 + 내 순위
create or replace function public.com_rank(p_key text, p_period text) returns jsonb language plpgsql security definer set search_path = public as $$
declare me text := coalesce(com_owner(p_key), ''); w record; r jsonb; mine jsonb;
begin
  perform com_award();
  select * into w from com_window(coalesce(p_period, 'm'));
  with s as (select s.*, rank() over (order by s.score desc) rk from com_scores(w.t0, w.t1) s where s.score > 0)
  select coalesce(jsonb_agg(jsonb_build_object('rk', s.rk, 'id', s.owner, 'nick', coalesce(f.nick, ''), 'fur', coalesce(f.fur, ''), 'badge', coalesce(f.badge, ''),
           'score', s.score, 'take', s.takes, 'like', s.likes) order by s.rk, s.owner) filter (where s.rk <= 50), '[]'::jsonb),
         (select jsonb_build_object('rk', s2.rk, 'score', s2.score) from s s2 where s2.owner = me)
    into r, mine from s left join com_profile f on f.owner = s.owner;
  return jsonb_build_object('period', w.pkey, 'from', w.t0, 'to', w.t1, 'list', r, 'me', mine);
end $$;

-- 프로필 보기(아무나): 닉네임·한마디·대표 배지·배지 전부·자랑 단어·숫자·최근 글
create or replace function public.com_profile_get(p_key text, p_id text) returns jsonb language plpgsql security definer set search_path = public as $$
declare me text := coalesce(com_owner(p_key), ''); pid text := coalesce(nullif(p_id, ''), me); f com_profile%rowtype; g int;
begin
  perform com_award();
  select * into f from com_profile where owner = pid;
  select rk into g from (select s.owner, rank() over (order by s.score desc) rk from com_scores('-infinity', 'infinity') s where s.score > 0) z where z.owner = pid;
  return jsonb_build_object('id', pid, 'me', pid = me, 'nick', coalesce(f.nick, ''), 'fur', coalesce(f.fur, ''), 'bio', coalesce(f.bio, ''), 'badge', coalesce(f.badge, ''),
    'goat', g,
    'badges', coalesce((select jsonb_agg(jsonb_build_object('p', period, 'rk', rank) order by period desc) from com_badge where owner = pid), '[]'::jsonb),
    'pins', coalesce((select jsonb_agg(com_card(p, me) order by array_position(f.pins, p.id)) from com_post p where p.id = any(coalesce(f.pins, '{}')) and p.owner = pid and p.status = 'published'), '[]'::jsonb),
    'n', jsonb_build_object('post', (select count(*) from com_post where owner = pid and status = 'published'),
      'take', (select coalesce(sum(n_take), 0) from com_post where owner = pid and status = 'published'),
      'like', (select coalesce(sum(n_like), 0) from com_post where owner = pid and status = 'published')),
    'recent', coalesce((select jsonb_agg(com_card(p, me) order by p.created desc) from (select * from com_post where owner = pid and status = 'published' order by created desc limit 10) p), '[]'::jsonb));
end $$;

-- 내 프로필 꾸미기. 대표 배지는 내가 받은 배지 또는 지금 GOAT 10위 안일 때 'goat'
create or replace function public.com_profile_set(p_key text, p_nick text, p_fur text, p_bio text, p_badge text, p_pins bigint[]) returns text
language plpgsql security definer set search_path = public as $$
declare o text := com_owner(p_key); b text := com_clip(p_badge, 16); ps bigint[];
begin
  if o is null then return 'bad'; end if;
  if b <> '' and b <> 'goat' and not exists(select 1 from com_badge where owner = o and period = b) then b := ''; end if;
  if b = 'goat' and not exists(select 1 from (select s.owner, rank() over (order by s.score desc) rk from com_scores('-infinity', 'infinity') s where s.score > 0) z where z.owner = o and z.rk <= 10) then b := ''; end if;
  select coalesce(array_agg(x order by ord), '{}') into ps from (select x, min(ord) ord from unnest(coalesce(p_pins, '{}')) with ordinality u(x, ord)
    where exists(select 1 from com_post where id = x and owner = o and status = 'published') group by x) z;
  ps := ps[1:3];
  perform com_prof_touch(o, p_nick, p_fur);
  update com_profile set bio = com_clip(p_bio, 60), badge = b, pins = ps, at = now() where owner = o;
  return 'ok';
end $$;

-- 내 기기 데이터 지우기·탈퇴용: 내 글·반응·프로필 삭제
create or replace function public.com_forget(p_key text) returns text language plpgsql security definer set search_path = public as $$
declare o text := com_owner(p_key);
begin
  if o is null then return 'bad'; end if;
  delete from com_vote where owner = o; delete from com_take where owner = o;
  delete from com_post where owner = o; delete from com_badge where owner = o; delete from com_profile where owner = o;
  return 'ok';
end $$;

-- 운영자: 검수 대기·숨김 목록 / 상태 바꾸기 / 검수 스위치. 운영자 비밀값 필요
create or replace function public.com_admin_list(p_secret text, p_status text) returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not fb_admin_ok(p_secret) then raise exception 'no'; end if;
  return jsonb_build_object('review', com_set('review'), 'list', coalesce((select jsonb_agg(com_card(p, '') || jsonb_build_object('reason', p.reason,
      'errs', (select coalesce(jsonb_agg(v.note), '[]'::jsonb) from com_vote v where v.post_id = p.id and v.kind = 'err')) order by p.created desc)
    from (select * from com_post where status = coalesce(p_status, 'pending') order by created desc limit 100) p), '[]'::jsonb));
end $$;
create or replace function public.com_admin_set(p_secret text, p_id bigint, p_status text) returns text language plpgsql security definer set search_path = public as $$
begin
  if not fb_admin_ok(p_secret) then raise exception 'no'; end if;
  if p_status not in ('published', 'pending', 'hidden', 'deleted') then return 'bad'; end if;
  update com_post set status = p_status, reason = case when p_status = 'published' then '' else 'admin' end where id = p_id;
  return 'ok';
end $$;
create or replace function public.com_admin_review(p_secret text, p_on boolean) returns text language plpgsql security definer set search_path = public as $$
begin
  if not fb_admin_ok(p_secret) then raise exception 'no'; end if;
  update com_setting set v = case when p_on then 'on' else 'off' end where k = 'review';
  return case when p_on then 'on' else 'off' end;
end $$;

do $$ declare f text; begin
  foreach f in array array['com_owner(text)', 'com_clip(text,integer)', 'com_set(text)', 'com_window(text,integer)', 'com_scores(timestamptz,timestamptz)', 'com_award()',
    'com_prof_touch(text,text,text)', 'com_card(com_post,text)', 'com_post_add(text,text,text,text,text,text,text,text,text,text[],text)', 'com_post_del(text,bigint)',
    'com_feed(text,text,text,text,integer,boolean)', 'com_img_get(bigint)', 'com_take_add(text,bigint,text,text)', 'com_vote_set(text,bigint,text,text)',
    'com_err_list(text,bigint)', 'com_rank(text,text)', 'com_profile_get(text,text)', 'com_profile_set(text,text,text,text,text,bigint[])', 'com_forget(text)',
    'com_admin_list(text,text)', 'com_admin_set(text,bigint,text)', 'com_admin_review(text,boolean)'] loop
    execute format('revoke all on function public.%s from public, anon, authenticated', f);
  end loop;
  foreach f in array array['com_post_add(text,text,text,text,text,text,text,text,text,text[],text)', 'com_post_del(text,bigint)',
    'com_feed(text,text,text,text,integer,boolean)', 'com_img_get(bigint)', 'com_take_add(text,bigint,text,text)', 'com_vote_set(text,bigint,text,text)',
    'com_err_list(text,bigint)', 'com_rank(text,text)', 'com_profile_get(text,text)', 'com_profile_set(text,text,text,text,text,bigint[])', 'com_forget(text)',
    'com_admin_list(text,text)', 'com_admin_set(text,bigint,text)', 'com_admin_review(text,boolean)'] loop
    execute format('grant execute on function public.%s to anon, authenticated', f);
  end loop;
end $$;

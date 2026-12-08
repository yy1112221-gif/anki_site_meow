-- community_setup.sql 동작 확인(로컬 Postgres 16, fb_admin_ok 가짜: 비밀값 's'). 실행: psql -v ON_ERROR_STOP=1 -f community_setup.sql -f 이 파일
\set A '''aaaaaaaaaaaaaaaaaaaaaaaaa'''
\set B '''bbbbbbbbbbbbbbbbbbbbbbbbb'''
\set C '''ccccccccccccccccccccccccc'''
\set D '''ddddddddddddddddddddddddd'''
truncate com_post, com_take, com_vote, com_badge, com_profile, com_img restart identity cascade;
delete from com_setting where k like 'aw:%'; update com_setting set v = 'off' where k = 'review'; update com_setting set v = '3' where k = 'hide_at';
set role anon;
do $$ begin begin perform * from com_post; raise exception 'TABLE READABLE'; exception when insufficient_privilege then null; end; end $$;
do $$ begin begin perform com_scores('-infinity', 'infinity'); raise exception 'HELPER CALLABLE'; exception when insufficient_privilege then null; end; end $$;
select 'add1' t, com_post_add(:A, 'Aki', '', 'ja', 'ko', 'それは草', '그거 개웃기다', 'それは草。', '그거 개웃기다ㅋㅋ', array['草', 'くさ', 'それは草', ''], 'data:image/webp;base64,AAAA');
select 'dup' t, com_post_add(:A, 'Aki', '', 'ja', 'ko', ' それは草 ', 'x', '', '', null, null)->>'err' = 'dup' ok;
select 'badimg' t, com_post_add(:A, 'Aki', '', 'ja', 'ko', 'エモい', 'x', '', '', null, 'javascript:alert(1)')->>'err' = 'img' ok;
select 'badkey' t, com_post_add('short', 'x', '', 'ja', 'ko', 'w', 'm', '', '', null, null)->>'err' = 'bad' ok;
select 'add2' t, com_post_add(:B, 'Bo', '', 'ja', 'ko', 'エモい', '감성적이다', '', '', null, null)->>'st' = 'published' ok;
select 'alts' t, (com_feed(:C, 'ja', 'new', '', 0)->1->'alts') = '["くさ", "草"]'::jsonb ok;
select 'img' t, com_img_get(1) = 'data:image/webp;base64,AAAA' ok;
select 'take_self' t, com_take_add(:A, 1, '', '') = 'self' ok;
select 'take' t, com_take_add(:B, 1, 'Bo', '') = 'ok' and com_take_add(:B, 1, '', '') = 'dup' and com_take_add(:C, 1, 'Cy', '') = 'ok' ok;
select 'vote_notake' t, com_vote_set(:D, 1, 'like', '')->>'err' = 'take' ok;
select 'like' t, (com_vote_set(:B, 1, 'like', '')->>'like')::int = 1 ok;
select 'meh_swap' t, (com_vote_set(:B, 1, 'meh', '')) @> '{"like":0,"meh":1}' ok;
select 'like2' t, (com_vote_set(:B, 1, 'like', '')) @> '{"like":1,"meh":0}' and (com_vote_set(:C, 1, 'like', ''))  @> '{"like":2}' ok;
select 'self_vote' t, com_vote_set(:A, 1, 'like', '')->>'err' = 'self' ok;
select 'rank' t, (com_rank(:A, 'm')->'list'->0) @> '{"rk":1,"nick":"Aki","score":8}' and (com_rank(:A, 'all')->'me') @> '{"rk":1}' ok;
select 'hot' t, (com_feed(:C, 'ja', 'hot', '', 0)->0->>'w') = 'それは草' ok;
select 'search' t, jsonb_array_length(com_feed(:C, 'ja', 'new', '감성', 0)) = 1 ok;
select 'card_flags' t, (com_feed(:B, 'ja', 'new', '', 0)->1) @> '{"taken":true,"my":["like"],"mine":false}' ok;
-- 신고 3명 → 자동 숨김
select com_take_add(:D, 2, 'Dd', ''), com_take_add(:A, 2, '', ''), com_take_add(:C, 2, '', '');
select 'err1' t, (com_vote_set(:D, 2, 'err', '뜻이 틀렸어요')->>'st') = 'published' ok;
select 'errlist' t, jsonb_array_length(com_err_list(:B, 2)) = 1 and jsonb_array_length(com_err_list(:A, 2)) = 0 ok;
select com_vote_set(:A, 2, 'err', 'x'), com_vote_set(:A, 2, 'err', 'x2');
select 'err_same_person' t, (com_vote_set(:A, 2, 'err', 'x3')->>'st') = 'published' ok;
select 'err3_hide' t, (com_vote_set(:C, 2, 'err', 'y')->>'st') = 'hidden' ok;
select 'hidden_gone' t, jsonb_array_length(com_feed(:C, 'ja', 'new', '', 0)) = 1 and jsonb_array_length(com_feed(:B, 'ja', 'new', '', 0, true)) = 1 ok;
-- 프로필
select 'pset' t, com_profile_set(:A, 'Aki', 'fur_x', '유행어 장인 <b>', 'goat', array[1, 2, 1]::bigint[]) = 'ok' ok;
select 'pget' t, (com_profile_get(:C, encode(sha256(convert_to(:A, 'UTF8')), 'hex'))) @> '{"bio":"유행어 장인 <b>","badge":"goat","goat":1,"me":false}'
  and jsonb_array_length(com_profile_get(:C, encode(sha256(convert_to(:A, 'UTF8')), 'hex'))->'pins') = 1 ok;
select 'badge_fake' t, com_profile_set(:D, 'Dd', '', '', 'm2020-01', null) = 'ok' and (com_profile_get(:D, '')->>'badge') = '' ok;
select 'del' t, com_post_del(:A, 1) = 'ok' ok;
select 'del_feed' t, com_feed(:C, 'ja', 'new', '', 0) = '[]'::jsonb ok;
select 'del_img' t, com_img_get(1) is null ok;
select 're_add_after_del' t, com_post_add(:A, 'Aki', '', 'ja', 'ko', 'それは草', 'm', '', '', null, null) ? 'id' ok;
-- 운영자
do $$ begin begin perform com_admin_review('wrong', true); raise exception 'ADMIN OPEN'; exception when others then if sqlerrm = 'ADMIN OPEN' then raise; end if; end; end $$;
select 'review_on' t, com_admin_review('s', true) = 'on' ok;
select 'pending' t, (com_post_add(:C, 'Cy', '', 'ja', 'ko', 'ぴえん', '흑흑', '', '', null, null)->>'st') = 'pending' ok;
select 'pending_hidden' t, jsonb_array_length(com_feed(:D, 'ja', 'new', 'ぴえん', 0)) = 0 and jsonb_array_length(com_feed(:C, 'ja', 'new', 'ぴえん', 0)) = 1 ok;
select 'pending_notake' t, com_take_add(:D, 4, '', '') = 'none' ok;
select 'admin_list' t, jsonb_array_length(com_admin_list('s', 'pending')->'list') = 1 ok;
select 'approve' t, com_admin_set('s', 4, 'published') = 'ok' and jsonb_array_length(com_feed(:D, 'ja', 'new', 'ぴえん', 0)) = 1 ok;
select com_admin_review('s', false);
reset role;
-- 배지: 지난달 점수 만들기
update com_take set at = (date_trunc('month', now() at time zone 'Asia/Seoul') - interval '2 days') at time zone 'Asia/Seoul'; update com_vote set at = (date_trunc('month', now() at time zone 'Asia/Seoul') - interval '2 days') at time zone 'Asia/Seoul';
update com_post set status = 'published' where id = 2; delete from com_setting where k like 'aw:%';  -- 실제로는 지난 기간에 새 기록이 생길 수 없음
set role anon;
select 'award' t, jsonb_array_length(com_profile_get(:B, '')->'badges') >= 1 ok;
select 'award_once' t, (select count(*) from (select com_rank(:A, 'm')) z) = 1 ok;
reset role;
select 'badge_rows' t, count(*) from com_badge;
set role anon;
select 'forget' t, com_forget(:B) = 'ok' ok;
reset role;

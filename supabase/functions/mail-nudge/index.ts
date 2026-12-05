// MEOWCA! 학습 알림 메일 — 수신 동의한 사람에게만, 공부를 쉰 날 저녁에 한 통 (mail_setup.sql 먼저 실행)
// act=sub   : 앱 「받기」 → mail_sub 행 만들기 + 확인 메일(링크를 눌러야 발송 시작 — 남의 주소로 신청 막기)
// act=daily : pg_cron이 매일 UTC 10시(한국·일본 19시)에 부름. 쉬는 날수 1·2·3·5·7·14·30일째에만 보내고 30일 뒤엔 멈춤
// 필요한 Secret (Supabase → Edge Functions → Secrets. 채팅에 붙이지 말 것):
//   MAIL_PROVIDER = resend | brevo,  MAIL_API_KEY = 그 서비스의 API 키,  MAIL_FROM = "MEOWCA <neko@meowca.app>",  MAIL_CRON_KEY = 아무 긴 문자열(cron 호출 확인용)
// SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY 는 Supabase가 자동으로 넣어 줌. 함수 설정에서 「Verify JWT」는 끔(앱이 공개 키로 부름)
// 웹 푸시(12-05): VAPID_PUBLIC_KEY / VAPID_PRIVATE_KEY Secrets가 있으면 push_sub(push_setup.sql)에도 같은 규칙으로 보냄. act=psub/punsub 은 앱이 부름
import webpush from "npm:web-push@3.6.7";
const VPUB = Deno.env.get("VAPID_PUBLIC_KEY") || "", VPRI = Deno.env.get("VAPID_PRIVATE_KEY") || "";
if (VPUB && VPRI) webpush.setVapidDetails("https://meowca.app", VPUB, VPRI);
const SB = Deno.env.get("SUPABASE_URL")!, SR = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const PROV = (Deno.env.get("MAIL_PROVIDER") || "resend").toLowerCase(), KEY = Deno.env.get("MAIL_API_KEY") || "", FROM = Deno.env.get("MAIL_FROM") || "MEOWCA <neko@meowca.app>", CRON = Deno.env.get("MAIL_CRON_KEY") || "";
const SITE = "https://meowca.app";
const ORIGINS = ["https://meowca.app", "https://www.meowca.app", "https://yy1112221-gif.github.io"];
const cors = (o: string | null) => ({ "Access-Control-Allow-Origin": o && ORIGINS.includes(o) ? o : ORIGINS[0], "Access-Control-Allow-Headers": "content-type, apikey, authorization", "Access-Control-Allow-Methods": "POST, OPTIONS", "content-type": "application/json" });
const db = (path: string, init: RequestInit = {}) => fetch(`${SB}/rest/v1/${path}`, { ...init, headers: { apikey: SR, Authorization: `Bearer ${SR}`, "content-type": "application/json", Prefer: "return=representation", ...(init.headers || {}) } });
const J = (b: unknown, H: Record<string, string>, status = 200) => new Response(JSON.stringify(b), { status, headers: H });
const esc = (s: string) => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]!));
const EMAIL_RE = /^[^\s@<>()",;]+@[^\s@<>()",;]+\.[a-z]{2,}$/i;

async function send(to: string, subject: string, html: string, unsub: string) {
  const headers = { "List-Unsubscribe": `<${unsub}>` };
  if (PROV === "brevo") {
    const m = FROM.match(/^(.*?)\s*<(.+)>$/) || [, "MEOWCA", FROM];
    const r = await fetch("https://api.brevo.com/v3/smtp/email", { method: "POST", headers: { "api-key": KEY, "content-type": "application/json", accept: "application/json" },
      body: JSON.stringify({ sender: { name: m[1] || "MEOWCA", email: m[2] }, to: [{ email: to }], subject, htmlContent: html, headers }) });
    if (!r.ok) throw new Error("brevo " + r.status + " " + (await r.text()).slice(0, 120));
    return;
  }
  const r = await fetch("https://api.resend.com/emails", { method: "POST", headers: { Authorization: `Bearer ${KEY}`, "content-type": "application/json" },
    body: JSON.stringify({ from: FROM, to: [to], subject, html, headers }) });
  if (!r.ok) throw new Error("resend " + r.status + " " + (await r.text()).slice(0, 120));
}

// 메일 틀: 냥이 아이콘 + 한두 줄 + 큰 버튼 + 하단(보낸 곳·수신 거부). 한국어는 정보통신망법 광고성 정보 표기((광고)·수신 거부), 일본어는 特定電子メール法 표기
function frame(lang: string, title: string, body: string, cta: string, href: string, utok: string) {
  const ja = lang === "ja", un = `${SITE}/mail.html?u=${utok}`;
  const foot = ja ? `このメールは MEOWCA! で受信に同意した方にお送りしています。<br>送信者: 묘카(MEOWCA) · 大韓民国 釜山広域市 · <a href="${SITE}/terms.html">${SITE.replace("https://", "")}</a><br><a href="${un}">配信停止はこちら</a>（ワンクリックで止まり、アドレスも削除されます）`
    : `MEOWCA! 앱에서 메일 수신에 동의하셔서 보내 드려요.<br>보낸 곳: 묘카(MEOWCA) · 부산광역시 부산진구 · 사업자 109-28-98580<br><a href="${un}">수신 거부</a> (누르면 바로 멈추고 주소도 지워져요)`;
  return { html: `<!doctype html><html><body style="margin:0;background:#F2ECE1;font-family:-apple-system,'Apple SD Gothic Neo','Hiragino Sans','Noto Sans KR','Noto Sans JP',sans-serif;color:#1E1A16">
<div style="max-width:480px;margin:0 auto;padding:28px 20px"><div style="background:#FBF8F2;border-radius:20px;padding:26px 22px;text-align:center">
<img src="${SITE}/icon-192.png" width="72" height="72" alt="MEOWCA" style="border-radius:18px"><h1 style="font-size:20px;line-height:1.4;margin:16px 0 8px">${title}</h1>
<p style="font-size:15px;line-height:1.7;margin:0 0 20px;color:#3d362e">${body}</p>
<a href="${href}" style="display:inline-block;background:#D94A7E;color:#fff;text-decoration:none;font-weight:800;font-size:16px;padding:14px 28px;border-radius:14px">${cta}</a></div>
<p style="font-size:11px;line-height:1.6;color:#7A6E5F;text-align:center;margin:18px 8px 0">${foot}</p></div></body></html>`, unsub: un };
}
const go = (kind: string) => `${SITE}/?src=mail&utm_medium=email&utm_campaign=nudge&utm_content=${kind}`;

// 쉬는 날수(gap)·연속·출석으로 문구 고르기
function pick(s: any, gap: number) {
  const ja = s.lang === "ja", nx = s.next_d && s.days != null ? s.next_d - s.days : null, nn = s.next_name ? esc(s.next_name) : "";
  const reward = nx && nx > 0 ? (ja ? `<br>あと <b>${nx}日</b> 来たら 🎁 ${nn}` : `<br>출석 <b>${nx}일</b>만 더 하면 🎁 ${nn}`) : "";
  if (gap === 1 && s.streak >= 2) return { kind: "streak", subj: ja ? `🔥 連続${s.streak}日、今夜で切れちゃうニャ` : `🔥 연속 ${s.streak}일, 오늘 밤에 끊긴다냥`,
    title: ja ? `連続 ${s.streak}日、守ろうニャ` : `연속 ${s.streak}일, 지키자냥`, body: (ja ? "今日の分はほんの数分。ネコが待ってるニャ。" : "오늘 분량은 몇 분이면 끝나. 냥이가 기다린다냥.") + reward, cta: ja ? "連続を守る" : "연속 지키러 가기" };
  if (gap <= 3) return { kind: "d" + gap, subj: ja ? (nx === 1 ? "🎁 あと1日でごほうびニャ" : "🐾 ネコがおなかすかせてるニャ") : (nx === 1 ? "🎁 출석 1일만 더 하면 보상이다냥" : "🐾 냥이가 배고프다냥"),
    title: ja ? "今日は少しだけでいいニャ" : "오늘은 조금만 해도 된다냥", body: (ja ? "1回だけ解けば、おやつがもらえるニャ。" : "한 판만 풀면 간식을 받을 수 있다냥.") + reward, cta: ja ? "1回だけやる" : "한 판만 하기" };
  if (gap <= 7) return { kind: "d" + gap, subj: ja ? "😾 ネコ、ちょっとすねてるニャ" : "😾 냥이가 조금 삐졌다냥", title: ja ? "ずっと待ってたニャ…" : "계속 기다렸다냥…",
    body: (ja ? "覚えた単語、まだ間に合うニャ。休んだ日があっても出席日数は減らないニャ。" : "외운 단어, 지금 복습하면 아직 안 늦었다냥. 쉬어도 출석 일수는 안 줄어들어.") + reward, cta: ja ? "もどる" : "돌아가기" };
  return { kind: "d" + gap, subj: ja ? "🐱 ネコから最後のお便り" : "🐱 냥이의 마지막 편지", title: ja ? "いつでも待ってるニャ" : "언제든 기다릴게",
    body: (ja ? "このメールはしばらくお休みするニャ。また来たら、続きからできるニャ。" : "이 메일은 당분간 쉴게. 다시 오면 하던 데부터 이어서 할 수 있다냥.") + reward, cta: ja ? "のぞいてみる" : "들러 보기" };
}
const SEND_GAPS = [1, 2, 3, 5, 7, 14, 30];
const plain = (h: string) => h.replace(/<br>/g, " ").replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').trim();

// 앱 하루는 새벽 4시에 바뀜 → 19시(한국·일본)의 앱 날짜 = 그날 달력 날짜
function todayIn(tz: string) { try { return new Intl.DateTimeFormat("en-CA", { timeZone: tz || "Asia/Seoul" }).format(new Date()); } catch { return new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Seoul" }).format(new Date()); } }
const dayDiff = (a: string, b: string) => Math.round((Date.parse(b) - Date.parse(a)) / 864e5);

Deno.serve(async (req) => {
  const H = cors(req.headers.get("origin"));
  if (req.method === "OPTIONS") return new Response("ok", { headers: H });
  try {
    const q = await req.json();
    if (q.act === "sub") {
      const email = String(q.email || "").trim().toLowerCase().slice(0, 254), lang = q.lang === "ja" ? "ja" : "ko";
      if (!EMAIL_RE.test(email) || !q.ver) return J({ ok: false, code: "BAD" }, H, 400);
      const old = (await (await db(`mail_sub?email=eq.${encodeURIComponent(email)}&select=id,confirmed_at,consent_at,unsub_at`)).json())[0];
      if (old && !old.unsub_at && Date.now() - Date.parse(old.consent_at) < 10 * 60e3) return J({ ok: false, code: "WAIT" }, H, 429);   // 같은 주소 10분에 한 번
      const row = { email, lang, tz: String(q.tz || "").slice(0, 40), consent_ver: String(q.ver).slice(0, 24), consent_at: new Date().toISOString(), unsub_at: null, confirmed_at: null,
        tok: crypto.randomUUID(), utok: crypto.randomUUID(), last_study: /^\d{4}-\d{2}-\d{2}$/.test(q.last || "") ? q.last : null, streak: Math.max(0, +q.streak || 0), days: Math.max(0, +q.days || 0),
        next_d: Number.isFinite(+q.next_d) && q.next_d != null ? +q.next_d : null, next_name: q.next_name ? String(q.next_name).slice(0, 60) : null };
      const r = old ? await db(`mail_sub?id=eq.${old.id}`, { method: "PATCH", body: JSON.stringify(row) }) : await db("mail_sub", { method: "POST", body: JSON.stringify(row) });
      if (!r.ok) return J({ ok: false, code: "DB" }, H, 500);
      const ja = lang === "ja", f = frame(lang, ja ? "ネコからのメール、受け取る？" : "냥이 알림 메일, 받을래냥?",
        ja ? "MEOWCA! で受信の申し込みがありました。下のボタンを押すと、勉強を休んだ日の夜だけメールが届きます。心当たりがなければ、このメールは無視してください。" : "MEOWCA! 앱에서 메일 수신 신청이 들어왔어요. 아래 버튼을 누르면 공부를 쉰 날 저녁에만 메일이 와요. 신청한 적이 없다면 이 메일은 무시해 주세요.",
        ja ? "受け取る" : "받을게", `${SITE}/mail.html?c=${row.utok}`, row.utok);
      try { await send(email, ja ? "【MEOWCA!】メール受信の確認" : "[MEOWCA!] 알림 메일 수신 확인", f.html, f.unsub); }
      catch (e) { await db("mail_log", { method: "POST", body: JSON.stringify({ kind: "confirm", ok: false, err: String(e).slice(0, 200) }) }); return J({ ok: false, code: "SEND" }, H, 502); }
      await db("mail_log", { method: "POST", body: JSON.stringify({ kind: "confirm", ok: true }) });
      return J({ ok: true, tok: row.tok }, H);
    }
    if (q.act === "psub") {   // 웹 푸시 구독 저장(같은 endpoint면 갱신)
      const sub = q.sub || {}, ep = String(sub.endpoint || ""), k = sub.keys || {};
      if (!/^https:\/\//.test(ep) || ep.length > 1000 || !k.p256dh || !k.auth) return J({ ok: false, code: "BAD" }, H, 400);
      const row = { endpoint: ep, p256dh: String(k.p256dh).slice(0, 200), auth: String(k.auth).slice(0, 100), lang: q.lang === "ja" ? "ja" : "ko", tz: String(q.tz || "").slice(0, 40), tok: crypto.randomUUID(),
        last_study: /^\d{4}-\d{2}-\d{2}$/.test(q.last || "") ? q.last : null, streak: Math.max(0, +q.streak || 0), days: Math.max(0, +q.days || 0), next_d: q.next_d != null && Number.isFinite(+q.next_d) ? +q.next_d : null, next_name: q.next_name ? String(q.next_name).slice(0, 60) : null, created_at: new Date().toISOString() };
      const r = await db("push_sub?on_conflict=endpoint", { method: "POST", headers: { Prefer: "resolution=merge-duplicates,return=representation" }, body: JSON.stringify(row) });
      if (!r.ok) return J({ ok: false, code: "DB" }, H, 500);
      return J({ ok: true, tok: row.tok }, H);
    }
    if (q.act === "daily") {
      if (!CRON || q.key !== CRON) return J({ ok: false }, H, 403);
      const subs = await (await db("mail_sub?unsub_at=is.null&confirmed_at=not.is.null&select=*")).json();
      let sent = 0, skip = 0, fail = 0;
      for (const s of subs) {
        const td = todayIn(s.tz), base = s.last_study || String(s.confirmed_at).slice(0, 10), gap = dayDiff(base, td);
        if (s.sent_at && todayIn(s.tz) === new Intl.DateTimeFormat("en-CA", { timeZone: s.tz || "Asia/Seoul" }).format(new Date(s.sent_at))) { skip++; continue; }   // 하루 한 통
        if (!SEND_GAPS.includes(gap)) { skip++; continue; }
        const p = pick(s, gap), f = frame(s.lang, p.title, p.body, p.cta, go(p.kind), s.utok);
        const subj = s.lang === "ja" ? p.subj : "(광고) " + p.subj;   // 정보통신망법 제50조: 광고성 정보는 제목 맨 앞에 (광고)
        try { await send(s.email, subj, f.html, f.unsub); sent++;
          await db(`mail_sub?id=eq.${s.id}`, { method: "PATCH", body: JSON.stringify({ sent_at: new Date().toISOString(), sent_n: (s.sent_n || 0) + 1, last_kind: p.kind }) });
          await db("mail_log", { method: "POST", body: JSON.stringify({ sub_id: s.id, kind: p.kind, ok: true }) }); }
        catch (e) { fail++; await db("mail_log", { method: "POST", body: JSON.stringify({ sub_id: s.id, kind: p.kind, ok: false, err: String(e).slice(0, 200) }) }); }
        await new Promise(r => setTimeout(r, 600));   // 무료 요금제 초당 한도(Resend 2건/초)
      }
      let psent = 0, pgone = 0, pfail = 0;
      if (VPUB && VPRI) {
        const ps = await (await db("push_sub?select=*")).json();
        for (const s of ps) {
          const td = todayIn(s.tz), base = s.last_study || String(s.created_at).slice(0, 10), gap = dayDiff(base, td);
          if (s.sent_at && td === todayIn(s.tz) && new Intl.DateTimeFormat("en-CA", { timeZone: s.tz || "Asia/Seoul" }).format(new Date(s.sent_at)) === td) continue;
          if (!SEND_GAPS.includes(gap)) continue;
          const p = pick(s, gap);
          try { await webpush.sendNotification({ endpoint: s.endpoint, keys: { p256dh: s.p256dh, auth: s.auth } }, JSON.stringify({ title: plain(p.subj), body: plain(p.body), url: go(p.kind).replace("utm_medium=email", "utm_medium=push").replace("src=mail", "src=push") }), { TTL: 6 * 3600 });
            psent++; await db(`push_sub?id=eq.${s.id}`, { method: "PATCH", body: JSON.stringify({ sent_at: new Date().toISOString(), sent_n: (s.sent_n || 0) + 1, last_kind: p.kind }) });
            await db("mail_log", { method: "POST", body: JSON.stringify({ sub_id: -s.id, kind: "push_" + p.kind, ok: true }) }); }
          catch (e: any) { if (e && (e.statusCode === 404 || e.statusCode === 410)) { pgone++; await db(`push_sub?id=eq.${s.id}`, { method: "DELETE" }); }   // 알림 끔·앱 지움 → 구독 삭제
            else { pfail++; await db("mail_log", { method: "POST", body: JSON.stringify({ sub_id: -s.id, kind: "push_" + p.kind, ok: false, err: String(e?.body || e).slice(0, 200) }) }); } }
        }
      }
      return J({ ok: true, sent, skip, fail, total: subs.length, psent, pgone, pfail }, H);
    }
    return J({ ok: false, code: "ACT" }, H, 400);
  } catch (_) { return J({ ok: false, code: "ERR" }, H, 500); }
});

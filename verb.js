/* ════════ 동사 뿌수기 (스페인어 동사 활용 게임) ════════
   index.html 의 vbOpen() 이 처음 열 때만 이 파일과 data/verbs_es.json 을 불러온다.
   데이터: tools/verbs/ 의 규칙 엔진으로 만들고 verbecc 와 대조(차이 = verbecc 의 형용사형 분사·옛 악센트뿐, README 참고).
   저장: S.meta.vb = { t:[시제], vos, ty:"pick"|"type", tm(타이머), v(고른 동사), grp, win:{동사:n}, best:{키:점수}, miss:{"동사.시제.인칭":n} } */
(function(){
"use strict";
let C = {};   // index.html 이 넘겨주는 다리: { S, save, track, speak, sndOff, snd(kind, n), renderAll }
const SM = () => { try{ return C.S ? C.S().meta : null; }catch(_){ return null; } };
const UI = () => { const m = SM(); return (m && m.settings && m.settings.ui) || "ko"; };
const LT = () => UI() === "ja" ? "ja" : UI() === "en" ? "en" : "ko";
const T_ALL = ["pres", "pret", "impf", "perf", "plus", "fut", "cond", "subj", "part", "ger"];
const T_DEF = ["pres", "pret", "impf", "perf", "plus", "part"];
const PRON = ["yo", "tú", "él / ella / usted", "nosotros", "vosotros", "ellos / ellas / ustedes"];
const HAB = { pres: ["he", "has", "ha", "hemos", "habéis", "han"], impf: ["había", "habías", "había", "habíamos", "habíais", "habían"] };
const END = { ar: { pres: ["o","as","a","amos","áis","an"], pret: ["é","aste","ó","amos","asteis","aron"], impf: ["aba","abas","aba","ábamos","abais","aban"], subj: ["e","es","e","emos","éis","en"] },
  er: { pres: ["o","es","e","emos","éis","en"], pret: ["í","iste","ió","imos","isteis","ieron"], impf: ["ía","ías","ía","íamos","íais","ían"], subj: ["a","as","a","amos","áis","an"] },
  ir: { pres: ["o","es","e","imos","ís","en"], pret: ["í","iste","ió","imos","isteis","ieron"], impf: ["ía","ías","ía","íamos","íais","ían"], subj: ["a","as","a","amos","áis","an"] } };
const FUT = ["é","ás","á","emos","éis","án"], COND = ["ía","ías","ía","íamos","íais","ían"];

const TX = {
  ko: { title: "동사 뿌수기", sub: "동사 하나를 골라 활용을 끝까지 뿌수자냥", battle: "격투", battleD: "냥이 vs 동사 괴물", ta: "타임어택", taD: "60초 동안 몇 개?", table: "활용표", tableD: "먼저 훑어보기",
    pickVerb: "동사 고르기", search: "동사·뜻 검색", mix: "섞어서", mixD: "고른 묶음에서 아무거나", grp: { mine: "내 단어장", all: "전체", irr: "불규칙", stem: "어간변화", spell: "철자·분사", reg: "규칙" },
    range: "출제 범위", vos: "vosotros 포함 (스페인식)", ansPick: "보기 고르기", ansType: "직접 쓰기", timer: "제한 시간", tOn: "켬", tOff: "끔(느긋하게)",
    tn: { pres: "현재", pret: "점과거", impf: "선과거", perf: "현재완료", plus: "대과거", fut: "미래", cond: "가능법", subj: "접속법 현재", part: "과거분사", ger: "현재분사" },
    tnD: { pret: "단순과거", impf: "불완료과거", perf: "haber 현재 + 과거분사", plus: "haber 선과거 + 과거분사", cond: "조건법", part: "인칭 없음", ger: "인칭 없음" },
    pr: ["나", "너", "그·그녀·당신", "우리", "너희", "그들·당신들"], q: (v, tn, p) => p ? `<b>${v}</b>의 <b>${tn}</b> · <b>${p}</b>는?` : `<b>${v}</b>의 <b>${tn}</b>은?`,
    ok: ["좋았어!", "뿌셨다냥!", "정확해!", "냥펀치!"], ng: "정답은", accent: "악센트까지 맞혀야 해", timeout: "시간 초과!", next: "다음", send: "확인", back: "뒤로", close: "닫기",
    win: v => `${v} 격파!`, lose: "냥이가 쓰러졌다…", again: "다시 하기", other: "다른 동사", acc: "정답률", combo: "최고 콤보", score: "점수", best: "최고", newBest: "최고 기록!",
    misses: "틀린 활용", noMiss: "하나도 안 틀렸다냥. 완벽해!", enemy: { irr: "불규칙 대마왕", stem: "어간 바꾸미", spell: "철자 꼬리", reg: "규칙 슬라임", mix: "뒤섞인 괴물" },
    mineNone: "단어장에 넣은 스페인어 동사가 아직 없어요. 동사를 단어장에 넣으면 여기 모여요.", mineOut: (n, l) => `단어장 동사 중 ${n}개는 아직 활용 데이터가 없어서 연습할 수 없어요 (${l})`, ready: "준비…", go: "시작!", timeLeft: "남은 시간", wins: n => `${n}승`, irrMark: "노란 칸 = 규칙에서 벗어난 형태", tapSay: "줄을 누르면 읽어 줘요", vsHint: "맞히면 냥이 공격, 틀리거나 시간이 다 되면 괴물 공격" },
  ja: { title: "動詞つぶし", sub: "動詞をひとつ選んで、活用を全部つぶすニャ", battle: "バトル", battleD: "ネコ vs 動詞モンスター", ta: "タイムアタック", taD: "60秒でいくつ？", table: "活用表", tableD: "先にざっと見る",
    pickVerb: "動詞をえらぶ", search: "動詞・意味で検索", mix: "まぜる", mixD: "選んだグループからランダム", grp: { mine: "単語帳", all: "全部", irr: "不規則", stem: "語幹変化", spell: "つづり・分詞", reg: "規則" },
    range: "出題範囲", vos: "vosotros を含める（スペイン式）", ansPick: "選択肢", ansType: "自分で書く", timer: "制限時間", tOn: "あり", tOff: "なし（のんびり）",
    tn: { pres: "直説法現在", pret: "点過去", impf: "線過去", perf: "現在完了", plus: "過去完了", fut: "未来", cond: "過去未来", subj: "接続法現在", part: "過去分詞", ger: "現在分詞" },
    tnD: { pret: "完了過去", impf: "不完了過去", perf: "haber 現在 + 過去分詞", plus: "haber 線過去 + 過去分詞", cond: "条件法", part: "人称なし", ger: "人称なし" },
    pr: ["私", "君", "彼・彼女・あなた", "私たち", "君たち", "彼ら・あなたたち"], q: (v, tn, p) => p ? `<b>${v}</b> の <b>${tn}</b>・<b>${p}</b> は？` : `<b>${v}</b> の <b>${tn}</b> は？`,
    ok: ["いいね！", "つぶしたニャ！", "正解！", "ネコパンチ！"], ng: "正解は", accent: "アクセント記号まで正確に", timeout: "時間切れ！", next: "次へ", send: "OK", back: "もどる", close: "閉じる",
    win: v => `${v} 撃破！`, lose: "ネコがやられた…", again: "もう一回", other: "ほかの動詞", acc: "正答率", combo: "最高コンボ", score: "スコア", best: "ベスト", newBest: "ベスト更新！",
    misses: "まちがえた活用", noMiss: "ミスなし。完璧ニャ！", enemy: { irr: "不規則大魔王", stem: "語幹かえ太", spell: "つづりしっぽ", reg: "規則スライム", mix: "ごちゃまぜ怪物" },
    mineNone: "単語帳にスペイン語の動詞がまだありません。動詞を単語帳に入れるとここに集まります。", mineOut: (n, l) => `単語帳の動詞のうち${n}個は活用データがまだないので練習できません（${l}）`, ready: "よーい…", go: "スタート！", timeLeft: "残り時間", wins: n => `${n}勝`, irrMark: "黄色 = 規則どおりでない形", tapSay: "行をタップで読み上げ", vsHint: "正解でネコの攻撃、ミスか時間切れでモンスターの攻撃" },
  en: { title: "Verb Smash", sub: "Pick one verb and smash every form of it", battle: "Battle", battleD: "Cat vs verb monster", ta: "Time attack", taD: "How many in 60 s?", table: "Table", tableD: "Look it over first",
    pickVerb: "Choose a verb", search: "Search verb or meaning", mix: "Mix", mixD: "Random verbs from this group", grp: { mine: "My words", all: "All", irr: "Irregular", stem: "Stem-change", spell: "Spelling / participle", reg: "Regular" },
    range: "What to practice", vos: "Include vosotros (Spain)", ansPick: "Multiple choice", ansType: "Type it", timer: "Timer", tOn: "On", tOff: "Off (relaxed)",
    tn: { pres: "Present", pret: "Preterite", impf: "Imperfect", perf: "Present perfect", plus: "Pluperfect", fut: "Future", cond: "Conditional", subj: "Present subjunctive", part: "Past participle", ger: "Gerund" },
    tnD: { perf: "haber (present) + participle", plus: "haber (imperfect) + participle", part: "no person", ger: "no person" },
    pr: ["I", "you", "he / she / you (formal)", "we", "you all", "they / you all (formal)"], q: (v, tn, p) => p ? `<b>${v}</b> · <b>${tn}</b> · <b>${p}</b>?` : `<b>${v}</b> · <b>${tn}</b>?`,
    ok: ["Nice!", "Smashed!", "Correct!", "Cat punch!"], ng: "Answer:", accent: "Accents count too", timeout: "Time's up!", next: "Next", send: "Check", back: "Back", close: "Close",
    win: v => `${v} defeated!`, lose: "The cat is down…", again: "Play again", other: "Other verb", acc: "Accuracy", combo: "Best combo", score: "Score", best: "Best", newBest: "New best!",
    misses: "Forms you missed", noMiss: "No misses. Purrfect!", enemy: { irr: "Irregular Overlord", stem: "Stem Shifter", spell: "Spelling Tail", reg: "Regular Slime", mix: "Mixed Monster" },
    mineNone: "No Spanish verbs in your word list yet. Add verbs and they gather here.", mineOut: (n, l) => `${n} verbs in your list have no conjugation data yet, so they can't be practiced (${l})`, ready: "Ready…", go: "Go!", timeLeft: "Time left", wins: n => `${n} win${n === 1 ? "" : "s"}`, irrMark: "Yellow = breaks the regular pattern", tapSay: "Tap a row to hear it", vsHint: "Right answer: the cat attacks. Wrong or too slow: the monster attacks" } };
const X = () => TX[LT()];

let D = null, BY = {}, ROOT = null, G = null;
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const shuf = a => { for(let i = a.length - 1; i > 0; i--){ const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const RM = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
function st(){ const m = SM() || window.__vbMeta || (window.__vbMeta = {}); const z = m.vb || (m.vb = {});
  if(!Array.isArray(z.t) || !z.t.length) z.t = T_DEF.slice(); if(z.vos === undefined) z.vos = true; if(!z.ty) z.ty = "pick"; if(z.tm === undefined) z.tm = true; if(!z.grp) z.grp = "irr";
  z.win = z.win || {}; z.best = z.best || {}; z.miss = z.miss || {}; return z; }
function persist(){ try{ C.save && C.save(); }catch(_){} }
function trk(n, p){ try{ C.track && C.track(n, p); }catch(_){} }

/* ── 활용형 ── */
function form(o, t, i){ const f = o.f;
  if(t === "part" || t === "ger") return f[t];
  if(t === "perf") return HAB.pres[i] + " " + f.part;
  if(t === "plus") return HAB.impf[i] + " " + f.part;
  return f[t][i]; }
function accepts(o, t, i){ const a = [form(o, t, i)], alt = o.a && o.a[t + (t === "part" || t === "ger" ? "" : i)]; if(alt) a.push(...alt); return a; }
function isIrr(o, t, i){ const x = o.x || {}; if(t === "perf" || t === "plus") return !!x.part; if(t === "part" || t === "ger") return !!x[t]; return !!(x[t] && x[t].includes(i)); }
function naive(o, t, i){ const v = o.v.replace("í", "i"), cls = v.slice(-2), stem = v.slice(0, -2), E = END[cls] || END.ar;
  const part = stem + (cls === "ar" ? "ado" : "ido");
  if(t === "part") return part; if(t === "ger") return stem + (cls === "ar" ? "ando" : "iendo");
  if(t === "perf") return HAB.pres[i] + " " + part; if(t === "plus") return HAB.impf[i] + " " + part;
  if(t === "fut") return v + FUT[i]; if(t === "cond") return v + COND[i];
  return stem + E[t][i]; }
const norm = s => String(s || "").toLowerCase().replace(/\s+/g, " ").trim();
const bare = s => norm(s).normalize("NFD").replace(/[̀-ͯ]/g, "");
function persons(){ return st().vos ? [0, 1, 2, 3, 4, 5] : [0, 1, 2, 3, 5]; }
function pool(o){ const z = st(), L = [];
  z.t.forEach(t => { if(o.v === "haber" && (t === "perf" || t === "plus")) return;
    if(t === "part" || t === "ger") L.push({ o, t, i: -1 }); else persons().forEach(i => L.push({ o, t, i })); });
  return L; }
const key = q => `${q.o.v}.${q.t}.${q.i}`;

/* ── 보기 4개 ── */
function choices(q){ const ans = accepts(q.o, q.t, q.i), right = ans[0], seen = new Set(ans.map(norm)), out = [];
  const add = s => { if(!s) return false; const n = norm(s); if(seen.has(n)) return false; seen.add(n); out.push(s); return true; };
  const per = q.i < 0 ? 2 : q.i;
  // ① 규칙대로 만든 틀린 형태(가장 흔한 실수)  ② 같은 시제 다른 인칭  ③ 같은 인칭 다른 시제  ④ 악센트만 다른 형태
  if(isIrr(q.o, q.t, q.i)) add(naive(q.o, q.t, per));
  const sameT = q.i < 0 ? [] : shuf([0, 1, 2, 3, 4, 5].filter(i => i !== q.i)).map(i => form(q.o, q.t, i));
  const otherT = shuf(T_ALL.filter(t => t !== q.t)).map(t => form(q.o, t, per));
  if(q.t === "part") otherT.unshift(q.o.f.ger); if(q.t === "ger") otherT.unshift(q.o.f.part);
  const accentTwin = shuf(T_ALL.concat()).flatMap(t => [0, 1, 2, 3, 4, 5].map(i => form(q.o, t, i))).find(s => bare(s) === bare(right) && norm(s) !== norm(right));
  if(accentTwin) add(accentTwin);
  for(let k = 0; out.length < 3 && k < 12; k++){ if(k % 2 === 0 && sameT.length) add(sameT.shift()); else if(otherT.length) add(otherT.shift()); else if(sameT.length) add(sameT.shift()); }
  if(out.length < 3 && q.i >= 0) [0, 1, 2, 3, 4, 5].forEach(i => out.length < 3 && add(naive(q.o, q.t, i)));
  return shuf([right, ...out.slice(0, 3)]); }

/* ── 소리·진동 ── */
function fxOn(){ try{ const m = SM(); return !(m && m.settings && m.settings.ansFx === false); }catch(_){ return true; } }
function beep(kind, n){ if(!fxOn()) return; try{ C.snd && C.snd(kind, n); }catch(_){} }
function buzz(ms){ if(!fxOn()) return; try{ navigator.vibrate && navigator.vibrate(ms); }catch(_){} }
function sayEs(s){ try{ if(C.speak){ C.speak(s, { lang: "es" }); return; } const u = new SpeechSynthesisUtterance(s); u.lang = "es-ES"; speechSynthesis.cancel(); speechSynthesis.speak(u); }catch(_){} }

/* ── 화면 ── */
const CSS = `
body.vb-open{overflow:hidden}
#vbRoot{position:fixed;inset:0;z-index:900;background:var(--bg,#F2ECE1);color:var(--ink,#1E1A16);overflow-y:auto;-webkit-overflow-scrolling:touch;font-family:var(--body,system-ui)}
#vbRoot *{box-sizing:border-box}
.vb-wrap{max-width:560px;margin:0 auto;padding:12px 16px calc(28px + env(safe-area-inset-bottom))}
.vb-top{display:flex;align-items:center;gap:8px;position:sticky;top:0;background:var(--bg,#F2ECE1);padding:8px 0;z-index:2}
.vb-top h1{font:800 18px/1.2 var(--display,system-ui);margin:0;flex:1}
.vb-ib{min-width:44px;min-height:44px;border:0;background:transparent;font-size:20px;border-radius:12px;cursor:pointer;color:inherit}
.vb-ib:focus-visible,.vb-btn:focus-visible,.vb-chip:focus-visible,.vb-verb:focus-visible,.vb-opt:focus-visible,.vb-mode:focus-visible{outline:3px solid var(--accent,#D94A7E);outline-offset:2px}
.vb-sub{color:var(--muted,#7A6E5F);font-size:13px;margin:-2px 0 12px}
.vb-hero{background:var(--surface,#FBF8F2);border:1px solid var(--line,#E3D9C8);border-radius:20px;padding:16px;display:flex;gap:12px;align-items:center}
.vb-hero img{width:76px;height:56px;flex:none}
.vb-hero b{font:800 28px/1.1 var(--display,system-ui);display:block;letter-spacing:-.01em}
.vb-hero small{color:var(--muted,#7A6E5F);font-size:13px}
.vb-badge{display:inline-block;font-size:11px;padding:2px 8px;border-radius:99px;background:var(--accent-soft,#FBE3EC);color:var(--accent,#D94A7E);font-weight:700;margin-left:6px;vertical-align:middle}
.vb-modes{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:12px 0}
.vb-mode{border:0;border-radius:18px;padding:14px 6px;background:var(--ink,#1E1A16);color:var(--on-accent,#FFFDF8);cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:2px;min-height:84px;font:inherit}
.vb-mode.p{background:var(--accent,#D94A7E)} .vb-mode.l{background:var(--surface,#FBF8F2);color:var(--ink,#1E1A16);border:1px solid var(--line,#E3D9C8)}
.vb-mode b{font-size:15px} .vb-mode span{font-size:22px} .vb-mode small{font-size:11px;opacity:.8;text-align:center}
.vb-sec{margin:16px 0 8px;font-weight:800;font-size:14px;display:flex;align-items:center;gap:8px}
details.vb-range{background:var(--surface,#FBF8F2);border:1px solid var(--line,#E3D9C8);border-radius:16px;padding:10px 14px}
details.vb-range summary{cursor:pointer;font-weight:700;font-size:14px;min-height:32px;display:flex;align-items:center}
details.vb-range summary small{color:var(--muted,#7A6E5F);font-weight:400;margin-left:8px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1}
.vb-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.vb-chip{border:1px solid var(--line,#E3D9C8);background:#fff;border-radius:99px;padding:7px 12px;font:inherit;font-size:13px;cursor:pointer;min-height:36px;color:inherit}
.vb-chip[aria-pressed="true"]{background:var(--ink,#1E1A16);color:var(--on-accent,#FFFDF8);border-color:var(--ink,#1E1A16)}
.vb-search{width:100%;border:1px solid var(--line,#E3D9C8);border-radius:14px;padding:11px 14px;font:inherit;font-size:16px;background:#fff;color:inherit}
.vb-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:6px;margin-top:8px}
.vb-verb{border:1px solid var(--line,#E3D9C8);background:var(--surface,#FBF8F2);border-radius:14px;padding:9px 11px;text-align:left;cursor:pointer;font:inherit;color:inherit;min-height:52px}
.vb-verb b{display:block;font-size:15px} .vb-verb small{color:var(--muted,#7A6E5F);font-size:11.5px;display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.vb-verb[aria-current="true"]{border:2px solid var(--accent,#D94A7E);background:var(--accent-soft,#FBE3EC)}
.vb-verb .w{float:right;font-size:11px;color:var(--accent,#D94A7E);font-weight:700}
.vb-verb.mix{background:var(--warn-soft,#F4E9D2)}
/* 전투 */
.vb-arena{position:relative;background:linear-gradient(180deg,#FFF6E8,#F7E7D2);border-radius:22px;border:1px solid var(--line,#E3D9C8);padding:12px 12px 6px;overflow:hidden}
.vb-hps{display:flex;gap:10px;font-size:11px;font-weight:700}
.vb-hp{flex:1} .vb-hp i{display:block;height:10px;border-radius:99px;background:#E7DCCB;overflow:hidden;margin-top:3px}
.vb-hp i u{display:block;height:100%;background:var(--good,#2F6F4F);transition:width .35s ease;text-decoration:none}
.vb-hp.e i u{background:var(--accent,#D94A7E)} .vb-hp.e{text-align:right}
.vb-stage{display:flex;justify-content:space-between;align-items:flex-end;height:128px;position:relative}
.vb-cat{width:120px;height:88px;transition:transform .18s ease}
.vb-mon{width:120px;height:118px;transition:transform .18s ease;position:relative}
.vb-mon svg{width:100%;height:100%;overflow:visible}
.vb-cat.atk{transform:translateX(70px) rotate(8deg)} .vb-mon.atk{transform:translateX(-70px)}
.vb-cat.hurt,.vb-mon.hurt{animation:vbShake .35s}
@keyframes vbShake{0%,100%{translate:0}20%{translate:-8px}40%{translate:8px}60%{translate:-5px}80%{translate:5px}}
.vb-mon.dead{transform:scale(.2) rotate(40deg);opacity:0;transition:all .6s ease}
.vb-dmg{position:absolute;font:900 22px var(--display,system-ui);color:var(--accent,#D94A7E);-webkit-text-stroke:1px #fff;pointer-events:none;animation:vbUp .8s forwards}
.vb-dmg.c{color:var(--rust,#B4532A)}
@keyframes vbUp{from{opacity:1;transform:translateY(0)}to{opacity:0;transform:translateY(-40px)}}
.vb-charge{height:6px;border-radius:99px;background:#E7DCCB;margin:6px 0 2px;overflow:hidden} .vb-charge u{display:block;height:100%;background:var(--rust,#B4532A);width:0;text-decoration:none}
.vb-combo{position:absolute;left:12px;top:44px;font:900 15px var(--display,system-ui);color:var(--accent,#D94A7E)}
.vb-q{background:var(--surface,#FBF8F2);border:1px solid var(--line,#E3D9C8);border-radius:20px;padding:14px;margin-top:10px}
.vb-qv{font:800 30px/1.1 var(--display,system-ui);text-align:center;margin:2px 0 8px}
.vb-qm{color:var(--muted,#7A6E5F);font-size:12px;text-align:center;margin-top:-4px;margin-bottom:8px}
.vb-qtags{display:flex;justify-content:center;gap:6px;flex-wrap:wrap}
.vb-tag{border-radius:10px;padding:6px 10px;font-weight:800;font-size:15px;background:var(--ink,#1E1A16);color:var(--on-accent,#FFFDF8)}
.vb-tag.p{background:var(--accent-soft,#FBE3EC);color:var(--ink,#1E1A16)} .vb-tag small{font-weight:500;font-size:11px;opacity:.75;margin-left:4px}
.vb-qsr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.vb-opts{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:12px}
.vb-opt{border:2px solid var(--line,#E3D9C8);background:#fff;border-radius:16px;min-height:56px;padding:8px;font:700 17px var(--body,system-ui);cursor:pointer;color:inherit}
.vb-opt.ok{border-color:var(--good,#2F6F4F);background:var(--good-soft,#E3EEE5)} .vb-opt.ng{border-color:var(--bad,#B4532A);background:var(--bad-soft,#F6E4DA);text-decoration:line-through}
.vb-type{display:flex;gap:6px;margin-top:12px} .vb-type input{flex:1;min-width:0;border:2px solid var(--line,#E3D9C8);border-radius:14px;padding:12px;font:600 18px var(--body,system-ui);background:#fff;color:inherit}
.vb-acc{display:flex;gap:4px;margin-top:6px;flex-wrap:wrap} .vb-acc button{min-width:40px;min-height:40px;border:1px solid var(--line,#E3D9C8);background:#fff;border-radius:10px;font:600 16px var(--body,system-ui);cursor:pointer;color:inherit}
.vb-btn{border:0;border-radius:14px;padding:12px 18px;font:700 15px var(--body,system-ui);cursor:pointer;background:var(--ink,#1E1A16);color:var(--on-accent,#FFFDF8);min-height:48px}
.vb-btn.p{background:var(--accent,#D94A7E)} .vb-btn.l{background:var(--surface,#FBF8F2);color:var(--ink,#1E1A16);border:1px solid var(--line,#E3D9C8)}
.vb-fb{min-height:30px;margin-top:10px;text-align:center;font-weight:700}
.vb-ans{display:inline-block;background:#FFE14D;color:#1E1A16;border-radius:10px;padding:6px 12px;font:800 20px var(--display,system-ui);margin-top:4px}
.vb-tabar{display:flex;align-items:center;gap:10px;margin-bottom:4px}
.vb-clock{font:800 28px var(--mono,monospace);min-width:64px} .vb-clock.low{color:var(--bad,#B4532A)}
.vb-tbar{flex:1;height:10px;border-radius:99px;background:#E7DCCB;overflow:hidden} .vb-tbar u{display:block;height:100%;background:var(--accent,#D94A7E);text-decoration:none;transition:width .25s linear}
.vb-sc{font:800 22px var(--display,system-ui)}
/* 끝 */
.vb-end{text-align:center;background:var(--surface,#FBF8F2);border:1px solid var(--line,#E3D9C8);border-radius:22px;padding:18px}
.vb-end img{width:130px;height:96px} .vb-end h2{font:900 24px var(--display,system-ui);margin:6px 0}
.vb-stats{display:flex;justify-content:center;gap:18px;margin:10px 0} .vb-stats div{display:flex;flex-direction:column} .vb-stats b{font:800 22px var(--display,system-ui)} .vb-stats small{color:var(--muted,#7A6E5F);font-size:12px}
.vb-ml{text-align:left;margin:12px 0 4px;padding:0;list-style:none} .vb-ml li{padding:8px 0;border-top:1px dashed var(--line,#E3D9C8);font-size:14px;display:flex;justify-content:space-between;gap:8px} .vb-ml li b{background:#FFE14D;border-radius:6px;padding:0 6px}
.vb-row{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-top:12px}
/* 표 */
.vb-tbl{background:var(--surface,#FBF8F2);border:1px solid var(--line,#E3D9C8);border-radius:18px;padding:10px 12px;margin-top:10px}
.vb-tbl h3{margin:2px 0 6px;font-size:15px} .vb-tbl h3 small{color:var(--muted,#7A6E5F);font-weight:400;font-size:12px;margin-left:6px}
.vb-tbl button{display:flex;width:100%;justify-content:space-between;gap:8px;border:0;background:transparent;padding:7px 4px;border-top:1px solid var(--line,#E3D9C8);font:inherit;color:inherit;cursor:pointer;text-align:left}
.vb-tbl button:first-of-type{border-top:0} .vb-tbl button span{color:var(--muted,#7A6E5F);font-size:13px} .vb-tbl button b{font-size:16px}
.vb-tbl b.x{background:#FFE14D;border-radius:6px;padding:0 6px}
@media (prefers-reduced-motion: reduce){ .vb-cat,.vb-mon,.vb-hp i u{transition:none} .vb-cat.hurt,.vb-mon.hurt{animation:none} .vb-dmg{animation:none;opacity:0} }
/* 다크 모드(12-05 「흰 버튼에 흰 글씨」): 흰 바탕 칸은 어두운 칸으로, 노란 형광펜·밝은 경기장 위 글씨는 늘 진한 색 */
.vb-tbl b.x,.vb-ml li b,.vb-arena{color:#1E1A16}
@media (prefers-color-scheme:dark){
.vb-chip,.vb-search,.vb-opt,.vb-type input,.vb-acc button{background:#262a35;border-color:rgba(236,238,242,.16);color:var(--ink,#eceef2)}
.vb-opt.ok{background:rgba(47,160,100,.22)} .vb-opt.ng{background:rgba(220,110,80,.2)}
.vb-tag.p{color:var(--ink,#eceef2)} .vb-verb.mix{background:rgba(244,233,210,.1)}
}
`;
const CAT = n => `cat/melt/cat_${n}.svg`;
function monSVG(grp, label){ const C = { irr: ["#6B3FA0", "#9C6BD6"], stem: ["#2F6F4F", "#5FA880"], spell: ["#B4532A", "#E08A5C"], reg: ["#3E6FB0", "#7DA6DA"], mix: ["#1E1A16", "#5A5048"] }[grp] || ["#1E1A16", "#5A5048"];
  const fs = label.length > 9 ? 13 : label.length > 6 ? 16 : 19;
  return `<svg viewBox="0 0 120 118" aria-hidden="true"><defs><radialGradient id="vbg${grp}" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="${C[1]}"/><stop offset="1" stop-color="${C[0]}"/></radialGradient></defs>
  <path d="M14 112 C4 70 18 18 60 14 C102 18 116 70 106 112 C96 104 88 116 80 108 C72 116 66 104 60 112 C52 104 46 116 38 108 C30 116 22 104 14 112Z" fill="url(#vbg${grp})" stroke="#1E1A16" stroke-width="3"/>
  <path d="M30 18 L24 2 L42 14 M90 18 L96 2 L78 14" fill="${C[0]}" stroke="#1E1A16" stroke-width="3" stroke-linejoin="round"/>
  <ellipse cx="44" cy="46" rx="9" ry="11" fill="#fff" stroke="#1E1A16" stroke-width="2.5"/><ellipse cx="76" cy="46" rx="9" ry="11" fill="#fff" stroke="#1E1A16" stroke-width="2.5"/>
  <circle class="vb-eye" cx="46" cy="48" r="4" fill="#1E1A16"/><circle class="vb-eye" cx="74" cy="48" r="4" fill="#1E1A16"/>
  <path d="M34 32 L52 38 M86 32 L68 38" stroke="#1E1A16" stroke-width="3.5" stroke-linecap="round"/>
  <path d="M48 64 L54 70 L60 64 L66 70 L72 64" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>
  <rect x="22" y="78" width="76" height="24" rx="8" fill="#FFE14D" stroke="#1E1A16" stroke-width="2.5"/>
  <text x="60" y="${90 + fs * .35}" text-anchor="middle" font-family="system-ui,sans-serif" font-weight="800" font-size="${fs}" fill="#1E1A16">${esc(label)}</text></svg>`; }

function ensureRoot(){ if(!document.getElementById("vbCss")){ const s = document.createElement("style"); s.id = "vbCss"; s.textContent = CSS; document.head.appendChild(s); }
  if(!ROOT){ ROOT = document.createElement("div"); ROOT.id = "vbRoot"; ROOT.setAttribute("role", "dialog"); ROOT.setAttribute("aria-modal", "true"); ROOT.setAttribute("aria-label", X().title); document.body.appendChild(ROOT); }
  return ROOT; }
function stopGame(){ if(G){ clearInterval(G.iv); clearTimeout(G.to); G.dead = 1; } G = null; }
function close(fromPop){ stopGame(); if(ROOT){ ROOT.remove(); ROOT = null; } document.body.classList.remove("vb-open"); document.removeEventListener("keydown", onKey);
  if(!fromPop && history.state && history.state.vb) history.back(); try{ C.renderAll && C.renderAll(); }catch(_){} }
window.addEventListener("popstate", () => { if(ROOT) close(true); });
function onKey(e){ if(!ROOT) return; if(e.key === "Escape"){ if(G) home(); else close(); return; }
  if(G && G.q && !G.locked && st().ty === "pick" && /^[1-4]$/.test(e.key)){ const b = ROOT.querySelectorAll(".vb-opt")[+e.key - 1]; if(b) b.click(); }
  else if(G && G.locked && G.waitNext && (e.key === "Enter" || e.key === " ")){ e.preventDefault(); G.waitNext(); } }

function curVerb(){ const z = st(); return z.v === "*" ? null : (BY[z.v] || BY.tener); }
/* 내 단어장(12-05 사용자 요청): 단어장의 스페인어 카드 중 활용 데이터가 있는 동사. 활용형·재귀형(levantarse)으로 넣은 것도 원형으로 */
let FORM = null;
function mine(){ const out = new Set(), miss = new Set(); let cards = []; try{ cards = Object.values(C.S().cards || {}); }catch(_){}
  if(!FORM){ FORM = {}; D.forEach(o => Object.values(o.f || {}).forEach(fs => (Array.isArray(fs) ? fs : [fs]).forEach(f => { f = String(f || "").toLowerCase(); if(f && !FORM[f]) FORM[f] = o.v; }))); }
  cards.forEach(c => { if((c.lang || "es") !== "es" || c.slang || c.script) return; const w = String(c.word || "").toLowerCase().trim().replace(/^(el|la|los|las|un|una)\s+/, "");
    const v = BY[w] ? w : (/se$/.test(w) && BY[w.slice(0, -2)]) ? w.slice(0, -2) : FORM[w] || null;
    if(v) out.add(v); else if(/^[a-záéíóúñü]+(ar|er|ir|ír)(se)?$/.test(w) && w.length > 4) miss.add(w); });
  return { set: out, miss: [...miss] }; }
function inGroup(o, g){ return g === "all" || (g === "mine" ? mine().set.has(o.v) : o.g === g); }
function mixList(){ const g = st().grp, my = g === "mine" ? mine().set : null; const L = D.filter(o => my ? my.has(o.v) : inGroup(o, g)); return L.length ? L : D; }

/* ── 홈(고르기) ── */
function top(title, backFn){ return `<div class="vb-top"><button type="button" class="vb-ib" data-a="${backFn}" aria-label="${esc(backFn === "close" ? X().close : X().back)}">${backFn === "close" ? "✕" : "←"}</button><h1>${esc(title)}</h1></div>`; }
function home(){ stopGame(); const x = X(), z = st(), o = curVerb(), lt = LT(), q = (home._q || "");
  const hero = o ? `<div class="vb-hero"><img src="${CAT("think")}" alt=""><div><b lang="es">${esc(o.v)}<span class="vb-badge">${esc(x.grp[o.g])}</span></b><small>${esc(o.m[lt] || o.m.ko)}${z.win[o.v] ? " · ⚔️ " + esc(x.wins(z.win[o.v])) : ""}</small></div></div>`
    : `<div class="vb-hero"><img src="${CAT("think")}" alt=""><div><b>🎲 ${esc(x.mix)}<span class="vb-badge">${esc(x.grp[z.grp])}</span></b><small>${esc(x.mixD)}</small></div></div>`;
  const tsum = z.t.map(t => x.tn[t]).join(" · ") + (z.vos ? "" : " · −vosotros") + " · " + (z.ty === "pick" ? x.ansPick : x.ansType);
  ROOT.innerHTML = `<div class="vb-wrap">${top(x.title, "close")}<p class="vb-sub">${esc(x.sub)}</p>${hero}
    <div class="vb-modes"><button type="button" class="vb-mode p" data-a="battle"><span>⚔️</span><b>${esc(x.battle)}</b><small>${esc(x.battleD)}</small></button>
    <button type="button" class="vb-mode" data-a="ta"><span>⏱️</span><b>${esc(x.ta)}</b><small>${esc(x.taD)}${z.best[taKey()] ? " · " + esc(x.best) + " " + z.best[taKey()] : ""}</small></button>
    <button type="button" class="vb-mode l" data-a="table"${o ? "" : " disabled style=\"opacity:.45\""}><span>📋</span><b>${esc(x.table)}</b><small>${esc(x.tableD)}</small></button></div>
    <details class="vb-range"${home._open ? " open" : ""}><summary>${esc(x.range)}<small>${esc(tsum)}</small></summary>
      <div class="vb-chips" role="group" aria-label="${esc(x.range)}">${T_ALL.map(t => `<button type="button" class="vb-chip" data-t="${t}" aria-pressed="${z.t.includes(t)}">${esc(x.tn[t])}</button>`).join("")}</div>
      <div class="vb-chips"><button type="button" class="vb-chip" data-o="vos" aria-pressed="${z.vos}">${esc(x.vos)}</button></div>
      <div class="vb-chips"><button type="button" class="vb-chip" data-o="pick" aria-pressed="${z.ty === "pick"}">${esc(x.ansPick)}</button><button type="button" class="vb-chip" data-o="type" aria-pressed="${z.ty === "type"}">${esc(x.ansType)}</button>
        <button type="button" class="vb-chip" data-o="tm" aria-pressed="${z.tm}">⏳ ${esc(x.timer)}: ${esc(z.tm ? x.tOn : x.tOff)}</button></div></details>
    <div class="vb-sec">${esc(x.pickVerb)}</div>
    <div class="vb-chips" role="group">${["mine", "irr", "stem", "spell", "reg", "all"].map(g => `<button type="button" class="vb-chip" data-g="${g}" aria-pressed="${z.grp === g}">${esc(x.grp[g])}</button>`).join("")}</div>
    <input class="vb-search" type="search" placeholder="${esc(x.search)}" value="${esc(q)}" aria-label="${esc(x.search)}" autocomplete="off" autocapitalize="off" spellcheck="false">
    <div class="vb-grid" id="vbGrid"></div></div>`;
  fillGrid(); bindCommon();
  ROOT.querySelector("details").ontoggle = e => { home._open = e.target.open; };
  const inp = ROOT.querySelector(".vb-search"); inp.oninput = () => { home._q = inp.value; fillGrid(); };
  ROOT.querySelectorAll("[data-t]").forEach(b => b.onclick = () => { const t = b.dataset.t; z.t = z.t.includes(t) ? z.t.filter(k => k !== t) : T_ALL.filter(k => k === t || z.t.includes(k)); if(!z.t.length) z.t = [t]; persist(); home(); });
  ROOT.querySelectorAll("[data-o]").forEach(b => b.onclick = () => { const k = b.dataset.o; if(k === "vos") z.vos = !z.vos; else if(k === "tm") z.tm = !z.tm; else z.ty = k; persist(); home(); });
  ROOT.querySelectorAll("[data-g]").forEach(b => b.onclick = () => { z.grp = b.dataset.g; persist(); home(); });
  ROOT.scrollTop = home._sc || 0; }
function fillGrid(){ const x = X(), z = st(), lt = LT(), q = bare(home._q || ""), g = ROOT.querySelector("#vbGrid"); if(!g) return;
  const my = z.grp === "mine" ? mine() : null;
  const L = D.filter(o => (q ? (bare(o.v).includes(q) || bare(o.m[lt] || "").includes(q) || bare(o.m.en).includes(q)) : my ? my.set.has(o.v) : inGroup(o, z.grp)));
  if(my && !q && !L.length){ g.innerHTML = `<p class="vb-sub" style="grid-column:1/-1">${esc(x.mineNone)}</p>` + (my.miss.length ? `<p class="vb-sub" style="grid-column:1/-1">${esc(x.mineOut(my.miss.length, my.miss.slice(0, 5).join(", ")))}</p>` : ""); return; }
  g.innerHTML = (my && !q && my.miss.length ? `<p class="vb-sub" style="grid-column:1/-1">${esc(x.mineOut(my.miss.length, my.miss.slice(0, 5).join(", ")))}</p>` : "") + (q ? "" : `<button type="button" class="vb-verb mix" data-v="*" aria-current="${z.v === "*"}"><b>🎲 ${esc(x.mix)}</b><small>${esc(x.grp[z.grp])}</small></button>`) +
    L.map(o => `<button type="button" class="vb-verb" data-v="${esc(o.v)}" aria-current="${z.v === o.v}"><b lang="es">${esc(o.v)}${z.win[o.v] ? `<span class="w">⚔️${z.win[o.v]}</span>` : ""}</b><small>${esc(o.m[lt] || o.m.ko)}</small></button>`).join("");
  g.querySelectorAll("[data-v]").forEach(b => b.onclick = () => { z.v = b.dataset.v; persist(); home._sc = 0; home(); ROOT.scrollTo({ top: 0, behavior: RM() ? "auto" : "smooth" }); }); }
function bindCommon(){ ROOT.querySelectorAll("[data-a]").forEach(b => b.onclick = () => { const a = b.dataset.a; home._sc = ROOT.scrollTop;
  if(a === "close") close(); else if(a === "home") home(); else if(a === "battle") battle(); else if(a === "ta") timeAttack(); else if(a === "table") table(); }); }
const taKey = () => { const z = st(); return (z.v === "*" ? "*" + z.grp : z.v) + "|" + z.t.join(",") + (z.vos ? "" : "-v") + "|" + z.ty; };

/* ── 활용표 ── */
function table(){ const x = X(), o = curVerb(); if(!o) return home(); const z = st();
  const blocks = T_ALL.map(t => { if(o.v === "haber" && (t === "perf" || t === "plus")) return "";
    const rows = (t === "part" || t === "ger") ? [[null, form(o, t, 0), isIrr(o, t, 0)]] : [0, 1, 2, 3, 4, 5].filter(i => z.vos || i !== 4).map(i => [PRON[i], form(o, t, i), isIrr(o, t, i)]);
    return `<div class="vb-tbl"><h3>${esc(x.tn[t])}${x.tnD[t] ? `<small>${esc(x.tnD[t])}</small>` : ""}</h3>${rows.map(r => `<button type="button" data-say="${esc(r[1])}"><span lang="es">${r[0] ? esc(r[0]) : ""}</span><b lang="es"${r[2] ? ' class="x"' : ""}>${esc(r[1])}</b></button>`).join("")}</div>`; }).join("");
  ROOT.innerHTML = `<div class="vb-wrap">${top(o.v + " · " + x.table, "home")}<p class="vb-sub">${esc(o.m[LT()] || o.m.ko)} · ${esc(x.irrMark)} · ${esc(x.tapSay)}</p>
    <div class="vb-row" style="justify-content:flex-start;margin:0 0 4px"><button type="button" class="vb-btn p" data-a="battle">⚔️ ${esc(x.battle)}</button><button type="button" class="vb-btn" data-a="ta">⏱️ ${esc(x.ta)}</button></div>${blocks}</div>`;
  bindCommon(); ROOT.scrollTop = 0; ROOT.querySelectorAll("[data-say]").forEach(b => b.onclick = () => sayEs(b.dataset.say)); }

/* ── 문제 뽑기 ── */
function nextQ(){ const z = st();
  if(G.redo.length && G.redo[0].at <= G.n){ return G.redo.shift().q; }
  let P; if(G.mix){ const o = G.mixL[Math.floor(Math.random() * G.mixL.length)]; P = pool(o); } else P = G.pool;
  const recent = G.recent; let best = null, bw = -1;
  for(let k = 0; k < 8; k++){ const q = P[Math.floor(Math.random() * P.length)]; if(recent.includes(key(q)) && k < 7) continue; const w = Math.random() * (1 + Math.min(3, z.miss[key(q)] || 0)); if(w > bw){ bw = w; best = q; } }
  return best || P[0]; }
function qHTML(q){ const x = X(), lt = LT(), tn = x.tn[q.t], p = q.i >= 0 ? PRON[q.i] : "";
  return `<div class="vb-q"><div class="vb-qv" lang="es">${esc(q.o.v)}</div><div class="vb-qm">${esc(q.o.m[lt] || q.o.m.ko)}</div>
    <div class="vb-qtags"><span class="vb-tag">${esc(tn)}</span>${p ? `<span class="vb-tag p" lang="es">${esc(p)}<small>${esc(x.pr[q.i])}</small></span>` : ""}</div>
    <p class="vb-qsr" aria-live="polite">${x.q(esc(q.o.v), esc(tn), esc(p))}</p>
    ${st().ty === "pick" ? `<div class="vb-opts">${choices(q).map((c, k) => `<button type="button" class="vb-opt" data-c="${esc(c)}" lang="es"><span aria-hidden="true" style="opacity:.35;font-size:11px;margin-right:6px">${k + 1}</span>${esc(c)}</button>`).join("")}</div>`
      : `<form class="vb-type" autocomplete="off"><input lang="es" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="done" aria-label="answer"><button class="vb-btn p" type="submit">${esc(x.send)}</button></form><div class="vb-acc">${["á", "é", "í", "ó", "ú", "ñ", "ü"].map(c => `<button type="button" data-k="${c}">${c}</button>`).join("")}</div>`}
    <div class="vb-fb" aria-live="assertive"></div></div>`; }
function bindQ(q, done){ const box = ROOT.querySelector(".vb-q"), ans = accepts(q.o, q.t, q.i).map(norm);
  const judge = (v, btn) => { if(G.locked) return; G.locked = 1; const n = norm(v), ok = ans.includes(n), near = !ok && ans.some(a => bare(a) === bare(n));
    if(st().ty === "pick") box.querySelectorAll(".vb-opt").forEach(b => { if(ans.includes(norm(b.dataset.c))) b.classList.add("ok"); else if(b === btn) b.classList.add("ng"); b.disabled = true; });
    done(ok, near); };
  if(st().ty === "pick") box.querySelectorAll(".vb-opt").forEach(b => b.onclick = () => judge(b.dataset.c, b));
  else { const f = box.querySelector("form"), inp = f.querySelector("input"); f.onsubmit = e => { e.preventDefault(); if(!inp.value.trim()) return; inp.disabled = true; judge(inp.value); };
    box.querySelectorAll("[data-k]").forEach(b => b.onclick = () => { const s = inp.selectionStart ?? inp.value.length, e2 = inp.selectionEnd ?? s; inp.value = inp.value.slice(0, s) + b.dataset.k + inp.value.slice(e2); inp.focus(); inp.setSelectionRange(s + 1, s + 1); });
    setTimeout(() => { try{ inp.focus({ preventScroll: true }); }catch(_){} }, 30); } }
function showFb(ok, near, q, extra){ const x = X(), fb = ROOT.querySelector(".vb-fb"); if(!fb) return;
  fb.innerHTML = ok ? `<span style="color:var(--good,#2F6F4F)">${esc(x.ok[Math.floor(Math.random() * x.ok.length)])}</span>${extra || ""}`
    : `${near ? `<div style="color:var(--bad,#B4532A);font-size:13px">${esc(x.accent)}</div>` : extra || ""}${esc(x.ng)} <span class="vb-ans" lang="es">${esc(form(q.o, q.t, q.i))}</span>`; }
function noteMiss(q, ok){ const z = st(), k = key(q); if(ok){ if(z.miss[k]){ z.miss[k]--; if(!z.miss[k]) delete z.miss[k]; } } else z.miss[k] = Math.min(9, (z.miss[k] || 0) + 1); }

function newGame(kind){ const z = st(), mix = z.v === "*", o = curVerb();
  G = { kind, mix, o, mixL: mix ? mixList() : null, pool: mix ? null : pool(o), redo: [], recent: [], n: 0, ok: 0, combo: 0, maxC: 0, miss: [], q: null, locked: 0 };
  return G; }
function pushRecent(q){ G.recent.push(key(q)); if(G.recent.length > 4) G.recent.shift(); }

/* ── 격투 ── */
function battle(){ stopGame(); const x = X(), z = st(); newGame("battle"); const grp = G.mix ? "mix" : G.o.g, label = G.mix ? "?" : G.o.v;
  G.eMax = G.mix ? 160 : Math.max(110, Math.min(170, G.pool.length * 8)); G.eHp = G.eMax; G.cHp = 100;
  ROOT.innerHTML = `<div class="vb-wrap">${top(x.battle, "home")}<p class="vb-sub">${esc(x.vsHint)}</p>
    <div class="vb-arena"><div class="vb-hps"><div class="vb-hp c">🐱 <i><u style="width:100%"></u></i></div><div class="vb-hp e">${esc(x.enemy[grp])} <i><u style="width:100%"></u></i></div></div>
    <div class="vb-combo" aria-hidden="true"></div>
    <div class="vb-stage"><img class="vb-cat" src="${CAT("think")}" alt=""><div class="vb-mon">${monSVG(grp, label)}</div></div>
    <div class="vb-charge"${z.tm ? "" : ' style="visibility:hidden"'}><u></u></div></div><div id="vbQ"></div></div>`;
  bindCommon(); ROOT.scrollTop = 0; G.gid = Math.random(); bTurn(); }
function setHp(){ const a = ROOT.querySelectorAll(".vb-hp i u"); if(a[0]) a[0].style.width = Math.max(0, G.cHp) + "%"; if(a[1]) a[1].style.width = Math.max(0, G.eHp / G.eMax * 100) + "%"; }
function pop(el, txt, crit){ const r = el.getBoundingClientRect(), ar = ROOT.querySelector(".vb-arena").getBoundingClientRect(), d = document.createElement("div"); d.className = "vb-dmg" + (crit ? " c" : ""); d.textContent = txt;
  d.style.left = (r.left - ar.left + r.width / 2 - 14) + "px"; d.style.top = (r.top - ar.top + 6) + "px"; ROOT.querySelector(".vb-arena").appendChild(d); setTimeout(() => d.remove(), 850); }
function anim(el, cls, ms){ if(!el) return; el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls); setTimeout(() => el.classList.remove(cls), ms); }
function bTurn(){ if(!G || G.dead) return; const z = st(), q = nextQ(); G.q = q; G.locked = 0; G.n++; pushRecent(q);
  ROOT.querySelector("#vbQ").innerHTML = qHTML(q); const cat = ROOT.querySelector(".vb-cat"); if(cat && !cat._lock) cat.src = CAT(G.combo >= 5 ? "love" : "think");
  const ch = ROOT.querySelector(".vb-charge u"); clearInterval(G.iv);
  if(z.tm){ const lim = (z.ty === "pick" ? 9 : 16) * 1000, t0 = Date.now(); ch.style.width = "0";
    G.iv = setInterval(() => { if(!G || G.locked) return; const p = (Date.now() - t0) / lim; ch.style.width = Math.min(100, p * 100) + "%"; if(p >= 1){ clearInterval(G.iv); G.locked = 1; ROOT.querySelectorAll(".vb-opt").forEach(b => { if(accepts(q.o, q.t, q.i).map(norm).includes(norm(b.dataset.c))) b.classList.add("ok"); b.disabled = true; }); const i2 = ROOT.querySelector(".vb-type input"); if(i2) i2.disabled = true; bResolve(false, false, true); } }, 100); }
  bindQ(q, (ok, near) => { clearInterval(G.iv); bResolve(ok, near, false); }); }
function bResolve(ok, near, timeout){ const x = X(), q = G.q, cat = ROOT.querySelector(".vb-cat"), mon = ROOT.querySelector(".vb-mon"); noteMiss(q, ok);
  if(ok){ G.ok++; G.combo++; G.maxC = Math.max(G.maxC, G.combo); const crit = G.combo >= 3, dmg = 10 + Math.min(G.combo - 1, 4) * 3;
    G.eHp -= dmg; cat.src = CAT(G.combo >= 3 ? "love" : "happy"); anim(cat, "atk", 220); setTimeout(() => { anim(mon, "hurt", 360); pop(mon, "-" + dmg, crit); setHp(); }, RM() ? 0 : 160);
    beep("ok", G.combo); buzz(12); ROOT.querySelector(".vb-combo").textContent = G.combo >= 2 ? `${G.combo} COMBO` : "";
    showFb(true, false, q); }
  else { G.combo = 0; G.cHp -= 25; G.miss.push(q); G.redo.push({ q, at: G.n + 3 }); cat.src = CAT("surprised"); anim(mon, "atk", 220); setTimeout(() => { anim(cat, "hurt", 360); pop(cat, "-25"); setHp(); }, RM() ? 0 : 160);
    beep("hit"); buzz([30, 40, 30]); ROOT.querySelector(".vb-combo").textContent = "";
    showFb(false, near, q, timeout ? `<div style="color:var(--bad,#B4532A);font-size:13px">${esc(x.timeout)}</div>` : ""); }
  const end = G.eHp <= 0 ? "win" : G.cHp <= 0 ? "lose" : null, gid = G.gid;
  const go = () => { if(!G || G.gid !== gid) return; G.waitNext = null; if(end) return bEnd(end); bTurn(); };
  if(ok) G.to = setTimeout(go, end ? 900 : 650);
  else { const fb = ROOT.querySelector(".vb-fb"); const b = document.createElement("div"); b.innerHTML = `<button type="button" class="vb-btn" style="margin-top:8px">${esc(x.next)} →</button>`; fb.appendChild(b); b.firstChild.onclick = go; G.waitNext = go; G.to = setTimeout(go, end ? 1600 : 2600); }
  if(end === "win") setTimeout(() => { mon && mon.classList.add("dead"); beep("win"); }, 400); }
function bEnd(res){ const x = X(), z = st(), acc = Math.round(G.ok / Math.max(1, G.n) * 100);
  if(res === "win" && !G.mix){ z.win[G.o.v] = (z.win[G.o.v] || 0) + 1; } persist(); trk("vb_battle", { v: G.mix ? "*" : G.o.v, r: res, acc, n: G.n });
  endScreen(res === "win" ? x.win(G.mix ? x.enemy.mix : G.o.v) : x.lose, res === "win" ? "love" : "gloom", [[x.acc, acc + "%"], [x.combo, G.maxC]], "battle"); }

/* ── 타임어택 ── */
function timeAttack(){ stopGame(); const x = X(); newGame("ta"); G.left = 60; G.score = 0;
  ROOT.innerHTML = `<div class="vb-wrap">${top(x.ta, "home")}<div class="vb-tabar"><div class="vb-clock" aria-label="${esc(x.timeLeft)}">60</div><div class="vb-tbar"><u style="width:100%"></u></div><div class="vb-sc" aria-live="polite">0</div></div><div id="vbQ"><div class="vb-q" style="text-align:center;padding:40px 0"><b style="font-size:26px">${esc(x.ready)}</b></div></div></div>`;
  bindCommon(); ROOT.scrollTop = 0; const gid = G.gid = Math.random();
  G.to = setTimeout(() => { if(!G || G.gid !== gid) return; const t0 = Date.now(); G.iv = setInterval(() => { if(!G) return; G.left = Math.max(0, 60 - (Date.now() - t0) / 1000 - (G.pen || 0)); const c = ROOT.querySelector(".vb-clock"); c.textContent = Math.ceil(G.left); c.classList.toggle("low", G.left <= 10); ROOT.querySelector(".vb-tbar u").style.width = (G.left / 60 * 100) + "%"; if(G.left <= 0){ clearInterval(G.iv); clearTimeout(G.to); taEnd(); } }, 200); taTurn(); }, 700); }
function taTurn(){ if(!G || G.dead || G.left <= 0) return; const q = nextQ(); G.q = q; G.locked = 0; G.n++; pushRecent(q); ROOT.querySelector("#vbQ").innerHTML = qHTML(q);
  bindQ(q, (ok, near) => { noteMiss(q, ok); if(ok){ G.ok++; G.score++; G.combo++; G.maxC = Math.max(G.maxC, G.combo); beep("ok", G.combo); buzz(10); } else { G.combo = 0; G.miss.push(q); G.redo.push({ q, at: G.n + 4 }); beep("hit"); buzz([25, 30, 25]); }
    ROOT.querySelector(".vb-sc").textContent = G.score; showFb(ok, near, q); const gid = G.gid; G.to = setTimeout(() => { if(G && G.gid === gid) taTurn(); }, ok ? 380 : 1500); }); }
function taEnd(){ if(!G) return; const x = X(), z = st(), k = taKey(), prev = z.best[k] || 0, nb = G.score > prev; if(nb) z.best[k] = G.score; persist(); trk("vb_ta", { v: G.mix ? "*" : G.o.v, s: G.score, n: G.n });
  endScreen(nb && G.score ? x.newBest : `${x.score} ${G.score}`, G.score >= 15 ? "love" : G.score >= 6 ? "happy" : "sleepy", [[x.score, G.score], [x.best, Math.max(prev, G.score)], [x.acc, Math.round(G.ok / Math.max(1, G.n) * 100) + "%"]], "ta"); }

/* ── 끝 화면 ── */
function endScreen(title, face, stats, again){ const x = X(), lt = LT(), seen = new Set(), ms = G.miss.filter(q => { const k = key(q); if(seen.has(k)) return false; seen.add(k); return true; });
  stopGame();
  ROOT.innerHTML = `<div class="vb-wrap">${top(again === "battle" ? x.battle : x.ta, "home")}<div class="vb-end"><img src="${CAT(face)}" alt=""><h2>${esc(title)}</h2>
    <div class="vb-stats">${stats.map(s => `<div><b>${esc(s[1])}</b><small>${esc(s[0])}</small></div>`).join("")}</div>
    <div class="vb-sec" style="justify-content:center">${esc(x.misses)}</div>
    ${ms.length ? `<ul class="vb-ml">${ms.map(q => `<li><span><span lang="es">${esc(q.o.v)}</span> · ${esc(x.tn[q.t])}${q.i >= 0 ? ` · <span lang="es">${esc(PRON[q.i])}</span>` : ""}</span><b lang="es">${esc(form(q.o, q.t, q.i))}</b></li>`).join("")}</ul>` : `<p class="vb-sub" style="margin:4px 0">${esc(x.noMiss)}</p>`}
    <div class="vb-row"><button type="button" class="vb-btn p" data-a="${again}">${esc(x.again)}</button>${curVerb() ? `<button type="button" class="vb-btn l" data-a="table">📋 ${esc(x.table)}</button>` : ""}<button type="button" class="vb-btn l" data-a="home">${esc(x.other)}</button></div></div></div>`;
  bindCommon(); ROOT.scrollTop = 0; }

/* ── 열기 ── */
async function load(){ if(D) return; const r = await fetch("data/verbs_es.json", { cache: "no-cache" }); D = await r.json(); BY = {}; D.forEach(o => BY[o.v] = o); }
window.vbStart = async function(opts, ctx){ opts = opts || {}; if(ctx) C = ctx; ensureRoot(); document.body.classList.add("vb-open"); ROOT.innerHTML = `<div class="vb-wrap"><p style="text-align:center;margin-top:30vh">🐱 …</p></div>`;
  try{ await load(); }catch(e){ ROOT.innerHTML = `<div class="vb-wrap">${top(X().title, "close")}<p>⚠️ ${esc(String(e && e.message || e))}</p></div>`; bindCommon(); return; }
  if(opts.verb && BY[opts.verb]){ st().v = opts.verb; persist(); }
  if(!st().v || (st().v !== "*" && !BY[st().v])) st().v = "tener";
  if(!history.state || !history.state.vb) try{ history.pushState({ vb: 1 }, ""); }catch(_){}
  document.removeEventListener("keydown", onKey); document.addEventListener("keydown", onKey);
  trk("vb_open"); home(); };
window.vbClose = () => close();
window.__vbTest = { form, accepts, choices, naive, isIrr, data: () => D, state: st, cur: () => G && G.q ? form(G.q.o, G.q.t, G.q.i) : null };
})();

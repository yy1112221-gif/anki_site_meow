/* 어느 페이지에서든: 단어를 드래그하면 냥이 버튼 → 누르면 뜻 말풍선 → 「묘카에 담기」 */
(() => {
  if(window.__mgGrab) return; window.__mgGrab = 1;
  const ICON = chrome.runtime.getURL("icons/i32.png"), CAT = chrome.runtime.getURL("icons/cat_happy.svg"), CAT_ASK = chrome.runtime.getURL("icons/cat_ask.svg");
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  let host = null, root = null, cur = null, C = null;
  MG.cfg().then(c => { C = c; if(c.pet !== false && document.documentElement && innerWidth >= 420) mount(); });
  chrome.storage.onChanged.addListener((ch, a) => { if(a === "local" && ch.cfg) MG.cfg().then(c => C = c); });

  function mount(){
    if(host && host.isConnected) return;
    host = document.createElement("meowca-grab"); host.style.cssText = "all:initial;position:absolute;top:0;left:0;width:0;height:0;z-index:2147483647";
    root = host.attachShadow({ mode: "closed" });
    root.innerHTML = `<style>
      :host{all:initial}
      .b{position:absolute;width:30px;height:30px;border-radius:50%;border:0;padding:0;cursor:pointer;background:#fff url(${ICON}) center/22px no-repeat;box-shadow:0 2px 10px rgba(46,31,39,.28);animation:pop .22s cubic-bezier(.3,1.6,.6,1)}
      .b:hover{transform:scale(1.12)}
      .p{position:absolute;width:320px;box-sizing:border-box;background:#FFFBF6;color:#2E1F27;border:1.5px solid #F1DCCB;border-radius:18px;padding:12px 14px 12px;box-shadow:0 10px 30px rgba(46,31,39,.22);font:14px/1.45 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Hiragino Sans","Noto Sans KR","Noto Sans JP",sans-serif;animation:pop .2s cubic-bezier(.3,1.5,.6,1);text-align:left}
      .top{display:flex;align-items:center;gap:8px}
      .w{flex:1;min-width:0;font-weight:800;font-size:18px;border:0;background:transparent;color:inherit;font-family:inherit;padding:2px 0;border-bottom:1.5px dashed transparent;outline:0}
      .w:focus{border-bottom-color:#E8A6BF}
      select{font:12px inherit;border:1px solid #F1DCCB;border-radius:999px;background:#fff;color:#2E1F27;padding:2px 4px}
      .x{border:0;background:none;font-size:15px;cursor:pointer;color:#9B8790;padding:2px 4px}
      .sp-b{border:0;background:none;cursor:pointer;font-size:15px;padding:2px}
      .rd{font-size:12px;color:#9B8790;min-height:0}
      .m{margin:6px 0 2px;font-size:15px;min-height:21px}
      .t{font:13px inherit;font-family:inherit;border:1px solid #F1DCCB;background:#fff;color:#2E1F27;border-radius:999px;padding:2px 9px;margin:2px 4px 2px 0;cursor:pointer}
      .t.on{background:#FFE1EB;border-color:#E88BAE;font-weight:700}
      .t.big{font-size:16px;padding:4px 12px}
      .pr{margin-top:3px}.pr i{font-style:normal;font-size:11px;color:#B23A68;background:#FFE7EF;border-radius:6px;padding:1px 5px;margin-right:6px}
      .tag{font-size:11px;font-weight:700;color:#B23A68;margin-bottom:2px}
      .note{font-size:12.5px;margin-top:6px;background:#FFF4D6;border-radius:10px;padding:5px 8px;color:#5A4A1E}
      .hint{font-size:11px;color:#9B8790;margin-top:3px}
      .bs{font-size:12.5px;margin-top:6px;color:#6E5A64}.bs:empty{display:none}
      .bb{margin-left:6px;font:700 12px inherit;font-family:inherit;border:0;border-radius:999px;background:#F3E4D8;color:#2E1F27;padding:3px 9px;cursor:pointer}
      .ext{margin-top:3px;color:#9B8790}.ext:empty{display:none}
      .m.dim{color:#9B8790;font-size:13px}
      .ex{margin:8px 0 0;font-size:12.5px;color:#6E5A64;background:#F8EEE6;border-radius:10px;padding:6px 8px;max-height:96px;overflow:auto}
      .ex mark{background:#FFD9E6;color:inherit;border-radius:3px;padding:0 1px}
      .exn{font-size:11px;color:#9B8790;margin-top:3px}
      .go{margin-top:10px;width:100%;border:0;border-radius:14px;padding:10px 12px;font:800 15px inherit;font-family:inherit;color:#fff;background:#D94A7E;cursor:pointer;box-shadow:0 3px 0 #A8325D;transition:transform .08s}
      .go:active{transform:translateY(2px);box-shadow:0 1px 0 #A8325D}
      .go[disabled]{background:#E7C9D5;box-shadow:none;cursor:default}
      .done{display:flex;align-items:center;gap:10px;margin-top:10px;padding:8px 10px;border-radius:14px;background:#FFE7EF;font-weight:700;animation:pop .3s cubic-bezier(.3,1.8,.6,1)}
      .done img{width:58px;height:43px;animation:hop .6s ease-out}
      .done.dup{background:#F3ECE6;font-weight:600}
      .lk{display:block;margin-top:8px;text-align:center;font-size:12.5px;color:#B23A68;cursor:pointer;text-decoration:underline;border:0;background:none;width:100%;font-family:inherit}
      .sp{position:absolute;pointer-events:none;font-size:16px;animation:fly .8s ease-out forwards}
      @keyframes pop{from{transform:scale(.6);opacity:0}to{transform:scale(1);opacity:1}}
      @keyframes hop{0%{transform:translateY(0) rotate(0)}30%{transform:translateY(-12px) rotate(-8deg)}60%{transform:translateY(0) rotate(5deg)}100%{transform:none}}
      @keyframes fly{to{transform:translate(var(--dx),var(--dy)) scale(.4);opacity:0}}
      @media (prefers-color-scheme:dark){.p{background:#2B2228;color:#F6EAF0;border-color:#4A3A43}.t{background:#3A2E35;color:#F6EAF0;border-color:#4A3A43}.t.on{background:#7A3552;border-color:#C0668A}.pr i{background:#4A2A38;color:#F59BBE}.bs{color:#D8C6CE}.bb{background:#4A3A43;color:#F6EAF0}.rd,.hint,.ext{color:#B9A6AF}.tag{color:#F59BBE}.note{background:#4A4024;color:#F3E6B8}.m.dim,.exn,.x{color:#B9A6AF}.ex{background:#3A2E35;color:#E3D3DA}.ex mark{background:#7A3552}select{background:#3A2E35;color:#F6EAF0;border-color:#4A3A43}.done{background:#4A2A38}.done.dup{background:#3A2E35}.lk{color:#F59BBE}}
    </style><div id="z"></div>`;
    document.documentElement.appendChild(host);
    if(C && C.pet !== false && innerWidth >= 420){ MGPet.init(root); MGPet.onPoke = async () => { const o = await chrome.storage.local.get(["day"]); MGPet.say(MG.tx(C).today(o.day && o.day.d === MG.today() ? o.day.n : 0), 2200); }; }
  }
  const Z = () => root.getElementById("z");
  function close(){ if(root) Z().innerHTML = ""; cur = null; if(MGPet.asking) MGPet.home(); }

  /* 고른 단어가 들어 있던 문장(예문으로 씀): 가까운 블록의 글에서 문장 끝 기호 사이를 자른다 */
  function sentenceOf(range, word){
    let el = range.commonAncestorContainer; if(el.nodeType !== 1) el = el.parentElement;
    for(let i = 0; el && i < 6; i++){ const d = getComputedStyle(el).display; if(!/^inline/.test(d) && (el.innerText || "").length > word.length) break; el = el.parentElement; }
    const txt = ((el && el.innerText) || "").replace(/[ \t ]+/g, " "); if(!txt) return "";
    let at = txt.indexOf(word); if(at < 0) at = txt.toLowerCase().indexOf(word.toLowerCase()); if(at < 0) return "";
    const END = /[.!?。！？\n]/; let s = at, e = at + word.length;
    while(s > 0 && !END.test(txt[s - 1])) s--;
    while(e < txt.length && !END.test(txt[e])) e++;
    if(e < txt.length && txt[e] !== "\n") e++;
    let out = txt.slice(s, e).trim();
    if(out.length > 220){ const a = Math.max(0, out.indexOf(word) - 90); out = (a ? "…" : "") + out.slice(a, a + 200).trim() + "…"; }
    return out === word ? "" : out;
  }
  const okWord = s => s && s.length <= 40 && !/^[\d\s.,:;!?'"()\-–—/\\@#%&*+=<>[\]{}|~^`$€£¥₩]+$/.test(s) && !/https?:|www\./i.test(s);
  const editable = n => { const e = n && (n.nodeType === 1 ? n : n.parentElement); return !!(e && e.closest && e.closest("input,textarea,select,[contenteditable=''],[contenteditable=true]")); };

  /* 드래그가 끝나면 선택 끝 쪽에 냥이 버튼 */
  document.addEventListener("mouseup", e => {
    if(host && e.composedPath().includes(host)) return;
    setTimeout(() => {
      if(!C || (C.btn === false && !C.auto && C.pet === false)) return;
      const sel = getSelection(); if(!sel || sel.isCollapsed || !sel.rangeCount) return;
      const text = sel.toString().replace(/\s+/g, " ").trim(); if(!okWord(text) || editable(sel.anchorNode)) return;
      const r = sel.getRangeAt(0), rect = [...r.getClientRects()].pop() || r.getBoundingClientRect(); if(!rect || (!rect.width && !rect.height)) return;
      mount(); cur = { text, ex: sentenceOf(r, text), x: rect.right + scrollX, y: rect.bottom + scrollY, rect: { l: rect.left + scrollX, b: rect.bottom + scrollY } };
      /* 도트 냥이가 있으면 냥이가 달려와서 버튼이 되고, 없으면 동그란 버튼 */
      const c0 = cur; Z().innerHTML = "";
      if(!MGPet.call(rect.right, rect.bottom, () => { if(cur === c0) open(c0); })){
        Z().innerHTML = `<button class="b" type="button" title="MEOWCA" style="left:${cur.x + 4}px;top:${cur.y + 4}px"></button>`;
        Z().querySelector(".b").onclick = ev => { ev.stopPropagation(); open(cur); };
      }
      if(C.auto) open(cur);
    }, 10);
  }, true);
  document.addEventListener("mousedown", e => { if(host && e.composedPath().includes(host)) return; if(cur && !cur.open) close(); }, true);
  document.addEventListener("keydown", e => { if(e.key === "Escape" && cur) close(); }, true);
  addEventListener("pointerdown", e => { if(cur && cur.open && host && !e.composedPath().includes(host)) close(); }, true);

  /* 말풍선: 읽기·발음, 대표 뜻, 품사별 뜻(눌러서 고르기), 원형, 문장과 그 번역 */
  async function open(c){
    C = await MG.cfg(); const x = MG.tx(C); c.open = true; c.lang = MG.detect(c.text, C); c.fixed = ""; c.pick = new Set(); c.ex0 = c.ex || "";
    const W = 320, left = Math.max(scrollX + 8, Math.min(c.rect.l, scrollX + document.documentElement.clientWidth - W - 12));
    const langs = Object.keys(MG.FLAGS);
    Z().innerHTML = `<div class="p" role="dialog" aria-label="MEOWCA" style="left:${left}px;top:${c.rect.b + 8}px">
      <div class="top"><input class="w" value="${esc(c.text)}" spellcheck="false" aria-label="word"><button class="sp-b" type="button" title="${esc(x.speak)}" aria-label="${esc(x.speak)}">🔊</button><select aria-label="${esc(x.lang)}">${langs.map(k => `<option value="${k}"${k === c.lang ? " selected" : ""}>${MG.FLAGS[k]} ${esc(MG.LANG_NAMES[C.ui][k])}</option>`).join("")}</select><button class="x" type="button" aria-label="close">✕</button></div>
      <div class="rd"></div><div class="m dim">${esc(x.finding)}</div><div class="ps"></div><div class="bs"></div>
      <div class="nt"></div><div class="exw"></div>
      <button class="go" type="button">${esc(x.grab)}</button><div class="res"></div></div>`;
    const P = Z().querySelector(".p"), inp = P.querySelector(".w"), sel = P.querySelector("select");
    P.querySelector(".x").onclick = close;
    P.querySelector(".sp-b").onclick = () => { try{ speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(inp.value.trim()); u.lang = MG.SPEECH[c.lang] || c.lang; u.rate = .9; speechSynthesis.speak(u); }catch(_){} };
    sel.onchange = () => { c.lang = c.fixed = sel.value; c.ex = c.ex0; look(); };
    let tm; inp.oninput = () => { clearTimeout(tm); tm = setTimeout(look, 450); };
    inp.onkeydown = e => { if(e.key === "Enter") P.querySelector(".go").click(); e.stopPropagation(); };
    inp.onkeyup = inp.onkeypress = e => e.stopPropagation();
    P.querySelector(".go").onclick = () => grab(c, P);
    look();
    /* ① 유행어 사전·② 구글 사전으로 바로 보여 주고, ③ AI 키가 있으면 이 문장에 맞는 뜻·문장 번역으로 바꿔 끼운다 */
    async function look(){
      const w = inp.value.replace(/\s+/g, " ").trim(), m = P.querySelector(".m"), ps = P.querySelector(".ps"), bs = P.querySelector(".bs"), rd = P.querySelector(".rd"), nt = P.querySelector(".nt"); c.m = ""; c.pick = new Set(); c.exTr = c.exAi = ""; c.ex = c.ex0;
      ps.innerHTML = bs.innerHTML = nt.innerHTML = ""; rd.textContent = ""; m.className = "m dim"; m.textContent = x.finding; if(!w) return;
      const live = () => inp.value.replace(/\s+/g, " ").trim() === w && P.isConnected;
      let r = null; try{ r = await chrome.runtime.sendMessage({ type: "mg-look", q: w, hint: c.fixed || MG.detect(w, C), fixed: c.fixed, to: C.ui }); }catch(_){}
      if(!live()) return;
      r = r || { m: "", pos: [], base: "", read: "" };
      if(r.lang && !c.fixed){ c.lang = r.lang; sel.value = r.lang; }
      if(c.lang === C.ui){ m.textContent = x.same; return; }
      if(!c.ex0 && r.slEx){ c.ex = r.slEx; c.exTr = r.slTr || ""; }   // 페이지에 문장이 없으면(단어만 있는 제목 등) 유행어 사전의 예문을 쓴다
      const main = r.m || (r.pos[0] && r.pos[0].terms[0].w) || "";
      draw({ main, tag: r.via === "slang" ? x.slangTag : "", pos: r.pos || [], base: r.base, read: r.read, note: "" }); exDraw(); if(!c.exTr) exTr();
      if(!r.ai) return;
      nt.innerHTML = `<div class="hint">${esc(x.aiFinding)}</div>`;
      let a = null; try{ a = await chrome.runtime.sendMessage({ type: "mg-ai", q: w, ex: c.ex0 || "", lang: c.lang, to: C.ui }); }catch(_){}
      if(!live()) return;
      if(!a || a.err || !a.m){ nt.innerHTML = `<div class="hint">${esc(a && a.err === "key" ? x.aiKey : x.aiErr)}</div>`; return; }
      const pos = (a.others.length ? [{ pos: "", terms: a.others.map(t => ({ w: t })) }] : []).concat((r.pos || []).map(e => ({ pos: e.pos, terms: e.terms.filter(t => !a.others.includes(t.w)) })));
      draw({ main: a.m, tag: x.aiTag, pos, base: a.base || r.base, read: a.read || r.read, note: a.note });
      if(a.sent && c.ex0){ c.exTr = a.sent; c.exAi = 1; exDraw(); }
    }
    function draw(o){
      const m = P.querySelector(".m"), ps = P.querySelector(".ps"), bs = P.querySelector(".bs"), rd = P.querySelector(".rd"), nt = P.querySelector(".nt");
      rd.textContent = o.read || ""; c.m = o.main; c.pick = new Set(); nt.innerHTML = o.note ? `<div class="note">💡 ${esc(o.note)}</div>` : ""; ps.innerHTML = bs.innerHTML = "";
      if(!o.main){ m.className = "m dim"; m.textContent = x.noMean; return; }
      c.pick.add(o.main); m.className = "m"; m.innerHTML = (o.tag ? `<div class="tag">${esc(o.tag)}</div>` : "") + `<button type="button" class="t on big" data-t="${esc(o.main)}">${esc(o.main)}</button>`;
      ps.innerHTML = o.pos.map(e => { const ts = e.terms.filter(t => t.w !== o.main); return ts.length ? `<div class="pr">${e.pos ? `<i>${esc(x.pos[e.pos] || e.pos)}</i>` : ""}${ts.map(t => `<button type="button" class="t" data-t="${esc(t.w)}">${esc(t.w)}</button>`).join("")}</div>` : ""; }).join("");
      if(ps.innerHTML) ps.insertAdjacentHTML("beforeend", `<div class="hint">${esc(x.pick)}</div>`);
      P.querySelectorAll(".t").forEach(b => b.onclick = () => { const t = b.dataset.t; if(c.pick.has(t)){ if(c.pick.size > 1){ c.pick.delete(t); b.classList.remove("on"); } } else { c.pick.add(t); b.classList.add("on"); } });
      if(o.base){ bs.innerHTML = `<span>${esc(x.base(o.base))}</span><button type="button" class="bb">${esc(x.baseBtn)}</button>`; bs.querySelector(".bb").onclick = () => { inp.value = o.base; look(); }; }
    }
    function exDraw(){ const el = P.querySelector(".exw"); el.innerHTML = c.ex ? `<div class="ex">${hl(c.ex, inp.value.trim())}<div class="ext">${esc(c.exTr || "")}</div></div><div class="exn">${esc(x.fromSentence)}</div>` : ""; }
    async function exTr(){
      if(!c.ex || c.lang === C.ui) return; const ex = c.ex; let r = null;
      try{ r = await chrome.runtime.sendMessage({ type: "mg-sent", q: ex, from: c.lang, to: C.ui }); }catch(_){}
      if(!P.isConnected || c.ex !== ex || c.exAi) return; c.exTr = (r && r.m) || ""; exDraw();
    }
  }
  function hl(s, w){ const i = s.toLowerCase().indexOf(w.toLowerCase()); return i < 0 ? esc(s) : esc(s.slice(0, i)) + "<mark>" + esc(s.slice(i, i + w.length)) + "</mark>" + esc(s.slice(i + w.length)); }

  async function grab(c, P){
    const x = MG.tx(C), w = P.querySelector(".w").value.replace(/\s+/g, " ").trim(); if(!w) return;
    if(w.length > 40){ P.querySelector(".res").innerHTML = `<div class="done dup">${esc(x.tooLong)}</div>`; return; }
    const go = P.querySelector(".go"); go.disabled = true;
    const r = await MG.push({ w, l: c.lang, m: [...c.pick].join(", ").slice(0, 80), ex: c.ex || "", x: c.ex ? (c.exTr || "") : "", to: C.ui, u: location.href.slice(0, 300), ti: document.title.slice(0, 120) });
    go.remove();
    P.querySelector(".res").innerHTML = r.dup ? `<div class="done dup"><img src="${CAT_ASK}" alt="">${esc(x.already)}</div>`
      : `<div class="done"><img src="${CAT}" alt="">${esc(x.saved(r.n))}</div>`;
    P.querySelector(".res").insertAdjacentHTML("beforeend", `<button class="lk" type="button">${esc(x.open)} →</button>`);
    P.querySelector(".lk").onclick = () => chrome.runtime.sendMessage({ type: "mg-open" });
    if(!r.dup){ sparkle(P); if(MGPet.on) MGPet.carry(w, "+1 🧺 " + r.n); }
  }
  function sparkle(P){
    const b = P.getBoundingClientRect(), cx = b.left + scrollX + 40, cy = b.top + scrollY + b.height - 40;
    ["✨", "🐾", "💖", "⭐", "🐾", "✨", "💫", "🐟"].forEach((e, i) => { const s = document.createElement("span"); s.className = "sp"; s.textContent = e;
      const a = (i / 8) * Math.PI * 2; s.style.cssText = `left:${cx}px;top:${cy}px;--dx:${Math.cos(a) * 70}px;--dy:${Math.sin(a) * 60 - 20}px`; Z().appendChild(s); setTimeout(() => s.remove(), 900); });
  }

  /* AI 대화 화면 등에서 「묘카 카드」(MEOWCA 1 | ja>ko 로 시작하는 코드 블록)를 찾으면 냥이가 달려가고, 누르면 한꺼번에 담는다 */
  const cardSeen = new Set(), cardLast = new WeakMap();
  function scanCards(){
    if(document.hidden || !C || (cur && cur.open) || MGPet.asking) return; const els = document.querySelectorAll("pre, code"); if(els.length > 400) return;
    for(const el of els){ const tx = (el.textContent || "").trim(); if(tx.length > 8000 || !/^MEOWCA\s*1\s*\|/m.test(tx) || cardSeen.has(tx)) continue;
      if(cardLast.get(el) !== tx){ cardLast.set(el, tx); continue; }   // 아직 쓰는 중일 수 있어서, 두 번 연달아 같은 글일 때만
      const items = MG.parseCard(tx), r = el.getBoundingClientRect(); if(!items.length || r.bottom < 40 || r.top > innerHeight - 40 || !r.width) continue;
      cardSeen.add(tx); mount(); const x = MG.tx(C), act = async () => { let n = 0, last = 0; for(const it of items){ const o = await MG.push(Object.assign({ u: location.href.slice(0, 300), ti: document.title.slice(0, 120) }, it)); if(!o.dup) n++; last = o.n; }
        Z().innerHTML = ""; if(MGPet.on) MGPet.carry(items[0].w + (items.length > 1 ? " …" : ""), n ? x.cardDone(n) + " " + last : x.already); };
      if(!MGPet.call(Math.min(r.right - 70, innerWidth - 80), Math.max(60, r.top + 44), act, x.card(items.length))){
        Z().innerHTML = `<button class="b" type="button" title="${esc(x.card(items.length))}" style="left:${r.right + scrollX - 40}px;top:${r.top + scrollY + 6}px"></button>`; Z().querySelector(".b").onclick = ev => { ev.stopPropagation(); act(); }; }
      return; }
  }
  setInterval(scanCards, 2500);

  /* 우클릭 메뉴 「묘카에 담기」 → 말풍선을 연다 */
  chrome.runtime.onMessage.addListener((msg, _s, reply) => {
    if(!msg || msg.type !== "mg-grab-sel") return;
    const sel = getSelection(); let r = sel && sel.rangeCount ? sel.getRangeAt(0) : null; const text = msg.text.replace(/\s+/g, " ").trim();
    const rect = r ? ([...r.getClientRects()].pop() || r.getBoundingClientRect()) : { left: 40, bottom: 40, right: 40 };
    mount(); cur = { text: text.slice(0, 40), ex: r ? sentenceOf(r, text) : "", rect: { l: rect.left + scrollX, b: rect.bottom + scrollY } };
    open(cur); reply({ ok: 1 });
  });
})();

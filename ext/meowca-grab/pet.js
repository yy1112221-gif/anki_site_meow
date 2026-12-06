/* 도트 냥이: 페이지 아래를 걸어 다니다가, 단어를 드래그하면 달려오고, 담으면 단어를 물고 바구니로 가져간다 */
const MGPet = (() => {
  const F = {"walk1":["..........k...k.",".........kpk.kpk",".........kwwkwwk",".k.......kwwwwwk","kwk......kwkwkwk","kwk.kkkkkkpwwwpk",".kwkwwwwwwwwwwwk",".kwwwwwwwwwwwwk.","..kwwwwwwwwwwwk.","..kwwwwwwwwwwsk.","..kwskkwskkwskk.","..kwk..kwk.kwk..","..kkk..kkk.kkk.."],"walk2":["..........k...k.",".........kpk.kpk",".........kwwkwwk",".........kwwwwwk",".kk......kwkwkwk","kwwkkkkkkkpwwwpk",".kwwwwwwwwwwwwwk","..kwwwwwwwwwwwk.","..kwwwwwwwwwwwk.","..kwwwwwwwwwwsk.","..kkwskkkwskkk..","...kwk..kwk.....","...kkk..kkk....."],"sit":["................","..........k...k.",".........kpk.kpk",".........kwwkwwk",".........kwwwwwk",".........kwkwkwk","....kkkkkkpwwwpk","...kwwwwwwwwwwwk","..kwwwwwwwwwwwwk",".kkwwwwwwwwwwwsk","kwkwwwwwwwwwwwsk","kwwkwwkwwwkwwksk",".kkkkkkkkkkkkkk."]};
  const PAL = { k: "#2E1F27", w: "#FFFDF8", p: "#F28AB2", s: "#E8DCCB" }, SC = 3, W = 16 * SC, H = 13 * SC;
  let el = null, cv = null, g = null, tag = null, box = null, st = null, raf = 0, onClick = null, sayTm = 0;
  function paint(name){ if(st.frame === name) return; st.frame = name; g.clearRect(0, 0, 16, 13); F[name].forEach((r, y) => { for(let x = 0; x < 16; x++){ const c = PAL[r[x]]; if(c){ g.fillStyle = c; g.fillRect(x, y, 1, 1); } } }); }
  const homeY = () => innerHeight - H - 2, maxX = () => Math.max(0, document.documentElement.clientWidth - W - 4);
  function init(root){
    if(el) return; box = document.createElement("div"); box.id = "pet";
    box.innerHTML = `<style>
      .cat{position:fixed;left:0;top:0;width:${W}px;height:${H}px;cursor:pointer;z-index:2;will-change:transform;filter:drop-shadow(0 2px 2px rgba(46,31,39,.25))}
      .cat canvas{width:${W}px;height:${H}px;image-rendering:pixelated;display:block}
      .cat.l canvas{transform:scaleX(-1)}
      .cat.hop canvas{animation:phop .35s ease-out}
      .tg{position:absolute;left:50%;bottom:${H + 4}px;transform:translateX(-50%);white-space:nowrap;background:#FFFBF6;color:#2E1F27;border:2px solid #2E1F27;border-radius:8px;padding:2px 7px;font:700 12px/1.3 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Hiragino Sans","Noto Sans KR",sans-serif;pointer-events:none;max-width:220px;overflow:hidden;text-overflow:ellipsis}
      .tg:empty{display:none}
      .tg.word{background:#FFE08A}
      .hid{position:absolute;right:-8px;top:-10px;width:16px;height:16px;border-radius:50%;border:0;background:#2E1F27;color:#fff;font:700 10px/16px sans-serif;padding:0;cursor:pointer;display:none}
      .cat:hover .hid{display:block}
      @keyframes phop{0%{translate:0 0}45%{translate:0 -12px}100%{translate:0 0}}
      @media (prefers-reduced-motion:reduce){.cat.hop canvas{animation:none}}
    </style><div class="cat"><div class="tg"></div><canvas width="16" height="13"></canvas><button class="hid" type="button" aria-label="hide">×</button></div>`;
    root.appendChild(box); el = box.querySelector(".cat"); cv = el.querySelector("canvas"); g = cv.getContext("2d"); tag = el.querySelector(".tg");
    st = { x: Math.random() * maxX(), y: homeY(), tx: null, ty: null, dir: 1, mode: "wander", frame: "", rest: 0, t: 0, ft: 0, wait: 1 + Math.random() * 3 };
    paint("sit"); place();
    el.addEventListener("click", e => { e.stopPropagation(); if(e.target.classList.contains("hid")){ hide(); return; } if((st.mode === "ask" || st.mode === "run") && onClick){ const f = onClick; f(); return; } hop(); if(MGPet.onPoke) MGPet.onPoke(); });
    el.addEventListener("mousedown", e => e.stopPropagation()); el.addEventListener("mouseup", e => e.stopPropagation());
    addEventListener("resize", () => { if(st.mode === "wander" || st.mode === "home") st.y = homeY(); st.x = Math.min(st.x, maxX()); place(); });
    addEventListener("scroll", () => { if(st && st.mode === "ask") home(); }, { passive: true });
    document.addEventListener("visibilitychange", () => { if(document.hidden) cancelAnimationFrame(raf); else { st.t = 0; raf = requestAnimationFrame(tick); } });
    raf = requestAnimationFrame(tick);
  }
  function place(){ el.style.transform = `translate(${Math.round(st.x)}px,${Math.round(st.y)}px)`; el.classList.toggle("l", st.dir < 0); }
  function hop(){ el.classList.remove("hop"); void el.offsetWidth; el.classList.add("hop"); }
  function say(text, ms, cls){ clearTimeout(sayTm); tag.className = "tg" + (cls ? " " + cls : ""); tag.textContent = text || ""; if(ms) sayTm = setTimeout(() => { tag.textContent = ""; }, ms); }
  function tick(now){
    raf = requestAnimationFrame(tick); const dt = Math.min(.05, st.t ? (now - st.t) / 1000 : 0); st.t = now; st.ft += dt;
    if(st.tx != null){   // 목표로 달려가기
      const dx = st.tx - st.x, dy = st.ty - st.y, d = Math.hypot(dx, dy), sp = st.speed * dt; if(Math.abs(dx) > 2) st.dir = dx > 0 ? 1 : -1;
      if(d <= sp){ st.x = st.tx; st.y = st.ty; st.tx = st.ty = null; const f = st.arrive; st.arrive = null; paint("sit"); place(); if(f) f(); return; }
      st.x += dx / d * sp; st.y += dy / d * sp; paint(Math.floor(st.ft * 12) % 2 ? "walk1" : "walk2"); place(); return;
    }
    if(st.mode !== "wander") return;
    if(st.wait > 0){ st.wait -= dt; paint("sit"); return; }   // 잠깐 앉아 쉬기
    if(st.rest <= 0){ st.rest = 2 + Math.random() * 5; st.dir = Math.random() < .5 ? -1 : 1; }
    st.rest -= dt; st.x += st.dir * 34 * dt; if(st.x <= 0){ st.x = 0; st.dir = 1; } if(st.x >= maxX()){ st.x = maxX(); st.dir = -1; }
    if(st.rest <= 0) st.wait = 1.5 + Math.random() * 6;
    paint(Math.floor(st.ft * 6) % 2 ? "walk1" : "walk2"); place();
  }
  function go(x, y, speed, arrive){ st.tx = Math.max(0, Math.min(maxX(), x)); st.ty = Math.max(0, Math.min(homeY(), y)); st.speed = speed; st.arrive = arrive; }
  /* 고른 단어 옆으로 달려와서 기다린다(누르면 뜻 말풍선) */
  function call(cx, cy, fn, label){ if(!el || st.hidden) return false; st.seq = (st.seq || 0) + 1; onClick = fn; st.mode = "run"; say(""); go(cx + 4, cy - H + 2, 1500, () => { st.mode = "ask"; st.dir = -1; place(); say(label || "?", 0); hop(); }); return true; }
  function home(){ if(!el || st.hidden) return; onClick = null; if(st.mode === "carry") return; st.mode = "home"; say(""); go(st.x, homeY(), 700, () => { st.mode = "wander"; st.wait = 1; }); }
  /* 단어를 물고 오른쪽 아래 바구니로 */
  function carry(word, done){ if(!el || st.hidden) return; onClick = null; st.mode = "carry"; say(word, 0, "word"); hop(); const q = st.seq = (st.seq || 0) + 1;
    setTimeout(() => q === st.seq && go(maxX() - 6, homeY(), 520, () => { say(done || "", 2600); hop(); st.mode = "wander"; st.wait = 2.6; }), 380); }
  function hide(){ if(!el) return; st.hidden = true; cancelAnimationFrame(raf); el.style.display = "none"; }
  return { init, call, home, carry, say, hop, get on(){ return !!el && !st.hidden; }, get asking(){ return !!el && st.mode === "ask"; }, onPoke: null };
})();

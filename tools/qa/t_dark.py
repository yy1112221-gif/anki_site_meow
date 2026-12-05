# 다크 모드 글자 대비 (12-05 「다크모드에서 흰 버튼에 흰 글씨」): 다크(와 라이트) 모드로 주요 화면을 열어 보이는 글자마다
# 글자색과 실제 바탕색(반투명·그라데이션 겹침 계산)의 대비를 재고 3:1 미만이면 실패. LINE 버튼(브랜드 색)은 제외.
# 화면: 홈·단어장·단어 추가·원리/설정·친구·풀이(쓰기·고르기·오답)·동사 뿌수기(홈·격투·활용표·타임어택)·냥이(꾸미기·자랑하기)
import asyncio, json, datetime
from playwright.async_api import async_playwright
SCAN = r"""// returns list of low-contrast visible text elements
(() => {
  const P = s => { const m = s.match(/rgba?\(([^)]+)\)/); if(!m) return null; const a = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [a[0],a[1],a[2],a.length>3?a[3]:1]; };
  const L = c => { const f = v => { v/=255; return v<=.03928? v/12.92 : Math.pow((v+.055)/1.055,2.4); }; return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2]); };
  const over = (top, bot) => { const a = top[3]; return [top[0]*a+bot[0]*(1-a), top[1]*a+bot[1]*(1-a), top[2]*a+bot[2]*(1-a), 1]; };
  const bgOf = el => { const st = []; let e = el, img = false;
    for(; e; e = e.parentElement){ const cs = getComputedStyle(e); let c = P(cs.backgroundColor); if(cs.backgroundImage !== 'none' && /gradient/.test(cs.backgroundImage)){ img = true; const g = P(cs.backgroundImage); if(g && g[3] > 0 && (!c || c[3] === 0)) c = g; } if(c && c[3] > 0) { st.push(c); if(c[3] >= 1) break; } }
    let b = [255,255,255,1]; if(!e){ b = P(getComputedStyle(document.documentElement).backgroundColor) || b; if(b[3]===0) b=[255,255,255,1]; }
    for(let i = st.length-1; i>=0; i--) b = over(st[i], b); return {b, img}; };
  const out = [], seen = new Set();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for(let n; n = walker.nextNode();){ const t = n.textContent.trim(); if(!t || !/[\p{L}\p{N}]/u.test(t)) continue; const el = n.parentElement; if(!el || seen.has(el) || el.closest('svg')) continue; seen.add(el);
    const r = el.getBoundingClientRect(); if(r.width < 2 || r.height < 2 || r.bottom < 0 || r.top > innerHeight) continue;
    const cs = getComputedStyle(el); if(cs.visibility === 'hidden' || +cs.opacity === 0) continue; const cx = Math.min(innerWidth-1, Math.max(0, r.left + Math.min(r.width/2, 12))), cy = Math.min(innerHeight-1, Math.max(0, r.top + r.height/2)); const hit = document.elementFromPoint(cx, cy); if(hit && !(hit === el || el.contains(hit) || hit.contains(el))) continue;
    let op = 1; for(let e = el; e; e = e.parentElement){ op *= +getComputedStyle(e).opacity; } if(op < .05) continue;
    const fg = P(cs.color); if(!fg) continue; const {b, img} = bgOf(el); const f = over(fg, b);
    const l1 = L(f), l2 = L(b), cr = (Math.max(l1,l2)+.05)/(Math.min(l1,l2)+.05);
    if(cr < 3) out.push({cr: +cr.toFixed(2), img, t: t.slice(0,30), sel: el.tagName.toLowerCase() + (el.id?'#'+el.id:'') + (el.className && typeof el.className==='string' ? '.'+el.className.trim().split(/\s+/).join('.') : ''), par: (el.closest('button,.btn,[class]')||el).className.toString().slice(0,60), fg: cs.color, bg: 'rgb('+b.slice(0,3).map(Math.round).join(',')+')'}); }
  return out;
})()
"""
MIN = 3.0
SKIP = ("btn.prov",)
def ds(d): return (datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=d, hours=4)).strftime("%Y-%m-%d")
def card(i,lang,word,meaning,**k):
  c=dict(id=i,lang=lang,word=word,meaning=meaning,deck="default",example="",due=ds(1),level=2,reps=3,lapses=0,created=1,introduced="2025-12-01",S=4,D=5,last=ds(5),step=4,log=[]); c.update(k); return c
def state(ui, lang):
  cards={"e1":card("e1","es","mesa","탁자"),"e2":card("e2","es","ser","~이다"),"e3":card("e3","es","comer","먹다"),"h1":card("h1","ko","고양이","猫")}
  return {"cards":cards,"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"stepv":1,"settings":{"ui":ui,"lang":lang}}}
CLEAN="()=>{document.querySelectorAll('.sheet-bg,#riskPop,.sup-ov,#s7,.toast').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')){const c=document.querySelector('#petClose'); c&&c.click();}}"
ASK="""([id,mode])=>{ const t=window.__t; document.querySelectorAll('.sheet-bg,#riskPop,.sup-ov,#s7').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')) document.querySelector('#petClose').click();
  t.showView('today'); t.setSES({queue:[{id,mode,st:4,k:'w'}],done:0,failed:{},remaining:{[id]:1},finished:[],state:null,course:{n:12,i:0,newK:0,ok:0,g:0}}); t.$('#sessionStart').classList.add('hidden'); t.$('#sessionBox').classList.remove('hidden'); t.nextItem(); return 1; }"""
BAD=[]; N=[0]
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); errs=[]
    for scheme in ["dark","light"]:
      for ui,lang in [("ko","es"),("ja","ko")]:
        ctx=await b.new_context(viewport={"width":390,"height":844},locale="ko-KR",has_touch=True,is_mobile=True,color_scheme=scheme)
        pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto("http://localhost:8765/index.html")
        await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(state(ui,lang))); await pg.reload(); await pg.wait_for_timeout(1500)
        async def scan(name, scroll=None):
          res=[]
          for y in range(0, 3600, 600):
            await pg.evaluate("([y,s])=>{ const r = s ? document.querySelector(s) : document.scrollingElement; if(r) r.scrollTo(0,y); }", [y, scroll]); await pg.wait_for_timeout(80)
            res += await pg.evaluate(SCAN)
          await pg.evaluate("(s)=>{ const r = s ? document.querySelector(s) : document.scrollingElement; if(r) r.scrollTo(0,0); }", scroll)
          N[0]+=1; seen=set()
          for r in res:
            k=(r["sel"],r["t"])
            if k in seen or any(s in r["sel"] for s in SKIP) or r["cr"]>=MIN: continue
            seen.add(k); BAD.append(f"[{scheme}/{ui}] {name}: {r['cr']} {r['sel'][:50]} 「{r['t']}」 {r['fg']} on {r['bg']}")
        await pg.evaluate(CLEAN); await pg.wait_for_timeout(300); await scan("홈")
        for v,nm in [("list","단어장"),("add","단어 추가"),("how","원리·설정"),("fr","친구")]:
          await pg.evaluate(f"()=>window.__t.showView('{v}')"); await pg.wait_for_timeout(400); await scan(nm)
        cid = "e1" if lang=="es" else "h1"
        for mode in ["recall","choice"]:
          await pg.evaluate(ASK,[cid,mode]); await pg.wait_for_timeout(600); await scan("풀이 "+mode)
        await pg.evaluate(ASK,[cid,"recall"]); await pg.wait_for_timeout(500)
        await pg.evaluate("()=>{ const i=document.querySelector('#ans'); i.value='x'; i.dispatchEvent(new Event('input',{bubbles:true})); document.querySelector('.vk-host [data-v=\"@ok\"], #chk').click(); }"); await pg.wait_for_timeout(600); await scan("오답")
        await pg.evaluate("()=>{ document.body.classList.remove('focus'); window.__t.showView('today'); }"); await pg.goto("http://localhost:8765/index.html"); await pg.wait_for_timeout(1500); await pg.evaluate(CLEAN)
        if lang=="es":
          await pg.evaluate("()=>document.querySelector('[data-vb]').click()"); await pg.wait_for_timeout(2500); await scan("동사 뿌수기", "#vbRoot")
          for a,nm in [("battle","격투"),("table","활용표"),("ta","타임어택")]:
            await pg.evaluate("()=>document.querySelector('#vbRoot [data-a=\"home\"]')?.click()"); await pg.wait_for_timeout(500)
            await pg.evaluate(f"()=>document.querySelector('#vbRoot [data-a=\"{a}\"]')?.click()"); await pg.wait_for_timeout(1300); await scan(nm, "#vbRoot")
          await pg.goto("http://localhost:8765/index.html"); await pg.wait_for_timeout(1500); await pg.evaluate(CLEAN)
        await pg.evaluate("()=>document.querySelector('.hv2-feed')?.click()"); await pg.wait_for_timeout(1500); await scan("냥이")
        await pg.evaluate("()=>document.querySelector('#petCos')?.click()"); await pg.wait_for_timeout(1000); await scan("꾸미기")
        await pg.evaluate("()=>document.querySelector('#petBrag')?.click()"); await pg.wait_for_timeout(1200); await scan("자랑하기")
        await ctx.close()
    for x in BAD: print("❌", x)
    print(("✅" if not BAD else "❌"), f"다크·라이트 대비 {N[0]}개 화면, 3:1 미만 {len(BAD)}곳")
    if errs: print("❌ 페이지 오류", errs[:3])
    if BAD or errs: raise SystemExit(1)
asyncio.run(main())

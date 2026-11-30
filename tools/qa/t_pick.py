# R-1130-루프-pick접근성 (검수단 R1-40-2·R1-40-3·R1-40-4): 뜻 고르기 보기 포커스·✓✗ 기호·aria-label·분홍 대비 4.5:1
import asyncio, json, datetime
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
def ds(d): return (datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=d, hours=4)).strftime("%Y-%m-%d")
def card(i,word,meaning):
  return dict(id=i,lang="es",word=word,meaning=meaning,deck="default",example="",exampleKo="",due=ds(1),level=2,reps=3,lapses=0,created=1,introduced="2025-12-01",S=4,D=5,last=ds(5),step=1,log=[])
W8=[("len","lento","느린"),("mesa","mesa","탁자"),("silla","silla","의자"),("casa","casa","집"),("perro","perro","개"),("gato","gato","고양이"),("agua","agua","물"),("libro","libro","책")]
def state(ui):
  return {"cards":{i:card(i,w,m) for i,w,m in W8},"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"stepv":1,"settings":{"ui":ui,"lang":"es","vk":True}}}
ASK="""([id,mode,st])=>{ const t=window.__t; document.querySelectorAll('.sheet-bg,#riskPop,.sup-ov,#s7').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')) document.querySelector('#petClose').click();
  t.showView('today'); t.setSES({queue:[{id,mode,st:st||1,k:'w'}],done:0,failed:{},remaining:{[id]:1},finished:[],state:null,course:{n:12,i:0,newK:0,ok:0,g:0}}); t.$('#sessionStart').classList.add('hidden'); t.$('#sessionBox').classList.remove('hidden'); t.nextItem(); return 1; }"""
# 냥이 화면·팝업이 늦게 열리면(부하) 먼저 닫음 — 뒤 화면 클릭이 가로막히지 않게
CLOSE="()=>{ document.querySelectorAll('.sheet-bg,#riskPop,.sup-ov,#s7').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')){ const c=document.querySelector('#petClose'); if(c) c.click(); } return 1; }"
CLICK="sel=>{ const e=document.querySelector(sel); if(e) e.click(); return !!e; }"
SCROLL="()=>{ const e=document.scrollingElement; return e.scrollHeight-e.clientHeight; }"
INFO="""()=>{ const bs=[...document.querySelectorAll('#pkG .pk-b')]; const a=document.activeElement;
  return { act: a ? (a.id || a.tagName) : null, bs: bs.map(b=>({t:b.textContent, c:b.className, l:b.getAttribute('aria-label'), m:(b.querySelector('.pk-m[aria-hidden="true"]')||{}).textContent||'', vis:(()=>{ const m=b.querySelector('.pk-m'); if(!m) return 0; const r=m.getBoundingClientRect(); return r.width>4&&r.height>4?1:0; })()})) }; }"""
CONTRAST="""()=>{ const P=s=>{ const m=s.match(/[\\d.]+/g).map(Number); return m; };
  const L=([r,g,b])=>{ const f=v=>{ v/=255; return v<=0.03928? v/12.92 : Math.pow((v+0.055)/1.055,2.4); }; return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b); };
  const cr=(a,b)=>{ const x=L(a), y=L(b); return (Math.max(x,y)+.05)/(Math.min(x,y)+.05); };
  const bgOf=e=>{ while(e){ const c=P(getComputedStyle(e).backgroundColor); if(c.length<4||c[3]>0.5) { if(c.length===3||c[3]>0.5) return c.slice(0,3); } e=e.parentElement; } return [255,255,255]; };
  const out={}; for(const sel of ['#chk','#hfToggle','.vk-ok']){ const e=document.querySelector(sel); if(!e){ out[sel]=null; continue; } const cs=getComputedStyle(e); const fg=P(cs.color).slice(0,3); const bg=bgOf(e); out[sel]=+cr(fg,bg).toFixed(2); } return out; }"""
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); errs=[]
    for scheme in ["light","dark"]:
     for W,H in [(390,844),(360,640)]:
      for ui in ["ko","ja"]:
        tag=f"{scheme} {W}x{H} ui {ui}"
        ctx=await b.new_context(viewport={"width":W,"height":H},locale="ko-KR",color_scheme=scheme)
        pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto("http://localhost:8765/index.html")
        await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(state(ui))); await pg.reload(); await pg.wait_for_timeout(2500); await pg.evaluate(CLOSE)
        await pg.evaluate(ASK,["len","pick",1]); await pg.wait_for_timeout(400)
        a=await pg.evaluate(INFO)
        ok(f"{tag} 뜻 고르기 보기 4개", len(a["bs"])==4, a)
        if len(a["bs"])!=4: await ctx.close(); continue
        ok(f"{tag} 답하기 전 기호·이름 없음", all(x["l"] is None and x["m"]=="" for x in a["bs"]), a["bs"])
        if scheme=="light":
          # 오답 고르기 (키보드로: 보기에 포커스 → Enter)
          wrong=[i for i,x in enumerate(a["bs"]) if x["t"]!="느린"][0]
          await pg.evaluate(CLOSE); await pg.focus(f'#pkG .pk-b[data-i="{wrong}"]'); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(300)
          a=await pg.evaluate(INFO)
          ok(f"{tag} 오답 뒤 포커스 = 다음 버튼(#chk)", a["act"]=="chk", a["act"])
          okb=[x for x in a["bs"] if "ok" in x["c"].split()]; nob=[x for x in a["bs"] if "no" in x["c"].split()]
          ok(f"{tag} 정답 보기 ✓(화면에 보임) + aria-label", len(okb)==1 and "✓" in okb[0]["m"] and okb[0]["vis"] and okb[0]["l"] and ("正解" if ui=="ja" else "정답") in okb[0]["l"] and okb[0]["t"].replace("✓","") in okb[0]["l"], okb)
          ok(f"{tag} 고른 오답 ✗(화면에 보임) + aria-label", len(nob)==1 and "✗" in nob[0]["m"] and nob[0]["vis"] and nob[0]["l"] and ("不正解" if ui=="ja" else "오답") in nob[0]["l"], nob)
          ok(f"{tag} 나머지 보기는 기호·이름 없음", sum(1 for x in a["bs"] if x["l"] is None and x["m"]=="")==2, a["bs"])
          ok(f"{tag} 오답 판정 회귀(.feedback.no)", await pg.query_selector("#fb .feedback.no") is not None)
          ok(f"{tag} 오답 화면 스크롤 없음", await pg.evaluate(SCROLL)<=2)
          await pg.evaluate(CLOSE); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(500)   # 포커스된 다음 버튼 → 다음으로 넘어감
          ok(f"{tag} Enter로 다음 진행(보기 화면 사라짐)", await pg.evaluate("()=>!document.querySelector('#pkG .pk-b[data-i]') || document.querySelectorAll('#pkG .pk-b.ok').length===0"))
          # 정답 고르기
          await pg.evaluate(ASK,["len","pick",1]); await pg.wait_for_timeout(400)
          a=await pg.evaluate(INFO); right=[i for i,x in enumerate(a["bs"]) if x["t"]=="느린"][0]
          await pg.evaluate(CLICK, f'#pkG .pk-b[data-i="{right}"]'); await pg.wait_for_timeout(300)
          a=await pg.evaluate(INFO)
          ok(f"{tag} 정답 뒤 포커스 = #chk", a["act"]=="chk", a["act"])
          okb=[x for x in a["bs"] if "ok" in x["c"].split()]
          ok(f"{tag} 고른 정답 ✓ + 「고른 답」 이름", len(okb)==1 and "✓" in okb[0]["m"] and ("選んだ" if ui=="ja" else "고른 답") in (okb[0]["l"] or ""), okb)
          ok(f"{tag} 정답 판정 회귀(.feedback.ok)", await pg.query_selector("#fb .feedback.ok") is not None)
          # 모르겠어 → 정답만 ✓
          await pg.evaluate(ASK,["len","pick",1]); await pg.wait_for_timeout(400)
          await pg.evaluate(CLICK, "#idk"); await pg.wait_for_timeout(300); a=await pg.evaluate(INFO)
          ok(f"{tag} 모르겠어: 정답만 ✓·포커스 #chk", a["act"]=="chk" and sum(1 for x in a["bs"] if "✓" in x["m"])==1 and not any("✗" in x["m"] for x in a["bs"]), a)
        # 대비 (#chk 활성·#hfToggle·.vk-ok)
        await pg.evaluate(ASK,["len","pick",1]); await pg.wait_for_timeout(300); await pg.evaluate(CLICK, '#pkG .pk-b[data-i="0"]'); await pg.wait_for_timeout(200)
        c1=await pg.evaluate(CONTRAST)
        ok(f"{tag} #chk 대비 ≥ 4.5", c1["#chk"] and c1["#chk"]>=4.5, c1)
        ok(f"{tag} #hfToggle 대비 ≥ 4.5", c1["#hfToggle"] and c1["#hfToggle"]>=4.5, c1)
        await pg.evaluate(ASK,["len","meaning",3]); await pg.wait_for_timeout(400)
        c2=await pg.evaluate(CONTRAST)
        ok(f"{tag} .vk-ok(화면 자판 ↵) 대비 ≥ 4.5", c2[".vk-ok"] and c2[".vk-ok"]>=4.5, c2)
        if W==360 and ui=="ja" and scheme=="light":
          await pg.evaluate(ASK,["len","pick",1]); await pg.wait_for_timeout(300); await pg.evaluate(CLICK, '#pkG .pk-b[data-i="0"]'); await pg.wait_for_timeout(300)
          await pg.screenshot(path="/tmp/pick_360ja.png")
        await ctx.close()
    ok("오류 없음", not errs, errs[:3])
    await b.close()
asyncio.run(main()); import sys; sys.exit(0 if all(R) else 1)

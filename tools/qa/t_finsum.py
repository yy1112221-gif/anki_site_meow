# 검수단 R1-6-1 판 끝 「n문제 중 m개」 단위 · R1-48-3 보상 읽을 틈(냥이 화면 이동 시점) · R1-48-4 100% 진행 막대 채움
import asyncio, json, sys
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(c); print(("✅" if c else "❌"), n, "" if c else i)
U="http://localhost:8765/index.html"
def card(i,w,**kw):
  d=dict(id=f"c{i}",lang="ja",word=w,meaning=f"뜻{i}",example="",deck="default",due="2026-11-20",level=2,reps=3,isNew=False,lapses=0,created=i,introduced="2025-12-01",mastered=False,relearn=False,log=[],step=2,S=30,D=5,last="2026-10-01"); d.update(kw); return d
def st(n, ui="ko", days=None):
  cs={f"c{i}":card(i,f"単語{i}") for i in range(n)}
  for j in range(4): cs[f"n{j}"]=card(100+j,f"新語{j}",id=f"n{j}",isNew=True,reps=0,introduced=None,due=None,step=0,S=None,last=None)   # 새 단어 → 보여 주기(채점 안 함) 칸이 섞임
  return {"cards":cs,"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"stepv":1,"days":days or {},"settings":{"ui":ui,"lang":"ja","homePet":False}}}
async def put(pg, s):
  await pg.goto(U); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(s)); await pg.goto(U); await pg.wait_for_timeout(1800)
  await pg.evaluate("()=>{ const p=document.querySelector('#pet'); if(p && !p.classList.contains('hidden')) document.querySelector('#petClose').click(); }")
# 판을 시작해 정해진 순서(ok 패턴)로 답하고, 채점 문제 수·맞힌 수를 세어 돌려줌
PLAY="""pat=>{ __t.setSES(null); document.querySelector('#startBtn, #moreBtn, #resumeBtn').click(); let g=0,k=0,i=0;
  for(let n=0;n<60;n++){ const S=__t.getSES(); if(!S||!S.queue.length) break; const it=S.queue[0], gr=!['study','scriptNew','juku'].includes(it.mode); const v=pat[i++%pat.length]; if(gr){ g++; if(v) k++; } S.state={answered:true}; __t.settleItem(v); }
  return {g,k,n:(__t.getSES()&&__t.getSES().course)?__t.getSES().course.n:0, txt:document.querySelector('#sessionBox').innerText}; }"""
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); errs=[]
    for W,H in [(390,844),(360,640)]:
      for ui in ["ko","ja"]:
        tag=f"{W}×{H} {ui}"
        ctx=await b.new_context(viewport={"width":W,"height":H}); pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
        # ── R1-6-1: 1판(12문제)·2판(짧은 판) 분모·분자 = 실제 채점 수 ──
        await put(pg, st(16, ui))
        r1=await pg.evaluate(PLAY,[True,False,True,True,False,True])
        want=(f"{r1['g']}問中 {r1['k']}問 正解" if ui=="ja" else f"{r1['g']}문제 중 {r1['k']}개 맞힘")
        ok(f"{tag} 1판 끝 숫자 = 채점 {r1['g']}문제·맞힘 {r1['k']}(판 {r1['n']}칸, 보여 주기 포함)", want in r1["txt"] and r1["g"]>0, (want, r1["txt"][:160]))
        ok(f"{tag} 1판 끝 스크롤 없음", await pg.evaluate("()=>document.scrollingElement.scrollHeight<=innerHeight+1"))
        await pg.evaluate("()=>document.querySelector('#oneMore') && (__t.setSES(null), 1)")
        await pg.evaluate("()=>{ const b=document.querySelector('#backHome'); if(b) b.click(); }"); await pg.wait_for_timeout(300)
        r2=await pg.evaluate(PLAY,[True,True,False])
        want2=(f"{r2['g']}問中 {r2['k']}問 正解" if ui=="ja" else f"{r2['g']}문제 중 {r2['k']}개 맞힘")
        ok(f"{tag} 2판 끝 숫자 = 채점 {r2['g']}문제·맞힘 {r2['k']}(판 문제 수 {r2['n']})", r2["g"]>0 and want2 in r2["txt"], (want2, r2["txt"][:160]))
        # ceSum 단위
        r=await pg.evaluate("()=>[__t.ceSum({n:12,g:6,ok:5},11), __t.ceSum({n:12,g:0,ok:0},0), __t.ceSum({n:6,g:6,ok:9},0)]")
        e=(["6問中 5問 正解 · 階段 +11","","6問中 6問 正解"] if ui=="ja" else ["6문제 중 5개 맞힘 · 계단 +11","","6문제 중 6개 맞힘"])
        ok(f"{tag} ceSum: 채점 문제 단위·채점 0이면 숫자 없음·맞힘 ≤ 채점", r==e, r)
        await ctx.close()
    # ── R1-48-3: 보상이 있으면 판 끝 화면을 CE_READ_MS 동안 두고 냥이로 ──
    for ui in ["ko","ja"]:
      ctx=await b.new_context(viewport={"width":390,"height":844}); pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
      await put(pg, st(16, ui))
      await pg.evaluate("()=>{ window.__fx=0; new MutationObserver(()=>{ if(document.querySelector('#pawFx') && !window.__fx) window.__fx=performance.now(); if(window.__fx && !document.querySelector('#pawFx') && !window.__fx2) window.__fx2=performance.now(); }).observe(document.body,{childList:true}); }")
      await pg.evaluate(PLAY,[True])
      await pg.wait_for_function("()=>window.__fx2", timeout=8000)
      await pg.wait_for_timeout(2300)
      r=await pg.evaluate("()=>({pet:!document.querySelector('#pet')||document.querySelector('#pet').classList.contains('hidden'), dash:!!document.querySelector('.dash-ov'), grant:!!document.querySelector('#sessionBox .petgrant'), read:__t.CE_READ_MS})")
      ok(f"390 {ui} 달력 뒤 2.3초: 아직 판 끝 화면(보상 카드 보임, 냥이·달리기 없음)", r["pet"] and not r["dash"] and r["grant"] and r["read"]>=2500, r)
      await pg.wait_for_function("()=>document.querySelector('#pet') && !document.querySelector('#pet').classList.contains('hidden')", timeout=9000)
      ok(f"390 {ui} 그 뒤 냥이 화면으로 감(openPet 그대로)", True)
      await ctx.close()
    for act in ["#backHome","#oneMore"]:
      ctx=await b.new_context(viewport={"width":390,"height":844}); pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
      await put(pg, st(30))
      await pg.evaluate(PLAY,[True])
      await pg.wait_for_function("()=>!document.querySelector('#pawFx')", timeout=8000)
      await pg.evaluate("a=>document.querySelector(a).click()", act); await pg.wait_for_timeout(6000)
      r=await pg.evaluate("()=>({pet:!document.querySelector('#pet')||document.querySelector('#pet').classList.contains('hidden'), ses:!!__t.getSES()})")
      ok(f"390 판 끝에서 {act} 누르면 냥이 화면이 끼어들지 않음", r["pet"] and (r["ses"] if act=="#oneMore" else True), r)
      await ctx.close()
    # ── R1-48-4: 100% 막대는 분홍으로 채움, 50%는 그대로 흰 뱃살 ──
    ctx=await b.new_context(viewport={"width":390,"height":844}); pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
    await put(pg, st(4))
    px="""p=>new Promise(res=>{ const h=document.createElement('div'); h.style.cssText='position:fixed;left:20px;top:300px;width:330px'; h.innerHTML=__t.catBarHTML(p,'home'); document.body.appendChild(h);
      setTimeout(()=>{ const el=h.firstElementChild, cv=el.firstElementChild, d=cv.width/el.offsetWidth, g=cv.getContext('2d'); const a=g.getImageData(Math.round(40*d), Math.round(cv.height/2+6*d), 1, 1).data; h.remove(); res([...a]); }, 700); })"""
    a=await pg.evaluate(px,100); c=await pg.evaluate(px,50)
    ok("100% 막대 뱃살 안이 분홍(빈 관 아님)", a[3]>200 and a[0]-a[1]>25, a)
    ok("50% 막대 뱃살은 그대로(분홍 없음)", c[3]>200 and abs(c[0]-c[1])<15, c)
    ok("페이지 오류 없음", not errs, errs[:3])
    await b.close()
  print(f"{sum(R)}/{len(R)}"); sys.exit(0 if all(R) else 1)
asyncio.run(main())

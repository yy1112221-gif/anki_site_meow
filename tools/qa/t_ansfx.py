# 정답 반응(UI·UX 레퍼런스 12-04): 맞히면 냥이 웃음+튐·진동·띵동, 틀리면 놀람+갸웃, 판 안 3·5·8·12연속 칩, 설정으로 소리·진동 끔
import asyncio, sys, json
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
INIT="""(()=>{ window.__vib=[]; try{ Object.defineProperty(navigator,'vibrate',{value:p=>{window.__vib.push(p);return true},configurable:true}); }catch(e){} })()"""
def state(ui="ko", fx=None):
  cs={f"d{i}":dict(id=f"d{i}",lang="es",word=f"palabra{i}",meaning=f"뜻{i}",example="",level=2,due="2026-01-01",isNew=False,lapses=0,reps=3,created=i,introduced="2025-12-01",mastered=False,relearn=False,log=[],deck="default",step=2+(i%3),S=5+i%7,D=5,last="2025-12-20") for i in range(80)}
  st={"ui":ui,"lang":"es","vk":False}
  if fx is not None: st["ansFx"]=fx
  return {"cards":cs,"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"stepv":1,"settings":st}}
ANSWER="""(good)=>{ const t=window.__t, s=t.getSES(), it=s.queue[0], c=t.S().cards[it.id];
  const pk=[...document.querySelectorAll('#sessionBox .pk-b')];
  if(pk.length){ let b=pk.find(x=>[c.meaning,c.word].includes(x.textContent.trim())); if(!good) b=pk.find(x=>x!==b); if(!b) return {skip:it.mode}; b.click(); return {mode:it.mode}; }
  const i=document.querySelector('#ans'); if(!i) return {skip:it.mode};
  i.value = good ? (it.mode==='recall' ? c.word : c.meaning) : 'zzzz'; document.querySelector('#chk').click(); return {mode:it.mode}; }"""
LOOK="""()=>{ const img=document.querySelector('#sessionBox .stage > .say.qc img.nm'); const cb=document.querySelector('#fb .combo');
  return {src:img?img.getAttribute('src'):'', cls:img?img.className:'', combo:cb?cb.textContent:null, vib:window.__vib.slice(), sc:document.scrollingElement.scrollHeight-innerHeight, combo_n:(window.__t.getSES()||{}).combo}; }"""
NEXT="""()=>{ const n=document.querySelector('#nx')||document.querySelector('#skipCopy')||document.querySelector('#mNo'); if(n){ n.click(); return 1;} const c=document.querySelector('#chk'); if(c&&!c.disabled){ c.click(); return 1;} return 0; }"""
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); errs=[]
    async def page(W,H,st):
      ctx=await b.new_context(viewport={"width":W,"height":H},locale="ko-KR",has_touch=True,is_mobile=True); await ctx.add_init_script(INIT)
      pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
      await pg.goto("http://localhost:8765/index.html"); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(st)); await pg.reload(); await pg.wait_for_timeout(1500)
      await pg.evaluate("() => { document.querySelectorAll('.sheet-bg,#riskPop,.sup-ov,#s7').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')) document.querySelector('#petClose').click(); window.__t.showView('today'); window.__t.setSES(null); window.__t.startSession(); }")
      await pg.wait_for_timeout(900); return ctx,pg
    for W,H in [(390,844),(360,640)]:
      ctx,pg=await page(W,H,state())
      seen=[]; maxsc=0; combo3=None
      for k,good in enumerate([True,True,True,False,True]):
        a=await pg.evaluate(ANSWER, good); await pg.wait_for_timeout(350)
        r=await pg.evaluate(LOOK); seen.append((good,a,r)); maxsc=max(maxsc,r["sc"])
        if k==2: combo3=r
        await pg.evaluate("()=>{window.__vib=[]}"); await pg.evaluate(NEXT); await pg.wait_for_timeout(500)
      g=[x for x in seen if "mode" in x[1]]
      ok(f"{W}: 문제 5개를 풀었음", len(g)==5, [x[1] for x in seen])
      r0=seen[0][2]; ok(f"{W}: 맞히면 냥이 웃는 얼굴 + 튐", "cat_happy" in r0["src"] and "boing" in r0["cls"], r0)
      ok(f"{W}: 맞히면 가벼운 진동 한 번", r0["vib"]==[12], r0["vib"])
      ok(f"{W}: 3연속에 「3연속!」 칩·하트 얼굴", combo3 and combo3["combo"]=="3연속!" and "cat_love" in combo3["src"], combo3)
      ok(f"{W}: 3연속 진동은 두 번 톡톡", combo3 and combo3["vib"]==[[12,50,18]], combo3 and combo3["vib"])
      r3=seen[3][2]; ok(f"{W}: 틀리면 놀란 얼굴 + 갸웃, 칩 없음", "cat_surprised" in r3["src"] and "tilt" in r3["cls"] and r3["combo"] is None, r3)
      ok(f"{W}: 틀리면 약한 진동, 연속 0으로", r3["vib"]==[[8,40,8]] and r3["combo_n"]==0, r3)
      r4=seen[4][2]; ok(f"{W}: 틀린 뒤 다시 맞히면 연속 1부터(칩 없음)", r4["combo_n"]==1 and r4["combo"] is None, r4)
      ok(f"{W}: 반응 화면 스크롤 없음", maxsc<=2, maxsc)
      await ctx.close()
    # 설정 끔: 진동 없음, 냥이 얼굴은 그대로 반응
    ctx,pg=await page(390,844,state(fx=False))
    await pg.evaluate(ANSWER, True); await pg.wait_for_timeout(300); r=await pg.evaluate(LOOK)
    ok("설정 끔: 진동 없음", r["vib"]==[], r["vib"]); ok("설정 끔: 냥이 얼굴 반응은 그대로", "cat_happy" in r["src"], r)
    await ctx.close()
    # 설정 화면 토글: 한·일·영 이름, 끄면 저장
    for ui,lb in [("ko","정답 반응"),("ja","正解リアクション"),("en","Answer reactions")]:
      ctx,pg=await page(390,844,state(ui=ui))
      await pg.evaluate("()=>{ window.__t.setSES(null); window.__t.showView('how'); }"); await pg.wait_for_timeout(500)
      r=await pg.evaluate("()=>{ const c=document.querySelector('#fxOnChk'), l=document.querySelector('#fxLbl'); if(!c) return null; const on=c.checked; c.click(); return {on, lbl:l.textContent, saved:JSON.parse(localStorage.getItem('focus-vocab-v1')).meta.settings.ansFx}; }")
      ok(f"설정 {ui}: 토글 있음·기본 켬·끄면 저장", r and r["on"] and lb in r["lbl"] and r["saved"] is False, r)
      await ctx.close()
    ok("페이지 오류 없음", not errs, errs[:3])
    await b.close()
  print("결과:", "통과" if all(R) else "실패"); sys.exit(0 if all(R) else 1)
asyncio.run(main())

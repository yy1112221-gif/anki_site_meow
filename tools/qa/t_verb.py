# 동사 뿌수기(스페인어 동사 활용 게임, 12-04): 홈 카드 → 열기 → 활용표 → 격투(이기기·지기) → 타임어택 → 닫기, 3개 화면 언어 · 2개 화면 크기
# 사용: 저장소 루트에서 python3 -m http.server 8765 & 띄운 뒤 python3 tools/qa/t_verb.py
import asyncio, json, sys
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
def state(ui="ko", lang="es"):
  cs={f"d{i}":dict(id=f"d{i}",lang=lang,word=f"palabra{i}",meaning=f"뜻{i}",example="",level=2,due="2026-01-01",isNew=False,lapses=0,reps=3,created=i,introduced="2025-12-01",mastered=False,relearn=False,log=[],deck="default",step=2+(i%3),S=5+i%7,D=5,last="2025-12-20") for i in range(30)}
  return {"cards":cs,"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"stepv":1,"settings":{"ui":ui,"lang":lang,"vk":False}}}
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); errs=[]
    async def page(W,H,st):
      ctx=await b.new_context(viewport={"width":W,"height":H},locale="ko-KR",has_touch=True,is_mobile=True)
      pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
      await pg.goto("http://localhost:8765/index.html"); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(st)); await pg.reload(); await pg.wait_for_timeout(1500)
      await pg.evaluate("() => { document.querySelectorAll('.sheet-bg,#riskPop,.sup-ov,#s7').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')) document.querySelector('#petClose').click(); }")
      return ctx,pg
    # 0) 스페인어가 아니면 카드 없음
    ctx,pg=await page(390,844,state("ko","ja")); ok("일본어 학습자 홈에는 동사 카드 없음", await pg.locator(".vbc").count()==0); await ctx.close()
    for ui,W,H in [("ko",390,844),("ja",360,640),("en",390,844)]:
      ctx,pg=await page(W,H,state(ui)); tag=f"[{ui} {W}]"
      ok(f"{tag} 홈에 동사 뿌수기 카드", await pg.locator(".vbc").count()==1)
      await pg.click(".vbc [data-vb]"); await pg.wait_for_selector("#vbRoot .vb-mode", timeout=5000)
      ok(f"{tag} 열면 모드 3개 + 동사 목록", await pg.locator(".vb-mode").count()==3 and await pg.locator(".vb-verb").count()>=10)
      # 가로 넘침 없음
      ov=await pg.evaluate("()=>{ const r=document.querySelector('#vbRoot'); return r.scrollWidth-r.clientWidth; }"); ok(f"{tag} 가로 넘침 없음", ov<=0, ov)
      # 동사 고르기: 검색으로 ir
      await pg.fill(".vb-search","ir"); await pg.wait_for_timeout(100)
      await pg.click(".vb-verb[data-v='ir']"); await pg.wait_for_timeout(150)
      ok(f"{tag} ir 선택됨", "ir" in (await pg.locator(".vb-hero b").inner_text()))
      # 활용표: 점과거 fui 가 노란 칸
      await pg.click("[data-a='table']"); await pg.wait_for_timeout(150)
      t=await pg.evaluate("()=>[...document.querySelectorAll('.vb-tbl b')].map(b=>[b.textContent,b.classList.contains('x')])")
      ok(f"{tag} 활용표에 fui(불규칙 표시)·he ido", ["fui",True] in t and ["he ido",False] in t, t[:8])
      await pg.click("[data-a='home']"); await pg.wait_for_timeout(100)
      # 격투: 정답만 → 이김
      await pg.click("[data-a='battle']"); await pg.wait_for_timeout(200)
      qs=[]; won=False
      for k in range(40):
        info=await pg.evaluate("""()=>{ const T=window.__vbTest, o=[...document.querySelectorAll('.vb-opt:not([disabled])')]; if(!o.length) return null;
          const v=document.querySelector('.vb-qv').textContent; return {v, opts:o.map(b=>b.dataset.c)}; }""")
        if info is None:
          if await pg.locator(".vb-end").count(): won=True; break
          await pg.wait_for_timeout(250); continue
        right=await pg.evaluate("()=>window.__vbTest.cur()")
        qs.append((info["v"],len(info["opts"]),len(set(info["opts"])),right in info["opts"]))
        await pg.click(f".vb-opt[data-c='{right}']"); await pg.wait_for_timeout(750)
      ok(f"{tag} 격투: 보기 4개·중복 없음·정답 포함", all(n==4 and u==4 and r for _,n,u,r in qs), qs[:5])
      ok(f"{tag} 격투: 다 맞히면 이김(끝 화면)", won and "love" in (await pg.locator(".vb-end img").get_attribute("src")), len(qs))
      ok(f"{tag} 격투: 승수 저장", await pg.evaluate("()=>JSON.parse(localStorage.getItem('focus-vocab-v1')).meta.vb.win.ir")==1)
      # 다시 → 전부 틀림 → 짐 (틀린 활용 목록)
      await pg.click(".vb-end [data-a='battle']"); await pg.wait_for_timeout(200)
      for k in range(12):
        if await pg.locator(".vb-end").count(): break
        wrong=await pg.evaluate("()=>{ const r=window.__vbTest.cur(); const b=[...document.querySelectorAll('.vb-opt:not([disabled])')].find(b=>b.dataset.c!==r); return b?b.dataset.c:null; }")
        if wrong is None: await pg.wait_for_timeout(250); continue
        await pg.click(f".vb-opt[data-c='{wrong}']"); await pg.wait_for_timeout(250)
        ans=await pg.locator(".vb-fb .vb-ans").count();
        if k==0: ok(f"{tag} 틀리면 정답 노란 박스 + 다음 버튼", ans==1 and await pg.locator(".vb-fb .vb-btn").count()==1)
        await pg.click(".vb-fb .vb-btn"); await pg.wait_for_timeout(300)
      ok(f"{tag} 4번 틀리면 짐 + 틀린 활용 목록", await pg.locator(".vb-end").count()==1 and "gloom" in (await pg.locator(".vb-end img").get_attribute("src")) and await pg.locator(".vb-ml li").count()>=1)
      # 타임어택(쓰기 모드로): 정답 입력 → 점수 오름
      await pg.click(".vb-end [data-a='home']"); await pg.wait_for_timeout(150)
      await pg.evaluate("()=>{ document.querySelector('details.vb-range').open=true }")
      await pg.click("[data-o='type']"); await pg.wait_for_timeout(100)
      await pg.click("[data-a='ta']"); await pg.wait_for_timeout(1100)
      for k in range(3):
        r=await pg.evaluate("()=>window.__vbTest.cur()")
        await pg.fill(".vb-type input", r); await pg.press(".vb-type input","Enter"); await pg.wait_for_timeout(500)
      sc=await pg.locator(".vb-sc").inner_text(); ok(f"{tag} 타임어택 쓰기: 3개 맞히면 3점", sc=="3", sc)
      # 악센트 빠지면 오답 처리 + 안내
      r=await pg.evaluate("()=>window.__vbTest.cur()")
      bare=await pg.evaluate("s=>s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'')", r)
      if bare!=r:
        await pg.fill(".vb-type input", bare); await pg.press(".vb-type input","Enter"); await pg.wait_for_timeout(200)
        ok(f"{tag} 악센트 빠짐 = 오답 + 안내", (await pg.locator(".vb-sc").inner_text())=="3" and await pg.locator(".vb-fb .vb-ans").count()==1)
      # 닫기 → 홈 복귀
      await pg.click("#vbRoot .vb-top [data-a='home']"); await pg.wait_for_timeout(100)
      await pg.click("#vbRoot .vb-top [data-a='close']"); await pg.wait_for_timeout(200)
      ok(f"{tag} 닫으면 사라지고 스크롤 잠금 풀림", await pg.locator("#vbRoot").count()==0 and not await pg.evaluate("()=>document.body.classList.contains('vb-open')"))
      await ctx.close()
    # #verbs=tener 로 바로 열기
    ctx,pg=await page(390,844,state("ko")); await pg.goto("http://localhost:8765/index.html#verbs=tener"); await pg.reload(); await pg.wait_for_timeout(2600)
    ok("#verbs=tener 주소로 바로 열림", await pg.locator("#vbRoot .vb-hero").count()==1 and "tener" in await pg.locator(".vb-hero b").inner_text())
    await ctx.close()
    ok("페이지 오류 없음", not errs, errs[:5])
    await b.close()
  print(f"\n{sum(R)}/{len(R)} 통과"); sys.exit(0 if all(R) else 1)
asyncio.run(main())

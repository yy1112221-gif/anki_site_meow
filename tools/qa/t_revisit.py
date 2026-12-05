# 12-03 사용자: 재방문 3종 — ① 누적 출석 보상(쉬어도 안 줄어듦, 홈에 바) ② 홈 화면 추가 유도(iPhone은 기록 맡기기) ③ 학습 알림 메일 동의
import asyncio, json
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
def cards(n):
  return {f"c{i}":{"id":f"c{i}","lang":"es","word":w,"meaning":m,"example":"","isNew":True,"level":0,"due":None,"lapses":0,"reps":0,"log":[],"created":i,"u":1,"deck":"default"} for i,(w,m) in enumerate([("casa","집"),("perro","개"),("gato","고양이"),("agua","물"),("libro","책"),("mesa","탁자")][:n])}
IPHONE="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch()
    ctx=await b.new_context(viewport={"width":360,"height":640},user_agent=IPHONE); pg=await ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    async def seed(meta):
      await pg.goto("http://localhost:8765/index.html"); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps({"cards":cards(6),"meta":meta})); await pg.goto("http://localhost:8765/index.html"); await pg.wait_for_timeout(1500)
    days={f"2026-11-{d:02d}":True for d in (1,3,5,9,12,20)}   # 띄엄띄엄 6일(연속 아님)
    base={"setup":1,"tutAsked":1,"loginAsked":1,"days":days,"settings":{"ui":"ko","lang":"es","newLimit":3,"homePet":False},"stepv":1,"riskSnooze":9999999999999}
    await seed(base)
    n=await pg.evaluate("()=>window.__t.attDays()"); ok("누적 출석 = 공부한 날 수(연속 아님)", n==6, n)
    bar=await pg.evaluate("()=>{const e=document.querySelector('#sessionStart .att-bar'); return e && e.textContent}"); ok("홈에 출석 바", bar and "6" in bar and "오늘 받는다냥" in bar, bar)
    ok("다음 보상 = 7일 우유 냥 스킨", await pg.evaluate("()=>window.__t.attNext().d")==7)
    r=await pg.evaluate("""()=>{ const t=window.__t, S=t.S(); S.meta.days[t.today()]=true; const w=t.attCheck(); const again=t.attCheck(); return [w, again, !!(S.meta.cos.own||{}).att_milk, S.meta.pet.inv.sasa||0, S.meta.pet.freezes||0]; }""")
    ok("밀린 칸까지 한 번에 지급(2·3·5·7)", r[0]==[2,3,5,7], r); ok("두 번 안 줌", r[1] is None, r); ok("7일 스킨 보유", r[2], r); ok("2일 간식 지급", r[3]>=2, r); ok("3일 쉬는 날 쿠폰", r[4]>=1, r)
    hid=await pg.evaluate("()=>{const t=window.__t; return t.attDays()}"); ok("오늘 포함 7일", hid==7, hid)
    # 출석 보상판
    await pg.evaluate("()=>document.querySelector('#sessionStart .att-bar').click()"); await pg.wait_for_timeout(300)
    cells=await pg.evaluate("()=>[...document.querySelectorAll('.att-cell')].map(c=>c.className)"); ok("보상판 11칸·받은 칸 표시", len(cells)==11 and sum('got' in c for c in cells)==4, cells)
    # 홈 화면 추가: iPhone Safari → 배너, 기록 맡기기 안내
    await seed(base)
    ok("iPhone Safari 판정", await pg.evaluate("()=>window.__t.a2hsPlat()")=="ios")
    ok("홈 화면 추가 배너", await pg.evaluate("()=>!!document.querySelector('#a2hsBar')"))
    await pg.click("#a2hsGo"); await pg.wait_for_selector("#a2hsKeep button, #a2hsKeep .provs", timeout=8000)
    ok("iPhone 안내: 공유→홈 화면에 추가 + 기록 맡기기", await pg.evaluate("()=>{const s=document.querySelector('.a2hs-sheet'); return !!s && /홈 화면에 추가/.test(s.textContent) && !!s.querySelector('#a2hsKeepGo')}"))
    await pg.wait_for_selector(".a2hs-sheet", timeout=8000)
    ok("iPhone Chrome도 같은 안내(공유→홈 화면에 추가, Safari로 보내지 않음)", await pg.evaluate("()=>{const s=document.querySelector('.a2hs-sheet').textContent; return /Chrome은 주소창/.test(s) && !/Safari로 열어야/.test(s)}"))
    await pg.evaluate("()=>{ window.__t.S().meta.acct='google'; document.querySelector('.sheet-bg .x').click(); }"); await pg.wait_for_selector("#a2hsGo", timeout=8000); await pg.click("#a2hsGo")
    try: await pg.wait_for_function("()=>{const s=document.querySelector('.a2hs-sheet'); return s && /같은 계정으로 로그인/.test(s.textContent)}", timeout=8000)
    except Exception: pass
    ok("로그인한 사람은 번호 없이 '같은 계정으로 로그인' 안내", await pg.evaluate("()=>{const s=document.querySelector('.a2hs-sheet'); return /같은 계정으로 로그인/.test(s.textContent) && !s.querySelector('#a2hsKeepGo')}"))
    await pg.evaluate("()=>{ window.__t.S().meta.acct=null; document.querySelector('.sheet-bg .x').click(); }")
    await pg.click("#a2hsX"); ok("닫으면 2일 동안 안 보임", await pg.evaluate("()=>!window.__t.a2hsWant() && !document.querySelector('#a2hsBar')"))
    await seed(dict(base, days={}))
    ok("한 번도 공부 안 했으면 배너 없음", await pg.evaluate("()=>!document.querySelector('#a2hsBar')"))
    # 메일 동의: 판 끝 카드 — 동의 체크 전엔 버튼 꺼짐, 만 14세 미만은 안 보임
    await seed(base)
    h=await pg.evaluate("()=>{const d=document.createElement('div'); d.innerHTML=window.__t.mailFinHTML(); document.body.appendChild(d); return d.innerHTML}")
    ok("메일 카드 + 선택 동의 문구", "mail-card" in h and "[선택]" in h and "광고성" in h, h[:200])
    ok("동의 전 받기 버튼 꺼짐", await pg.evaluate("()=>{const c=document.querySelector('.mail-card'); c.querySelector('.mail-in').value='a@b.co'; c.querySelector('.mail-in').dispatchEvent(new Event('input')); return c.querySelector('.mail-go').disabled}") is True)
    await seed(dict(base, by=2016))
    ok("만 14세 미만은 메일 카드 없음", await pg.evaluate("()=>window.__t.mailFinHTML()")=="")
    ctxm=await pg.evaluate("()=>window.__t.mailCtx()"); ok("메일 서버로 가는 건 날짜·숫자뿐(단어 없음)", set(ctxm)=={"last","streak","days","next_d","next_name"} and "casa" not in json.dumps(ctxm), ctxm)
    pc=await pg.evaluate("()=>[window.__t.pushCan(), window.__t.pushWant()]"); ok("iPhone 브라우저(홈 화면 앱 아님)에선 푸시 권유 안 함", pc==[False,False], pc)
    ok("푸시 카드 문구", "알림 받기" in await pg.evaluate("()=>window.__t.pushCardHTML('home')"))
    ok("오류 없음", not errs, errs)
    await b.close()
  print("통과" if all(R) else "실패", f"{sum(R)}/{len(R)}"); raise SystemExit(0 if all(R) else 1)
asyncio.run(main())

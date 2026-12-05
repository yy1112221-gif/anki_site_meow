# 12-05 장애: 다른 언어를 하다가 일본어로 바꾸고, 며칠 쉬다 온 날(복귀 판) 「시작하기」를 눌러도 판이 비어 아무 일도 안 일어남
# → 모든 화면 언어 × 학습 언어 조합에서, 다른 언어 카드가 있고 3일 이상 쉰 상태로 레벨 고르고 「시작하기」를 누르면 반드시 판이 시작되는지
import asyncio, json, datetime
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
OTHER={"es":[("casa","집"),("perro","개"),("gato","고양이")],"en":[("house","집"),("dog","개"),("cat","고양이")]}
def cards(lang):
  return {f"o{i}":{"id":f"o{i}","lang":lang,"word":w,"meaning":m,"example":"","isNew":False,"level":2,"due":"2026-11-20","lapses":0,"reps":3,"log":[],"created":i,"u":1,"deck":"default","introduced":"2026-11-10"} for i,(w,m) in enumerate(OTHER[lang])}
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch()
    for ui,lang in [("ko","ja"),("ko","en"),("ko","es"),("ja","ko"),("ja","en"),("ja","es"),("en","ko"),("en","ja"),("en","es")]:
      for gap in (0,6):
        pg=await b.new_page(viewport={"width":390,"height":800}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto("http://localhost:8765/index.html")
        other="en" if lang=="es" else "es"
        td=await pg.evaluate("()=>window.__t.today()")
        d0=datetime.date.fromisoformat(td)
        days={(d0-datetime.timedelta(days=gap+k)).isoformat():True for k in range(2)} if gap else {}
        meta={"setup":1,"tutAsked":1,"loginAsked":1,"days":days,"settings":{"ui":ui,"lang":lang,"newLimit":10,"homePet":False},"stepv":1}
        cs=cards(other)
        if lang=="en":   # 영어는 레벨 세트가 없어 직접 넣은 새 단어 10개로
          cs.update({f"n{i}":{"id":f"n{i}","lang":"en","word":w,"meaning":m,"example":"","isNew":True,"level":0,"due":None,"lapses":0,"reps":0,"log":[],"created":100+i,"u":1,"deck":"default"} for i,(w,m) in enumerate([("apple","사과"),("water","물"),("book","책"),("sun","해"),("moon","달"),("tree","나무"),("road","길"),("rain","비"),("snow","눈"),("fire","불")])})
        await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps({"cards":cs,"meta":meta}))
        await pg.goto("http://localhost:8765/index.html"); await pg.wait_for_timeout(1200)
        await pg.evaluate("()=>document.querySelectorAll('.tour,#tutAsk').forEach(e=>e.remove())")
        tag=f"{ui}→{lang} 쉰 날 {gap}일"
        if lang!="en":
          lv=pg.locator("[data-oblv]")
          if not await lv.count(): ok(f"{tag}: 레벨 버튼", False, "없음"); await pg.close(); continue
          await lv.first.evaluate("e=>e.click()"); await pg.wait_for_timeout(2500)
        sb=pg.locator("#startBtn")
        if not await sb.count(): ok(f"{tag}: 시작하기 버튼", False, "없음"); await pg.close(); continue
        await sb.evaluate("e=>e.click()"); await pg.wait_for_timeout(1200)
        r=await pg.evaluate("()=>{const s=window.__t.getSES(); return {n:s?s.queue.length:0, box:!document.querySelector('#sessionBox').classList.contains('hidden')}}")
        ok(f"{tag}: 시작하기 → 판 시작", r["n"]>0 and r["box"], r)
        ok(f"{tag}: 오류 없음", not errs, errs[:2])
        await pg.close()
    await b.close()
  print("통과" if all(R) else "실패", f"{sum(R)}/{len(R)}"); raise SystemExit(0 if all(R) else 1)
asyncio.run(main())

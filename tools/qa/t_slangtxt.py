# 유행어 덱 안내 문구(검수단 R1-60-7, R-1202-루프-유행어문구): ko·ja·es 유행어는 사람이 고른 *_core.json만 쓰므로
# 「매일 자동 수집」이라 단정하지 않음 · en(매일 수집)은 그대로 · 단어장 추가 화면 390×844·360×640 글자 넘침 없음
import asyncio, json, sys
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(c); print(("✅" if c else "❌"), n, "" if c else i)
U="http://localhost:8765/index.html"
AUTO={"ko":["매일","자동"],"ja":["毎日","自動"]}
def st(ui,lang): return {"cards":{},"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"settings":{"ui":ui,"lang":lang,"homePet":False}}}
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); errs=[]
    for W,H in [(390,844),(360,640)]:
      for ui in ["ko","ja"]:
        for lang in (["es","ja","en"] if ui=="ko" else ["es","ko","en"]):
          ctx=await b.new_context(viewport={"width":W,"height":H}); pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
          await pg.route("**/*supabase*/**", lambda r: r.abort())
          tag=f"{W}×{H} ui {ui} · 학습 {lang}"
          await pg.goto(U); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(st(ui,lang))); await pg.goto(U); await pg.wait_for_timeout(1300)
          await pg.evaluate("()=>{const c=document.querySelector('#petClose'); if(c) c.click();}")
          await pg.evaluate("()=>{__t.showView('add')}"); await pg.wait_for_timeout(300)
          sub=await pg.evaluate("()=>document.querySelector('.am-sl small').innerText")
          ok(f"{tag}: 메뉴 버튼 부제에 「매일 수집」 단정 없음", not any(w in sub for w in AUTO[ui]), sub)
          await pg.click(".am-sl"); await pg.wait_for_timeout(700)
          r=await pg.evaluate("""()=>{const b=document.querySelector('#slangBox'); const core=__t.CORE_SL||[];
            const over=[...b.querySelectorAll('*')].filter(e=>e.offsetParent && e.scrollWidth>e.clientWidth+1 && getComputedStyle(e).overflowX!=='visible').length;
            const rr=b.getBoundingClientRect(); return {txt:b.innerText, over, out: rr.right>innerWidth+1, docW: document.documentElement.scrollWidth<=innerWidth+1};}""")
          auto = any(w in r["txt"] for w in AUTO[ui])
          if lang=="en": ok(f"{tag}: en(매일 수집 덱)은 매일 수집 문구 그대로", auto, r["txt"][:120])
          else: ok(f"{tag}: 사람이 고른 덱 → 「매일·자동」 없음·「고른/選んで」 있음", (not auto) and (("골라" in r["txt"]) if ui=="ko" else ("選んで" in r["txt"])), r["txt"][:160])
          ok(f"{tag}: 글자 넘침 없음", r["over"]==0 and not r["out"] and r["docW"], r)
          if W==360 and ui=="ja" and lang=="ko": await pg.screenshot(path="/tmp/slangtxt_360ja.png")
          await ctx.close()
    await b.close()
    ok("페이지 오류 없음", not errs, errs[:3])
  print(f"t_slangtxt: {sum(R)}/{len(R)}")
  if not all(R): sys.exit(1)
asyncio.run(main())

# 음성 인식 없는 브라우저(검수단 R1-53-5, v216): 말하기 문제를 출제하지 않음 · 저장된 판에 남은 말하기 문제는 쓰기(또는 뜻 보고 쓰기)로 · 음성 인식 있는 브라우저는 그대로
import asyncio, json, sys
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(c); print(("✅" if c else "❌"), n, "" if c else i)
U="http://localhost:8765/index.html"
NO_SR="Object.defineProperty(window,'SpeechRecognition',{value:undefined,configurable:true}); Object.defineProperty(window,'webkitSpeechRecognition',{value:undefined,configurable:true});"
FAKE_SR="if(!window.SpeechRecognition && !window.webkitSpeechRecognition){ window.SpeechRecognition = function(){ this.start=()=>{}; this.stop=()=>{}; }; }"
CARD=dict(id="c1",lang="es",word="casa",meaning="집",example="Mi casa es grande.",exampleKo="우리 집은 크다.",form="casa",deck="default",due="2000-01-01",level=5,reps=6,isNew=False,lapses=0,created=1,log=[],step=5)
def st(writing=True, speaking=True):
  return {"cards":{"c1":CARD},"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"settings":{"ui":"ko","lang":"es","speaking":speaking,"writing":writing,"homePet":False}}}
MODES="()=>{const c=__t.S().cards.c1; const out=[]; for(let r=0;r<12;r++){ c.reps=r; out.push(__t.stepMode(c,5)); } return out}"
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); errs=[]
    for W,H in [(390,844),(360,640)]:
      for has in [False, True]:
        ctx=await b.new_context(viewport={"width":W,"height":H},locale="ko-KR"); await ctx.add_init_script(FAKE_SR if has else NO_SR)
        pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e))); tag=f"{W}×{H} 음성인식{'있음' if has else '없음'}"
        await pg.goto(U); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(st())); await pg.goto(U); await pg.wait_for_timeout(1500)
        ok(f"{tag}: SR 판정", bool(await pg.evaluate("()=>!!__t.SR()"))==has)
        m=await pg.evaluate(MODES)
        if has: ok(f"{tag}: 칸 5에 말하기 문제 나옴(그대로)", "speak" in m, m)
        else: ok(f"{tag}: 칸 5에 말하기 문제 0개", "speak" not in m and len(m)==12, m)
        if not has:
          await pg.evaluate("s=>{const S=__t.S(); S.meta.settings.writing=s;}", False)
          m=await pg.evaluate(MODES); ok(f"{tag}: 쓰기도 끄면 말하기 없이 순서/빈칸/뜻 보고 쓰기만", "speak" not in m and "write" not in m, m)
          await pg.evaluate("()=>{__t.S().meta.settings.writing=true}")
        # 저장된 판에 남은 말하기 문제를 그릴 때
        await pg.evaluate("()=>{__t.showView('today'); __t.startSession();}"); await pg.wait_for_timeout(600)
        await pg.evaluate("()=>{__t.renderItem(__t.S().cards.c1,'speak')}"); await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>({mic:!!document.querySelector('#micBtn'), heard:!!document.querySelector('#heard'), ans:!!document.querySelector('#sessionBox textarea, #sessionBox #ans'), txt:document.querySelector('#sessionBox').innerText.slice(0,200)})")
        if has: ok(f"{tag}: 말하기 화면 마이크 버튼 그대로", r["mic"] and r["heard"], r)
        else: ok(f"{tag}: 말하기 문제 자리 → 입력 문제(마이크 없는 말하기 화면 없음)", not r["heard"] and r["ans"], r)
        ok(f"{tag}: 스크롤 없음", await pg.evaluate("()=>document.scrollingElement.scrollHeight<=innerHeight+1"))
        if not has and W==360: await pg.screenshot(path="/tmp/srless_360.png")
        await ctx.close()
    await b.close()
    ok("페이지 오류 없음", not errs, errs[:3])
  print(f"t_srless: {sum(R)}/{len(R)}")
  if not all(R): sys.exit(1)
asyncio.run(main())

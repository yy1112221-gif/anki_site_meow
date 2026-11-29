# R-1129-루프-피드백접근성 (검수단 R1-7-4): 예문 단어 lang·빈칸 이름·#fb status·정오 기호 ✓✗△
import asyncio, json, datetime, re
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
def ds(d): return (datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=d, hours=4)).strftime("%Y-%m-%d")
def card(i,lang,word,meaning,ex="",exk="",reading=""):
  d=dict(id=i,lang=lang,word=word,meaning=meaning,deck="default",example=ex,exampleKo=exk,due=ds(1),level=2,reps=3,lapses=0,created=1,introduced="2025-12-01",S=4,D=5,last=ds(5),step=4,log=[])
  if reading: d["reading"]=reading
  return d
CARDS=[card("emb","es","embargo","(sin embargo) 그러나","Sin embargo, no quiero ir.","그러나 가고 싶지 않다."),
  card("duc","es","duchar","(ducharse) 샤워하다"), card("men","es","menudo","(a menudo) 자주","Voy al cine a menudo.","나는 자주 영화관에 간다."),
  card("tv","es","tv","TV"), card("dvd","es","dvd","DVD"), card("cv","es","cv","이력서 (CV)"), card("pin","es","pin","핀, PIN 번호"),
  card("len","es","lento","느린","El tren es lento.","기차가 느리다."), card("mesa","es","mesa","탁자"), card("silla","es","silla","의자"), card("casa","es","casa","집"), card("perro","es","perro","개"),
  card("ban","ja","晩","ばん · 저녁",reading="ばん"), card("hiro","ja","広い","ひろい · 넓다",reading="ひろい")]
def state(ui="ko", lang="es", cards=None):
  cs={c["id"]:c for c in (cards or CARDS) if c["lang"]==lang}
  return {"cards":cs,"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"stepv":1,"settings":{"ui":ui,"lang":lang,"vk":False}}}
INIT="""(()=>{ window.__spoken=[]; const V=%s; if(V===null) return;
  try{ class U{ constructor(t){ this.text=t; this.lang=''; this.voice=null; } } window.SpeechSynthesisUtterance=U;
    speechSynthesis.getVoices=()=>V; speechSynthesis.speak=u=>window.__spoken.push({text:u.text,lang:u.lang}); speechSynthesis.cancel=()=>{}; }catch(e){} })()"""
ESV=[{"name":"es","lang":"es-ES","localService":True,"default":False,"voiceURI":"es"},{"name":"ko","lang":"ko-KR","localService":True,"default":True,"voiceURI":"ko"},{"name":"ja","lang":"ja-JP","localService":True,"default":False,"voiceURI":"ja"}]
ASK="""([id,mode,st])=>{ const t=window.__t; document.querySelectorAll('.sheet-bg,#riskPop,.sup-ov,#s7').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')) document.querySelector('#petClose').click();
  t.showView('today'); t.setSES({queue:[{id,mode,st:st||4,k:'w'}],done:0,failed:{},remaining:{[id]:1},finished:[],state:null,course:{n:12,i:0,newK:0,ok:0,g:0}}); t.$('#sessionStart').classList.add('hidden'); t.$('#sessionBox').classList.remove('hidden'); t.nextItem(); return 1; }"""
STAGE="()=>{ const s=document.querySelector('#sessionBox .stage'), g=document.querySelector('#pkG'); return (s?s.innerText:'')+' | '+(g?g.innerText:''); }"
SCROLL="()=>{ const e=document.scrollingElement; return e.scrollHeight-e.clientHeight; }"
BEF="sel=>{ const e=document.querySelector(sel); return e?getComputedStyle(e,'::before').content:null; }"
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); errs=[]
    async def page(W,H,st):
      ctx=await b.new_context(viewport={"width":W,"height":H},locale="ko-KR",has_touch=True,is_mobile=True)
      await ctx.add_init_script(INIT%json.dumps(ESV))
      pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
      await pg.goto("http://localhost:8765/index.html")
      await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(st)); await pg.reload(); await pg.wait_for_timeout(1500)
      return ctx,pg
    for W,H in [(390,844),(360,640)]:
      for ui in ["ko","ja"]:
        tag=f"{W}x{H} ui {ui}"; ctx,pg=await page(W,H,state(ui=ui))
        await pg.evaluate(ASK,["len","cloze",3]); await pg.wait_for_timeout(400)
        a=await pg.evaluate("""()=>{ const fb=document.querySelector('#fb'), bl=document.querySelector('.stage .blank'), toks=[...document.querySelectorAll('.stage .sentence .tok')];
          return {fb: fb&&[fb.getAttribute('role'),fb.getAttribute('aria-live')], bl: bl&&[bl.getAttribute('role'),bl.getAttribute('aria-label')], n: toks.length, langs: [...new Set(toks.map(t=>t.getAttribute('lang')))]}; }""")
        ok(f"{tag} 빈칸: #fb role=status·aria-live=polite", a["fb"]==["status","polite"], a)
        ok(f"{tag} 빈칸: 이름 「{'空欄' if ui=='ja' else '빈칸'}」", a["bl"]==["img","空欄" if ui=="ja" else "빈칸"], a)
        ok(f"{tag} 예문 단어 lang=es", a["n"]>0 and a["langs"]==["es"], a)
        ok(f"{tag} 빈칸 화면 스크롤 없음", await pg.evaluate(SCROLL)<=2)
        await pg.fill("#ans","rapido"); await pg.click("#chk"); await pg.wait_for_timeout(500)
        if await pg.query_selector("#fb .feedback.meh"):   # 철자 안내가 먼저 나오면 한 번 더
          pass
        no=await pg.evaluate(BEF,"#fb .feedback.no>.fbh strong")
        ok(f"{tag} 오답 피드백 ✗ 기호", no is not None and "✗" in no, no)
        bl=await pg.evaluate("()=>{ const b=document.querySelector('.stage .blank'); return b&&[b.getAttribute('role'),b.getAttribute('aria-label'),b.textContent]; }")
        ok(f"{tag} 채운 빈칸은 이름 지우고 글자 그대로", bl==[None,None,"lento"], bl)
        ok(f"{tag} 오답 화면 스크롤 없음", await pg.evaluate(SCROLL)<=2)
        await pg.evaluate(ASK,["len","cloze",3]); await pg.wait_for_timeout(400)
        await pg.fill("#ans","lento"); await pg.click("#chk"); await pg.wait_for_timeout(500)
        yes=await pg.evaluate(BEF,"#fb .feedback.ok>.fbh strong")
        ok(f"{tag} 정답 피드백 ✓ 기호", yes is not None and "✓" in yes, yes)
        await pg.evaluate(ASK,["len","meaning",3]); await pg.wait_for_timeout(400)
        await pg.fill("#ans","빠른" if ui=="ko" else "はやい"); await pg.click("#chk"); await pg.wait_for_timeout(500)
        meh=await pg.evaluate(BEF,"#fb .feedback.meh>.fbh strong")
        ok(f"{tag} 뜻 확인(meh) 피드백 △ 기호", meh is not None and "△" in meh, meh)
        fb=await pg.evaluate("()=>document.querySelector('#fb').getAttribute('role')")
        ok(f"{tag} 뜻 맞히기 #fb role=status", fb=="status", fb)
        if W==360 and ui=="ja": await pg.screenshot(path="/tmp/a11y_360ja.png")
        await ctx.close()
    ok("오류 없음", not errs, errs[:3])
    await b.close()
asyncio.run(main()); import sys; sys.exit(0 if all(R) else 1)

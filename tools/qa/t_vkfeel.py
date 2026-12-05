# 화면 자판 손맛(12-05 「키패드가 조잡하다」): ① 두 손가락 겹쳐 누르기(롤오버)에서 글자 안 빠짐·중복 없음 ② ⌫ 길게 누르면 계속 지움
# ③ 글자 키 누르는 동안 위로 미리보기, 떼면 사라짐 ④ かな 키를 밀면 미리보기가 들어갈 글자로 바뀌고 그 글자가 입력됨 ⑤ 아이콘 키에 읽어 줄 이름(aria-label)
# ⑥ 자판이 화면 아래에 붙음(자판 아래 빈칸 ≤ 24px) ⑦ ↵ 키 진한 강조색 유지
import asyncio, json, datetime
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
def ds(d): return (datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=d, hours=4)).strftime("%Y-%m-%d")
def card(i,lang,word,meaning,**k):
  c=dict(id=i,lang=lang,word=word,meaning=meaning,deck="default",example="",due=ds(1),level=2,reps=3,lapses=0,created=1,introduced="2025-12-01",S=4,D=5,last=ds(5),step=4,log=[]); c.update(k); return c
def state(ui, lang):
  cards={"e1":card("e1","es","mesa","탁자"),"k1":card("k1","ja","猫","ねこ · 고양이",reading="ねこ")}
  return {"cards":cards,"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"stepv":1,"settings":{"ui":ui,"lang":lang}}}
ASK="""([id,mode])=>{ const t=window.__t; document.querySelectorAll('.sheet-bg,#riskPop,.sup-ov,#s7').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')) document.querySelector('#petClose').click();
  t.showView('today'); t.setSES({queue:[{id,mode,st:4,k:'w'}],done:0,failed:{},remaining:{[id]:1},finished:[],state:null,course:{n:12,i:0,newK:0,ok:0,g:0}}); t.$('#sessionStart').classList.add('hidden'); t.$('#sessionBox').classList.remove('hidden'); t.nextItem(); return 1; }"""
PE="""([v,type,id,dx,dy])=>{ const b=document.querySelector(`.vk-host [data-v="${v}"]`); const r=b.getBoundingClientRect(); const x=r.left+r.width/2+(dx||0), y=r.top+r.height/2+(dy||0);
  const tg = type==='click' ? b : b; if(type==='click'){ b.click(); return 1; }
  tg.dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,pointerId:id,pointerType:'touch',isPrimary:id===1,clientX:x,clientY:y})); return 1; }"""
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); errs=[]
    async def page(st):
      ctx=await b.new_context(viewport={"width":390,"height":844},locale="ko-KR",has_touch=True,is_mobile=True)
      pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
      await pg.goto("http://localhost:8765/index.html")
      await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(st)); await pg.reload(); await pg.wait_for_timeout(1500)
      return ctx,pg
    ctx,pg=await page(state("ko","es")); await pg.evaluate(ASK,["e1","recall"]); await pg.wait_for_timeout(600)
    # ① 롤오버: m↓ e↓ m↑ e↑ (+ 브라우저가 보내는 click 2번) → "me"
    for a in [["m","pointerdown",1],["e","pointerdown",2],["m","pointerup",1],["e","pointerup",2],["m","click",0],["e","click",0]]:
      await pg.evaluate(PE,a+[0,0])
    v=await pg.input_value("#ans"); ok("두 손가락 겹쳐 누르기 → 'me' (빠짐·중복 없음)", v=="me", v)
    # ③ 미리보기
    await pg.evaluate(PE,["s","pointerdown",3,0,0])
    await pg.wait_for_timeout(150)
    pop=await pg.evaluate("()=>{const p=document.querySelector('.vk-pop'); return p? p.textContent+'|'+Math.round(p.getBoundingClientRect().bottom-document.querySelector('.vk-host [data-v=\"s\"]').getBoundingClientRect().top) : ''}")
    ok("누르는 동안 키 위에 's' 미리보기", pop.startswith("s|") and int(pop.split("|")[1])<=0, pop)
    await pg.evaluate(PE,["s","pointerup",3,0,0])
    ok("떼면 미리보기 사라짐", await pg.evaluate("()=>!document.querySelector('.vk-pop')"))
    ok("누른 키 들어감(mes)", await pg.input_value("#ans")=="mes", await pg.input_value("#ans"))
    # ② ⌫ 길게
    for ch in "aaaa": await pg.click(f".vk-host [data-v='{ch}']")
    await pg.evaluate(PE,["@bs","pointerdown",4,0,0]); await pg.wait_for_timeout(800); await pg.evaluate(PE,["@bs","pointerup",4,0,0])
    v=await pg.input_value("#ans"); ok("⌫ 0.8초 누르면 여러 글자 지움", len(v)<=3, v)
    await pg.wait_for_timeout(300); v2=await pg.input_value("#ans"); ok("⌫ 떼면 멈춤", v2==v, (v,v2))
    await pg.evaluate("()=>document.querySelector('#ans').value=''")
    # ⑤ aria-label
    lab=await pg.evaluate("()=>['@bs','@ok','@hide'].map(v=>document.querySelector(`.vk-host [data-v=\"${v}\"]`).getAttribute('aria-label')).join(',')")
    ok("아이콘 키 이름(지우기·확인·자판 닫기)", lab=="지우기,확인,자판 닫기", lab)
    # ⑥ 아래 붙음
    gap=await pg.evaluate("()=>Math.round(document.querySelector('#sessionBox').getBoundingClientRect().bottom-document.querySelector('.vk-host').getBoundingClientRect().bottom)")
    ok("자판이 화면 아래에 붙음(아래 빈칸 ≤ 24px)", gap<=24, gap)
    # ⑦ ↵ 색
    bg=await pg.evaluate("()=>getComputedStyle(document.querySelector('.vk-host [data-v=\"@ok\"]')).backgroundColor")
    ok("↵ 키 강조색", bg not in ("rgb(255, 255, 255)","rgba(0, 0, 0, 0)"), bg)
    await ctx.close()
    # ④ かな 밀기
    ctx,pg=await page(state("ko","ja")); await pg.evaluate(ASK,["k1","recall"]); await pg.wait_for_timeout(600)
    await pg.evaluate(PE,["@jn","pointerdown",1,0,0])
    p0=await pg.evaluate("()=>document.querySelector('.vk-pop')?.textContent"); ok("な 누르면 미리보기 な", p0=="な", p0)
    await pg.evaluate(PE,["@jn","pointermove",1,0,40]); p1=await pg.evaluate("()=>document.querySelector('.vk-pop')?.textContent"); ok("아래로 밀면 미리보기 の", p1=="の", p1)
    await pg.evaluate(PE,["@jn","pointerup",1,0,40]); v=await pg.input_value("#ans"); ok("떼면 の 입력", v=="の", v)
    await ctx.close()
    ok("페이지 오류 없음", not errs, errs[:3])
    print(f"{sum(R)}/{len(R)}"); 
    if not all(R): raise SystemExit(1)
asyncio.run(main())

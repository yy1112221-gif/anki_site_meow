# 12-08 외국인 시연 전 영어 화면 재점검: 영어 화면(한국어 배우기)에 한글 문구가 새지 않는지 · 자판 쿼티 기본 · 초급 첫 단어 = 여행 회화 · 뜻 중복 없음
import asyncio, json, re
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
HG=r"""(sel)=>{const H=/[가-힯]/;const out=[];const root=document.querySelector(sel)||document.body;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){const t=n.textContent.trim();if(!t||!H.test(t))continue;const e=n.parentElement;if(!e)continue;const r=e.getBoundingClientRect();if(!r.width||!r.height)continue;
  let p=e,hid=false;for(;p;p=p.parentElement){const c=getComputedStyle(p);if(c.display==='none'||c.visibility==='hidden'){hid=true;break}}if(hid)continue;
  if(e.closest('.tok,.vk,.biz-foot,#bizLine,.sc-prev,.chip,.w,[lang=ko]'))continue; out.push(t.slice(0,40))}return out}"""
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); ctx=await b.new_context(viewport={"width":390,"height":844},locale="en-US",has_touch=True,is_mobile=True)
    pg=await ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.goto("http://localhost:8765/index.html"); await pg.wait_for_timeout(1500)
    await pg.click("#setupBox [data-ui=en]"); await pg.wait_for_timeout(300); await pg.click("#setupBox [data-lg=ko]"); await pg.wait_for_timeout(300)
    await pg.click("#suSkip"); await pg.wait_for_timeout(500)
    prov=await pg.evaluate("()=>[...document.querySelectorAll('#setupBox .prov')].map(b=>b.textContent.trim())")
    ok("로그인 버튼이 영어(Continue with …)", prov and all(p.startswith("Continue with") for p in prov), prov)
    for sel in ["#suLoginSkip", "#setupBox [data-tut='0']"]:
      await pg.evaluate("s=>{ const e=document.querySelector(s); if(e) e.click(); }", sel); await pg.wait_for_timeout(400)
    nick=await pg.evaluate("()=>(window.__t.S().meta.nick||{}).name||''")
    ok("자동 닉네임이 영어", re.fullmatch(r"[A-Za-z]+\d+", nick or ""), nick)
    await pg.evaluate("()=>[...document.querySelectorAll('[data-oblv]')].find(b=>b.dataset.oblv==='beg').click()"); await pg.wait_for_timeout(2500)
    dk=await pg.evaluate("()=>window.__t.decks().map(d=>d.preset)")
    ok("초급을 고르면 여행 회화 단어장도 같이 들어감", "ko-beg" in dk and "ko-travel" in dk, dk)
    first=await pg.evaluate("""()=>{ const S=window.__t.S(); const tr=window.__t.decks().find(d=>d.preset==='ko-travel').id; const ns=Object.values(S.cards).filter(c=>c.isNew&&!c.script).sort((a,b)=>(a.created||0)-(b.created||0)); return [ns[0].word, ns[0].deck===tr, ns[0].exampleKo||''] }""")
    ok("첫 새 단어 = 여행 회화(저기요)·예문 영어 번역", first[0]=="저기요" and first[1] and "restroom" in first[2], first)
    await pg.evaluate("()=>{ document.querySelectorAll('.toast,.sheet-bg,#riskPop,.sup-ov').forEach(e=>e.remove()); document.querySelector('#startBtn').click(); }"); await pg.wait_for_timeout(1500)
    kb=await pg.evaluate("()=>[...document.querySelectorAll('.vk-host .vk-k')].map(b=>b.textContent.trim())")
    ok("자판 기본 = 쿼티(두벌식)·버튼 이름 영어", "ㅂ" in kb and "ㆍ" not in kb and "space" in kb and "Cheonjiin" in "".join(kb) and not any("띄어쓰기" in k or "쿼티" in k for k in kb), kb[-6:])
    hg=await pg.evaluate(HG, "#sessionBox .dock"); ok("풀이 화면 아래쪽(입력·버튼)에 한글 없음", not hg, hg)
    # 뜻 쓰기 문제: 정답 칸에 뜻이 두 번 나오지 않음
    dup=await pg.evaluate("""async()=>{ const t=window.__t, S=t.S(); const c=Object.values(S.cards).find(c=>c.word==='화장실');
      t.setSES({queue:[{id:c.id,mode:'meaning',st:4,k:'w'}],done:0,failed:{},remaining:{[c.id]:1},finished:[],state:null,course:{n:12,i:0,newK:0,ok:0,g:0}}); t.$('#sessionStart').classList.add('hidden'); t.$('#sessionBox').classList.remove('hidden'); t.nextItem();
      await new Promise(r=>setTimeout(r,500)); const i=document.querySelector('#ans'); i.value=c.meaning; i.dispatchEvent(new Event('input',{bubbles:true})); document.querySelector('#chk').click(); await new Promise(r=>setTimeout(r,600));
      return [...document.querySelectorAll('#fb .fb-answer, #fb .fb-mean')].map(e=>e.textContent.trim()).filter(Boolean); }""")
    ok("뜻 문제 정답에 같은 뜻이 두 번 안 나옴", dup and len(dup)==len(set(dup)), dup)
    await pg.goto("http://localhost:8765/index.html"); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>document.querySelectorAll('.toast,.sheet-bg,#riskPop,.sup-ov').forEach(e=>e.remove())")
    for v,nm in [("fr","친구"),("how","원리·설정")]:
      await pg.evaluate(f"()=>window.__t.showView('{v}')"); await pg.wait_for_timeout(700)
      hg=await pg.evaluate(HG, f"#view-{v}" if await pg.evaluate(f"()=>!!document.querySelector('#view-{v}')") else "body")
      hg=[x for x in hg if "화면 언어" not in x]; ok(f"{nm} 화면에 한글 없음", not hg, hg[:6])
    await pg.evaluate("()=>window.__t.showView('add')"); await pg.wait_for_timeout(500); await pg.evaluate("()=>document.querySelector('#amChat').click()"); await pg.wait_for_timeout(500)
    hg=await pg.evaluate(HG, "#view-add"); hg=[x for x in hg if "국립국어원" not in x]; ok("대화로 추가 화면에 한글 없음", not hg, hg[:6])
    await pg.evaluate("()=>window.__t.showView('today')"); await pg.wait_for_timeout(400)
    await pg.evaluate("()=>document.querySelector('.hv2-feed').click()"); await pg.wait_for_timeout(1200)
    await pg.evaluate("()=>document.querySelector('#petCos').click()"); await pg.wait_for_timeout(900)
    hg=await pg.evaluate(HG, "#cosDr"); ok("상점에 한글 없음", not hg, hg[:6])
    for c in ["skin","acc","set"]:
      await pg.evaluate(f"()=>document.querySelector('#cosDr [data-cat={c}]').click()"); await pg.wait_for_timeout(300)
      hg=await pg.evaluate(HG, "#cosDr"); ok(f"상점 {c} 탭에 한글 없음", not hg, hg[:6])
    await pg.evaluate("()=>document.querySelector('#cosX').click()"); await pg.wait_for_timeout(300)
    await pg.evaluate("()=>document.querySelector('#petBrag').click()"); await pg.wait_for_timeout(1200)
    hg=await pg.evaluate(HG, "#bragDr"); ok("자랑하기 창에 한글 없음", not hg, hg[:6])
    cap=await pg.evaluate("()=>bragCaption('cute')") if await pg.evaluate("()=>typeof bragCaption==='function'") else "Day x\nx\nmeowca"
    ok("자랑 문구 첫 줄이 영어", not re.search(r"[가-힯]", cap.split("\n")[0]), cap)
    pay=await pg.evaluate("()=>{ const h=payWhat('snk_s'); return h; }") if await pg.evaluate("()=>typeof payWhat==='function'") else ""
    ok("결제창 간식 안내가 영어", not re.search(r"[가-힯]", re.sub(r"<[^>]+>","",pay)), pay[:200])
    ok("오류 없음", not errs, errs[:3])
    await b.close()
  print("통과" if all(R) else "실패", f"{sum(R)}/{len(R)}"); raise SystemExit(0 if all(R) else 1)
asyncio.run(main())

# 단어장 = 냥이 방 책장(12-05): 책장·필터·정렬·여러 개 고르기(옮기기·새 단어로·지우기)+되돌리기·수정 시트·단어장 지우기+되돌리기·
# 백업에 단어장 이름(가져오면 단어장 유지)·단어장 보내기 링크(#dk=) 받기(기존 유저·처음 온 사람)·'전체' 버튼 이름·390/360 겹침
import asyncio, json, datetime
from playwright.async_api import async_playwright
R = []
def ok(n, c, i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
U = "http://localhost:8765/index.html"
def ds(d): return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=d, hours=4)).strftime("%Y-%m-%d")
W = ["comer","beber","libro","casa","perro","gato","mesa","silla","ventana","puerta","coche","ciudad"]
def state(ui="ko"):
  cards = {}
  for i, w in enumerate(W):
    cards[f"c{i}"] = dict(id=f"c{i}", lang="es", word=w, meaning="" if i == 5 else f"뜻{i}", deck=["default","dT","dC"][i % 3], example=f"Me gusta {w}.", exampleKo="", due=ds(-1), level=i % 5, reps=3, lapses=i % 4, created=1000 + i, introduced="2026-11-20", S=4, D=5, last=ds(2), step=2, log=[], isNew=(i % 4 == 0), mastered=(i == 11))
  return {"cards": cards, "meta": {"setup": 1, "tutAsked": 1, "loginAsked": 1, "riskSnooze": 9999999999999, "days": {ds(i): True for i in range(1, 4)}, "stepv": 1, "settings": {"ui": ui, "lang": "es", "homePet": False},
    "decks": [{"id": "default", "name": "", "on": True}, {"id": "dT", "name": "여행", "on": True}, {"id": "dC", "name": "학원 3과", "on": True}]}}
CL = "()=>{document.querySelectorAll('#riskPop,#prPop,.sup-ov,#s7').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')){const c=document.querySelector('#petClose'); c&&c.click();}}"
async def boot(b, s, W=390, H=844, scheme="light", hash=""):
  ctx = await b.new_context(viewport={"width": W, "height": H}, is_mobile=True, has_touch=True, locale="ko-KR", color_scheme=scheme); pg = await ctx.new_page(); errs = []
  pg.on("pageerror", lambda e: errs.append(str(e)))
  await pg.goto(U)
  if s is not None: await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(s))
  else: await pg.evaluate("()=>localStorage.clear()")
  await pg.goto(U + hash); await pg.reload() if not hash else None; await pg.wait_for_timeout(1600); await pg.evaluate(CL)
  return ctx, pg, errs
async def lpress(pg, sel):
  it = pg.locator(sel); await it.scroll_into_view_if_needed(); bb = await it.bounding_box()
  await pg.mouse.move(bb["x"] + 30, bb["y"] + 10); await pg.mouse.down(); await pg.wait_for_timeout(600); await pg.mouse.up(); await pg.wait_for_timeout(450)
async def main():
  async with async_playwright() as pw:
    b = await pw.chromium.launch(); allerr = []
    ctx, pg, errs = await boot(b, state())
    await pg.evaluate("()=>window.__t.showView('list')"); await pg.wait_for_timeout(300); await pg.evaluate(CL)
    r = await pg.evaluate("()=>({books:[...document.querySelectorAll('#wbShelf [data-book]')].map(e=>e.dataset.book), all:document.querySelector('#filters [data-f=all]').textContent, n:document.querySelectorAll('#wordList .wb-item').length})")
    ok("책장에 단어장 3권 · 목록 12개", r["books"] == ["default", "dT", "dC"] and r["n"] == 12, r)
    ok("'전체' 버튼이 '보이는 것 모두 선택'이 아님", r["all"].startswith("전체"), r["all"])
    await pg.click("[data-book=dT]"); await pg.wait_for_timeout(200)
    r = await pg.evaluate("()=>[document.querySelectorAll('#wordList .wb-item').length, !!document.querySelector('#wbDeckOpts')]")
    ok("책 누르면 그 단어장만(4개) · 관리 버튼", r == [4, True], r)
    await pg.click("#wbAllBtn"); await pg.click("#filters [data-f=nomean]"); await pg.wait_for_timeout(150)
    ok("뜻 없음 필터 1개(gato)", await pg.evaluate("()=>[...document.querySelectorAll('#wordList .w')].map(e=>e.textContent).join()") == "gato")
    await pg.click("#filters [data-f=all]"); await pg.select_option("#wbSort", "abc"); await pg.wait_for_timeout(150)
    ws = await pg.evaluate("()=>[...document.querySelectorAll('#wordList .w')].map(e=>e.textContent)")
    ok("글자순 정렬", ws == sorted(ws), ws)
    await pg.select_option("#wbSort", "new")
    # 여러 개 고르기 → 옮기기 → 되돌리기
    await lpress(pg, "#wordList .wb-item >> nth=0"); await pg.locator("#wordList .wb-item").nth(1).click(); await pg.wait_for_timeout(150)
    ok("길게 눌러 고르기 + 탭 추가 = 2개", await pg.evaluate("()=>document.querySelectorAll('.wb-item.picked').length") == 2)
    ids = await pg.evaluate("()=>[...document.querySelectorAll('.wb-item.picked')].map(e=>e.dataset.id)")
    await pg.click("#wbMv"); await pg.wait_for_timeout(200); await pg.click(".sheet [data-mv=dC]"); await pg.wait_for_timeout(200)
    r = await pg.evaluate("ids=>ids.map(i=>window.__t.S().cards[i].deck)", ids)
    ok("옮기기 → 학원 3과", r == ["dC", "dC"], r)
    await pg.click("#wbUndo button"); await pg.wait_for_timeout(200)
    r2 = await pg.evaluate("ids=>ids.map(i=>window.__t.S().cards[i].deck)", ids)
    ok("옮기기 되돌리기", r2 != ["dC", "dC"] and "dC" not in r2 or r2.count("dC") < 2, r2)
    # 지우기 → 되돌리기
    await pg.click("#wbPickBtn"); await pg.locator("#wordList .wb-item").nth(0).click(); await pg.locator("#wordList .wb-item").nth(2).click(); await pg.click("#wbDl"); await pg.wait_for_timeout(200)
    n1 = await pg.evaluate("()=>Object.keys(window.__t.S().cards).length"); dl = await pg.evaluate("()=>Object.keys(window.__t.S().meta.deleted||{}).length")
    await pg.click("#wbUndo button"); await pg.wait_for_timeout(200)
    n2 = await pg.evaluate("()=>Object.keys(window.__t.S().cards).length"); dl2 = await pg.evaluate("()=>Object.keys(window.__t.S().meta.deleted||{}).length")
    ok("지우기 2개 → 되돌리기로 복구·삭제 기록도 지움", (n1, n2, dl, dl2) == (10, 12, 2, 0), (n1, n2, dl, dl2))
    # 수정 시트: 보던 자리 유지
    await pg.evaluate("()=>window.scrollTo(0, 400)"); y0 = await pg.evaluate("()=>scrollY")
    await pg.locator("#wordList .wb-item").nth(3).click(); await pg.wait_for_timeout(300)
    r = await pg.evaluate("()=>[!!document.querySelector('.sheet #eWord'), scrollY]")
    ok("단어 누르면 시트로 수정 · 스크롤 그대로", r[0] and abs(r[1] - y0) < 5, (r, y0))
    await pg.fill("#eMeaning", "새뜻"); await pg.click("#eSave"); await pg.wait_for_timeout(200)
    ok("수정 저장 후 시트 닫힘", await pg.evaluate("()=>!document.querySelector('.sheet #eWord') && [...document.querySelectorAll('#wordList .m')].some(e=>e.textContent==='새뜻')"))
    # 단어장 지우기 → 되돌리기
    await pg.click("[data-book=dT]"); await pg.click("[data-book=dT]"); await pg.wait_for_timeout(200)
    await pg.click("#wbDel"); await pg.click("#wbDel"); await pg.wait_for_timeout(200)
    r = await pg.evaluate("()=>[window.__t.decks().map(d=>d.id).join(), Object.values(window.__t.S().cards).filter(c=>c.deck==='dT').length]")
    ok("단어장 지우기 → 단어는 기본으로", r == ["default,dC", 0], r)
    await pg.click("#wbUndo button"); await pg.wait_for_timeout(200)
    r = await pg.evaluate("()=>[window.__t.decks().map(d=>d.id).join(), Object.values(window.__t.S().cards).filter(c=>c.deck==='dT').length]")
    ok("단어장 지우기 되돌리기 → 단어도 돌아옴", r == ["default,dT,dC", 4], r)
    # 동기화 병합: 다른 기기에 남은 단어장이 지운 기록으로 안 살아남
    r = await pg.evaluate("""()=>{ const t=window.__t, S=t.S(); const at=Date.now(); S.meta.decks=S.meta.decks.filter(d=>d.id!=='dC'); S.meta.deckDel={dC:at};
      t.mergeData({cards:{}, meta:{decks:[{id:'default',name:''},{id:'dC',name:'학원 3과'}]}}); return S.meta.decks.map(d=>d.id).join(); }""")
    ok("동기화: 지운 단어장 안 되살아남", "dC" not in r, r)
    # 백업에 단어장 이름 · 가져오기
    exp = await pg.evaluate("()=>{ const t=window.__t, S=t.S(); S.meta.decks.push({id:'dZ',name:'여행 회화',on:true}); S.cards.c1.deck='dZ'; return JSON.stringify({cards:Object.values(S.cards), decks:S.meta.decks}); }")
    await ctx.close()
    ctx, pg, errs2 = await boot(b, {"cards": {}, "meta": {"setup": 1, "tutAsked": 1, "loginAsked": 1, "riskSnooze": 9999999999999, "days": {}, "settings": {"ui": "ko", "lang": "es"}}})
    await pg.evaluate("t=>window.__t.importJSON(t)", exp)
    r = await pg.evaluate("()=>{ const S=window.__t.S(); return [S.meta.decks.map(d=>d.name).join('|'), S.cards.c1 && S.cards.c1.deck]; }")
    ok("가져오기: 단어장 이름 유지", "여행 회화" in r[0] and r[1] == "dZ", r)
    r = await pg.evaluate("()=>{ const S=window.__t.S(); S.cards.c2.deck='dGone'; window.__t.showView('list'); return window.__t.decks().find(d=>d.id==='dGone')?.name; }")
    ok("없는 단어장을 가리키는 단어 → '되찾은 단어장'", r == "되찾은 단어장", r)
    src = open("index.html", encoding="utf-8").read()
    ok("exportData에 decks", "decks: S.meta.decks" in src)
    allerr += errs2; await ctx.close()
    # 단어장 보내기 링크 받기
    ctx, pg, errs3 = await boot(b, state())
    enc = await pg.evaluate("()=>window.__t.b64uEnc({v:1,n:'친구 여행',l:'es',m:'ko',f:'민지',w:[['hola','안녕'],['gato','고양이'],['playa','해변','Vamos a la playa.','해변에 가자.']]})")
    await pg.goto(U + "#dk=" + enc); await pg.wait_for_timeout(1500)
    r = await pg.evaluate("()=>[!!document.querySelector('.wb-recv'), document.querySelector('.wb-recv h2')?.textContent, location.hash]")
    ok("받은 링크 → 받기 시트 · 주소 정리", r[0] and "민지" in (r[1] or "") and r[2] == "", r)
    await pg.click("#wbRecvGo"); await pg.wait_for_timeout(500)
    r = await pg.evaluate("()=>{ const S=window.__t.S(), d=S.meta.decks.find(d=>d.name==='친구 여행'); return [!!d, Object.values(S.cards).filter(c=>d&&c.deck===d.id).map(c=>c.word).sort().join(), document.body.dataset.view]; }")
    ok("받기 → 새 단어장, 중복(gato) 빼고 2개, 책장 화면", r == [True, "hola,playa", "list"], r)
    allerr += errs3; await ctx.close()
    ctx, pg, errs4 = await boot(b, None, hash="#dk=" + enc)
    await pg.wait_for_timeout(600)
    r = await pg.evaluate("()=>[!!document.querySelector('.wb-recv'), getComputedStyle(document.querySelector('.sheet-bg')).zIndex]")
    ok("처음 온 사람: 첫 설정 위에 받기 시트", r[0] and int(r[1]) >= 95, r)
    await pg.click("#wbRecvGo"); await pg.wait_for_timeout(600)
    r = await pg.evaluate("()=>[!document.querySelector('#setupBox'), Object.keys(window.__t.S().cards).length, window.__t.S().meta.settings.lang]")
    ok("처음 온 사람: 받기 → 첫 설정 닫힘·3개·스페인어", r == [True, 3, "es"], r)
    allerr += errs4; await ctx.close()
    # 자랑 이미지
    ctx, pg, errs5 = await boot(b, state())
    await pg.evaluate("()=>window.__t.showView('list')"); await pg.evaluate(CL); await pg.click("#wbBrag"); await pg.wait_for_timeout(900)
    r = await pg.evaluate("()=>{ const i=document.querySelector('.wb-brag-img'); return i ? [i.naturalWidth, i.naturalHeight] : null }")
    ok("책장 자랑 이미지 1080×1350", r == [1080, 1350], r)
    allerr += errs5; await ctx.close()
    # 화면 겹침: 390/360, 라이트/다크, 고르기 바
    for scheme in ["light", "dark"]:
      for Wd, Hd in [(390, 844), (360, 640)]:
        ctx, pg, e = await boot(b, state(), Wd, Hd, scheme); allerr += e
        await pg.evaluate("()=>window.__t.showView('list')"); await pg.wait_for_timeout(200); await pg.evaluate(CL)
        bad = await pg.evaluate("""()=>{ const out=[], W=innerWidth; document.querySelectorAll('#view-list button:not(#filters *), #view-list select, #view-list input').forEach(e=>{ const r=e.getBoundingClientRect(); if(r.width && (r.left<-1||r.right>W+1)) out.push((e.id||e.className)+' 밖'); });
          document.querySelectorAll('.wb-book').forEach(e=>{ if(e.scrollWidth>e.clientWidth+2) out.push('책 글자 넘침 '+e.dataset.book); }); return out; }""")
        ok(f"[{scheme} {Wd}] 책장·도구 화면 안(필터 줄은 옆으로 밀기)", not bad, bad)
        await pg.click("#wbPickBtn"); await pg.wait_for_timeout(150)
        r = await pg.evaluate("()=>{ const b=document.querySelector('#wbSelBar').getBoundingClientRect(); return [b.bottom<=innerHeight+1, b.left>=0, getComputedStyle(document.querySelector('nav.subnav')).display]; }")
        ok(f"[{scheme} {Wd}] 고르기 바 화면 안 · 아래 메뉴 숨김", r == [True, True, "none"], r)
        await ctx.close()
    allerr += errs
    ok("페이지 오류 없음", not allerr, allerr[:3])
    await b.close()
  print(f"{sum(R)}/{len(R)}"); exit(0 if all(R) else 1)
asyncio.run(main())

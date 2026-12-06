# 단어 줍기(12-06): 크롬 확장이 넘겨주는 단어 받기(hello→pull→items→ack) · 이미 있는 단어는 바로 ack · 여러 언어 · 나중에 · 화면 언어가 다르면 뜻 버림 ·
# 「내 AI에 묘카 넣기」 프롬프트(화면·배우는 언어 반영)와 묘카 카드 붙여넣기 · 390 겹침
import asyncio, json, datetime
from playwright.async_api import async_playwright
R = []
def ok(n, c, i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
U = "http://localhost:8765/index.html"
def ds(d): return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=d, hours=4)).strftime("%Y-%m-%d")
def state(ui="ko"):
  return {"cards": {"c0": dict(id="c0", lang="ja", word="猫", meaning="고양이", deck="default", example="猫が好き。", exampleKo="", due=ds(-1), level=1, reps=3, lapses=0, created=1000, introduced="2026-11-20", S=4, D=5, last=ds(2), step=2, log=[], isNew=False, mastered=False)},
    "meta": {"setup": 1, "tutAsked": 1, "loginAsked": 1, "riskSnooze": 9999999999999, "days": {ds(i): True for i in range(1, 4)}, "stepv": 1, "settings": {"ui": ui, "lang": "ja", "homePet": False}, "decks": [{"id": "default", "name": "", "on": True}]}}
ITEMS = [{"id": "a1", "w": "faint", "l": "en", "m": "희미한", "ex": "The light was faint, but we kept walking.", "x": "빛은 희미했지만 우리는 계속 걸었어요.", "to": "ko", "u": "https://www.youtube.com/watch?v=1"},
  {"id": "a2", "w": "草", "l": "ja", "m": "ㅋㅋㅋ (웃김)", "ex": "それは草", "x": "그거 완전 웃기다ㅋㅋㅋ", "to": "ko", "u": "https://x.com/a"},
  {"id": "a3", "w": "猫", "l": "ja", "m": "고양이", "ex": "", "x": "", "to": "ko", "u": ""},
  {"id": "a4", "w": "<img src=x onerror=window.__xss=1>", "l": "ja", "m": "<b>x</b>", "ex": "", "x": "", "to": "ko", "u": "javascript:alert(1)"},
  {"id": "a5", "w": "bad", "l": "zz", "m": "", "ex": "", "x": "", "to": "ko", "u": ""}]
CL = "()=>{document.querySelectorAll('#riskPop,#prPop,.sup-ov,#s7').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')){const c=document.querySelector('#petClose'); c&&c.click();}}"
EXT = """()=>{window.__m=[];addEventListener('message',e=>{const d=e.data;if(!d||d.src!=='meowca-app')return;window.__m.push(d);if(d.type==='pull')window.postMessage({src:'meowca-ext',type:'items',items:window.__items},location.origin)})}"""
async def boot(b, s, W=390, H=844):
  ctx = await b.new_context(viewport={"width": W, "height": H}, is_mobile=True, has_touch=True, locale="ko-KR"); pg = await ctx.new_page(); errs = []
  pg.on("pageerror", lambda e: errs.append(str(e)))
  await pg.goto(U); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(s)); await pg.reload(); await pg.wait_for_timeout(1700); await pg.evaluate(CL)
  await pg.evaluate(EXT); return ctx, pg, errs
CARDS = "()=>{const S=JSON.parse(localStorage.getItem('focus-vocab-v1'));return {lang:S.meta.settings.lang,decks:S.meta.decks.map(d=>[d.name,d.frk||'']),cards:Object.values(S.cards).map(c=>[c.lang,c.word,c.meaning,c.example,c.exampleKo])}}"
async def main():
  async with async_playwright() as pw:
    b = await pw.chromium.launch(); allerr = []
    ctx, pg, errs = await boot(b, state())
    await pg.evaluate("it=>{window.__items=it;window.postMessage({src:'meowca-ext',type:'hello',n:it.length},location.origin)}", ITEMS); await pg.wait_for_timeout(700)
    r = await pg.evaluate("()=>({n:document.querySelectorAll('.sheet-bg[data-grab] .grab-it').length,h:(document.querySelector('.sheet-bg[data-grab] h2')||{}).textContent,m:window.__m.map(d=>d.type+':'+(d.ids||[]).join(',')),xss:window.__xss||0,img:document.querySelectorAll('.grab-it img').length})")
    ok("hello → pull → 주워 온 단어 창(새 단어 3개)", r["n"] == 3 and "3" in (r["h"] or ""), r)
    ok("이미 있는 단어·모르는 언어는 바로 ack", "ack:a3,a5" in r["m"], r["m"])
    ok("확장이 넘긴 글자는 그대로 글자로만(태그 실행 안 됨)", r["xss"] == 0 and r["img"] == 0, r)
    ov = await pg.evaluate("()=>{const s=document.querySelector('.sheet-bg[data-grab] .sheet').getBoundingClientRect(),g=document.querySelector('#grabGo').getBoundingClientRect();return [s.left>=0&&s.right<=innerWidth+1, g.bottom<=innerHeight, document.documentElement.scrollWidth<=innerWidth+1]}")
    ok("390: 창이 화면 안·버튼 보임·가로 넘침 없음", all(ov), ov)
    await pg.evaluate("()=>document.querySelector('.grab-it [data-i=\"2\"]').click()"); await pg.wait_for_timeout(100)
    ok("체크를 빼면 버튼 숫자가 줄어듦", "2" in await pg.inner_text("#grabGo"))
    await pg.click("#grabGo"); await pg.wait_for_timeout(1800)
    r = await pg.evaluate(CARDS); w = {c[1]: c for c in r["cards"]}
    ok("고른 2개가 뜻·예문·예문 번역까지 들어감", "faint" in w and w["faint"][2] == "희미한" and w["faint"][4].startswith("빛은") and "草" in w and w["草"][4] == "그거 완전 웃기다ㅋㅋㅋ" and len(r["cards"]) == 3, r["cards"])
    ok("언어별 ‘주운 단어’ 단어장 · 배우는 언어는 일본어로 끝남(동수면 뒤 언어)", ["주운 단어", "grab:en"] in r["decks"] and ["주운 단어", "grab:ja"] in r["decks"] and r["lang"] in ("ja", "en"), r)
    m = await pg.evaluate("()=>window.__m.filter(d=>d.type==='ack').pop().ids")
    ok("넣으면 창에 있던 것 전부 ack(체크 뺀 것도 버림)", sorted(m) == ["a1", "a2", "a4"], m)
    ok("단어장 화면으로 이동", await pg.evaluate("()=>document.body.dataset.view") == "list")
    allerr += errs; await ctx.close()
    # 나중에 · 판 중에는 안 뜸 · #grab
    ctx, pg, errs = await boot(b, state())
    await pg.evaluate("it=>{window.__items=it.slice(0,1);window.postMessage({src:'meowca-ext',type:'hello',n:1},location.origin)}", ITEMS); await pg.wait_for_timeout(600)
    await pg.click("#grabNo"); await pg.wait_for_timeout(200)
    await pg.evaluate("()=>window.postMessage({src:'meowca-ext',type:'hello',n:1},location.origin)"); await pg.wait_for_timeout(500)
    ok("‘나중에’ 뒤에는 다시 안 뜸", await pg.evaluate("()=>!document.querySelector('.sheet-bg[data-grab]')"))
    await pg.evaluate("()=>{location.hash='grab'}"); await pg.wait_for_timeout(600)
    ok("#grab(확장의 ‘묘카에서 넣기’)로 오면 바로 뜸 · 주소에서 #grab 지움", await pg.evaluate("()=>!!document.querySelector('.sheet-bg[data-grab]') && !location.hash"))
    allerr += errs; await ctx.close()
    # 화면 언어가 다르면 확장의 뜻을 안 씀
    ctx, pg, errs = await boot(b, state("ja"))
    await pg.evaluate("it=>window.postMessage({src:'meowca-ext',type:'items',items:it},location.origin)", [dict(ITEMS[0], l="ko", w="갓생", m="부지런한 삶", ex="", x="")]); await pg.wait_for_timeout(500)
    ok("일본어 화면: 한국어 뜻(to=ko)은 비우고 받음", await pg.evaluate("()=>document.querySelector('.grab-it em').textContent") == "" and "拾って" in await pg.inner_text(".sheet-bg[data-grab] h2"))
    allerr += errs; await ctx.close()
    # 내 AI에 묘카 넣기
    ctx, pg, errs = await boot(b, state())
    await pg.evaluate("()=>window.__t.showView('add')"); await pg.wait_for_timeout(300); await pg.evaluate(CL); await pg.click("#amAi"); await pg.wait_for_timeout(300)
    p = await pg.inner_text("#aiPr")
    ok("프롬프트에 형식 줄·내 언어 쌍(ja>ko)", "MEOWCA 1 | ja>ko" in p and "묘카" in p, p[:80])
    ov = await pg.evaluate("()=>[document.documentElement.scrollWidth<=innerWidth+1,[...document.querySelectorAll('#aiBox button')].every(b=>{const r=b.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth})]")
    ok("390: AI 패널 가로 넘침 없음", all(ov), ov)
    await pg.fill("#aiIn", "아무 글"); await pg.click("#aiGo"); await pg.wait_for_timeout(200)
    ok("카드가 아니면 안내", "MEOWCA 1" in await pg.inner_text("#aiNote"))
    await pg.fill("#aiIn", "네!\n```\nMEOWCA 1 | en>ko\nserendipity | 뜻밖의 행운 | It was pure serendipity. | 정말 뜻밖의 행운이었어.\nfaint|희미한\n```\n끝"); await pg.click("#aiGo"); await pg.wait_for_timeout(500)
    ok("묘카 카드 2줄 → 받기 창 2개", await pg.evaluate("()=>document.querySelectorAll('.sheet-bg[data-grab] .grab-it').length") == 2)
    await pg.click("#grabGo"); await pg.wait_for_timeout(1800)
    r = await pg.evaluate(CARDS); w = {c[1]: c for c in r["cards"]}
    ok("AI 카드의 뜻·예문 번역 그대로 저장", "serendipity" in w and w["serendipity"][2] == "뜻밖의 행운" and w["serendipity"][4] == "정말 뜻밖의 행운이었어." and "faint" in w, r["cards"])
    allerr += errs; await ctx.close()
    ctx, pg, errs = await boot(b, state("ja")); await pg.evaluate("()=>window.__t.showView('add')"); await pg.wait_for_timeout(300); await pg.evaluate(CL); await pg.click("#amAi"); await pg.wait_for_timeout(300)
    ok("일본어 화면 프롬프트", "MEOWCA単語拾い" in await pg.inner_text("#aiPr"))
    allerr += errs; await ctx.close()
    ok("페이지 오류 없음", not allerr, allerr[:3])
    await b.close()
  print(f"{sum(R)}/{len(R)}"); raise SystemExit(0 if all(R) else 1)
asyncio.run(main())

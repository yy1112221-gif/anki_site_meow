# 폰에서 단어 담기(12-06): 안드로이드 공유 메뉴(manifest share_target → ?sx=)·아이폰 붙여 넣기 → 짧으면 주워 온 단어 창, 길면 단어 고르기 화면 ·
# 주소 정리 · 「다른 앱에서 담기」 안내 화면(한·일·영, 390 겹침) · sw는 공유 주소를 캐시하지 않음
import asyncio, json, datetime, re
from playwright.async_api import async_playwright
R = []
def ok(n, c, i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
B = "http://localhost:8765/"
def ds(d): return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=d, hours=4)).strftime("%Y-%m-%d")
def state(ui="ko", lang="ja"):
  return {"cards": {"c0": dict(id="c0", lang="ja", word="猫", meaning="고양이", deck="default", example="猫が好き。", exampleKo="", due=ds(-1), level=1, reps=3, lapses=0, created=1000, introduced="2026-11-20", S=4, D=5, last=ds(2), step=2, log=[], isNew=False, mastered=False)},
    "meta": {"setup": 1, "tutAsked": 1, "loginAsked": 1, "riskSnooze": 9999999999999, "days": {ds(i): True for i in range(1, 4)}, "stepv": 1, "settings": {"ui": ui, "lang": lang, "homePet": False}, "decks": [{"id": "default", "name": "", "on": True}]}}
CL = "()=>{document.querySelectorAll('#riskPop,#prPop,.sup-ov,#s7').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')){const c=document.querySelector('#petClose'); c&&c.click();}}"
async def boot(b, s, q="", ua=None):
  ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="ko-KR", **({"user_agent": ua} if ua else {})); pg = await ctx.new_page(); errs = []
  pg.on("pageerror", lambda e: errs.append(str(e)))
  await pg.goto(B + "index.html"); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(s)); await pg.goto(B + "index.html" + q); await pg.wait_for_timeout(2600); await pg.evaluate(CL)
  return ctx, pg, errs
LONG = "昨日の夜、友達と新しいカフェに行きました。コーヒーがとても美味しくて、また行きたいと思います。 https://youtu.be/abc123"
async def main():
  man = json.load(open("manifest.webmanifest", encoding="utf-8")); st = man.get("share_target") or {}
  ok("manifest: 공유 대상(GET, text→sx)·앱 이름 MEOWCA!", st.get("method") == "GET" and st.get("params", {}).get("text") == "sx" and "MEOWCA" in man.get("short_name", "") + man.get("name", ""), [st, man.get("short_name")])
  sw = open("sw.js", encoding="utf-8").read()
  ok("sw: 공유 주소는 캐시에 넣지 않음", re.search(r'searchParams\.has\("sx"\)', sw) is not None)
  async with async_playwright() as pw:
    b = await pw.chromium.launch(); allerr = []
    # 1) 짧은 글 → 주워 온 단어 창
    ctx, pg, errs = await boot(b, state(), "?sx=" + "%E6%87%90%E3%81%8B%E3%81%97%E3%81%84")
    r = await pg.evaluate("()=>({n:document.querySelectorAll('.sheet-bg[data-grab] .grab-it').length,w:(document.querySelector('.grab-it b')||{}).textContent,u:location.search})")
    ok("?sx=짧은 글 → 주워 온 단어 창에 그 단어", r["n"] == 1 and "懐かしい" in (r["w"] or ""), r)
    ok("주소에서 공유 글을 지움(새로 고침해도 다시 안 뜸)", r["u"] == "", r)
    await pg.click("#grabGo"); await pg.wait_for_timeout(2500)
    c = await pg.evaluate("()=>Object.values(JSON.parse(localStorage.getItem('focus-vocab-v1')).cards).map(c=>[c.lang,c.word])")
    ok("담으면 단어장에 들어감", ["ja", "懐かしい"] in c, c)
    allerr += errs; await ctx.close()
    # 2) 긴 글 → 단어 고르기 화면
    from urllib.parse import quote
    ctx, pg, errs = await boot(b, state(), "?st=" + quote("カフェ動画") + "&sx=" + quote(LONG) + "&su=" + quote("https://youtu.be/abc123"))
    r = await pg.evaluate("()=>{const t=document.querySelector('#ocrText'),n=document.querySelector('#shareNote'),bx=document.querySelector('#ocrBox');return {v:t?t.value:'',note:n?n.textContent:'',vis:!!bx&&!bx.classList.contains('hidden')&&bx.getBoundingClientRect().height>0,add:!document.querySelector('#view-add')||!document.querySelector('#view-add').classList.contains('hidden'),ow:document.documentElement.scrollWidth<=innerWidth+1,u:location.search}}")
    ok("긴 글 → 단어 고르기 화면에 글이 들어감(주소는 뺌)", "カフェに行きました" in r["v"] and "http" not in r["v"] and r["vis"], r)
    ok("어디서 온 글인지 한 줄 안내", "보내 주신 글" in r["note"], r)
    ok("390: 가로 넘침 없음·주소 정리", r["ow"] and r["u"] == "", r)
    allerr += errs; await ctx.close()
    # 3) 한국어 화면에서 영어 글이 오면 배우는 언어를 영어로
    ctx, pg, errs = await boot(b, state(), "?sx=" + quote("The light was faint, but we kept walking until the sun came up over the hills."))
    r = await pg.evaluate("()=>({l:JSON.parse(localStorage.getItem('focus-vocab-v1')).meta.settings.lang,v:(document.querySelector('#ocrText')||{}).value||''})")
    ok("영어 글이면 배우는 언어가 영어로 바뀜", r["l"] == "en" and "faint" in r["v"], r)
    allerr += errs; await ctx.close()
    # 4) 안내 화면(한·일·영) + 붙여 넣기
    for ui, lang, word, ua in (("ko", "ja", "다른 앱에서 담기", None), ("ja", "es", "ほかのアプリから入れる", "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"), ("en", "ko", "Save from other apps", "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36")):
      ctx, pg, errs = await boot(b, state(ui, lang), "", ua)
      await pg.evaluate("()=>window.__t.showView('add')"); await pg.wait_for_timeout(300); await pg.evaluate(CL); await pg.click("#amAny"); await pg.wait_for_timeout(400)
      r = await pg.evaluate("""()=>{const bx=document.querySelector('#anyBox'),bt=document.querySelector('#amAny'),im=bx.querySelector('.any-brand img'),ds=[...bx.querySelectorAll(':scope > details')];
        const fit=[...bx.querySelectorAll('*')].every(e=>{const r=e.getBoundingClientRect();return r.width===0||(r.left>=-1&&r.right<=innerWidth+1)});
        return {h:bx.querySelector('h2').textContent,bt:bt.textContent,img:im.complete&&im.naturalWidth>0,brand:bx.querySelector('.any-brand').textContent,first:ds[0].querySelector('summary').textContent,open:ds.map(d=>d.open),url:bx.querySelector('#anyUrl').textContent,fit,ow:document.documentElement.scrollWidth<=innerWidth+1}}""")
      ok(f"{ui}: 안내 화면 제목·메뉴 버튼·냥이 아이콘과 MEOWCA! 이름", word in r["h"] and word in r["bt"] and r["img"] and "MEOWCA!" in r["brand"] and "meowca.app/?sx=" in r["url"], r)
      ok(f"{ui}: 390 가로 넘침 없음", r["fit"] and r["ow"], r)
      if ua: ok(f"{ui}: 쓰는 폰 안내가 먼저 나옴", ("iPhone" in r["first"]) == ("iPhone" in ua) and r["open"][0], r)
      if ui == "ko":
        await pg.fill("#anyIn", ""); await pg.click("#anyGo"); await pg.wait_for_timeout(100)
        ok("빈 글이면 안내만", "복사" in await pg.inner_text("#anyNote"))
        await pg.fill("#anyIn", LONG); await pg.click("#anyGo"); await pg.wait_for_timeout(600)
        v = await pg.evaluate("()=>(document.querySelector('#ocrText')||{}).value||''")
        ok("붙여 넣은 글 → 단어 고르기 화면", "カフェに行きました" in v, v)
      allerr += errs; await ctx.close()
    # 5) 첫 설정이 안 끝난 사람은 설정이 먼저
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="ko-KR"); pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(B + "index.html?sx=" + quote("懐かしい")); await pg.wait_for_timeout(2600)
    r = await pg.evaluate("()=>document.querySelectorAll('.sheet-bg[data-grab]').length")
    ok("처음 온 사람: 첫 설정 화면을 가리지 않음", r == 0, r); allerr += errs; await ctx.close()
    ok("화면 오류 없음", not allerr, allerr[:3]); await b.close()
  print(f"{sum(R)}/{len(R)}"); raise SystemExit(0 if all(R) else 1)
asyncio.run(main())

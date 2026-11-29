# 보안 점검(11-29): 밖에서 들어오는 값(친구 서버 응답·선물 카드 링크·주소 매개변수·동기화로 온 데이터)이 화면 코드로 실행되지 않는지 + 선물 카드 내용은 주소 # 뒤로
import asyncio, json, base64, re, sys
from playwright.async_api import async_playwright
def Q(l): return '"><img src=x onerror="(window.__x=window.__x||[]).push(\''+l+'\')">'
P=None
def b64(o): return base64.urlsafe_b64encode(json.dumps(o,ensure_ascii=False).encode()).decode().rstrip("=")
seed=lambda ui: {"cards":{"c1":{"id":"c1","lang":"ja","word":"先生"+Q("word"),"meaning":"선생"+Q("mean"),"example":"先生"+Q("ex")+"です","u":1,"due":"2026-11-20","deck":"d1"}},"decks":[{"id":"d1","name":"덱"+Q("deck")}],"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"stepv":1,"days":{},"settings":{"ui":ui,"lang":"ja","homePet":False},
 "nick":{"name":"닉"+Q("nick"),"key":"a"*36},"fr":{"list":[{"id":"ab"*16,"nick":"친구"+Q("frnick"),"fur":Q("frfur"),"stats":{"sk":Q("sk"),"wk":Q("wk"),"lang":Q("frlang")},"bday":Q("bday")}],"ann":{"ab"*16:[{"d":"12-01","t":Q("ann")}]},"gifts":{"recv":[{"id":"g1","at":1,"o":{"n":Q("gn"),"m":Q("gm"),"p":Q("gp"),"to":Q("gto"),"c":Q("gc"),"w":Q("gw")}}],"sent":[]}}}}
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); res=[]
    for ui in ["ko","ja"]:
      ctx=await b.new_context(viewport={"width":390,"height":844}); await ctx.route(re.compile(r"(supabase\.co|tosspayments|mymemory|googleapis)"), lambda r: r.abort())
      pg=await ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
      await pg.goto("http://localhost:8765/index.html"); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1',s)", json.dumps(seed(ui)))
      g=b64({"n":Q("un"),"c":Q("uc"),"w":Q("uw"),"m":"안녕"+Q("um"),"p":"こんにちは"+Q("up"),"ml":Q("uml"),"pl":Q("upl"),"to":Q("uto"),"k":Q("uk")})
      await pg.goto(f"http://localhost:8765/index.html?g={g}&w={Q("qw")}&f={Q("qf")}&src={Q("qsrc")}&diag={Q("qdiag")}"); await pg.wait_for_timeout(2500)
      for v in ["today","fr","how","decks","add","list"]:
        try: await pg.evaluate(f"()=>{{try{{window.__t.showView('{v}'); window.__t.renderAll&&window.__t.renderAll()}}catch(e){{}}}}"); await pg.wait_for_timeout(500)
        except Exception as e: pass
      for sel in ["#cdBox",".cdx-bx",".fr-it","[data-fid]",".gift-it","#snFr"]:
        try:
          el=await pg.query_selector(sel)
          if el: await el.click(timeout=800); await pg.wait_for_timeout(400)
        except Exception: pass
      x=await pg.evaluate("()=>[window.__x||[], window.__t.S().meta.fr.list.length, window.__t.S().meta.fr.list[0]&&window.__t.S().meta.fr.list[0].nick.slice(0,6)]"); res.append((ui,x,errs[:2]))
      await ctx.close()
    R=[]
    for ui,(x,n,nk),e in res:
      R.append(not x); print(("✅" if not x else "❌"), ui, "밖에서 온 값 실행 0", x)
      R.append(n==1 and nk.startswith("친구")); print(("✅" if R[-1] else "❌"), ui, "친구 목록은 남고 값만 정리", n, nk)
      R.append(not e); print(("✅" if not e else "❌"), ui, "오류 없음", e)
    # 선물 카드: 새 링크는 # 뒤, 옛 ?g= 와 새 #g= 둘 다 열림
    ctx=await b.new_context(viewport={"width":390,"height":844}); await ctx.route(re.compile(r"(supabase\.co|googleapis|gstatic)"), lambda r: r.abort()); pg=await ctx.new_page()
    await pg.goto("http://localhost:8765/index.html"); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1',s)", json.dumps(seed("ko")))
    g=b64({"n":"미나","c":"love","w":"pink","m":"고마워","ml":"ko","k":"free"})
    for q in ["?g="+g+"&src=gift", "?src=gift#g="+g]:
      await pg.goto("http://localhost:8765/index.html"+q); await pg.wait_for_timeout(1800)
      st=await pg.evaluate("()=>[!!document.querySelector('.cdx-note'), location.href.includes('g='), (window.__t.S().meta.fr.gifts.recv||[]).length]")
      R.append(st[0] and not st[1]); print(("✅" if R[-1] else "❌"), q[:8], "카드 열림·주소에서 카드 내용 지움", st)
    await ctx.close(); await b.close()
    import collections, pathlib
    names=re.findall(r"^(?:async )?function (\w+)\(", pathlib.Path(__file__).resolve().parents[2].joinpath("index.html").read_text(encoding="utf-8"), re.M)
    dup=[n for n,c in collections.Counter(names).items() if c>1]
    R.append(not dup); print(("✅" if not dup else "❌"), "같은 이름 함수 두 번 선언 없음(뒤 것이 앞 것을 덮어 버그)", dup)
    print(f"t_security: {sum(R)}/{len(R)}"); sys.exit(0 if all(R) else 1)
asyncio.run(main())

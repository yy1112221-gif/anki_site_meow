# 냥이 방 홈(12-05 C+ 시안): 홈이 방 한 장 — 위 머리줄·떠 있는 메뉴 숨김, 방 물건이 메뉴(책장=단어장, 창문=친구, +=단어 추가, ⚙=설정, 밥그릇=오늘 시트, 냥이=간식),
# 시작 버튼 하나로 판 시작, 다른 화면에선 아래 메뉴 다시 보임, 라이트·다크 × 390/360에서 방 물건끼리 안 겹침
import asyncio, json, re, pathlib, datetime, sys
from playwright.async_api import async_playwright
SRC = pathlib.Path(__file__).with_name("t_dark.py").read_text(encoding="utf-8")
exec(re.search(r'(def ds\(d\).*?)\nCLEAN', SRC, re.S).group(1))
R = []
def ok(n, c, i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
CL = "()=>{document.querySelectorAll('.sheet-bg,#riskPop,.toast,#prPop').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')) document.querySelector('#petClose').click();}"
async def main():
  async with async_playwright() as pw:
    b = await pw.chromium.launch(); errs = []
    for m in ["light", "dark"]:
      for W, H in [(390, 844), (360, 640)]:
        ctx = await b.new_context(viewport={"width": W, "height": H}, color_scheme=m, is_mobile=True, has_touch=True, locale="ko-KR"); pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        s = state("ko", "es"); s["meta"]["days"] = {ds(i): True for i in range(1, 4)}
        await pg.goto("http://localhost:8765/index.html"); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(s)); await pg.reload(); await pg.wait_for_timeout(1800); await pg.evaluate(CL); await pg.wait_for_timeout(400)
        k = f"[{m} {W}×{H}]"
        v = await pg.evaluate("()=>({rm:!!document.querySelector('#sessionStart .rm'), hd:getComputedStyle(document.querySelector('header.top')).display, nav:getComputedStyle(document.querySelector('nav.subnav')).display, sh:document.scrollingElement.scrollHeight, ih:innerHeight})")
        ok(f"{k} 방 홈 · 머리줄·아래 메뉴 숨김 · 스크롤 없음", v["rm"] and v["hd"] == "none" and v["nav"] == "none" and v["sh"] <= v["ih"] + 2, v)
        bad = await pg.evaluate("""()=>{ const S=['.rm-hud','.rm-shelf','.rm-win','.rm-cal','.rm-bowl','.rm-dock','.rm-toys','.rm-shelf .rm-tag','.rm-bowl .rm-tag','.rm-cat .rm-tag'];
          const B=S.map(s=>[s,document.querySelector(s)]).filter(([s,e])=>e&&e.offsetParent!==null).map(([s,e])=>[s,e.getBoundingClientRect()]); const out=[];
          const nest=(a,b)=>a.startsWith(b)||b.startsWith(a);
          for(let i=0;i<B.length;i++) for(let j=i+1;j<B.length;j++){ const [sa,a]=B[i],[sb,c]=B[j]; if(nest(sa.split(' ')[0],sb.split(' ')[0])) continue; if(a.left<c.right-2&&c.left<a.right-2&&a.top<c.bottom-2&&c.top<a.bottom-2) out.push(sa+' × '+sb); }
          B.forEach(([s,r])=>{ if(r.left<-1||r.right>innerWidth+1||r.top<-1||r.bottom>innerHeight+1) out.push(s+' 화면 밖'); }); return out; }""")
        ok(f"{k} 방 물건·이름표·버튼 안 겹침·화면 안", not bad, bad)
        if (m, W) == ("light", 390):
          for sel, view in [(".rm-shelf", "list"), (".rm-dock [data-rmv=add]", "add"), (".rm-dock [data-rmv=how]", "how"), (".rm-win", "fr")]:
            await pg.evaluate("()=>window.__t.showView('today')"); await pg.wait_for_timeout(200)
            await pg.evaluate(CL); await pg.click(sel); await pg.wait_for_timeout(300)
            got = await pg.evaluate("()=>[document.body.dataset.view, getComputedStyle(document.querySelector('nav.subnav')).display]")
            ok(f"{k} {sel} → {view} 화면, 거기선 아래 메뉴 보임", got[0] == view and got[1] != "none", got)
          await pg.evaluate("()=>window.__t.showView('today')"); await pg.wait_for_timeout(200)
          await pg.evaluate(CL); await pg.click(".rm-bowl"); await pg.wait_for_timeout(300)
          ok(f"{k} 밥그릇 → 오늘 시트", await pg.evaluate("()=>!!document.querySelector('.sheet-bg .sheet') && /밥그릇/.test(document.querySelector('.sheet').textContent)"))
          await pg.evaluate(CL); await pg.click(".rm-cat"); await pg.wait_for_timeout(700)
          ok(f"{k} 냥이 → 간식 주기(냥이 화면)", await pg.evaluate("()=>!document.querySelector('#pet').classList.contains('hidden')"))
          await pg.evaluate(CL); await pg.wait_for_timeout(300); await pg.click("#startBtn"); await pg.wait_for_timeout(600)
          ok(f"{k} 시작 버튼 → 판 시작", await pg.evaluate("()=>!document.querySelector('#sessionBox').classList.contains('hidden') && document.body.classList.contains('focus')"))
        await ctx.close()
    ok("페이지 오류 없음", not errs, errs[:3])
    await b.close()
  print("결과:", "통과" if all(R) else "실패"); sys.exit(0 if all(R) else 1)
asyncio.run(main())

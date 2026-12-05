# 팝업·모달 글자 대비 (12-05 「다크모드에서 수험생 팝업 글자 안 보임」): t_dark.py 가 화면만 보고 팝업은 빠졌던 것.
# 다크·라이트 × 한국어/일본어 화면에서 프로모션(수험생·간식·일본 결제)·출석·홈 화면 추가·알림·문의·데이터 위험·
# 글자 코스·산타·링크 단어·서포터 상점·투어·첫 질문·일반 시트를 하나씩 열어, 보이는 글자의 대비가 3:1 미만이면 실패.
import asyncio, json, re, pathlib, datetime
from playwright.async_api import async_playwright
SRC = pathlib.Path(__file__).with_name("t_dark.py").read_text(encoding="utf-8")
SCAN = re.search(r'SCAN = r"""(.*?)"""', SRC, re.S).group(1)
state = None; exec(re.search(r'(def ds\(d\).*?)\nCLEAN', SRC, re.S).group(1))   # ds·card·state 재사용
MIN = 3.0
OV = ".sheet-bg,#riskPop,.sup-ov,#s7,.santa-pop,.tour,.tutask,.toast,#fbBox,.att-sheet,.a2hs-in"
CLEAN = "(s)=>{ try{ window.__t.POPS.closePop(); }catch(e){} document.querySelectorAll(s).forEach(e=>e.remove()); document.body.classList.remove('s7open','fbopen'); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')){const c=document.querySelector('#petClose'); c&&c.click();} }"
POPS = [
  ("수험생 응원", "()=>window.__t.prExam()"),
  ("수험생 체크 후", "()=>{ window.__t.prExam(); const c=document.querySelector('#prExamChk'); if(c){ c.click(); } }"),
  ("오늘의 간식", "()=>{ const z=window.__t.prState(); z.ds=''; window.__t.prSnackPick(); }"),
  ("일본 결제", "()=>window.__t.prPrereg('t')"),
  ("산타", "()=>window.__t.POPS.santaShow()"),
  ("링크 단어", "()=>window.__t.POPS.wlShow({word:'gato',meaning:'고양이',lang:'es',example:'El gato duerme.'}, false, 0)"),
  ("서포터 상점", "()=>window.__t.POPS.supShopOpen()"),
  ("출석", "()=>window.__t.POPS.attOpen()"),
  ("홈 화면 추가", "()=>window.__t.POPS.a2hsAsk()"),
  ("문의", "()=>window.__t.POPS.fbOpen()"),
  ("데이터 위험", "()=>window.__t.POPS.openRisk()"),
  ("글자 코스", "()=>window.__t.POPS.scr7Open()"),
  ("투어", "()=>window.__t.POPS.runTour()"),
  ("첫 질문", "()=>{ window.__t.POPS.maybeTutAsk(); }"),
  ("시트", "()=>window.__t.POPS.openSheet('<h2>제목 見出し</h2><p>본문 本文 <span class=\"muted\">보조</span></p><button class=\"opt\" type=\"button\">고르기</button><button class=\"btn primary\" type=\"button\">확인</button><button class=\"btn\" type=\"button\">취소</button>')"),
]
async def main():
  BAD, errs, n, opened = [], [], 0, {}
  async with async_playwright() as pw:
    b = await pw.chromium.launch()
    for scheme in ["dark", "light"]:
      for ui, lang in [("ko", "es"), ("ja", "ko")]:
        ctx = await b.new_context(viewport={"width":390,"height":844}, locale="ko-KR", has_touch=True, is_mobile=True, color_scheme=scheme)
        pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("http://localhost:8765/index.html")
        await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(state(ui, lang))); await pg.reload(); await pg.wait_for_timeout(1500)
        for name, js in POPS:
          await pg.evaluate(CLEAN, OV); await pg.wait_for_timeout(150)
          try: await pg.evaluate(js)
          except Exception as e: errs.append(f"{name}: {str(e)[:120]}"); continue
          await pg.wait_for_timeout(700)
          vis = await pg.evaluate("(s)=>[...document.querySelectorAll(s+',#prPop,#santaPop,#wlPop')].some(e=>{const r=e.getBoundingClientRect(); return r.width>0&&r.height>0;})", OV)
          if not vis: continue
          opened[name] = opened.get(name, 0) + 1; n += 1
          seen = set()
          for r in await pg.evaluate(SCAN):
            k = (r["sel"], r["t"])
            if k in seen or "btn.prov" in r["sel"] or r["cr"] >= MIN: continue
            seen.add(k); BAD.append(f"[{scheme}/{ui}] {name}: {r['cr']} {r['sel'][:50]} 「{r['t']}」 {r['fg']} on {r['bg']}")
        await ctx.close()
    # 화면 말을 일본어 → 한국어로 바꾸면 아래 친구 버튼도 바뀌어야 함(12-05 한국어 화면에 「友だち」)
    pg = await b.new_page(); await pg.goto("http://localhost:8765/index.html")
    await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(state("ja", "es"))); await pg.reload(); await pg.wait_for_timeout(1500)
    await pg.evaluate(CLEAN, OV); await pg.evaluate("()=>{ document.querySelector('#uiBtn').click(); document.querySelector('[data-ui=ko]').click(); }"); await pg.wait_for_timeout(500)
    fr = await pg.evaluate("()=>document.querySelector('#snFr small').textContent")
    if fr != "친구": BAD.append(f"한국어로 바꾼 뒤 친구 버튼이 「{fr}」")
    await b.close()
  for x in BAD: print("❌", x)
  miss = [p for p, _ in POPS if p not in opened]
  print("열린 팝업:", ", ".join(f"{k}×{v}" for k, v in opened.items()))
  if miss: print("ℹ 이 상태에서 안 뜬 팝업:", ", ".join(miss))
  print(("✅" if not BAD else "❌"), f"팝업 대비 {n}개, 3:1 미만 {len(BAD)}곳")
  if errs: print("❌ 페이지 오류", errs[:5])
  if BAD or errs or len(opened) < 10: raise SystemExit(1)
asyncio.run(main())

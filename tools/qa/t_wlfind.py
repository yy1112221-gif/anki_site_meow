# 링크 단어 찾기(검수단 R1-46-1·3·4·5·6, v216): 활용형·오쿠리가나·가나 표기 찾기 / 못 찾으면 안내 / ?ui= 규칙 / &r=읽기 / 읽기 두 번 안 보임 / 레벨 표시
import asyncio, json, urllib.parse, sys
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(c); print(("✅" if c else "❌"), n, "" if c else i)
U="http://localhost:8765/index.html"
def q(w,extra=""): return "?w="+urllib.parse.quote(w)+"&src=ig_test"+extra
CARDS={f"k{i}":dict(id=f"k{i}",lang="ja",word=w,meaning=f"뜻{i}",deck="default",due="2099-01-01",level=2,reps=2,isNew=False,lapses=0,created=i,log=[]) for i,w in enumerate(["先生","学校","猫"])}
def base(ui="ko",lang="ja"):
  return {"cards":CARDS,"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"tutWant":0,"days":{"2026-11-20":True},"settings":{"ui":ui,"lang":lang,"homePet":False}}}
POP="()=>{const p=document.querySelector('#wlPop'); return p?{t:p.innerText, w:(p.querySelector('.wl-w')||{}).textContent, m:(p.querySelector('.wl-m')||{}).textContent||'', lv:(p.querySelector('.wl-lv')||{}).textContent||'', via:(p.querySelector('.wl-via')||{}).textContent||'', add:!!p.querySelector('#wlAdd')}:null}"
TOAST="()=>{const t=document.querySelector('#toast'); return t&&t.classList.contains('show')?t.textContent:''}"
async def user(pg, st, w, extra=""):
  await pg.goto(U); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(st)); await pg.goto(U+q(w,extra)); await pg.wait_for_timeout(3000)
async def fresh(pg, w, extra=""):
  await pg.goto(U); await pg.evaluate("()=>localStorage.clear()"); await pg.goto(U+q(w,extra)); await pg.wait_for_timeout(3600)
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); errs=[]
    ctx=await b.new_context(viewport={"width":390,"height":844},locale="ko-KR"); pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.goto(U); await pg.wait_for_timeout(1200)
    # ① 함수: 활용형·변이·가나 표기
    for w,want in [("晴れた","晴れる"),("食べた","食べる"),("静かな","静か"),("延びて","延びる"),("狭かった","狭い"),("気づく","気付く"),("だいじょうぶ","大丈夫"),("きれい","綺麗"),("おいしい","美味しい"),("読んだ","読む"),("行かない","行く"),("食べます","食べる")]:
      r=await pg.evaluate("async w=>{const h=await __t.wlFind(w); return h&&h.it?h.it[0]:null}", w)
      ok(f"wlFind {w} → {want}", r==want, r)
    for w in ["猫舌","없는단어냥","tienes"]:
      r=await pg.evaluate("async w=>{const h=await __t.wlFind(w); return h?1:0}", w); ok(f"wlFind {w} → 없음(엉뚱한 단어 안 잡음)", r==0, r)
    r=await pg.evaluate("async()=>{const a=await __t.wlFind('一'), b=await __t.wlFind('一','ひと'), c=await __t.wlFind('手','しゅ'); return [a.lv,a.it[1],b.lv,b.it[1],c.lv,c.it[1]]}")
    ok("&r=읽기: 一 기본 n5 いち, r=ひと → n2 ひと, 手 r=しゅ → n2", r==["n5","いち","n2","ひと","n2","しゅ"], r)
    for W,H in [(390,844),(360,640)]:
      await pg.set_viewport_size({"width":W,"height":H}); tag=f"{W}×{H}"
      # ② 쓰는 사람: 활용형 링크 → 표제어 카드 + 「링크 속 모양」 + 레벨 + 넣기 → 표제어로 저장
      await user(pg, base(), "晴れた"); r=await pg.evaluate(POP)
      ok(f"{tag} ?w=晴れた: 카드 晴れる·링크 속 모양 晴れた·N5·넣기", bool(r) and r["w"]=="晴れる" and "晴れた" in r["via"] and r["lv"]=="N5" and r["add"], r)
      ok(f"{tag} 카드 창 화면 안", await pg.evaluate("()=>{const r=document.querySelector('.wl-card').getBoundingClientRect(); return r.top>=0&&r.bottom<=innerHeight}"))
      await pg.screenshot(path=f"/tmp/wlf_pop_{W}.png")
      await pg.click("#wlAdd"); await pg.wait_for_timeout(300)
      r=await pg.evaluate("()=>{const cs=Object.values(__t.S().cards); return {n:cs.length, w:cs.filter(c=>c.word==='晴れる').length, bad:cs.filter(c=>c.word==='晴れた').length, old:['k0','k1','k2'].map(k=>__t.S().cards[k].word+__t.S().cards[k].due).join()}}")
      ok(f"{tag} 넣기: 晴れる 1장(晴れた 카드 없음), 기존 카드 그대로", r["n"]==4 and r["w"]==1 and r["bad"]==0 and r["old"]=="先生2099-01-01,学校2099-01-01,猫2099-01-01", r)
      # ③ 읽기 두 번 안 보임(R1-46-5) + 레벨 N5
      await user(pg, base(), "狭い"); r=await pg.evaluate(POP)
      ok(f"{tag} ?w=狭い: 뜻 줄에 읽기 せまい 없음(작은 글씨 한 번만)·N5", bool(r) and "せまい" not in r["m"] and r["m"].strip()!="" and r["t"].count("せまい")==1 and r["lv"]=="N5", r)
      # ④ &r=ひと → N2 항목, 레벨 N2
      await user(pg, base(), "一", "&r=%E3%81%B2%E3%81%A8"); r=await pg.evaluate(POP)
      ok(f"{tag} ?w=一&r=ひと: N2 ひと 항목", bool(r) and r["lv"]=="N2" and "ひと" in r["t"], r)
      # ⑤ 못 찾음 → 안내 토스트(쓰는 사람·카드 창 없음)
      await pg.goto(U); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(base())); await pg.goto(U+q("猫舌")); await pg.wait_for_timeout(1800)
      r=await pg.evaluate(TOAST); ok(f"{tag} ?w=猫舌(없음): 「단어장 데이터에 없었다냥」 토스트·카드 창 없음", "猫舌" in r and "없었다" in r and not await pg.query_selector("#wlPop"), r)
      await pg.goto(U); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(base("ja","ko"))); await pg.goto(U+q("猫舌")); await pg.wait_for_timeout(1800)
      r=await pg.evaluate(TOAST); ok(f"{tag} ui ja 못 찾음: 일본어 토스트(한글 없음)", "猫舌" in r and "ニャ" in r and not any('가'<=ch<='힣' for ch in r), r)
      # ⑥ 처음 온 사람: 気づく → 첫 판에 気付く + N3 안내
      await fresh(pg, "気づく"); r=await pg.evaluate("()=>{const s=__t.getSES(); const it=s&&s.queue[0]; const c=it&&__t.S().cards[it.id]; return {w:c&&c.word, ui:__t.S().meta.settings.ui, lang:__t.S().meta.settings.lang, bad:Object.values(__t.S().cards).filter(c=>c.word==='気づく').length}}")
      t=await pg.evaluate(TOAST)
      ok(f"{tag} 처음 온 사람 ?w=気づく: 첫 문제 気付く, 화면 ko·학습 ja", r["w"]=="気付く" and r["ui"]=="ko" and r["lang"]=="ja" and r["bad"]==0, r)
      ok(f"{tag} 처음 온 사람: 「N3 단어다냥. 나머지는 N5부터」 안내", "N3" in t and "N5" in t, t)
      ok(f"{tag} 첫 판 스크롤 없음", await pg.evaluate("()=>document.scrollingElement.scrollHeight<=innerHeight+1"))
      # ⑦ ?ui= 규칙(R1-46-3): 학습 언어와 다르면 따름, 같으면 반대 화면
      await fresh(pg, "tener", "&ui=ja"); r=await pg.evaluate("()=>__t.S().meta.settings")
      ok(f"{tag} 처음 ?w=tener&ui=ja → 화면 ja·학습 es", r["ui"]=="ja" and r["lang"]=="es", r)
      await fresh(pg, "食べる", "&ui=ja"); r=await pg.evaluate("()=>__t.S().meta.settings")
      ok(f"{tag} 처음 ?w=食べる&ui=ja → 화면 ko·학습 ja(모순 없음)", r["ui"]=="ko" and r["lang"]=="ja", r)
    await b.close()
    ok("페이지 오류 없음", not errs, errs[:3])
  print(f"t_wlfind: {sum(R)}/{len(R)}")
  if not all(R): sys.exit(1)
asyncio.run(main())

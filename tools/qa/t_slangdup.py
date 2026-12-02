# R-1130 유행어 중복 키(R1-27-1): 표준 단어와 겹치는 유행어(草·神·尊い·優勝)도 유행어 카드로 따로 생김 · 뜻에 「(유행어)」 · 기존 카드 변화 0
import asyncio, sys, json
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(c); print(("✅" if c else "❌"), n, "" if c else i)
def std(i,w,m): return dict(id=i,lang="ja",word=w,reading="",meaning=m,example="",level=2,due="2026-01-01",isNew=False,lapses=1,reps=3,created=1,introduced="2025-12-01",mastered=False,relearn=False,log=[{"d":"2025-12-01","r":1}],deck="dn5",step=2,S=5,D=5,last="2025-12-20")
async def seed(pg, cards, ui="ko"):
  meta={"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"settings":{"ui":ui,"lang":"ja"},"stepv":1,
        "decks":[{"id":"dn5","name":"N5","on":True,"preset":"ja-n5","cursor":99999},{"id":"dsl","name":"유행어","on":True,"preset":"ja-slang","slangMix":1,"slangAt":9e15}]}
  for _ in range(4):   # 떠나는 페이지의 저장(pagehide)이 방금 심은 시드를 덮을 수 있어 확인 후 다시 심음
    await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps({"cards":cards,"meta":meta})); await pg.reload(); await pg.wait_for_function("()=>window.__t && document.readyState==='complete'"); await pg.wait_for_timeout(1200)
    if await pg.evaluate("ids=>{const c=window.__t.S().cards; return ids.every(i=>c[i]) && Object.keys(c).length===ids.length}", list(cards.keys())): break
TERMS={"terms":[{"t":"草","ko":"ㅋㅋㅋ (웃김)","ja":"笑える","def":["笑えること"],"ex":["それは草。"]},{"t":"神","ko":"최고, 대박","ja":"最高","def":["すごい"],"ex":["この動画、神。"]},{"t":"エモい","ko":"감성적이다","ja":"エモーショナル","def":["感動的"],"ex":["この曲エモい。"]}]}
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); pg=await b.new_page(viewport={"width":390,"height":844}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.route("**/*supabase*/**", lambda r: r.abort())
    await pg.goto("http://localhost:8765/index.html")
    base={"s1":std("s1","草","くさ · 풀"),"s2":std("s2","神","かみ · 신")}
    await seed(pg, base)
    before=await pg.evaluate("()=>JSON.stringify([window.__t.S().cards.s1, window.__t.S().cards.s2])")
    r=await pg.evaluate("""T=>{ const t=window.__t, d=t.decks().find(x=>x.id==='dsl'); const n=t.topUpCore(d, JSON.parse(T), 'ja');
      const sl=Object.values(t.S().cards).filter(c=>c.slang); return {n, w:sl.map(c=>c.word).sort(), m:Object.fromEntries(sl.map(c=>[c.word,c.meaning]))}; }""", json.dumps(TERMS))
    ok("표준 草·神이 있어도 유행어 카드 3개 생김", r["n"]==3 and r["w"]==sorted(["草","神","エモい"]), r)
    ok("겹치는 유행어 뜻에 「(유행어)」", r["m"]["草"]=="ㅋㅋㅋ (웃김) (유행어)" and r["m"]["神"]=="최고, 대박 (유행어)", r["m"])
    ok("안 겹치는 유행어 뜻은 그대로", r["m"]["エモい"]=="감성적이다", r["m"])
    after=await pg.evaluate("()=>JSON.stringify([window.__t.S().cards.s1, window.__t.S().cards.s2])")
    ok("기존 표준 카드 변화 0", before==after)
    r=await pg.evaluate("""T=>{ const t=window.__t, d=t.decks().find(x=>x.id==='dsl'); return [t.topUpCore(d, JSON.parse(T), 'ja'), Object.values(t.S().cards).filter(c=>c.slang&&['草','神','エモい'].includes(c.word)).length]; }""", json.dumps(TERMS))
    ok("다시 돌려도 유행어 카드 중복 없음", r==[0,3], r)
    r=await pg.evaluate("()=>{ const t=window.__t, c=Object.values(t.S().cards).find(c=>c.slang&&c.word==='草'); return [t.meaningMatch('ㅋㅋㅋ', c.meaning), t.meaningMatch('웃김', c.meaning), t.meaningMatch('유행어', c.meaning)]; }")
    ok("뜻 채점: ㅋㅋㅋ 정답 · 표시 「유행어」만 쓰면 오답(괄호는 채점에서 빠짐)", r[0] and not r[2], r)
    # 뜻 고르기 보기: 같은 단어의 다른 카드 뜻은 오답 보기로 안 나옴
    extra={f"x{i}":dict(std(f"x{i}",f"単語{i}",f"たんご · 뜻{i}")) for i in range(8)}
    await seed(pg, dict(base, **extra)); await pg.evaluate("T=>{ const t=window.__t; t.topUpCore(t.decks().find(x=>x.id==='dsl'), JSON.parse(T), 'ja'); }", json.dumps(TERMS))
    r=await pg.evaluate("()=>{ const t=window.__t, c=t.S().cards.s1; let bad=0; for(let k=0;k<40;k++){ const o=t.pickOpts(c); if(o && o.opts.some(v=>/ㅋㅋ|유행어/.test(v))) bad++; } return bad; }")
    ok("표준 草 뜻 고르기 보기에 유행어 草 뜻 0", r==0, r)
    # ui ja 표시
    await seed(pg, base, ui="ja")
    r=await pg.evaluate("T=>{ const t=window.__t; t.topUpCore(t.decks().find(x=>x.id==='dsl'), JSON.parse(T), 'ja'); return Object.values(t.S().cards).filter(c=>c.slang).map(c=>c.meaning).sort(); }", json.dumps(TERMS))
    ok("일본어 화면 표시 「（スラング）」", "笑える（スラング）" in r and "最高（スラング）" in r and "エモーショナル" in r, r)
    # materialize: 유행어 카드가 있어도 표준 단어는 들어옴, 표준 카드가 있으면 안 들어옴
    sl={"q1":dict(std("q1","草",""),slang=1,meaning="ㅋㅋㅋ",deck="dsl")}
    await seed(pg, sl)
    r=await pg.evaluate("""()=>{ const t=window.__t, d=t.decks().find(x=>x.id==='dn5'); d.cursor=0; const n=t.materialize(d,{items:[["草","くさ","grass","풀"],["木","き","tree","나무"]]},10);
      const cs=Object.values(t.S().cards).filter(c=>c.word==='草'); return [n, cs.length, cs.filter(c=>!c.slang).length, t.S().cards.q1.meaning]; }""")
    ok("단어장: 유행어 草가 있어도 표준 草 추가(유행어 카드 그대로)", r==[2,2,1,"ㅋㅋㅋ"], r)
    r=await pg.evaluate("""()=>{ const t=window.__t, d=t.decks().find(x=>x.id==='dn5'); d.cursor=0; return t.materialize(d,{items:[["草","くさ","grass","풀"],["木","き","tree","나무"]]},10); }""")
    ok("단어장: 표준 카드가 이미 있으면 다시 안 넣음", r==0, r)
    # 가져오기: 같은 단어 표준+유행어 두 장
    await seed(pg, {})
    r=await pg.evaluate("""()=>{ const t=window.__t; t.importJSON(JSON.stringify({cards:[{id:'a',lang:'ja',word:'草',meaning:'풀'},{id:'b',lang:'ja',word:'草',meaning:'ㅋㅋㅋ',slang:1}]})); t.importJSON(JSON.stringify({cards:[{id:'c',lang:'ja',word:'草',meaning:'풀2'}]}));
      const cs=Object.values(t.S().cards).filter(c=>c.word==='草'); return [cs.length, cs.filter(c=>c.slang).length, cs.find(c=>!c.slang).meaning]; }""")
    ok("가져오기: 표준·유행어 두 장 유지, 같은 종류는 덮어씀", r==[2,1,"풀2"], r)
    # 실제 slang/ja_core.json
    real={f"r{i}":std(f"r{i}",w,f"뜻{i}") for i,w in enumerate(["草","神","尊い","優勝"])}
    await seed(pg, real)
    r=await pg.evaluate("""async()=>{ const t=window.__t, d=t.decks().find(x=>x.id==='dsl'); const n=await t.topUpSlang(d); const cs=Object.values(t.S().cards);
      return {n, sl:["草","神","尊い","優勝"].filter(w=>cs.some(c=>c.slang&&c.word===w)), std:["草","神","尊い","優勝"].filter(w=>cs.some(c=>!c.slang&&c.word===w)), dup:cs.filter(c=>c.slang).length-new Set(cs.filter(c=>c.slang).map(c=>c.word)).size}; }""")
    ok("실제 ja_core: 草·神·尊い·優勝 유행어 카드가 표준 카드와 함께", len(r["sl"])==4 and len(r["std"])==4 and r["dup"]==0 and r["n"]>=4, r)
    ok("페이지 오류 없음", not errs, errs)
    await b.close()
  print(f"{sum(R)}/{len(R)}"); sys.exit(0 if all(R) else 1)
asyncio.run(main())

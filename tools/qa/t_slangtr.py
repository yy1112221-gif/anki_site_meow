# 12-05 유행어 예문 번역: それは草。→「그건 풀이에요」(MyMemory 직역) 대신 사람이 쓴 번역(slang/*_core.json의 tr)
# 새 카드·이미 만든 카드(자동 번역이 들어간 것) 둘 다 · 사용자가 고친 번역은 안 건드림 · 영어 화면은 영어 뜻
import asyncio, sys, json
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(c); print(("✅" if c else "❌"), n, "" if c else i)
def sl(i,w,m,ex,tr,lang="ja",**k): return dict(dict(id=i,lang=lang,word=w,meaning=m,example=ex,exampleKo=tr,slang=1,mOk=1,level=0,due="2026-01-01",isNew=True,reps=0,lapses=0,created=1,log=[],deck="dsl"),**k)
async def seed(pg, cards, ui="ko", lang="ja"):
  meta={"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"settings":{"ui":ui,"lang":lang},"stepv":1,"slCl":{"es":1,"ko":1,"ja":1},"esSl":1,
        "decks":[{"id":"dsl","name":"유행어","on":True,"preset":lang+"-slang","slangMix":1,"slangAt":9e15}]}
  for _ in range(4):
    await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps({"cards":cards,"meta":meta})); await pg.reload(); await pg.wait_for_function("()=>window.__t && document.readyState==='complete'"); await pg.wait_for_timeout(800)
    if await pg.evaluate("ids=>{const c=window.__t.S().cards; return ids.every(i=>c[i]) && Object.keys(c).length===ids.length}", list(cards.keys())): break
async def main():
  # 데이터: 모든 core 용어에 화면 언어별 번역이 예문 수만큼
  for lg, uis in (("ja",["ko","en"]),("ko",["ja","en"]),("es",["ko","ja","en"])):
    ts=json.load(open(f"slang/{lg}_core.json"))["terms"]
    bad=[t["t"] for t in ts if not t.get("en") or any(len((t.get("tr") or {}).get(u) or [])!=len(t["ex"]) or not all((t.get("tr") or {}).get(u)) for u in uis)]
    ok(f"{lg}_core: 모든 예문에 번역({','.join(uis)})·영어 뜻", not bad, bad)
  # 톤(slang/TONE.md): 한국어 번역은 친구 카톡 말투 — 마침표 끝·존댓말·밋밋한 「완전 웃기다」·번역 투 금지
  import re
  bad=[]
  for lg in ("ja","es"):
    for t in json.load(open(f"slang/{lg}_core.json"))["terms"]:
      for k in t["tr"]["ko"]:
        if re.search(r"[.。]$", k) or re.search(r"(요|니다|세요)[.!?~]*$", k) or re.search(r"완전 (웃기|좋아)|되었|하였|것이다|[「」]", k): bad.append((t["t"],k))
  ok("한국어 번역 톤(마침표·존댓말·번역 투 없음)", not bad, bad)
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); pg=await b.new_page(viewport={"width":390,"height":844}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.route("**/*supabase*/**", lambda r: r.abort()); await pg.route("**/*mymemory*/**", lambda r: r.abort())
    await pg.goto("http://localhost:8765/index.html")
    # 새 카드
    await seed(pg, {})
    r=await pg.evaluate("""async()=>{ const t=window.__t; await t.topUpSlang(t.decks().find(x=>x.id==='dsl')); const c=Object.values(t.S().cards).find(c=>c.slang&&c.word==='草'); return [c.example, c.exampleKo]; }""")
    ok("새 草 카드: 예문 번역이 처음부터 사람이 쓴 것", r==["それは草。","그거 개웃기다ㅋㅋㅋ"], r)
    # 이미 있는 카드: 자동 번역 → 교체, 사용자 수정 → 유지, 다른 예문 → 그대로
    cards={"a":sl("a","草","ㅋㅋㅋ (웃김)","それは草。","그건 풀이에요"),"b":sl("b","ぴえん","힝","テスト落ちた、ぴえん。","내가 직접 고친 번역",slTrD={"ko":"시험 떨어졌어, 힝."}),
           "c":sl("c","神","갓","내가 쓴 예문 神。","내 번역"),"d":sl("d","ガチ","찐","ガチでおいしい。","")}
    await seed(pg, cards)
    r=await pg.evaluate("async()=>{ const t=window.__t, n=await t.slangTrSync(), C=t.S().cards; return [n, C.a.exampleKo, C.b.exampleKo, C.c.exampleKo, C.d.exampleKo, await t.slangTrSync()]; }")
    ok("옛 카드: 그건 풀이에요 → 사람 번역", r[1]=="그거 개웃기다ㅋㅋㅋ", r)
    ok("사용자가 고친 번역은 그대로", r[2]=="내가 직접 고친 번역", r)
    ok("사용자가 바꾼 예문은 그대로", r[3]=="내 번역", r)
    ok("번역 비어 있던 카드도 채움", r[4]=="이거 찐으로 맛있음", r)
    ok("두 번째 실행은 바꿀 것 0", r[0]==3 and r[5]==0, r)   # 12-06: 첫 실행 3 = 번역 2(a·d) + 神 읽기 채움(c)
    # 우리가 넣었던 옛 번역(완전 웃기다)은 데이터가 바뀌면 따라 바뀜
    await seed(pg, {"o":sl("o","草","ㅋㅋㅋ (웃김)","それは草。","그거 완전 웃기다ㅋㅋㅋ",slTrD={"ko":"그거 완전 웃기다ㅋㅋㅋ"})})
    r=await pg.evaluate("async()=>{ await window.__t.slangTrSync(); return window.__t.S().cards.o.exampleKo; }")
    ok("옛 사람 번역 → 새 번역(개웃기다)", r=="그거 개웃기다ㅋㅋㅋ", r)
    # 학습 화면에 실제로 보이는 번역
    await seed(pg, {"a":sl("a","草","ㅋㅋㅋ (웃김)","それは草。","그건 풀이에요")})
    await pg.evaluate("()=>window.__t.slangTrSync()")
    r=await pg.evaluate("()=>{ const c=window.__t.S().cards.a; return window.__t.trShow ? window.__t.trShow(c) : c.exampleKo; }")
    ok("화면에 보일 번역", r=="그거 개웃기다ㅋㅋㅋ", r)
    # 일본어 화면으로 한국어 유행어
    await seed(pg, {"k":sl("k","킹받네","めっちゃムカつく（冗談っぽく）","아 진짜 킹받네.","ああ本当に王が受けるね",lang="ko")}, ui="ja", lang="ko")
    r=await pg.evaluate("async()=>{ await window.__t.slangTrSync(); return window.__t.S().cards.k.exampleKo; }")
    ok("일본어 화면 · 한국어 유행어 예문 번역", r=="あー、マジでムカつく。", r)
    # 영어 화면: 뜻이 한국어로 들어가 있던 카드 → 영어, 새 카드도 영어
    await seed(pg, {"e":sl("e","草","ㅋㅋㅋ (웃김) (유행어)","それは草。","")}, ui="en")
    r=await pg.evaluate("async()=>{ const t=window.__t; await t.slangTrSync(); const e=t.S().cards.e; await t.topUpSlang(t.decks().find(x=>x.id==='dsl')); const g=Object.values(t.S().cards).find(c=>c.slang&&c.word==='ガチ'); return [e.meaning, e.exampleKo, g.meaning, g.exampleKo]; }")
    ok("영어 화면: 한국어 뜻 → 영어 뜻(표시 유지)", r[0]=="lol (funny) (slang)" and r[1]=="That's hilarious lol", r)
    ok("영어 화면 새 카드: 영어 뜻·영어 번역", r[2]=="for real, legit" and r[3]=="It's legit delicious.", r)
    # 스페인어 · 한국어 화면
    await seed(pg, {}, lang="es")
    r=await pg.evaluate("async()=>{ const t=window.__t; await t.topUpSlang(t.decks().find(x=>x.id==='dsl')); const c=Object.values(t.S().cards).find(c=>c.slang&&c.word==='vale'); return c && c.exampleKo; }")
    ok("스페인어 vale 예문 번역", r=="—6시에 볼까? —ㅇㅋ", r)
    ok("페이지 오류 없음", not errs, errs)
    await b.close()
  print(f"{sum(R)}/{len(R)}"); sys.exit(0 if all(R) else 1)
asyncio.run(main())

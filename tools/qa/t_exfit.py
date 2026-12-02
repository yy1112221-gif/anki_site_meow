# 예문 고르기 — 번역이 카드 뜻과 어긋난 예문 빼기(검수단 R1-19-7·R1-28-8): tatoeba(word, 뜻)·exFit·exTerms·fillLazy
# Tatoeba API 는 가짜 응답(page.route)으로. 뜻을 모를 때(옛 호출)는 그대로.
import asyncio, json, sys
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(c); print(("✅" if c else "❌"), n, "" if c else i)
U="http://localhost:8765/index.html"
def row(i,text,tr=None,lang="kor"):
  return {"id":i,"text":text,"translations":([{"lang":lang,"text":tr}] if tr else []),"audios":[]}
DB={
 "porte":[row(1,"Él se portó mal con su madre.","그는 엄마에게 버릇없이 굴었다."),row(2,"Tiene un porte muy elegante.","그는 아주 우아한 태도를 지녔다."),row(3,"El porte cuesta diez euros.","운송비는 10유로이다."),row(4,"Se portaron muy bien hoy.","오늘 그들은 아주 얌전했다.")],
 "acompañamiento":[row(11,"Te acompañaré a casa esta noche.","오늘 밤 집까지 데려다줄게."),row(12,"El acompañamiento de hoy es arroz.","오늘 반찬은 밥이다.")],
 "unidad":[row(21,"Vivo en los Estados Unidos ahora.","나는 지금 미국에 산다."),row(22,"La unidad hace la fuerza siempre.","단결은 힘이 된다."),row(23,"El metro es una unidad de longitud.","미터는 길이의 단위이다."),row(24,"La unidad de la familia es importante.","가족이 하나 되는 것이 중요하다."),row(25,"Esa unidad es nueva para mí.","")],
 "porte_ja":[row(31,"Él se portó mal con su madre.","彼は母親に行儀が悪かった。","jpn"),row(32,"Tiene un porte muy elegante.","彼はとても上品な態度だ。","jpn")],
 "食べる":[row(41,"毎朝パンを食べるのが好きだ。","매일 아침 빵을 먹는 게 좋다."),row(42,"すしを食べる時間だ。","초밥 시간이다.")],
}
async def route(r):
  q=parse_qs(urlparse(r.request.url).query); w=(q.get("q") or [""])[0].strip('"').rstrip("*"); tl=(q.get("trans:lang") or [""])[0]
  key = w+"_ja" if tl.startswith("jpn") and (w+"_ja") in DB else w
  await r.fulfill(status=200, content_type="application/json", body=json.dumps({"data":DB.get(key,[])}))
def st(ui,lang,cards=None): return {"cards":cards or {},"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"settings":{"ui":ui,"lang":lang,"homePet":False}}}
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); errs=[]
    async def page(ui,lang,cards=None):
      ctx=await b.new_context(viewport={"width":390,"height":844}); pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
      await ctx.route("**/api.tatoeba.org/**", route); await ctx.route("**/*supabase*/**", lambda r: r.abort())
      await pg.goto(U); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(st(ui,lang,cards))); await pg.goto(U); await pg.wait_for_timeout(1200)
      return ctx,pg
    ctx,pg=await page("ko","es")
    T=lambda w,m: pg.evaluate("([w,m])=>__t.tatoeba(w,m||undefined).then(a=>a.map(x=>x.text))",[w,m])
    a=await T("porte","태도, 운송")
    ok("porte(태도, 운송): portó·portaron 동사 예문 빠짐", not any("port" in x and "porte" not in x for x in a), a)
    ok("porte: 태도·운송 예문 남음(겹치는 것 먼저)", len(a)==2 and set(a)=={DB["porte"][1]["text"],DB["porte"][2]["text"]}, a)
    a0=await T("porte",None); ok("porte 뜻 없이(옛 호출): 예전처럼 다 나옴", len(a0)>=3, a0)
    a=await T("acompañamiento","반찬, 동반"); ok("acompañamiento(반찬, 동반): acompañaré 예문 빠짐·반찬 예문 남음", a==[DB["acompañamiento"][1]["text"]], a)
    a=await T("unidad","단위, 단결")
    ok("unidad: Estados Unidos 예문 빠짐", not any("Unidos" in x for x in a), a)
    ok("unidad: 뜻 겹치는 예문 2개가 맨 앞", set(a[:2])=={DB["unidad"][1]["text"],DB["unidad"][2]["text"]}, a)
    ok("unidad: 낱말 그대로인데 번역이 풀어 쓴 예문은 남음(뒤로)", DB["unidad"][3]["text"] in a[2:], a)
    ok("unidad: 번역 없는 예문은 판단 안 하고 남음", DB["unidad"][4]["text"] in a, a)
    fit=await pg.evaluate("()=>__t.tatoeba('unidad','단위, 단결').then(a=>a.map(x=>x.fit))"); ok("fit 표시(true/false/null)", fit[:2]==[True,True] and None in fit, fit)
    tm=await pg.evaluate("()=>[__t.exTerms('태도, 운송'),__t.exTerms('샤워하다'),__t.exTerms('좁다'),__t.exTerms('たいど · 態度、運送'),__t.exTerms('食べる'),__t.exTerms('(sin embargo) 그러나'),__t.exTerms('하다')]")
    ok("exTerms: 한국어 낱말·-하다·-다 어간", tm[0]==["태도","운송"] and tm[1]==["샤워"] and tm[2]==["좁"], tm)
    ok("exTerms: 일본어 읽기 앞부분 빼고 한자·끝 가나 어간", "態度" in tm[3] and "運送" in tm[3] and not any("たいど" in x for x in tm[3]) and "食べ" in tm[4], tm)
    ok("exTerms: 괄호 속·기능 조각 빠짐", tm[5]==["그러나"] and tm[6]==[], tm)
    # 직접 만든 카드 예문 찾기(뜻 칸)·lookup 흐름은 exFit 를 거침
    r=await pg.evaluate("()=>__t.exFit([{text:'a',tr:'',form:'x',score:1}],'',' x')"); ok("뜻이 비면 그대로", len(r)==1, r)
    # fillLazy: 단어장(뜻 확정 mOk) 카드에 붙는 첫 예문
    c={"id":"p1","lang":"es","word":"porte","meaning":"태도, 운송","mOk":1,"lazy":1,"example":"","exampleKo":"","form":"","deck":"default","due":None,"level":0,"isNew":True,"lapses":0,"reps":0,"created":1,"log":[]}
    await pg.evaluate("c=>{__t.S().cards[c.id]=c}", c)
    await pg.evaluate("()=>__t.fillLazy(__t.S().cards.p1)")
    ex=await pg.evaluate("()=>__t.S().cards.p1.example"); ok("fillLazy: porte 카드 예문이 뜻 맞는 것(동사 활용 예문 아님)", ex in (DB["porte"][1]["text"],DB["porte"][2]["text"]), ex)
    await ctx.close()
    # 화면 언어 ja: 일본어 번역과 뜻 비교
    ctx,pg=await page("ja","es")
    a=await pg.evaluate("()=>__t.tatoeba('porte','態度、運送').then(a=>a.map(x=>x.text))")
    ok("ui ja porte(態度、運送): portó 예문 빠지고 態度 예문 남음", a==[DB["porte_ja"][1]["text"]], a)
    await ctx.close()
    # 학습 언어 ja(한자·가나 단어): 안 겹쳐도 빼지 않고 순서만
    ctx,pg=await page("ko","ja")
    a0=await pg.evaluate("()=>__t.tatoeba('食べる').then(a=>a.map(x=>x.text))"); a=await pg.evaluate("()=>__t.tatoeba('食べる','먹다').then(a=>a.map(x=>x.text))")
    ok("ja 食べる(먹다): 둘 다 남고 '먹' 겹치는 예문 먼저", len(a)==2 and a[0]==DB["食べる"][0]["text"], a)
    await ctx.close()
    await b.close()
    ok("페이지 오류 없음", not errs, errs[:3])
  print(f"t_exfit: {sum(R)}/{len(R)}")
  if not all(R): sys.exit(1)
asyncio.run(main())

# 12-06 한자 단어를 가나로 답하기: 화면 자판(かな)엔 한자가 없으니 草 → くさ 도 정답이어야 함
# 원인: 유행어(slang/ja_core.json)·직접 입력 카드엔 읽기가 없어서 가나 답이 틀림 처리됨
# 사용: python3 -m http.server 8765 를 띄운 뒤 python3 tools/qa/t_kanakanji.py
import asyncio, sys, json, os
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
def state(ui="ko", cards=None, strict=False):
  return {"cards":cards or {},"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"stepv":1,"decks":[{"id":"dsl","name":"유행어","on":True,"preset":"ja-slang"}],"settings":{"ui":ui,"lang":"ja","strictKanji":strict}}}
OLD={"c1":{"id":"c1","word":"草","lang":"ja","deck":"dsl","slang":1,"meaning":"ㅋㅋㅋ (웃김)","mOk":1,"example":"それは草。","form":"草","reading":"","created":1},
     "c2":{"id":"c2","word":"猫","lang":"ja","deck":"dsl","meaning":"고양이","example":"猫がいる。","form":"猫","reading":"","created":2}}
async def boot(ctx, st):
  pg=await ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
  await pg.goto("http://localhost:8765/index.html")
  await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(st)); await pg.reload(); await pg.wait_for_timeout(1500)
  return pg, errs
async def main():
  async with async_playwright() as pw:
    b=await (pw.chromium.launch(executable_path="/opt/pw-browsers/chromium") if os.environ.get("PW_CHROMIUM") else pw.chromium.launch())
    ctx=await b.new_context(viewport={"width":390,"height":844},locale="ko-KR",is_mobile=True,has_touch=True)
    # 1) 새로 넣는 유행어 카드: 읽기가 들어가고 가나 답이 정답
    pg,errs=await boot(ctx, state())
    r=await pg.evaluate("""async()=>{ const t=window.__t, j=await (await fetch('slang/ja_core.json')).json(); const S=t.S(); S.cards={};
      t.topUpCore({id:'dsl',preset:'ja-slang'}, j, 'ja'); const by=w=>Object.values(S.cards).find(c=>c.word===w);
      const g=by('草'), o=by('映え'), y=by('陽キャ');
      return { rd:g.reading, kusa:t.ansOk(g,'くさ','草'), kata:t.ansOk(g,'クサ','草'), kanji:t.ansOk(g,'草','草'), bad:t.ansOk(g,'かみ','草'),
        hae:t.ansOk(o,'はえ','映え'), bae:t.ansOk(o,'ばえ','映え'), you:t.ansOk(y,'ようきゃ','陽キャ'),
        noR: j.terms.filter(x=>/[\\u3400-\\u9fff]/.test(x.t) && !x.r).map(x=>x.t) }; }""")
    ok("새 유행어 카드 草 읽기 くさ", r["rd"]=="くさ", r)
    ok("草: くさ·クサ·草 정답, かみ 오답", [r["kusa"],r["kata"],r["kanji"],r["bad"]]==["ok","ok","ok","no"], r)
    ok("다른 읽기(映え はえ/ばえ)·가타카나 섞인 말(陽キャ ようきゃ)", [r["hae"],r["bae"],r["you"]]==["ok","ok","ok"], r)
    ok("한자 들어간 유행어는 모두 읽기 r 있음", not r["noR"], r["noR"])
    ok("오류 없음", not errs, errs)
    await pg.close()
    # 2) 이미 만든 유행어 카드(읽기 없음): 켜면 읽기를 채움 — 한국어 화면·일본어 화면 모두
    for ui in ("ko","ja"):
      pg,errs=await boot(ctx, state(ui, json.loads(json.dumps(OLD))))
      await pg.wait_for_timeout(2500)
      r=await pg.evaluate("()=>{ const t=window.__t, S=t.S(); return { rd:S.cards.c1.reading, ok:t.ansOk(S.cards.c1,'くさ','草') }; }")
      ok(f"예전 草 카드 읽기 채움({ui} 화면)", r=={"rd":"くさ","ok":"ok"}, r)
      ok(f"오류 없음({ui})", not errs, errs)
      await pg.close()
    # 3) 읽기 없는 직접 입력 카드: 기본 읽기표로 가나 답 정답
    pg,errs=await boot(ctx, state("ko", json.loads(json.dumps(OLD))))
    r=await pg.evaluate("async()=>{ const t=window.__t; await t.jaYomiLoad(); const c=t.S().cards.c2; return [t.ansOk(c,'ねこ','猫'), t.ansOk(c,'いぬ','猫')]; }")
    ok("읽기 없는 猫 카드: ねこ 정답, いぬ 오답", r==["ok","no"], r)
    await pg.close()
    # 4) 「한자까지 정확히」를 켜면 그대로 가나 답은 오답(화면 자판도 꺼짐)
    pg,errs=await boot(ctx, state("ko", json.loads(json.dumps(OLD)), strict=True))
    await pg.wait_for_timeout(2500)
    r=await pg.evaluate("()=>{ const t=window.__t; return t.ansOk(t.S().cards.c1,'くさ','草'); }")
    ok("한자까지 정확히 켜면 くさ 오답(기존 규칙)", r=="no", r)
    await pg.close()
    # 4-2) 읽기 표시: 단어를 보여주는 문제엔 읽기, 읽기가 답인 문제엔 답 전엔 안 보임
    pg,errs=await boot(ctx, state("ko", {"c1":dict(OLD["c1"], reading="くさ")}))
    r=await pg.evaluate("()=>{ const t=window.__t, c=t.S().cards.c1; return [t.rubyHTML(c,'草'), t.rubyHTML(c,'それ'), t.rubyHTML(Object.assign({},c,{word:'ぴえん',reading:''}),'ぴえん')]; }")
    ok("ruby: 草→くさ, 가나는 그대로", r[0]=='<ruby lang="ja">草<rt>くさ</rt></ruby>' and r[1]=="それ" and r[2]=="ぴえん", r)
    q={}
    for mode in ("pick","meaning","study","cloze","recall"):
      await pg.evaluate("m=>{ const t=window.__t; t.setSES({queue:[], state:{}, items:[], i:0, done:0, total:1}); t.renderItem(t.S().cards.c1, m); }", mode)
      q[mode]=await pg.evaluate("()=>[...document.querySelectorAll('.stage rt')].map(e=>e.textContent).join(',')")
    ok("문제 화면 읽기: 뜻 고르기·뜻 쓰기엔 보임", q["pick"]=="くさ" and q["meaning"]=="くさ", q)
    ok("문제 화면 읽기: 먼저 맞혀보기·빈칸·뜻 보고 쓰기엔 답 전에 안 보임", q["study"]==q["cloze"]==q["recall"]=="", q)
    ok("오류 없음(읽기 표시)", not errs, errs)
    await pg.close()
    # 5) 실제 화면: 먼저 맞혀보기에서 くさ 입력 → 맞혔다는 말
    pg,errs=await boot(ctx, state("ko", {"c1":dict(OLD["c1"], reading="くさ")}))
    await pg.evaluate("()=>{ const t=window.__t; t.startSession(); }"); await pg.wait_for_timeout(1200)
    await pg.evaluate("()=>{ const t=window.__t; t.renderItem(t.S().cards.c1, 'study'); }"); await pg.wait_for_timeout(300)
    mode="study"
    if await pg.locator("#ans").count():
      await pg.evaluate("()=>{ const i=document.querySelector('#ans'); i.value='くさ'; }"); await pg.click("#chk"); await pg.wait_for_timeout(500)
      fb=await pg.inner_text("#fb")
      ok("화면에서 くさ 입력 → 정답 처리", "맞혔" in fb or "정답이다" in fb, f"mode={mode} fb={fb[:80]}")
      rb=await pg.evaluate("()=>[...document.querySelectorAll('#fb .fb-answer rt, .stage .blank rt')].map(e=>e.textContent)")
      ok("답한 뒤 정답·빈칸에 읽기(くさ) 표시", "くさ" in rb, rb)
      await pg.screenshot(path="/tmp/kanakanji.png")
    else: ok("화면에서 입력 칸 찾기", False, f"mode={mode}")
    ok("오류 없음(화면)", not errs, errs)
    await b.close()
  print(f"{sum(R)}/{len(R)}"); sys.exit(0 if all(R) else 1)
asyncio.run(main())

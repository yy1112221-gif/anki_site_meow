# 일본어 화면으로 스페인어 배우기 점검 12-05 (J1~J6): 일본어 뜻 채점(한자·가나·ます형)·일본어 섞인 사진·붙여넣기 ～／·교과서 번역 줄·활용 안내 문장·가나 자판 안내
# 사용: python3 -m http.server 8765 를 띄운 뒤 python3 tools/qa/t_jainput.py  (사진 칸은 글자 인식 엔진을 인터넷에서 받음)
import asyncio, sys, json, os
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
IMG=os.path.join(os.path.dirname(os.path.abspath(__file__)),"es_img")
def state(ui="ja"): return {"cards":{},"meta":{"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"stepv":1,"settings":{"ui":ui,"lang":"es"}}}
J1_OK=[["つかむ","つかむ、乗る"],["掴む","つかむ、乗る"],["乗ります","つかむ、乗る"],["乗って","つかむ、乗る"],["のる","つかむ、乗る"],["食べます","食べる"],["たべる","食べる"],["タベル","食べる"],["食べた","食べる"],["食べない","食べる"],
  ["いえ","家"],["うち","家"],["はなす","話す"],["話しました","話す"],["心配","心配する"],["心配します","心配する"],["おれんじ","オレンジ"],["飲んで","飲む"],["書きます","書く"],["高かった","高い"],["きれいです","きれい"]]
J1_NO=[["寝る","食べる"],["する","心配する"],["た","食べる"],["話す","書く"],["のむ","乗る"],["いく","家"]]
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); errs=[]
    ctx=await b.new_context(viewport={"width":390,"height":844},locale="ja-JP",is_mobile=True,has_touch=True)
    pg=await ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.goto("http://localhost:8765/index.html")
    await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(state())); await pg.reload(); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>window.__t.jaYomiLoad()")
    r=await pg.evaluate("p=>p.map(([a,m])=>window.__t.meaningMatch(a,m))", J1_OK)
    ok("J1 일본어 답 표기·활용이 달라도 정답", all(r), [p for p,x in zip(J1_OK,r) if not x])
    r=await pg.evaluate("p=>p.map(([a,m])=>window.__t.meaningMatch(a,m))", J1_NO)
    ok("J1 다른 뜻·기능 조각은 정답 아님", not any(r), [p for p,x in zip(J1_NO,r) if x])
    r=await pg.evaluate("()=>[['살다','살다, 거주하다'],['거주','거주하다'],['축하해요','축하하다']].map(([a,m])=>window.__t.meaningMatch(a,m))")
    ok("J1 한국어 채점은 그대로", all(r), r)
    pb=await pg.evaluate("""()=>window.__t.parseBulk(["ir a + inf ～するつもり","ser／estar ～である","hablar 話す","comer：食べる","1. dormir 寝る"].join("\\n")).map(o=>[o.word,o.meaning])""")
    ok("J3 붙여넣기 ～・／", pb==[["ir a","～するつもり (+ inf)"],["ser/estar","～である"],["hablar","話す"],["comer","食べる"],["dormir","寝る"]], pb)
    tx=await pg.evaluate("""async()=>{ const t=window.__t, D=await t.esDict(); const e=t.esInfo(D,'intentaré'); return t.esFindHTML('intentaré',{es:e,own:true}); }""")
    ok("J5 활용 안내 「未来形（yo＝私）です」", "intentar の未来形（yo＝私）です" in tx and "(yo)です" not in tx, tx[:200])
    # J2·J4 사진 글자(엔진 결과를 고정해 두고 처리만 확인)
    j1_spa="hablar 4\ncomer ENZ\nla mañana Es\n\nel año E\npequeño NEL\n¿por qué? He?\nenseñar MZ\n"
    j3_spa="EE hablar\nENZ comer\nMo beber\nEX» vivir\n=< escribir\n"
    j2b_spa="¿Dónde está la estación?\nRT TIDo\n\nMañana iremos a la montaña.\nRO. MSIE E=9,\n\nNo sé si podré llegar a tiempo.\nBC IDPPhIEtA,"
    j2_spa="¿Dónde está la estación?\nREC TID,\n\nMañana iremos a la montaña.\nRRA. MES TE E,\n\nNo sé si podré llegar a tiempo.\nBCS IDCIPIEFA,\n"
    plain="1. hablar\n2. comer\n3. dormir\nTengo 3 gatos en casa.\nEl gato duerme en la casa de mi abuela.\nMañana vamos a la playa con Pedro.\nMe gusta mucho leer libros de historia.\n"
    mx=await pg.evaluate("a=>Promise.all(a.map(x=>window.__t.ocrLooksMixed(x)))", [j1_spa,j3_spa,j2_spa,j2b_spa,plain])
    ok("J2 일본어 섞인 사진 알아봄(단어장·뜻 먼저·교과서), 스페인어만이면 아님", mx==[True,True,True,True,False], mx)
    j1_mix="hablar 話す\ncomer 食べ る\nla mañana 朝\n\nel año 年\npequeño 小さ い\n¿por qué? な ぜ ?\nensenar 教え る\n"
    pr=await pg.evaluate("t=>{ const x=window.__t.ocrTidy(t); return window.__t.ocrPairs(x).pairs.map(p=>p.word+'|'+p.meaning); }", j1_mix)
    ok("J2 단어장 사진 7쌍(띄어쓰기 지움·ñ 되살림)", pr==["hablar|話す","comer|食べる","la mañana|朝","el año|年","pequeño|小さい","¿por qué?|なぜ?","enseñar|教える"], pr)
    pr=await pg.evaluate("t=>window.__t.ocrPairs(window.__t.ocrTidy(t)).pairs.map(p=>p.word+'|'+p.meaning)", "話す hablar\n食べ る comer\n飲む beber\n住む vivir\n書く escribir\n")
    ok("J2 뜻이 먼저 오는 줄도 쌍으로", pr==["hablar|話す","comer|食べる","beber|飲む","vivir|住む","escribir|書く"], pr)
    j2_mix="¿Dónde está la estación?\n\n駅 は どこ で すか 。\n\nMañana iremos a la montaña.\n明日 、 私 た ち は 山 に 行き ます 。\n"
    tr=await pg.evaluate("t=>{ const r=window.__t.ocrPairs(window.__t.ocrTidy(t)); return {p:r.pairs.length, trs:r.trs, rest:r.rest}; }", j2_mix)
    ok("J4 교과서 번역 줄 → 문장 번역", tr["p"]==0 and [x["tr"] for x in tr["trs"]]==["駅はどこですか。","明日、私たちは山に行きます。"] and "駅" not in tr["rest"], tr)
    sw=await pg.evaluate("async t=>(await window.__t.scoreOcrWords(t)).map(w=>w.word)", j1_spa)
    ok("J2 대문자 찌꺼기(nel·enz)는 단어 후보 아님", not any(w in sw for w in ["nel","enz","mz"]) and "pequeño" in sw, sw)
    # J6 가나 자판: 스페인어 쓰기 문제에 가나를 넣으면 채점 안 하고 안내
    st=state(); st["meta"]["settings"]["vk"]=False
    st["cards"]={"c1":{"id":"c1","lang":"es","word":"perro","meaning":"犬","example":"","exampleKo":"","level":1,"due":None,"isNew":False,"lapses":0,"reps":2,"created":0,"introduced":None,"mastered":False,"relearn":False,"log":[]}}
    await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(st)); await pg.reload(); await pg.wait_for_timeout(1500)
    await pg.evaluate("""([id,mode])=>{ const t=window.__t; document.querySelectorAll('.sheet-bg,#riskPop,.sup-ov,#s7').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')) document.querySelector('#petClose').click();
      t.showView('today'); t.setSES({queue:[{id,mode,st:4,k:'w'}],done:0,failed:{},remaining:{[id]:1},finished:[],state:null,course:{n:12,i:0,newK:0,ok:0,g:0}}); t.$('#sessionStart').classList.add('hidden'); t.$('#sessionBox').classList.remove('hidden'); t.nextItem(); }""", ["c1","recall"])
    await pg.wait_for_timeout(500)
    await pg.fill("#ans","ぺっろ"); await pg.click("#chk"); await pg.wait_for_timeout(300)
    j6=await pg.evaluate("()=>({toast:document.body.innerText.includes('ローマ字'), fb:(document.querySelector('#fb')||{}).textContent||'', ans:!!(window.__t.getSES().state||{}).answered})")
    ok("J6 가나로 쓰면 오답 대신 자판 안내", j6["toast"] and not j6["ans"] and not j6["fb"].strip(), j6)
    await pg.fill("#ans","perro"); await pg.click("#chk"); await pg.wait_for_timeout(300)
    ok("J6 자판 바꿔 쓰면 정상 채점", await pg.locator("#fb .feedback.ok").count()>0, await pg.inner_text("#fb"))
    # 사진 끝까지(글자 인식 엔진 spa·spa+jpn 을 인터넷에서 받음)
    await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(state())); await pg.reload(); await pg.wait_for_timeout(1500)
    async def photo(img):
      await pg.evaluate("()=>{ window.__t.showView('add'); const p=document.querySelector('button.am[data-panel=\"photo\"]'); if(p) p.click(); document.querySelectorAll('#ocrQueue .oq-x').forEach(x=>x.click()); const c=document.querySelector('#oqClear'); if(c) c.click(); }")
      await pg.wait_for_timeout(300); await pg.set_input_files("#ocrFile", os.path.join(IMG,img))
      G="()=>({chips:[...document.querySelectorAll('#oChips [data-ow]')].map(b=>b.textContent.trim()), pairs:[...document.querySelectorAll('#ocrPairs [data-pr]')].map(b=>b.textContent.trim()), q:(document.querySelector('#ocrQueue')||{}).innerText||''})"
      for _ in range(150):
        await pg.wait_for_timeout(1000); r=await pg.evaluate(G)
        if "ぜんぶ読み取りました" in r["q"] and (r["chips"] or r["pairs"]): await pg.wait_for_timeout(1500); return await pg.evaluate(G)
      return await pg.evaluate(G)
    if os.environ.get("JDBG"):
      for im in ["j3_jp_first.png","j2_kyokasho.png"]:
        await photo(im); print(im, repr(await pg.evaluate("()=>document.querySelector('#ocrText').value")))
    r=await photo("j1_tango.png")
    ok("J2 사진: 일본어 뜻 단어장 → 쌍 6개 이상(enseñar ñ 포함)", len(r["pairs"])>=6 and any("enseñar" in p for p in r["pairs"]) and not any("nel" in c.lower() for c in r["chips"]), r)
    r=await photo("j3_jp_first.png")
    ok("J2 사진: 뜻이 먼저 오는 목록 → 쌍 4개 이상(書く는 엔진이 =< 로 읽음)", len(r["pairs"])>=4, r)
    r=await photo("j2_kyokasho.png")
    ok("J4 사진: 교과서 문장 단어 후보가 나옴", len(r["chips"])>=3, r)
    await pg.evaluate("()=>{ document.querySelectorAll('#oChips [data-ow]').forEach(b=>{ if(b.getAttribute('aria-pressed')!=='true') b.click(); }); }")
    added=await pg.evaluate("""async()=>{ const S=window.__t.S(); const n0=Object.keys(S.cards).length; const b=document.querySelector('#ocrAdd'); b.click(); for(let i=0;i<40 && Object.keys(S.cards).length===n0;i++) await new Promise(r=>setTimeout(r,250)); return Object.values(S.cards).map(c=>[c.word,c.example,c.exampleKo]); }""")
    ok("J4 저장한 단어의 예문 번역 = 사진 속 일본어 번역", any(e and "どこ" in (k or "") or ("山" in (k or "")) for w,e,k in added), added[:5])
    ok("페이지 오류 없음", not errs, errs[:3])
    await b.close()
  print(f"{sum(R)}/{len(R)}"); sys.exit(0 if all(R) else 1)
asyncio.run(main())

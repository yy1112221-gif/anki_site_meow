# 12-08 단어 광장(커뮤니티): 올리기·담기·이것도 정답·사진·반응·랭킹·프로필·보람 알림·14세 미만·서버 없음
# 서버는 진짜 SQL(community_setup.sql)을 로컬 Postgres에 깔고, 앱의 /rest/v1/rpc/com_* 요청을 anon 권한으로 그대로 실행함.
# Postgres(initdb·pg_ctl)가 없는 컴퓨터에서는 건너뜀(성공 처리).
import asyncio, json, re, os, shutil, subprocess, sys, glob, base64, struct, zlib
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(c); print(("✅" if c else "❌"), n, "" if c else i)
B="http://localhost:8765/index.html"
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PGB=next(iter(sorted(glob.glob("/usr/lib/postgresql/*/bin"))), "") or os.path.dirname(shutil.which("pg_ctl") or "")
if not (PGB and os.path.exists(os.path.join(PGB,"pg_ctl"))): print("⚠ Postgres 없음 — 광장 검사 건너뜀"); sys.exit(0)
D="/tmp/qa_compg"; PORT="5545"
def asuser(cmd):
  if os.geteuid()==0: return ["su","postgres","-c"," ".join(cmd)]
  return cmd
def psql(sql, role=True):
  r=subprocess.run(["psql","-h",D,"-p",PORT,"-U","postgres","-v","ON_ERROR_STOP=1","-q","-A","-t","-c",("set role anon; " if role else "")+sql],capture_output=True,text=True)
  if r.returncode: raise RuntimeError(r.stderr.strip()[:300])
  return r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
def pg_up():
  subprocess.run(asuser([os.path.join(PGB,"pg_ctl"),"-D",D+"/data","stop","-m","immediate"]),capture_output=True)
  shutil.rmtree(D,ignore_errors=True); os.makedirs(D)
  if os.geteuid()==0:
    subprocess.run(["id","postgres"],capture_output=True).returncode and subprocess.run(["useradd","-m","postgres"])
    shutil.chown(D,"postgres")
  subprocess.run(asuser([os.path.join(PGB,"initdb"),"-D",D+"/data","-A","trust","-U","postgres"]),capture_output=True,check=True)
  subprocess.run(asuser([os.path.join(PGB,"pg_ctl"),"-D",D+"/data","-l",D+"/log","-o",f"'-k {D} -p {PORT}'" if os.geteuid()==0 else f"-k {D} -p {PORT}","-w","start"]),capture_output=True,check=True)
  psql("create role anon; create role authenticated; create function public.fb_admin_ok(p_secret text) returns boolean language sql as $$ select p_secret = 's' $$;", role=False)
  r=subprocess.run(["psql","-h",D,"-p",PORT,"-U","postgres","-v","ON_ERROR_STOP=1","-q","-f",os.path.join(ROOT,"community_setup.sql")],capture_output=True,text=True)
  if r.returncode: raise RuntimeError(r.stderr[:500])
def lit(v):
  if v is None: return "null"
  if isinstance(v,bool): return "true" if v else "false"
  if isinstance(v,(int,float)): return str(v)
  if isinstance(v,list): return "'{"+",".join('"'+str(x).replace("\\","\\\\").replace('"','\\"')+'"' for x in v)+"}'"
  return "'"+str(v).replace("'","''")+"'"
DOWN=[False]
async def rpc(route):
  m=re.search(r"/rpc/(com_\w+)", route.request.url)
  if not m: return await route.abort()
  if DOWN[0]: return await route.fulfill(status=404, body="")
  fn=m.group(1); a=json.loads(route.request.post_data or "{}")
  if os.environ.get("QA_DBG"): print("RPC", fn, {k:(v if len(str(v))<60 else "…") for k,v in a.items()})
  try: out=psql(f"select to_json(public.{fn}({', '.join(f'{k} => {lit(v)}' for k,v in a.items())}))")
  except Exception as e: print("RPC 오류", fn, e); return await route.fulfill(status=400, body=str(e))
  await route.fulfill(status=200, content_type="application/json", body=out or "null")
def png(w=900,h=600):
  raw=b"".join(b"\x00"+bytes([(x*7)%256,(y*5)%256,120]*1)*1 for y in range(h) for x in range(1)) # 한 줄 = 1px 폭 → 아래에서 늘림
  rows=b"".join(b"\x00"+b"".join(bytes([(x*3+y)%256,(y*2)%256,(x+y*3)%256]) for x in range(w)) for y in range(h))
  ck=lambda t,d: struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
  return b"\x89PNG\r\n\x1a\n"+ck(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+ck(b"IDAT",zlib.compress(rows,9))+ck(b"IEND",b"")
KA="a"*36; KB="b"*36
ANSWER="""(good)=>{ const t=window.__t, s=t.getSES(), it=s.queue[0], c=t.S().cards[it.id];
  const pk=[...document.querySelectorAll('#sessionBox .pk-b')];
  if(pk.length){ let b=pk.find(x=>[c.meaning,c.word].includes(x.textContent.trim())); if(!good) b=pk.find(x=>x!==b); if(!b) b=pk[0]; b.click(); return {mode:it.mode}; }
  const i=document.querySelector('#ans'); if(!i){ const g=document.querySelector('#sessionBox .opt, #sessionBox [data-i]'); if(g) g.click(); return {skip:it.mode}; }
  i.value = good ? (it.mode==='recall' ? c.word : c.meaning) : 'zzzz'; document.querySelector('#chk').click(); return {mode:it.mode}; }"""
def meta(key, nick, ui="ko", lang="ja", by=1998):
  return {"setup":1,"tutAsked":1,"loginAsked":1,"days":{},"settings":{"ui":ui,"lang":lang,"homePet":False},"stepv":1,"by":by,"nick":{"name":nick,"key":key,"srv":1}}
CARD={"id":"c1","lang":"ja","word":"それは草","meaning":"그거 개웃기다","example":"それは草。","exampleKo":"그거 개웃기다ㅋㅋ","form":"","deck":"default","level":0,"due":None,"isNew":True,"lapses":0,"reps":0,"created":1,"log":[]}
async def seed(pg, m, cards=None):
  await pg.goto(B); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps({"cards":cards or {},"meta":m}))
  await pg.goto(B); await pg.wait_for_timeout(1500)
async def toast(pg): return await pg.evaluate("()=>document.querySelector('#toast').textContent")
async def main():
  pg_up(); f=os.path.join(D,"big.png"); open(f,"wb").write(png())
  async with async_playwright() as pw:
    b=await pw.chromium.launch()
    for vw,vh in [(360,640),(390,844)]:
      psql("truncate com_post, com_take, com_vote, com_badge, com_profile, com_img restart identity cascade;", role=False)
      ctx=await b.new_context(viewport={"width":vw,"height":vh}, locale="ko-KR"); pg=await ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
      await ctx.route(re.compile(r"supabase\.co"), rpc)
      await ctx.route(re.compile(r"(mymemory|tatoeba|wiktionary|tosspayments|googleapis|workers\.dev)"), lambda r: r.abort())
      # ── 14세 미만: 광장 버튼 없음
      await seed(pg, meta(KA,"아키",by=2015))
      ok(f"{vw} 14세 미만 광장 숨김", await pg.evaluate("()=>document.querySelector('#snCom').classList.contains('hidden') && !window.__t.COM.COM_OK()"))
      # ── A: 단어 올리기(이것도 정답 + 사진)
      await seed(pg, meta(KA,"아키"), {"c1":CARD})
      ok(f"{vw} 광장 버튼 보임(라벨 광장)", await pg.evaluate("()=>{const b=document.querySelector('#snCom');return !b.classList.contains('hidden')&&b.textContent.includes('광장')}"))
      await pg.evaluate("()=>window.__t.COM.openEdit('c1')"); await pg.wait_for_timeout(200)
      await pg.click("#eCom"); await pg.wait_for_timeout(200)
      ok(f"{vw} 올리기 창 미리 채움", await pg.input_value("#cmW")=="それは草" and await pg.input_value("#cmM")=="그거 개웃기다")
      await pg.fill("#cmA","くさ, 草"); await pg.set_input_files("#cmF", f); await pg.wait_for_timeout(800)
      src=await pg.get_attribute("#cmP","src") or ""
      ok(f"{vw} 사진 줄임(190KB 이하 webp/jpeg)", bool(re.match(r"data:image/(webp|jpeg);base64,",src)) and len(src)<=190000, len(src))
      await pg.click("#cmGo"); await pg.wait_for_timeout(700)
      ok(f"{vw} 올렸어요 알림", "올렸어요" in await toast(pg), await toast(pg))
      c=await pg.evaluate("()=>window.__t.S().cards.c1")
      ok(f"{vw} 카드에 cm·cmo·alt", c.get("cm")==1 and c.get("cmo")==1 and c.get("alt")==["くさ","草"], c)
      ok(f"{vw} 서버 글·사진 저장", psql("select count(*) from com_post p join com_img i on i.post_id=p.id where p.word='それは草' and p.alts='{くさ,草}'", role=False)=="1")
      # 같은 단어 다시 → 이미 올림
      await pg.evaluate("()=>window.__t.COM.comShareSheet('c1')"); await pg.wait_for_timeout(200); await pg.click("#cmGo"); await pg.wait_for_timeout(600)
      ok(f"{vw} 같은 단어 두 번 → 이미 올린 단어", "이미 올린" in await toast(pg))
      await pg.evaluate("()=>window.__t.COM.openEdit('c1')"); await pg.wait_for_timeout(200)
      ok(f"{vw} 올린 단어 수정 창 표시", "광장에 올린 단어" in await pg.evaluate("()=>document.querySelector('#eCom').textContent"))
      await pg.evaluate("()=>window.__t.closePop&&window.__t.closePop()") if False else None
      # ── B: 광장에서 보고 담기
      await seed(pg, meta(KB,"보리"))
      await pg.evaluate("()=>window.__t.COM.comOpen('new')"); await pg.wait_for_timeout(1000)
      txt=await pg.evaluate("()=>document.querySelector('#comList').textContent")
      ok(f"{vw} 새로 올라옴에 단어·닉네임", "それは草" in txt and "아키" in txt, txt[:200])
      ok(f"{vw} 핵심 문구(우리나라 유행어)", "유행어" in await pg.evaluate("()=>document.querySelector('#comBody').textContent"))
      ok(f"{vw} 사진 불러옴", await pg.evaluate("()=>{const i=document.querySelector('.com-img');return !!i&&!i.hidden&&i.src.startsWith('data:image/')}"))
      sw=await pg.evaluate("()=>document.documentElement.scrollWidth"); ok(f"{vw} 광장 가로 넘침 없음", sw<=vw, sw)
      if vw==390: await pg.screenshot(path="/tmp/com_feed_390.png")
      nav=await pg.evaluate("()=>{const r=[...document.querySelectorAll('nav.subnav button')].filter(b=>b.offsetParent).map(b=>b.getBoundingClientRect());return Math.max(...r.map(x=>x.right))}")
      ok(f"{vw} 아래 메뉴 6칸 화면 안", nav<=vw-4, nav)
      await pg.click("[data-take]"); await pg.wait_for_timeout(900)
      ok(f"{vw} 담기 알림", "담았어요" in await toast(pg), await toast(pg))
      cb=await pg.evaluate("()=>Object.values(window.__t.S().cards).find(c=>c.word==='それは草')")
      ok(f"{vw} 담은 카드(뜻·예문·cm·alt·cimg)", cb and cb.get("meaning")=="그거 개웃기다" and cb.get("cm")==1 and cb.get("alt")==["くさ","草"] and cb.get("cimg")==1 and not cb.get("cmo"), cb)
      ok(f"{vw} 광장 단어장 생김", await pg.evaluate("c=>{const d=window.__t.S().meta.decks.find(z=>z.id===c.deck);return !!d&&d.com===1&&d.name.includes('광장')}", cb))
      ok(f"{vw} 이것도 정답: くさ 정답", await pg.evaluate("id=>window.__t.COM.ansOk(window.__t.S().cards[id],'くさ',window.__t.S().cards[id].word)==='ok'", cb["id"]))
      ok(f"{vw} 엉뚱한 답은 오답", await pg.evaluate("id=>window.__t.COM.ansOk(window.__t.S().cards[id],'はな',window.__t.S().cards[id].word)==='no'", cb["id"]))
      ok(f"{vw} 서버 담기 수 1", psql("select n_take from com_post where id=1", role=False)=="1")
      # 반응: 풀기 전엔 안내, 푼 뒤 좋아요
      await pg.evaluate("id=>window.__t.COM.openEdit(id)", cb["id"]); await pg.wait_for_timeout(200)
      ok(f"{vw} 풀기 전 반응 안내", "풀어 본 뒤" in await pg.evaluate("()=>document.querySelector('#eComV').textContent"))
      await pg.evaluate("id=>{const c=window.__t.S().cards[id];c.reps=1;window.__t.COM.openEdit(id)}", cb["id"]); await pg.wait_for_timeout(300)
      ok(f"{vw} 수정 창 사진", await pg.evaluate("()=>{const i=document.querySelector('#eComV img');return !!i&&!i.hidden}"))
      await pg.click("#eComV [data-cv=like]"); await pg.wait_for_timeout(600)
      ok(f"{vw} 좋아요 저장", psql("select n_like from com_post where id=1", role=False)=="1" and await pg.get_attribute("#eComV [data-cv=like]","aria-pressed")=="true")
      await pg.click("#eComV [data-cv=err]"); await pg.fill("#eComV .com-errbox input","예문 번역이 좀 이상해요"); await pg.click("#eComV .com-errbox button"); await pg.wait_for_timeout(600)
      ok(f"{vw} 틀렸어요 한 줄 저장", psql("select note from com_vote where kind='err'", role=False)=="예문 번역이 좀 이상해요")
      ok(f"{vw} 틀렸어요 고마워요 알림", "고마워요" in await toast(pg), await toast(pg))
      # 문제 화면: 광장에서 담은 단어를 풀면 정답 아래 반응 버튼·사진
      await pg.evaluate("() => { document.querySelectorAll('.sheet-bg,#riskPop,.sup-ov,#s7').forEach(e=>e.remove()); window.__t.showView('today'); window.__t.setSES(null); window.__t.startSession(); }"); await pg.wait_for_timeout(700)
      got=False
      for _ in range(4):
        cur=await pg.evaluate("()=>{const s=window.__t.getSES(); return s&&s.queue[0]?s.queue[0].id:''}")
        r=await pg.evaluate(ANSWER, True); await pg.wait_for_timeout(500)
        if cur==cb["id"] and await pg.evaluate("()=>!!document.querySelector('#fb .com-after .com-vote [data-cv=like][aria-pressed]')"): got=True; break
        await pg.evaluate("()=>{const n=document.querySelector('#nx')||document.querySelector('#skipCopy')||document.querySelector('#mNo'); if(n) n.click();}"); await pg.wait_for_timeout(400)
      ok(f"{vw} 문제 화면 정답 뒤 반응 버튼", got)
      if vw==390 and got: await pg.evaluate("()=>document.querySelector('#fb .com-vote').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300); await pg.screenshot(path="/tmp/com_quiz_390.png") if vw==390 and got else None
      ok(f"{vw} 문제 화면 정답 뒤 사진", await pg.evaluate("()=>{const i=document.querySelector('#fb .com-after img');return !!i&&!i.hidden}"))
      await pg.evaluate("()=>window.__t.setSES(null)")
      # ── 랭킹: 아키 4점(담기 1 + 좋아요 3)
      await pg.keyboard.press("Escape")
      await pg.evaluate("()=>window.__t.COM.comOpen('rank')"); await pg.wait_for_timeout(1000)
      rk=await pg.evaluate("()=>document.querySelector('#comRk').textContent")
      ok(f"{vw} 랭킹 1위 아키 4점", "아키" in rk and "4점" in rk, rk[:200])
      if vw==390: await pg.screenshot(path="/tmp/com_rank_390.png")
      for per in ["q","y","all"]:
        await pg.click(f"[data-per={per}]"); await pg.wait_for_timeout(700)
        ok(f"{vw} 랭킹 {per}", "아키" in await pg.evaluate("()=>document.querySelector('#comRk').textContent"))
      await pg.click(".com-rrow"); await pg.wait_for_timeout(800)
      pt=await pg.evaluate("()=>(document.querySelector('#comPS')||{}).textContent||''")
      ok(f"{vw} 랭킹에서 프로필 보기(GOAT 배지)", "아키" in pt and "GOAT" in pt, pt[:200])
      ok(f"{vw} 에러 없음(B)", not errs, errs)
      # ── A: 내 프로필 꾸미기 + 보람 알림
      await seed(pg, meta(KA,"아키"), {"c1":dict(CARD, cm=1, cmo=1)})
      await pg.evaluate("()=>{window.__t.S().meta.com={take:0,like:0,at:0}}"); await pg.evaluate("()=>window.__t.COM.comBoot()"); await pg.wait_for_timeout(800)
      ok(f"{vw} 보람 알림(1명 새로 담음·좋아요)", "1명이 새로 담아" in await toast(pg) and "좋아요" in await toast(pg), await toast(pg))
      await pg.evaluate("()=>window.__t.COM.comOpen('me')"); await pg.wait_for_timeout(1200)
      me=await pg.evaluate("()=>document.querySelector('#comBody').textContent")
      ok(f"{vw} 내 프로필: 배우는 사람 수·내 글·내리기", "1명이 배우고" in me and "それは草" in me and "내리기" in me, me[:300])
      ok(f"{vw} 내 글 받은 지적 버튼", await pg.evaluate("()=>{const b=document.querySelector('[data-errs]');return !!b&&!b.hidden}"))
      await pg.evaluate("()=>document.querySelector('.com-edit').open=true")
      await pg.fill("#cpBio","일본 유행어는 나한테 물어봐"); await pg.select_option("#cpBadge","goat"); await pg.click("[data-pin]"); await pg.click("#cpSave"); await pg.wait_for_timeout(1200)
      ok(f"{vw} 프로필 저장(한마디·GOAT·자랑 단어)", psql("select bio||'|'||badge||'|'||array_length(pins,1) from com_profile where nick='아키'", role=False)=="일본 유행어는 나한테 물어봐|goat|1")
      me=await pg.evaluate("()=>document.querySelector('#comBody').textContent")
      ok(f"{vw} 저장 뒤 화면에 한마디·자랑 단어", "나한테 물어봐" in me and "자랑 단어" in me)
      sw=await pg.evaluate("()=>document.documentElement.scrollWidth"); ok(f"{vw} 프로필 가로 넘침 없음", sw<=vw, sw)
      if vw==390: await pg.screenshot(path="/tmp/com_profile_390.png", full_page=False)
      # 내리기
      await pg.evaluate("()=>{window.confirm=()=>true}"); await pg.click("[data-rm]"); await pg.wait_for_timeout(900)
      ok(f"{vw} 내리기 → 서버 deleted·카드 cm 지움", psql("select status from com_post where id=1", role=False)=="deleted" and not await pg.evaluate("()=>window.__t.S().cards.c1.cm"))
      # 단어장 통째로 올리기
      cards={f"d{i}":dict(CARD,id=f"d{i}",word=f"単語{i}",meaning=f"뜻{i}",deck="dx") for i in range(3)}
      m=meta(KA,"아키"); m["decks"]=[{"id":"default","name":"기본","on":True},{"id":"dx","name":"유행어","on":True}]
      await seed(pg, m, cards); await pg.evaluate("()=>window.__t.COM.deckSheet('dx')"); await pg.wait_for_timeout(200)
      await pg.click("#wbCom"); await pg.wait_for_timeout(2500)
      ok(f"{vw} 단어장 통째로 3개 올림", "3개를 올렸어요" in await toast(pg) and psql("select count(*) from com_post where word like '単語%'", role=False)=="3", await toast(pg))
      # 영어 화면 라벨
      await seed(pg, meta(KB,"Bory",ui="en",lang="ko")); await pg.evaluate("()=>window.__t.COM.comOpen('new')"); await pg.wait_for_timeout(800)
      ok(f"{vw} 영어 화면 라벨", await pg.evaluate("()=>document.querySelector('#snCom').textContent.includes('Plaza') && document.querySelector('#comView').textContent.includes('Word Plaza')"))
      ok(f"{vw} 영어 화면에 한국어 안 섞임", not re.search(r"[가-힣]", await pg.evaluate("()=>document.querySelector('#comView').textContent")))
      # 일본어 화면
      await seed(pg, meta(KB,"ボリ",ui="ja",lang="ko")); await pg.evaluate("()=>window.__t.COM.comOpen('rank')"); await pg.wait_for_timeout(800)
      ok(f"{vw} 일본어 화면 라벨", await pg.evaluate("()=>document.querySelector('#snCom').textContent.includes('広場') && document.querySelector('#comView').textContent.includes('ランキング')"))
      # 서버 없음(SQL 실행 전)
      DOWN[0]=True; await pg.evaluate("()=>window.__t.COM.comOpen('new')"); await pg.wait_for_timeout(800)
      ok(f"{vw} 서버 없음 → 준비 중 안내", "準備中" in await pg.evaluate("()=>document.querySelector('#comBody').textContent")); DOWN[0]=False
      # 데이터 보존: 저장 키 그대로
      ok(f"{vw} 저장 키 focus-vocab-v1 유지", await pg.evaluate("()=>!!localStorage.getItem('focus-vocab-v1')"))
      ok(f"{vw} 에러 없음", not errs, errs)
      await ctx.close()
    await b.close()
  subprocess.run(asuser([os.path.join(PGB,"pg_ctl"),"-D",D+"/data","stop","-m","fast"]),capture_output=True)
  print(f"\n{sum(R)}/{len(R)}"); sys.exit(0 if all(R) else 1)
asyncio.run(main())

# 냥이 방 홈 「실제 폰」 검사 (12-05 사용자 지적: 실제 iPhone 브라우저에서 글자 배치가 깨짐 — 예전 검사는 주소창 없는 390×844·360×640, 알림 카드 꺼짐, 간식 0개라 못 잡음)
# 주소창·아래 바가 있는 짧은 화면 + 홈 화면 추가 알림 + 공지 말풍선 + 동사/글자 카드 + 출석 칩 + 간식 수 배지를 전부 켠 상태로,
# 다크·라이트 × ko·ja에서 ① 글자 잘림 ② 물건·글자끼리 겹침 ③ 다른 것에 가려짐 ④ 말풍선 한두 글자만 다음 줄 ⑤ 벽 가운데 큰 빈칸 ⑥ 🔥 연속 학습 상세를 잡는다
import asyncio, json, re, pathlib, sys, datetime
from playwright.async_api import async_playwright
SRC = pathlib.Path(__file__).with_name("t_dark.py").read_text(encoding="utf-8")
exec(re.search(r'(def ds\(d\).*?)\nCLEAN', SRC, re.S).group(1))
R = []
def ok(n, c, i=""): R.append(bool(c)); print(("✅" if c else "❌"), n, "" if c else i)
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/131.0.0.0 Mobile/15E148 Safari/604.1"
# 보이는 영역(주소창·아래 바 뺀 크기): iPhone 15 크롬, iPhone 15 사파리, iPhone SE 사파리, 작은 안드로이드, 큰 안드로이드, 홈 화면 앱(전체 화면) 둘
SIZES = [(393, 662), (390, 664), (375, 553), (360, 560), (412, 760), (390, 844), (430, 932)]
CL = "()=>{document.querySelectorAll('.sheet-bg,#riskPop,.rp-card,.toast,#prPop,.santa-pop').forEach(e=>e.remove()); const p=document.querySelector('#pet'); if(p&&!p.classList.contains('hidden')) document.querySelector('#petClose').click();}"
CHECK = r"""()=>{ const rm=document.querySelector('#sessionStart .rm'); if(!rm) return ['방 없음']; const out=[], vis=e=>{ if(!e) return false; const r=e.getBoundingClientRect(), c=getComputedStyle(e); return r.width>1&&r.height>1&&c.visibility!=='hidden'&&c.display!=='none'; };
  const q=s=>[...rm.querySelectorAll(s)].filter(vis), nm=e=>(e.className&&e.className.baseVal!==undefined?e.className.baseVal:e.className||e.tagName).toString().split(' ').slice(0,2).join('.')+'「'+(e.textContent||'').trim().slice(0,10)+'」';
  // ① 글자 잘림: 글자를 담은 칸의 내용이 칸보다 크면 안 됨 (말줄임 포함)
  q('.rm-tag,.rm-pill,.rm-news > *,.rm-news .a2hs-tx,.rm-news .a2hs-tx *,.rm-news .hnote,.att-bar,.att-bar .att-t,.att-bar .att-n,.rm-say .bubble,.rm-toys .s7c,.rm-toys .s7c-tx b,.rm-toys .btn,.rm-go,.rm-re,.rm-logo').forEach(e=>{ const tail=e.classList.contains('bubble')?12:1; /* 말풍선 꼬리(::after)만큼은 봐 줌 */ if(e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+tail) out.push('잘림 '+nm(e)+` ${e.scrollWidth}×${e.scrollHeight} > ${e.clientWidth}×${e.clientHeight}`); });
  // ② 화면 밖
  const SOL=['.rm-hud','.rm-news','.rm-shelf > svg','.rm-shelf .rm-tag','.rm-win > svg','.rm-win .rm-tag','.rm-cal > svg','.rm-cal .att-bar','.rm-frame','.rm-say .bubble','.rm-cat .rm-tag','.rm-bowl > svg','.rm-bowl .rm-tag','.rm-toys','.rm-dock','.rm-re'];
  const B=[]; SOL.forEach(s=>q(s).forEach(e=>B.push([s,e.getBoundingClientRect()])));
  const cat=q('.rm-catimg')[0]; if(cat){ const r=cat.getBoundingClientRect(), ix=r.width*.16, iy=r.height*.14; B.push(['냥이',{left:r.left+ix,right:r.right-ix,top:r.top+iy,bottom:r.bottom-iy*.3}]); }
  B.forEach(([s,r])=>{ if(r.left<-1||r.right>innerWidth+1||r.top<-1||r.bottom>innerHeight+1) out.push('화면 밖 '+s); });
  // ③ 겹침 (냥이 발치 이름표는 냥이·방석 위에 얹는 것이라 그 쌍만 제외)
  const pass=(a,b)=>[a,b].includes('냥이')&&[a,b].includes('.rm-cat .rm-tag');
  for(let i=0;i<B.length;i++) for(let j=i+1;j<B.length;j++){ const [sa,a]=B[i],[sb,c]=B[j]; if(pass(sa,sb)) continue; if(a.left<c.right-2&&c.left<a.right-2&&a.top<c.bottom-2&&c.top<a.bottom-2) out.push('겹침 '+sa+' × '+sb); }
  // ④ 가려짐: 글자 칸 가운데를 눌렀을 때 그 칸(안쪽·바깥쪽)이 맨 위여야 함
  q('.rm-tag,.rm-pill,.att-bar,.rm-say .bubble,.rm-news .a2hs-tx b,.rm-news .btn,.rm-toys .btn,.rm-go,.rm-sq').forEach(e=>{ const r=e.getBoundingClientRect(); [[.5,.5],[.15,.5],[.85,.5]].forEach(([fx,fy])=>{ const t=document.elementFromPoint(r.left+r.width*fx,r.top+r.height*fy); if(t&&!(e===t||e.contains(t)||t.contains(e))) out.push('가려짐 '+nm(e)+' ← '+nm(t)); }); });
  // ⑤ 말풍선: 마지막 줄에 한두 글자만 떨어지면 안 됨
  const bub=q('.rm-say .bubble')[0]; if(bub&&bub.textContent.trim()){ const rg=document.createRange(); rg.selectNodeContents(bub); const L={}; [...rg.getClientRects()].forEach(r=>{ const k=Math.round(r.top/4); L[k]=L[k]||[1e9,-1e9]; L[k][0]=Math.min(L[k][0],r.left); L[k][1]=Math.max(L[k][1],r.right); });
    const W=Object.keys(L).map(Number).sort((a,b)=>a-b).map(k=>L[k][1]-L[k][0]); if(W.length>1&&W[W.length-1]<W[0]*.3) out.push('말풍선 마지막 줄에 글자 조금만 떨어짐 '+W.map(Math.round).join('/')); if(W.length>2) out.push('말풍선 3줄 이상'); }
  // ⑥ 벽 가운데 큰 빈칸: 벽 물건 맨 아래 ~ 말풍선 위
  const wb=Math.max(0,...B.filter(([s])=>/shelf|win|cal|frame/.test(s)).map(([s,r])=>r.bottom)), bt=bub?bub.getBoundingClientRect().top:0; if(bub&&bt-wb>innerHeight*.11) out.push(`벽 아래 빈칸 ${Math.round(bt-wb)}px`);
  if(document.scrollingElement.scrollHeight>innerHeight+2) out.push('스크롤 생김');
  return out; }"""
async def main():
  async with async_playwright() as pw:
    b = await pw.chromium.launch(); errs = []
    for m in ["dark", "light"]:
      for ui, lang in [("ko", "es"), ("ja", "ko")]:
        for W, H in SIZES:
          ctx = await b.new_context(viewport={"width": W, "height": H}, color_scheme=m, is_mobile=True, has_touch=True, locale="ko-KR", user_agent=UA, timezone_id="Asia/Seoul"); pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
          s = state(ui, lang); s["meta"]["days"] = {ds(i): True for i in range(1, 3)}; s["meta"]["pet"] = {"inv": {"kari": 21, "nibo": 4}}; s["meta"]["riskSnooze"] = 4102444800000
          await pg.goto("http://localhost:8765/index.html"); await pg.evaluate("s=>localStorage.setItem('focus-vocab-v1', s)", json.dumps(s)); await pg.reload(); await pg.wait_for_timeout(1700); await pg.evaluate(CL); await pg.wait_for_timeout(350)
          k = f"[{m} {ui} {W}×{H}]"
          on = await pg.evaluate("()=>({a2:!!document.querySelector('.rm-news #a2hsBar'), toy:!!document.querySelector('.rm-toys .s7c'), att:!!document.querySelector('.rm-cal .att-bar'), n:!!document.querySelector('.rm-cat .rm-tag em')})")
          ok(f"{k} 알림 카드·놀이 카드·출석 칩·간식 수가 다 켜진 상태", all(on.values()), on)
          # 공지 말풍선: 가장 긴 문구(수능 공지)와 평소 문구 둘 다
          for nm0, line in [("공지", {"ko": "🎓 수능 끝! 수험생은 여행 단어 + 합격 머리띠가 공짜다냥", "ja": "🎓 受験おつかれ！受験生には旅行単語＋合格ハチマキ（無料）ニャ"}[ui]), ("평소", None)]:
            if line: await pg.evaluate("t=>{document.querySelector('.rm-say .bubble').textContent=t}", line)
            else: await pg.evaluate("()=>window.__t.renderStart&&window.__t.renderStart()"); await pg.wait_for_timeout(250); await pg.evaluate(CL)
            await pg.wait_for_timeout(150); await pg.evaluate(CL); bad = await pg.evaluate(CHECK)
            ok(f"{k} {nm0} 말풍선: 잘림·겹침·가려짐·빈칸 없음", not bad, bad)
          # 안내 줄(hnote)이 알림 자리에 올 때
          await pg.evaluate("()=>{ const n=document.querySelector('.rm-news'); n.innerHTML='<div class=\"hnotes\"><p class=\"hnote\">📦 '+(window.__t.S().meta.settings.ui==='ja'?'今日は多いので 30問だけ出すニャ。残りは明日に回すよ':'오늘은 많아서 30문제만 낸다냥. 나머지는 내일로 넘길게')+'</p></div>'; window.dispatchEvent(new Event('resize')); }"); await pg.wait_for_timeout(200); await pg.evaluate(CL)
          bad = await pg.evaluate(CHECK); ok(f"{k} 안내 줄일 때도 이상 없음", not bad, bad)
          if (W, H) in [(393, 662), (360, 560)]:
            await pg.evaluate("()=>window.__t.renderStart()"); await pg.wait_for_timeout(250); await pg.evaluate(CL); await pg.click(".rm-pill[data-rmk=streak]"); await pg.wait_for_timeout(450)
            v = await pg.evaluate("""()=>{ const s=document.querySelector('.sheet-bg .sk-sheet'); if(!s) return {open:false}; const r=s.closest('.sheet').getBoundingClientRect(), cl=[];
              s.querySelectorAll('h2,.sk-big,.sk-big *,.sk-cal *,.sk-row,.sk-row *,.btn').forEach(e=>{ if(e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline') cl.push((e.className||e.tagName)+':'+e.textContent.trim().slice(0,12)); });
              return {open:true, days:s.querySelectorAll('.sk-cal .sk-d').length, paw:s.querySelectorAll('.sk-cal .sk-d.on').length, rows:s.querySelectorAll('.sk-row').length, fit:r.top>=-1&&r.bottom<=innerHeight+1&&r.left>=-1&&r.right<=innerWidth+1, cl}; }""")
            ok(f"{k} 🔥 → 연속 학습 상세(달력 28칸 이상·공부한 날 발자국 2·보상 줄) 화면 안·잘림 없음", v.get("open") and v["days"] >= 28 and v["paw"] == 2 and v["rows"] >= 2 and v["fit"] and not v["cl"], v)
            if ui != "en":
              await pg.click(".sk-sheet [data-att]"); await pg.wait_for_timeout(350)
              ok(f"{k} 상세에서 출석 보상 전체 보기", await pg.evaluate("()=>!!document.querySelector('.sheet-bg .att-sheet .att-grid')"))
          await ctx.close()
    ok("페이지 오류 없음", not errs, errs[:3])
    await b.close()
  print("결과:", "통과" if all(R) else "실패"); sys.exit(0 if all(R) else 1)
asyncio.run(main())

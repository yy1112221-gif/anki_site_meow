# R-1129-루프-뜻채점 (검수단 R1-9-1·R1-15-1·R1-43-2): 뜻 맞히기 meaningMatch — 조각·꼬리 입력은 오답, 한국어 존댓말·반말 어미 변형은 정답
import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(c); print(("✅" if c else "❌"), n, "" if c else i)
NO=[("시다","드시다"),("시다","하시다"),("시다","주시다"),("쌓","쌓이다"),("지평","지평선"),("컴퓨","컴퓨터"),("하다","공부하다"),("한","피곤한, 지친"),("이","이상하다"),
    ("름답다","아름답다"),("해요","축하해요"),("합니다","실례합니다"),("드","드시다"),("평선","지평선"),("레스토","레스토랑"),("남자아","남자아이"),("엘리베이","엘리베이터"),("수께끼","수수께끼"),("지난주","지지난주")]
YES=[("드시다","드시다"),("하시다","하시다"),("쌓이다","쌓이다"),("지평선","지평선"),("컴퓨터","컴퓨터"),("공부","공부하다"),("피곤","피곤하다"),("선생","선생님"),
     ("축하합니다","축하해요"),("축하해요","축하해요"),("축하하세요","축하해요"),("축하","축하해요"),("실례해요","실례합니다"),("실례합니다","실례합니다"),("실례","실례합니다"),
     ("감사해요","감사합니다"),("학생입니다","학생이에요"),("아름답다","아름답다"),("아름답","아름답다"),("어느 쪽","어느 쪽"),("저녁","저녁, 밤"),("늦다","늦다, 느리다"),
     ("피곤하게","피곤하게 하다"),("식사","먹다 / 식사하다"),("勉強","勉強する"),("やさしい","やさしい、親切な"),("고양이","고양이 (동물)"),("엘리베이타","엘리베이터"),("바꾸다","바꾸다 (convertirse ~이 되다)")]
JS="""async()=>{ const out={old:0,new:0,ex:[]}; const files=['ja-n5','ja-n4','ja-n3','ja-n2','ja-n1','es-a1','es-a2','es-b1','es-b2','es-c1','en-beg','en-mid','en-adv'];
  for(const f of files){ let j; try{ j=await (await fetch('presets/'+f+'.json')).json(); }catch(e){ continue; }
    for(const e of (j.items||[])){ const mk=[e[1],e[2],e[3]].find(v=>typeof v==='string'&&/[가-힣]/.test(v)); if(!mk) continue;
      const pieces=mk.replace(/[(（][^)）]*[)）]/g,',').split(/[,，、;；\\/・·]/).map(s=>s.trim()).filter(Boolean);
      const whole=new Set(pieces.flatMap(p=>[p.replace(/\\s+/g,''),...p.split(/\\s+/)]).flatMap(w=>[w,w.replace(/(하다|되다|하기|한|하는|이다|다|함|히|하게|스럽다|롭다|해|해요|합니다|하세요|된|되는|적인|적)$/,'')]));
      for(const p of pieces){ if(/\\s/.test(p)||!/^[가-힣]{3,}$/.test(p)) continue;
        const frs=[p.slice(1)]; if(!/(님|들|씨|교|분|다|히|적)$/.test(p)) frs.push(p.slice(0,-1));
        for(const fr of frs){ if(whole.has(fr)||[...whole].some(w=>w.length>=2&&fr.includes(w))) continue; if(window.__t.meaningMatch(fr,mk)){ out.new++; if(out.ex.length<8) out.ex.push(fr+'←'+mk); } } } } }
  return out; }"""
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.goto("http://localhost:8765/index.html"); await pg.wait_for_timeout(1200)
    r=await pg.evaluate("p=>p.map(([a,m])=>window.__t.meaningMatch(a,m))", NO)
    ok("조각·꼬리 입력은 오답 (%d쌍)"%len(NO), not any(r), [NO[i] for i,x in enumerate(r) if x])
    r=await pg.evaluate("p=>p.map(([a,m])=>window.__t.meaningMatch(a,m))", YES)
    ok("진짜 정답·어간·어미 변형은 정답 (%d쌍)"%len(YES), all(r), [YES[i] for i,x in enumerate(r) if not x])
    r=await pg.evaluate(JS)
    ok("단어장 전수: 앞·뒤 한 글자 뗀 조각이 정답인 카드 0", r["new"]==0, r)
    r=await pg.evaluate("()=>typeof window.__t.sameMeanSyn==='function'")
    ok("sameMeanSyn 그대로 있음", r)
    ok("오류 없음", not errs, errs[:3])
    await b.close()
asyncio.run(main()); import sys; sys.exit(0 if all(R) else 1)

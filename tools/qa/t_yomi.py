# 검수단 R1-18-2(겹읽기 家 いえ/うち·日本 にほん/にっぽん)·R1-42-3(가나 단어의 한자 표기 何しろ·喋る)·R1-18-3(「한자까지 정확히」에서 오쿠리가나 변이 気づく/気付く)
import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=""): R.append(c); print(("✅" if c else "❌"), n, "" if c else i)
CASES=[ # (strictKanji, word, reading, 입력, 기대)
 (False,"日本","にっぽん","にほん","ok"),(False,"日本","にっぽん","にっぽん","ok"),(False,"日本","にっぽん","日本","ok"),(False,"日本","にっぽん","にほ","no"),
 (False,"家","いえ","うち","ok"),(False,"家","いえ","いえ","ok"),(False,"家","いえ","や","no"),
 (False,"何","なん; なに","なに","ok"),(False,"何","なん; なに","なん","ok"),(False,"何","なん; なに","なにか","no"),
 (False,"寂しい","さびしい","さみしい","ok"),(False,"行く","いく","ゆく","ok"),(False,"行く","いく","行かう","no"),(False,"早急","さっきゅう","そうきゅう","ok"),
 (False,"なにしろ","","何しろ","ok"),(False,"なにしろ","","ナニシロ","ok"),(False,"なにしろ","","何","no"),
 (False,"しゃべる","","喋る","ok"),(False,"しゃべる","","話す","no"),(False,"こと","","事","ok"),(False,"ください","","下さい","ok"),(False,"いぬ","","犬","no"),
 (False,"気付く","きづく","気づく","ok"),(False,"気付く","きづく","きづく","ok"),
 (True,"気付く","きづく","気づく","ok"),(True,"気付く","きづく","気付く","ok"),(True,"気付く","きづく","きづく","no"),(True,"気付く","きづく","気着く","no"),(True,"気付く","きづく","気","no"),(True,"気付く","きづく","付く","no"),
 (True,"追い付く","おいつく","追いつく","ok"),(True,"申し込む","もうしこむ","申込む","ok"),(True,"表す","あらわす","表わす","ok"),(True,"受付","うけつけ","受け付け","ok"),
 (True,"日本","にっぽん","日本","ok"),(True,"日本","にっぽん","にほん","no"),(True,"下る","くだる","下がる","no"),(True,"行く","いく","ゆく","no"),
 (True,"遅い","おそい","遅い","ok"),(True,"遅い","おそい","おそい","no"),(False,"遅い","おそい","おそい","ok"),(False,"遅い","おそい","遅","no"),
]
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.route("**/*supabase*/**", lambda r: r.abort())
    await pg.goto("http://localhost:8765/index.html"); await pg.wait_for_timeout(1200)
    for st,w,rd,v,exp in CASES:
      r=await pg.evaluate("([st,w,rd,v])=>{const T=window.__t; T.S().meta.settings.strictKanji=st; const c={word:w,reading:rd,lang:'ja',meaning:'x'}; return T.ansOk(c,v,w)}",[st,w,rd,v])
      ok("%s%s ← %s → %s"%("[한자까지] " if st else "",w,v,exp), r==exp, r)
    r=await pg.evaluate("()=>{const T=window.__t; T.S().meta.settings.strictKanji=false; return [T.ansOk({word:'año',lang:'es',meaning:'해'},'ano','año'), T.ansOk({word:'café',lang:'es',meaning:'커피'},'cafe','café'), T.ansOk({word:'집',lang:'ko',meaning:'家'},'짐','집')]}")
    ok("다른 언어 회귀: es ñ 오답·악센트 관대·ko 오답", r==["no","accent","no"], r)
    r=await pg.evaluate("()=>{const T=window.__t; T.S().meta.settings.strictKanji=false; const c={word:'気付く',reading:'きづく',lang:'ja',meaning:'x',form:'気付いた',formR:'きづいた'}; return [T.ansOk(c,'気づいた','気付いた'), T.ansOk(c,'きづいた','気付いた'), T.ansOk(c,'気付いた','気付いた'), T.ansOk(c,'気がついた','気付いた')]}")
    ok("빈칸 활용형: 気づいた·きづいた 정답, 気がついた 오답", r==["ok","ok","ok","no"], r)
    r=await pg.evaluate("()=>[Object.keys(window.__t.JA_YOMI).length, Object.keys(window.__t.JA_KK).length]")
    ok("겹읽기 표 30개 이상·한자 표기 표 30개 이상", r[0]>=30 and r[1]>=30, r)
    s=await pg.evaluate("()=>JSON.stringify(Object.keys(JSON.parse(localStorage.getItem('focus-vocab-v1')||'{}')))")
    ok("오류 없음", not errs, errs[:3])
    await b.close()
asyncio.run(main()); import sys; sys.exit(0 if all(R) else 1)

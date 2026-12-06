# MEOWCA! 단어 줍기 (크롬 확장)

유튜브·기사·AI 대화 어디서든 단어를 드래그하면 도트 냥이가 달려오고, 누르면 뜻이 뜨고, 「묘카에 담기」를 누르면 냥이가 단어를 물고 가요. 묘카(meowca.app)를 열면 「냥이가 주워 온 단어」 창에서 단어장에 넣을 수 있어요.

## 설치 (스토어 등록 전, 내 크롬에 직접 올리기)
1. 크롬 주소창에 `chrome://extensions` 를 입력해요.
2. 오른쪽 위 「개발자 모드」를 켜요.
3. 「압축해제된 확장 프로그램을 로드합니다」를 누르고 `meowca-grab` 폴더를 골라요.
4. 이미 열려 있던 탭은 새로 고침해야 냥이가 나와요.

## 뜻 찾기 (세 겹)
1. 묘카 유행어 사전(`slang.json` — 저장소 `slang/*_core.json`에서 만든 사본). 草·エモい·tío처럼 번역기가 글자 그대로 옮기는 말.
2. 구글 번역 사전(품사별 뜻·원형·읽기·언어 자동 인식). 막히면 MyMemory.
3. AI(Claude) — 확장 설정에 Anthropic API 키를 넣었을 때만. 이 문장에서의 뜻, 자연스러운 문장 번역, 뉘앙스 한 줄. 키는 이 브라우저에만 저장되고 api.anthropic.com 으로만 보내요.

고른 글자와 그 문장은 뜻을 찾기 위해 위 번역 서비스로 보내져요. 주운 단어 목록은 브라우저 안(`chrome.storage.local`)에만 있고, 묘카 페이지가 받아 가면 지워져요. 서버·로그인은 없어요.

## 파일
- `manifest.json` MV3 · `shared.js` 문구·언어 짐작·큐 · `bg.js` 뜻 찾기·우클릭 메뉴·아이콘 숫자
- `content.js` 드래그 → 말풍선 · AI 화면의 「묘카 카드」 찾기 · `pet.js` 도트 냥이
- `bridge.js` meowca.app 페이지와 주고받기(`window.postMessage`: hello → pull → items → ack). 받는 쪽은 `index.html`의 `grabRecv`.
- `popup.html/js` 주운 단어 목록·설정

`slang.json`은 `slang/*_core.json`이 바뀌면 다시 만들어야 해요(README 아래 스크립트).

```bash
python3 - <<'PY'
import json
out={}
for l in ['ja','es','ko']:
    d=json.load(open(f'slang/{l}_core.json',encoding='utf-8'))
    out[l]=[{k:t[k] for k in ('t','ko','ja','en','ex','tr','reg') if k in t} for t in d['terms']]
json.dump(out,open('ext/meowca-grab/slang.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
PY
```

/* MEOWCA 단어 줍기 — 확장 프로그램 공통(말풍선·팝업·백그라운드·묘카 연결) */
const MG = (() => {
  const APP = "https://meowca.app/";
  const LANG_NAMES = {
    ko: { en: "영어", es: "스페인어", fr: "프랑스어", de: "독일어", it: "이탈리아어", pt: "포르투갈어", ja: "일본어", ko: "한국어" },
    ja: { en: "英語", es: "スペイン語", fr: "フランス語", de: "ドイツ語", it: "イタリア語", pt: "ポルトガル語", ja: "日本語", ko: "韓国語" },
    en: { en: "English", es: "Spanish", fr: "French", de: "German", it: "Italian", pt: "Portuguese", ja: "Japanese", ko: "Korean" }
  };
  const FLAGS = { en: "🇺🇸", es: "🇪🇸", fr: "🇫🇷", de: "🇩🇪", it: "🇮🇹", pt: "🇧🇷", ja: "🇯🇵", ko: "🇰🇷" };
  const LATIN = ["en", "es", "fr", "de", "it", "pt"];
  const T = {
    ko: {
      finding: "뜻을 찾고 있어요…", noMean: "뜻은 묘카에 넣을 때 다시 찾아볼게요.", grab: "🐾 묘카에 담기", saved: n => `냥이가 주웠어요! 오늘 ${n}개째예요.`,
      already: "이미 담아 둔 단어예요.", open: "묘카에서 단어장에 넣기", fromSentence: "이 문장도 예문으로 같이 담아요", waiting: n => `묘카에 넣기를 기다리는 단어가 ${n}개 있어요.`,
      empty: "아직 주운 단어가 없어요. 유튜브나 기사에서 단어를 드래그해 보세요.", same: "화면 언어와 같은 말이라 뜻을 찾지 않았어요.", lang: "언어", del: "빼기",
      setMean: "뜻을 볼 언어", setLatin: "알파벳 단어는 이 언어로 볼게요", setBtn: "드래그하면 냥이 버튼 띄우기", newbie: "묘카가 처음이에요? 단어를 담아 두면 냥이가 딱 필요한 만큼만 외우게 도와줘요.",
      aiFinding: "✨ AI가 이 문장에 맞는 뜻을 찾고 있어요…", aiTag: "✨ 이 문장에서의 뜻", slangTag: "🔥 묘카 유행어 사전", aiKey: "AI 키가 맞지 않아요. 확장 설정에서 키를 확인해 주세요.", aiErr: "AI 뜻은 지금 가져오지 못했어요. 사전 뜻으로 보여 드려요.",
      setKey: "AI 번역 키 (Anthropic API 키)", setKeyPh: "sk-ant-… 넣으면 AI 번역이 켜져요", setModel: "AI 모델", mOpus: "Opus 5.5 (가장 정확)", mHaiku: "Haiku 5.5 (빠르고 저렴)", aiUse: (n, i, o) => `AI로 찾은 단어 ${n}개 · 토큰 입력 ${i} / 출력 ${o}`, keyNote: "키는 이 브라우저에만 저장되고, Anthropic으로만 보내요.",
      base: b => `원형은 ${b}예요.`, baseBtn: "원형으로 바꾸기", speak: "발음 듣기", card: n => `묘카 카드 ${n}개! 눌러 주세요`, cardDone: n => `+${n} 🧺`, setAuto: "드래그하면 바로 뜻 보기", setPet: "도트 냥이가 페이지를 돌아다니기", pick: "담을 뜻은 눌러서 고를 수 있어요.", pos: { noun: "명", verb: "동", adjective: "형", adverb: "부", pronoun: "대", preposition: "전", conjunction: "접", interjection: "감", abbreviation: "약", phrase: "구" },
      menu: "묘카에 담기: “%s”", tooLong: "단어나 짧은 표현만 담을 수 있어요. 40자 안으로 골라 주세요.", today: n => `오늘 주운 단어 ${n}개`, total: n => `지금까지 ${n}개`, linked: "묘카와 연결됐어요. 묘카 설정에 맞춰 뜻을 보여 줄게요."
    },
    ja: {
      finding: "意味を探しています…", noMean: "意味はMEOWCAに入れるときにもう一度探します。", grab: "🐾 MEOWCAに入れる", saved: n => `ネコが拾いました！今日${n}個目です。`,
      already: "もう拾ってある単語です。", open: "MEOWCAで単語帳に入れる", fromSentence: "この文も例文として一緒に入れます", waiting: n => `MEOWCAに入れるのを待っている単語が${n}個あります。`,
      empty: "まだ拾った単語がありません。YouTubeや記事で単語をドラッグしてみてください。", same: "画面の言語と同じなので意味は探しませんでした。", lang: "言語", del: "外す",
      setMean: "意味を表示する言語", setLatin: "アルファベットの単語はこの言語として見ます", setBtn: "ドラッグしたらネコのボタンを出す", newbie: "MEOWCAは初めてですか？単語を入れておくと、ネコが必要な分だけ覚えるのを手伝います。",
      aiFinding: "✨ AIがこの文に合う意味を探しています…", aiTag: "✨ この文での意味", slangTag: "🔥 MEOWCA流行語辞典", aiKey: "AIキーが正しくありません。拡張機能の設定でキーを確認してください。", aiErr: "AIの意味は今取得できませんでした。辞書の意味を表示します。",
      setKey: "AI翻訳キー（Anthropic APIキー）", setKeyPh: "sk-ant-… を入れるとAI翻訳がオンになります", setModel: "AIモデル", mOpus: "Opus 5.5（いちばん正確）", mHaiku: "Haiku 5.5（速くて安い）", aiUse: (n, i, o) => `AIで調べた単語 ${n}個 · トークン 入力 ${i} / 出力 ${o}`, keyNote: "キーはこのブラウザにだけ保存され、Anthropicにだけ送られます。",
      base: b => `原形は ${b} です。`, baseBtn: "原形に変える", speak: "発音を聞く", card: n => `MEOWCAカード ${n}個！押してください`, cardDone: n => `+${n} 🧺`, setAuto: "ドラッグしたらすぐ意味を見る", setPet: "ドット絵のネコがページを歩き回る", pick: "入れる意味はタップして選べます。", pos: { noun: "名", verb: "動", adjective: "形", adverb: "副", pronoun: "代", preposition: "前", conjunction: "接", interjection: "感", abbreviation: "略", phrase: "句" },
      menu: "MEOWCAに入れる：「%s」", tooLong: "単語か短い表現だけ入れられます。40文字以内で選んでください。", today: n => `今日拾った単語 ${n}個`, total: n => `これまで ${n}個`, linked: "MEOWCAとつながりました。MEOWCAの設定に合わせて意味を表示します。"
    },
    en: {
      finding: "Looking up the meaning…", noMean: "I'll look up the meaning again when it goes into MEOWCA.", grab: "🐾 Save to MEOWCA", saved: n => `The cat picked it up! That's ${n} today.`,
      already: "You already saved this word.", open: "Put them in my MEOWCA word list", fromSentence: "The sentence is saved too, as an example", waiting: n => `${n} words are waiting to go into MEOWCA.`,
      empty: "No words yet. Try dragging over a word on YouTube or in an article.", same: "That's the same language as your screen, so I didn't look it up.", lang: "Language", del: "Remove",
      setMean: "Show meanings in", setLatin: "Treat Latin-alphabet words as", setBtn: "Show the cat button when I drag", newbie: "New to MEOWCA? Save words here and the cat helps you learn just the ones you need.",
      aiFinding: "✨ AI is finding the meaning in this sentence…", aiTag: "✨ Meaning in this sentence", slangTag: "🔥 MEOWCA slang dictionary", aiKey: "The AI key isn't valid. Check it in the extension settings.", aiErr: "Couldn't get the AI meaning right now. Showing the dictionary meaning.",
      setKey: "AI translation key (Anthropic API key)", setKeyPh: "Paste sk-ant-… to turn on AI translation", setModel: "AI model", mOpus: "Opus 5.5 (most accurate)", mHaiku: "Haiku 5.5 (fast and cheap)", aiUse: (n, i, o) => `${n} words looked up with AI · tokens in ${i} / out ${o}`, keyNote: "The key is stored only in this browser and sent only to Anthropic.",
      base: b => `The base form is ${b}.`, baseBtn: "Use the base form", speak: "Listen", card: n => `${n} MEOWCA card${n === 1 ? "" : "s"}! Tap me`, cardDone: n => `+${n} 🧺`, setAuto: "Show the meaning as soon as I drag", setPet: "Let the pixel cat walk around the page", pick: "Tap the meanings you want to save.", pos: { noun: "n.", verb: "v.", adjective: "adj.", adverb: "adv.", pronoun: "pron.", preposition: "prep.", conjunction: "conj.", interjection: "int.", abbreviation: "abbr.", phrase: "phr." },
      menu: "Save to MEOWCA: “%s”", tooLong: "Only words or short phrases can be saved. Pick 40 characters or fewer.", today: n => `${n} words today`, total: n => `${n} in total`, linked: "Connected to MEOWCA. Meanings follow your MEOWCA settings."
    }
  };
  const uiGuess = () => { const l = (navigator.language || "").toLowerCase(); return l.startsWith("ja") ? "ja" : l.startsWith("ko") ? "ko" : "en"; };
  const DEF = { ui: "", lang: "", latin: "", btn: true, auto: false, pet: true };
  const SPEECH = { en: "en-US", es: "es-ES", fr: "fr-FR", de: "de-DE", it: "it-IT", pt: "pt-BR", ja: "ja-JP", ko: "ko-KR" };
  async function cfg(){ const o = await chrome.storage.local.get(["cfg"]); const c = Object.assign({}, DEF, o.cfg || {}); if(!c.ui) c.ui = uiGuess(); if(!c.latin) c.latin = LATIN.includes(c.lang) ? c.lang : "en"; return c; }
  const tx = c => T[c.ui] || T.en;
  /* 고른 글자의 언어: 가나·한자 → 일본어, 한글 → 한국어, 알파벳 → 악센트로 짐작하고 아니면 설정한 언어 */
  function detect(s, c){
    if(/[぀-ヿ]/.test(s)) return "ja"; if(/[가-힯㄰-㆏]/.test(s)) return "ko"; if(/[一-鿿]/.test(s)) return "ja";
    if(/[ñ¿¡]/i.test(s)) return "es"; if(/[ãõ]/i.test(s)) return "pt"; if(/[ß]/.test(s) || (/[äöü]/i.test(s) && c.latin !== "es")) return "de"; if(/[èêçœâîû]/i.test(s) && !["it", "pt"].includes(c.latin)) return "fr";
    return c.latin || "en";
  }
  const today = () => { const d = new Date(); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };
  const key = w => String(w || "").trim().toLowerCase();
  /* 주운 단어 큐: [{id, w, l, m, ex, u, ti, t}] — 묘카가 받아 가면 지운다 */
  async function push(it){
    const o = await chrome.storage.local.get(["q", "day", "total"]); const q = o.q || [];
    if(q.some(z => key(z.w) === key(it.w) && z.l === it.l)) return { dup: true, n: (o.day && o.day.d === today() ? o.day.n : 0) };
    q.push(Object.assign({ id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), t: Date.now() }, it));
    const day = o.day && o.day.d === today() ? { d: o.day.d, n: o.day.n + 1 } : { d: today(), n: 1 };
    await chrome.storage.local.set({ q: q.slice(-300), day, total: (o.total || 0) + 1 }); return { dup: false, n: day.n };
  }
  /* AI가 써 준 「묘카 카드」: "MEOWCA 1 | ja>ko" 줄 뒤의 "단어 | 뜻 | 예문 | 번역" 줄들 */
  function parseCard(text){ const out = []; let l = "", to = ""; String(text || "").split(/\r?\n/).forEach(line => { line = line.trim(); const h = line.match(/^MEOWCA\s*1\s*\|\s*([a-z]{2})\s*>\s*([a-z]{2})\b/i);
    if(h){ l = h[1].toLowerCase(); to = h[2].toLowerCase(); return; } if(!l || !line || /^```/.test(line) || !FLAGS[l]) return; const f = line.split("|").map(v => v.trim()); if(!f[0] || f.length < 2 || f[0].length > 60) return;
    if(out.length < 60) out.push({ w: f[0], l, m: (f[1] || "").slice(0, 80), ex: (f[2] || "").slice(0, 220), x: (f[3] || "").slice(0, 220), to }); }); return out; }
  return { parseCard, SPEECH, APP, LANG_NAMES, FLAGS, LATIN, T, cfg, tx, detect, push, today, key };
})();

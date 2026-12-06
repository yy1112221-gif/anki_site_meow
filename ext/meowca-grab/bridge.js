/* 묘카(meowca.app) 페이지와 연결: 주운 단어를 페이지에 넘기고, 묘카 설정(화면 언어·배우는 언어)을 받아 둔다. 로그인·서버 없음 */
(() => {
  const post = o => window.postMessage(Object.assign({ src: "meowca-ext", v: 1 }, o), location.origin);
  const q = async () => (await chrome.storage.local.get(["q"])).q || [];
  const hello = async () => post({ type: "hello", n: (await q()).length });
  window.addEventListener("message", async e => {
    if(e.source !== window || e.origin !== location.origin) return; const d = e.data; if(!d || d.src !== "meowca-app") return;
    try{
      if(d.type === "ready"){
        const o = await chrome.storage.local.get(["cfg"]), c = Object.assign({}, o.cfg || {});
        if(/^(ko|ja|en)$/.test(d.ui || "")) c.ui = d.ui; if(/^[a-z]{2}$/.test(d.lang || "")){ c.lang = d.lang; if(MG.LATIN.includes(d.lang)) c.latin = d.lang; }
        if(JSON.stringify(c) !== JSON.stringify(o.cfg || {})) await chrome.storage.local.set({ cfg: c });
        hello();
      }
      if(d.type === "pull") post({ type: "items", items: await q() });
      if(d.type === "ack" && Array.isArray(d.ids)){ const ids = new Set(d.ids.map(String)); await chrome.storage.local.set({ q: (await q()).filter(z => !ids.has(z.id)) }); }
    }catch(_){}   // 확장을 새로 고친 뒤의 옛 탭 등
  });
  chrome.storage.onChanged.addListener((ch, a) => { if(a === "local" && ch.q) hello(); });
  hello();
})();

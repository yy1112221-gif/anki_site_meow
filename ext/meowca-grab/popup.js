/* 아이콘을 누르면: 주운 단어 목록 · 묘카에서 넣기 · 설정 */
const $ = s => document.querySelector(s);
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
async function draw(){
  const c = await MG.cfg(), x = MG.tx(c), o = await chrome.storage.local.get(["q", "day", "total"]), q = o.q || [];
  const dn = o.day && o.day.d === MG.today() ? o.day.n : 0;
  $("#hd").textContent = x.today(dn); $("#sub").textContent = x.total(o.total || 0) + (q.length ? " · " + x.waiting(q.length) : "");
  $("#list").innerHTML = q.length ? q.slice().reverse().map(z => `<div class="it"><b>${MG.FLAGS[z.l] || ""} ${esc(z.w)}</b><span>${esc(z.m || "")}</span><button type="button" data-id="${esc(z.id)}" title="${esc(x.del)}">✕</button></div>`).join("") : `<div class="empty">${esc(x.empty)}</div>`;
  $("#list").querySelectorAll("[data-id]").forEach(b => b.onclick = async () => { const cur = (await chrome.storage.local.get(["q"])).q || []; await chrome.storage.local.set({ q: cur.filter(z => z.id !== b.dataset.id) }); draw(); });
  $("#go").textContent = x.open; $("#go").style.display = q.length ? "" : "none";
  $("#lMean").textContent = x.setMean; $("#lLatin").textContent = x.setLatin; $("#lAuto").textContent = x.setAuto; $("#lPet").textContent = x.setPet; $("#cPet").checked = c.pet !== false; $("#lBtn").textContent = x.setBtn;
  $("#sMean").innerHTML = ["ko", "ja", "en"].map(k => `<option value="${k}"${k === c.ui ? " selected" : ""}>${MG.FLAGS[k]} ${esc(MG.LANG_NAMES[c.ui][k])}</option>`).join("");
  $("#sLatin").innerHTML = MG.LATIN.map(k => `<option value="${k}"${k === c.latin ? " selected" : ""}>${MG.FLAGS[k]} ${esc(MG.LANG_NAMES[c.ui][k])}</option>`).join("");
  $("#cAuto").checked = !!c.auto; $("#cBtn").checked = c.btn !== false;
  const sc = (await chrome.storage.local.get(["secret", "aiUse"])), se = sc.secret || {}, u = sc.aiUse;
  $("#lKey").textContent = x.setKey; $("#iKey").placeholder = x.setKeyPh; if(document.activeElement !== $("#iKey")) $("#iKey").value = se.key || "";
  $("#lModel").textContent = x.setModel; $("#sModel").innerHTML = [["claude-opus-5-5", x.mOpus], ["claude-haiku-5-5", x.mHaiku]].map(([v, l]) => `<option value="${v}"${v === (se.model || "claude-opus-5-5") ? " selected" : ""}>${esc(l)}</option>`).join("");
  $("#kn").textContent = x.keyNote + (u && u.n ? " " + x.aiUse(u.n, u.i, u.o) : "");
  $("#nb").innerHTML = `${esc(x.newbie)} <a href="${MG.APP}?utm_source=ext" target="_blank" rel="noopener">meowca.app</a>`;
}
const setCfg = async p => { const o = await chrome.storage.local.get(["cfg"]); await chrome.storage.local.set({ cfg: Object.assign({}, o.cfg || {}, p) }); draw(); };
$("#sMean").onchange = e => setCfg({ ui: e.target.value });
$("#sLatin").onchange = e => setCfg({ latin: e.target.value });
$("#cPet").onchange = e => setCfg({ pet: e.target.checked });
$("#cAuto").onchange = e => setCfg({ auto: e.target.checked });
$("#cBtn").onchange = e => setCfg({ btn: e.target.checked });
const setSecret = async p => { const o = await chrome.storage.local.get(["secret"]); await chrome.storage.local.set({ secret: Object.assign({}, o.secret || {}, p) }); };
$("#iKey").onchange = e => setSecret({ key: e.target.value.trim() });
$("#sModel").onchange = e => setSecret({ model: e.target.value });
$("#go").onclick = async () => { await chrome.runtime.sendMessage({ type: "mg-open" }); window.close(); };
draw();

// Global search over every table row. search.json: [areaId, areaTitle, sectionId, sectionTitle, row, cells, labels, note, instrs]
(() => {
  const q = document.getElementById("q"), box = document.getElementById("results");
  const btn = document.querySelector(".navbtn"), nav = document.getElementById("nav");
  btn?.addEventListener("click", () => {
    const open = nav.classList.toggle("open");
    btn.setAttribute("aria-expanded", open);
  });
  const tb = document.querySelector(".theme"), modes = ["auto", "light", "dark"], names = { auto: "Auto", light: "Light", dark: "Dark" };
  const show = m => { tb.querySelector(".tlabel").textContent = names[m]; tb.setAttribute("aria-label", `Theme: ${names[m]}. Change theme`); };
  let mode = document.documentElement.dataset.theme || "auto";
  show(mode);
  tb.addEventListener("click", () => {
    mode = modes[(modes.indexOf(mode) + 1) % 3];
    if (mode === "auto") { delete document.documentElement.dataset.theme; localStorage.removeItem("theme"); }
    else { document.documentElement.dataset.theme = mode; localStorage.setItem("theme", mode); }
    show(mode);
  });
  let rows = null, sel = -1;
  const load = () => rows ??= fetch("search.json").then(r => r.json()).then(d => d.map(r => ({
    r, hay: [r[1], r[3], ...r[5], r[7], ...r[8]].join(" ").toLowerCase(), instr: r[8].map(s => s.toLowerCase()),
  })));
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const hi = (s, terms) => {
    let out = esc(s);
    for (const t of terms) if (t.length > 1) out = out.replace(new RegExp(t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi"), m => `<mark>${m}</mark>`);
    return out;
  };
  async function run() {
    const v = q.value.trim().toLowerCase();
    if (!v) { box.hidden = true; return; }
    const terms = v.split(/\s+/);
    const data = await load();
    const hits = [];
    for (const d of data) {
      if (!terms.every(t => d.hay.includes(t))) continue;
      const score = (d.instr.includes(terms[0]) ? 0 : 1) + (d.r[5][0].toLowerCase().includes(terms[0]) ? 0 : 1);
      hits.push([score, d.r]);
    }
    hits.sort((a, b) => a[0] - b[0]);
    sel = -1;
    box.innerHTML = hits.length ? hits.slice(0, 60).map(([, r]) => {
      const cells = r[5].map((c, i) => c === "" ? "" : `${r[6][i]}: ${c}`).filter(Boolean).slice(1).join("; ");
      return `<a href="${r[0]}.html#${r[2]}-${r[4]}"><span class="where">${esc(r[1])}<br>${esc(r[3])}</span>` +
        `<span class="what">${hi(r[5][0], terms)}</span><span class="cells">${hi(cells, terms)}</span></a>`;
    }).join("") + (hits.length > 60 ? `<div class="empty">${hits.length - 60} more rows; add a word to narrow it down.</div>` : "")
      : `<div class="empty">No rows match "${esc(q.value)}". Try a mnemonic such as SFPMAD, or a unit such as unpack.</div>`;
    box.hidden = false;
  }
  q.addEventListener("input", run);
  q.addEventListener("focus", () => { load(); if (q.value) run(); });
  q.addEventListener("keydown", e => {
    const links = [...box.querySelectorAll("a")];
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      sel = Math.max(0, Math.min(links.length - 1, sel + (e.key === "ArrowDown" ? 1 : -1)));
      links.forEach((a, i) => a.classList.toggle("sel", i === sel));
      links[sel]?.scrollIntoView({ block: "nearest" });
    } else if (e.key === "Enter" && links.length) {
      location.href = links[Math.max(sel, 0)].href;
    } else if (e.key === "Escape") {
      box.hidden = true; q.blur();
    }
  });
  document.addEventListener("click", e => { if (!e.target.closest(".search")) box.hidden = true; });
  document.addEventListener("keydown", e => {
    if (e.key === "/" && document.activeElement !== q && !/input|textarea/i.test(document.activeElement.tagName)) {
      e.preventDefault(); q.focus();
    }
  });
})();

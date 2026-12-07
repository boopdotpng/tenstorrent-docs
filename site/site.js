// Theme toggle and the wall filter. Pages work without it.
const de = document.documentElement, tb = document.getElementById("theme");
const dark = () => (de.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")) === "dark";
const label = () => { tb.textContent = dark() ? "light" : "dark"; };
label();
tb.onclick = () => { de.dataset.theme = dark() ? "light" : "dark"; try { localStorage.theme = de.dataset.theme; } catch (e) {} label(); };

const f = document.getElementById("f");
if (f) {
  const run = () => {
    const w = f.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    for (const g of document.querySelectorAll("section.g")) {
      let any = false;
      for (const a of g.querySelectorAll(".wall a")) {
        const t = (a.firstChild.textContent + " " + (g.querySelector("h2")?.textContent || "")).toLowerCase();
        a.hidden = !w.every(x => t.includes(x)); any ||= !a.hidden;
      }
      g.hidden = !any;
    }
  };
  f.oninput = run;
  addEventListener("keydown", e => { if (e.key === "/" && document.activeElement !== f) { e.preventDefault(); f.focus(); } });
  f.onkeydown = e => {
    if (e.key === "Escape") { f.value = ""; run(); f.blur(); }
    if (e.key === "Enter") { const a = document.querySelector(".wall a:not([hidden])"); if (a) location = a.href; }
  };
}

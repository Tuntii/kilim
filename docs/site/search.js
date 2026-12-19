// Search over search.json, which the docs build writes: pages, sections and API
// members. Loaded on first focus; "/" focuses the box, arrows move, Enter opens.
(() => {
  const q = document.getElementById("q");
  const hits = document.getElementById("hits");
  if (!q || !hits) return;
  const prefix = q.dataset.prefix || "";
  let index = null;
  let shown = [];
  let at = -1;

  const load = () => {
    if (index) return Promise.resolve(index);
    return fetch(prefix + "search.json").then(r => r.json()).then(d => (index = d));
  };

  // Every word must appear; a match in the title counts far more than in the text.
  const score = (e, words) => {
    const t = e.t.toLowerCase();
    const x = e.x.toLowerCase();
    let s = 0;
    for (const w of words) {
      if (t.startsWith(w) || t.includes("#" + w) || t.includes("› " + w)) s += 10;
      else if (t.includes(w)) s += 6;
      else if (x.includes(w)) s += 1;
      else return 0;
    }
    return s - t.length / 100;
  };

  const close = () => {
    hits.hidden = true;
    q.setAttribute("aria-expanded", "false");
    at = -1;
  };

  const mark = i => {
    const items = hits.querySelectorAll("a");
    items.forEach((a, k) => a.classList.toggle("on", k === i));
    at = i;
  };

  const render = () => {
    const words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    if (!words.length || !index) return close();
    shown = index.map(e => [score(e, words), e]).filter(p => p[0] > 0)
      .sort((a, b) => b[0] - a[0]).slice(0, 12).map(p => p[1]);
    hits.replaceChildren(...(shown.length ? shown.map(e => {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = prefix + e.u;
      const t = document.createElement("strong");
      t.textContent = e.t;
      const x = document.createElement("span");
      x.textContent = e.x;
      a.append(t, x);
      li.append(a);
      return li;
    }) : [Object.assign(document.createElement("li"), { className: "none", textContent: "No matches" })]));
    hits.hidden = false;
    q.setAttribute("aria-expanded", "true");
    mark(shown.length ? 0 : -1);
  };

  q.addEventListener("focus", () => load().then(render));
  q.addEventListener("input", () => load().then(render));
  q.addEventListener("keydown", e => {
    const n = shown.length;
    if (e.key === "ArrowDown" && n) { mark((at + 1) % n); e.preventDefault(); }
    else if (e.key === "ArrowUp" && n) { mark((at - 1 + n) % n); e.preventDefault(); }
    else if (e.key === "Enter" && at >= 0) { location.href = prefix + shown[at].u; }
    else if (e.key === "Escape") { q.value = ""; close(); q.blur(); }
  });
  document.addEventListener("keydown", e => {
    if (e.key === "/" && document.activeElement !== q && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) {
      e.preventDefault();
      q.focus();
    }
  });
  document.addEventListener("click", e => { if (!e.target.closest(".search")) close(); });
})();

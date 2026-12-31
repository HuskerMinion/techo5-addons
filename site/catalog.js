const FAMILIES = [["show", "Echo Show"], ["spot", "Echo Spot"], ["dot", "Echo Dot"]];
const BOARDS = {
  checkers: "Show 5 1st gen",
  cronos: "Show 5 2nd gen",
  crown: "Show 8 1st gen",
  athena: "Show 8 2nd gen",
  rook: "Echo Spot",
  skylight: "Skylight Calendar",
};

// Catalog links become hrefs, so only https is allowed through.
function https(url) {
  return typeof url === "string" && url.startsWith("https://") ? url : undefined;
}

// Add-ons a device can install, each with the newest live version per device family: one family
// may get a newer version than the others.
function listings(catalog) {
  const out = [];
  for (const a of catalog.addons) {
    if (a.withdrawn) continue;
    const live = a.versions.filter((v) => !v.withdrawn);
    if (!live.length) continue;
    const newest = live[live.length - 1];
    const runs = [];
    for (const [key, family] of FAMILIES) {
      const v = live.filter((v) => key in (v.min_techo5 || {})).pop();
      if (v) runs.push({ family, version: v.version, min: v.min_techo5[key] });
    }
    out.push({
      id: a.id,
      name: a.name,
      author: a.author,
      summary: a.summary,
      repo: https(a.repo),
      page: https(a.page) || https(a.repo),
      runs,
      boards: (newest.boards || []).map((b) => BOARDS[b] || b),
      ports: newest.ports || [],
      root: !!newest.root,
    });
  }
  return out;
}

function el(tag, props = {}, ...children) {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...children.filter((c) => c != null));
  return e;
}

function port(p) {
  const range = p.port != null ? p.port : `${p.from}-${p.to}`;
  return `${p.proto.toUpperCase()} ${range} (${p.why})`;
}

function card(a) {
  const img = el("img", { src: `previews/${a.id}.png`, alt: "", loading: "lazy" });
  img.onerror = () => img.remove();
  const facts = [
    a.runs.length
      ? a.runs.map((r) => `${r.family} ${r.min}+ (version ${r.version})`).join(", ")
      : "See the device's Add-ons card for where it runs",
    a.boards.length ? `Only on: ${a.boards.join(", ")}` : null,
    a.ports.length ? `Opens ${a.ports.map(port).join(", ")}` : null,
    a.root ? "Runs as root" : null,
  ].filter(Boolean);
  return el("article", {},
    a.page ? el("a", { href: a.page }, img) : img,
    el("h2", {}, a.page ? el("a", { href: a.page, textContent: a.name }) : a.name),
    el("p", { className: "by", textContent: a.author ? `by ${a.author}` : "" }),
    el("p", { textContent: a.summary || "" }),
    el("ul", {}, ...facts.map((f) => el("li", { textContent: f }))),
    a.repo ? el("a", { href: a.repo, textContent: "Source" }) : null,
  );
}

async function main() {
  const res = await fetch("catalog.json");
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const catalog = await res.json();
  const items = listings(catalog).sort((x, y) => x.name.localeCompare(y.name));
  document.getElementById("serial").textContent = `Catalog serial ${catalog.serial}, ${items.length} add-ons.`;
  document.getElementById("list").replaceChildren(...items.map(card));
}

if (typeof module !== "undefined") module.exports = { listings };
else main().catch((e) => { document.getElementById("serial").textContent = `Could not load the catalog: ${e}`; });

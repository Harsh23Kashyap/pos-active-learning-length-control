import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Run { method: string; seed: number; round: number; tokens: number; sentences: number; corpus_weighted_f1: number; added_mean_len?: number }
type Data = StudyData & { runs: Run[] };

const ARMS: Record<string, string> = { al: "Uncertainty (AL)", random: "Random", short: "Short random", novelty: "Unseen forms first" };
const PREFS_KEY = "pos-length-prefs";
const LAST_ROUND = 8;
const CLAIM_IDS = ["C1", "C3", "C4"];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const f4 = (x: number) => x.toFixed(4);
const tok = (x: number) => x.toLocaleString("en-US");

function curve(runs: Run[], seed: number, arm: string): Run[] {
  return runs.filter((r) => r.seed === seed && r.method === arm).sort((a, b) => a.round - b.round);
}

function summarise(runs: Run[], seed: number, arm: string) {
  const c = curve(runs, seed, arm);
  const last = c.find((r) => r.round === LAST_ROUND)!;
  const lens = c.filter((r) => typeof r.added_mean_len === "number").map((r) => r.added_mean_len!);
  return { arm, tokens: last.tokens, sentences: last.sentences, f1: last.corpus_weighted_f1, mean_added_len: lens.reduce((s, x) => s + x, 0) / lens.length };
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text = ""): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text) e.textContent = text;
  return e;
}

function render(data: Data): void {
  const seeds = [...new Set(data.runs.map((r) => r.seed))].sort((a, b) => a - b);
  const prefs = readPrefs(PREFS_KEY, { seed: seeds[0], a: "al", b: "random" });
  const state = {
    seed: seeds.includes(Number(prefs.seed)) ? Number(prefs.seed) : seeds[0],
    a: prefs.a in ARMS ? prefs.a : "al",
    b: prefs.b in ARMS && prefs.b !== prefs.a ? prefs.b : "random",
    shown: LAST_ROUND,
  };
  if (state.a === state.b) state.b = state.a === "random" ? "al" : "random";

  app.replaceChildren();
  const controls = el("div", { class: "controls" });
  const mkSelect = (id: string, label: string, options: [string, string][], value: string) => {
    const wrap = el("label", { for: id }, label);
    const s = el("select", { id });
    for (const [v, t] of options) { const o = el("option", { value: v }, t); if (v === value) o.selected = true; s.append(o); }
    wrap.append(s);
    controls.append(wrap);
    return s;
  };
  const seedSel = mkSelect("seed", "Test seed", seeds.map((s) => [String(s), `Seed ${s}`]), String(state.seed));
  const armEntries = Object.entries(ARMS) as [string, string][];
  const aSel = mkSelect("arm-a", "Strategy A", armEntries, state.a);
  const bSel = mkSelect("arm-b", "Strategy B", armEntries, state.b);
  const playRow = el("div", { class: "playrow" });
  const play = el("button", { id: "play", type: "button" }, "Replay rounds");
  const playState = el("span", { id: "playstate", "aria-live": "polite" }, "");
  playRow.append(play, playState);
  controls.append(playRow);

  const panel = el("div", { class: "panel" });
  const chart = el("figure", { class: "chart" });
  const legend = el("ul", { class: "legend" });
  const chartCap = el("figcaption", { class: "note" });
  const tableWrap = el("div", { class: "scroll-region", role: "region", "aria-label": "Round 8 comparison table", tabindex: "0" });
  const result = el("div", { id: "result" });
  tableWrap.append(result);
  const side = el("div");
  const exportBtn = el("button", { id: "export", type: "button", class: "primary" }, "Export comparison (JSON)");
  const exportNote = el("p", { class: "note" }, "The file carries the data sha256 and claim ids; tools/check_export.py recomputes each value from the projected run data.");
  side.append(tableWrap, el("p"), exportBtn, exportNote);
  chart.append(el("div", { class: "scroll-region", role: "region", "aria-label": "Learning curve chart", tabindex: "0" }), legend, chartCap);
  panel.append(chart, side);
  app.append(controls, panel);

  const draw = () => {
    const W = 640, H = 360, L = 56, R = 16, T = 16, B = 44;
    const all = data.runs.filter((r) => r.seed === state.seed);
    const xs = all.map((r) => r.tokens), ys = all.map((r) => r.corpus_weighted_f1);
    const x0 = 1000, x1 = Math.ceil(Math.max(...xs) / 500) * 500;
    const y0 = Math.floor(Math.min(...ys) * 20) / 20, y1 = Math.ceil(Math.max(...ys) * 20) / 20;
    const X = (v: number) => L + ((v - x0) / (x1 - x0)) * (W - L - R);
    const Y = (v: number) => T + (1 - (v - y0) / (y1 - y0)) * (H - T - B);
    let svg = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="chart-t"><title id="chart-t">Corpus weighted F1 by labelled tokens for seed ${state.seed}: ${ARMS[state.a]} against ${ARMS[state.b]}, other strategies dashed</title><g class="axis">`;
    for (let v = y0; v <= y1 + 1e-9; v += 0.05) svg += `<line class="gridline" x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}"/><text x="${L - 8}" y="${Y(v) + 4}" text-anchor="end">${v.toFixed(2)}</text>`;
    for (let v = x0; v <= x1; v += 1000) svg += `<text x="${X(v)}" y="${H - B + 20}" text-anchor="middle">${tok(v)}</text>`;
    svg += `<text x="${(L + W - R) / 2}" y="${H - 6}" text-anchor="middle">Labelled training tokens</text></g>`;
    const order = Object.keys(ARMS).filter((k) => k !== state.a && k !== state.b).concat([state.b, state.a]);
    for (const arm of order) {
      const cls = arm === state.a ? "a" : arm === state.b ? "b" : "other";
      const pts = curve(data.runs, state.seed, arm).filter((r) => r.round <= state.shown);
      svg += `<polyline class="s ${cls} arm-${arm}" points="${pts.map((r) => `${X(r.tokens).toFixed(1)},${Y(r.corpus_weighted_f1).toFixed(1)}`).join(" ")}"/>`;
      if (cls !== "other") for (const r of pts) svg += `<circle class="dot ${cls}" r="3" cx="${X(r.tokens).toFixed(1)}" cy="${Y(r.corpus_weighted_f1).toFixed(1)}"/>`;
    }
    chart.firstElementChild!.innerHTML = svg + "</svg>";
    legend.replaceChildren(...order.slice().reverse().map((arm) => el("li", { class: `${arm === state.a ? "a" : arm === state.b ? "b" : "other"} arm-${arm}` }, ARMS[arm])));
    chartCap.textContent = `Seed ${state.seed}, all 454 test sentences, rounds 0 to ${state.shown} of ${LAST_ROUND}.`;
  };

  const table = () => {
    const A = summarise(data.runs, state.seed, state.a), Bs = summarise(data.runs, state.seed, state.b);
    const t = el("table");
    t.append(el("caption", {}, `Seed ${state.seed} after round ${LAST_ROUND}`));
    const head = el("tr");
    for (const [h, n] of [["Strategy", false], ["Tokens", true], ["Corpus weighted F1", true], ["Mean added sentence length", true]] as [string, boolean][]) head.append(el("th", n ? { class: "n", scope: "col" } : { scope: "col" }, h));
    t.append(head);
    for (const s of [A, Bs]) {
      const tr = el("tr");
      tr.append(el("th", { scope: "row" }, ARMS[s.arm]), el("td", { class: "n" }, tok(s.tokens)), el("td", { class: "n" }, f4(s.f1)), el("td", { class: "n" }, `${s.mean_added_len.toFixed(1)} tokens`));
      t.append(tr);
    }
    const d = el("tr", { class: "diff" });
    d.append(el("th", { scope: "row" }, "A minus B"), el("td"), el("td", { class: "n" }, f4(A.f1 - Bs.f1)), el("td", { class: "n" }, `${(A.mean_added_len - Bs.mean_added_len).toFixed(1)} tokens`));
    t.append(d);
    result.replaceChildren(t);
  };

  const save = () => writePrefs(PREFS_KEY, { seed: state.seed, a: state.a, b: state.b });
  const update = () => { draw(); table(); };

  let playing = false;
  const playback = new Playback(LAST_ROUND + 1, 450, (i) => { state.shown = i; draw(); }, (s) => {
    playing = s === "playing";
    playState.textContent = s;
    play.textContent = playing ? "Pause" : "Replay rounds";
  });
  play.addEventListener("click", () => {
    if (playing) { playback.pause(); return; }
    playback.reset();
    playback.play();
  });

  const syncMotion = () => { play.hidden = reducedMotion.matches; if (reducedMotion.matches) { playback.pause(); state.shown = LAST_ROUND; draw(); } };
  reducedMotion.addEventListener("change", syncMotion);

  seedSel.addEventListener("change", () => { state.seed = Number(seedSel.value); state.shown = LAST_ROUND; save(); update(); });
  const pick = (which: "a" | "b") => {
    const sel = which === "a" ? aSel : bSel, other = which === "a" ? bSel : aSel;
    state[which] = sel.value;
    if (state.a === state.b) { const alt = Object.keys(ARMS).find((k) => k !== sel.value)!; other.value = alt; state[which === "a" ? "b" : "a"] = alt; }
    save(); update();
  };
  aSel.addEventListener("change", () => pick("a"));
  bSel.addEventListener("change", () => pick("b"));
  exportBtn.addEventListener("click", () => {
    const A = summarise(data.runs, state.seed, state.a), Bs = summarise(data.runs, state.seed, state.b);
    downloadJson(`irish-pos-seed-${state.seed}-${state.a}-vs-${state.b}.json`, { kind: "seed comparison", seed: state.seed, round: LAST_ROUND, metric: "corpus_weighted_f1", a: A, b: Bs, difference: A.f1 - Bs.f1 }, data, CLAIM_IDS);
  });

  update();
  syncMotion();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.runs) || data.runs.length === 0) throw new Error("no runs");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();

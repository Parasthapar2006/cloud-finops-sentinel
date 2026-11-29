"""
HTML Dashboard Reporter
Builds a single self-contained HTML page (works offline, no extra installs)
with summary cards, bar charts and detail tables, then opens it in the browser.
"""

import json
import os
import webbrowser
from pathlib import Path

TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FinOps Sentinel Dashboard</title>
<style>
  :root {
    color-scheme: light;
    --bg: #f6f7f9; --surface: #ffffff; --border: #e3e5e8;
    --text: #191919; --muted: #666666; --grid: #ececec;
    --bar: #257de0; --bar-hover: #1b64be; --track: #eef2f7;
    --good: #0a7d24; --warn-bg: #fff6e0; --warn-text: #7a5200;
  }
  @media (prefers-color-scheme: dark) {
    :root:not([data-theme="light"]) {
      color-scheme: dark;
      --bg: #111214; --surface: #191919; --border: #2c2d30;
      --text: #efefef; --muted: #9c9c9c; --grid: #2a2a2a;
      --bar: #338ced; --bar-hover: #6aabf1; --track: #23272e;
      --good: #3ccb5a; --warn-bg: #2d2610; --warn-text: #f0c96a;
    }
  }
  :root[data-theme="dark"] {
    color-scheme: dark;
    --bg: #111214; --surface: #191919; --border: #2c2d30;
    --text: #efefef; --muted: #9c9c9c; --grid: #2a2a2a;
    --bar: #338ced; --bar-hover: #6aabf1; --track: #23272e;
    --good: #3ccb5a; --warn-bg: #2d2610; --warn-text: #f0c96a;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--text);
         font: 15px/1.5 "Segoe UI", system-ui, -apple-system, Roboto, sans-serif; }
  .wrap { max-width: 1100px; margin: 0 auto; padding: 28px 16px 48px; }
  header { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 12px; margin-bottom: 20px; }
  h1 { margin: 0; font-size: 26px; letter-spacing: -0.01em; }
  .sub { color: var(--muted); font-size: 14px; margin-top: 2px; }
  .badge { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600;
           background: var(--warn-bg); color: var(--warn-text); }
  .tools { display: flex; gap: 8px; align-items: center; }
  button { font: inherit; font-size: 13px; padding: 6px 12px; border-radius: 8px; border: 1px solid var(--border);
           background: var(--surface); color: var(--text); cursor: pointer; }
  button:hover { border-color: var(--bar); }
  .kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 16px; }
  .card { min-width: 0; background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; }
  .kpi .label { color: var(--muted); font-size: 13px; }
  .kpi .value { font-size: 28px; font-weight: 650; letter-spacing: -0.02em; margin-top: 4px; font-variant-numeric: tabular-nums; }
  .kpi .value.good { color: var(--good); }
  .kpi .hint { color: var(--muted); font-size: 12px; margin-top: 2px; }
  .charts { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 16px; }
  h2 { font-size: 16px; margin: 0 0 2px; }
  .card .desc { color: var(--muted); font-size: 13px; margin: 0 0 14px; }
  .bars { display: flex; flex-direction: column; gap: 10px; }
  .row { display: grid; grid-template-columns: 150px 1fr 74px; gap: 10px; align-items: center; font-size: 13px; cursor: default; }
  .row .name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .track { height: 18px; background: var(--track); border-radius: 4px; position: relative; }
  .fill { height: 100%; background: var(--bar); border-radius: 0 4px 4px 0; min-width: 2px; transition: background .15s; }
  .row:hover .fill { background: var(--bar-hover); }
  .row .amt { text-align: right; font-variant-numeric: tabular-nums; color: var(--text); }
  #tip { position: fixed; pointer-events: none; background: var(--text); color: var(--surface); font-size: 12px;
         padding: 6px 9px; border-radius: 6px; opacity: 0; transition: opacity .1s; white-space: nowrap; z-index: 10; }
  .tables { display: grid; gap: 12px; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--grid); }
  th { color: var(--muted); font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }
  td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
  .scroll { overflow-x: auto; }
  .empty { color: var(--muted); font-size: 13px; }
  footer { color: var(--muted); font-size: 12px; margin-top: 24px; text-align: center; }
  @media (max-width: 520px) {
    .kpi .value { font-size: 22px; }
    header { align-items: flex-start; }
  }
  @media (max-width: 820px) {
    .kpis { grid-template-columns: repeat(2, 1fr); }
    .charts { grid-template-columns: 1fr; }
    .row { grid-template-columns: 110px 1fr 64px; }
  }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>Cloud FinOps Sentinel</h1>
      <div class="sub" id="meta"></div>
    </div>
    <div class="tools">
      <span class="badge" id="mode"></span>
      <button id="theme" type="button">Toggle theme</button>
    </div>
  </header>

  <section class="kpis" id="kpis"></section>

  <section class="charts">
    <div class="card">
      <h2>Savings by category</h2>
      <p class="desc">Estimated monthly savings (USD) for each type of waste</p>
      <div class="bars" id="byCategory"></div>
    </div>
    <div class="card">
      <h2>Top wasteful resources</h2>
      <p class="desc">Resources with the highest monthly cost (USD)</p>
      <div class="bars" id="topItems"></div>
    </div>
  </section>

  <section class="tables" id="tables"></section>

  <footer>Generated by Cloud FinOps Sentinel. Prices are estimates.</footer>
</div>
<div id="tip" role="tooltip"></div>

<script>
const report = __REPORT_JSON__;

const usd = n => "$" + Number(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const w = report.waste || {};
const rs = report.rightsizing || [];
const sections = [
  { key: "unattached_disks",     label: "Unattached disks",  cols: [["name","Name"],["resource_group","Resource group"],["size_gb","Size (GB)"],["sku","SKU"]] },
  { key: "orphan_snapshots",     label: "Old snapshots",     cols: [["name","Name"],["age_days","Age (days)"],["size_gb","Size (GB)"]] },
  { key: "unassociated_pub_ips", label: "Unused public IPs", cols: [["name","Name"],["resource_group","Resource group"],["sku","SKU"]] },
];

// Header
const modeText = report.demo ? "Demo data" : (report.dry_run ? "Dry run" : "Live");
document.getElementById("mode").textContent = modeText;
document.getElementById("meta").textContent = "Report time: " + new Date(report.timestamp).toLocaleString();

// KPI cards
const total = report.total_monthly_savings_usd || 0;
const wasteCount = sections.reduce((s, x) => s + ((w[x.key] || {}).count || 0), 0);
const kpis = [
  { label: "Monthly savings", value: usd(total), cls: "good", hint: "if all actions are taken" },
  { label: "Yearly savings",  value: usd(total * 12), cls: "good", hint: "monthly × 12" },
  { label: "Wasted resources", value: wasteCount, hint: "disks, snapshots, IPs" },
  { label: "VMs to downsize", value: rs.length, hint: "avg CPU below 10%" },
];
document.getElementById("kpis").innerHTML = kpis.map(k =>
  `<div class="card kpi"><div class="label">${k.label}</div><div class="value ${k.cls || ""}">${k.value}</div><div class="hint">${k.hint}</div></div>`
).join("");

// Bar charts
const tip = document.getElementById("tip");
function bars(el, data) {
  if (!data.length) { el.innerHTML = '<div class="empty">Nothing found</div>'; return; }
  const max = Math.max(...data.map(d => d.value)) || 1;
  el.innerHTML = data.map(d =>
    `<div class="row" data-tip="${esc(d.tip)}"><span class="name" title="${esc(d.name)}">${esc(d.name)}</span>` +
    `<div class="track"><div class="fill" style="width:${(d.value / max * 100).toFixed(1)}%"></div></div>` +
    `<span class="amt">${usd(d.value)}</span></div>`
  ).join("");
}
const cat = sections.map(s => ({ name: s.label, value: (w[s.key] || {}).total_savings_usd || 0, n: (w[s.key] || {}).count || 0 }))
  .concat([{ name: "VM rightsizing", value: rs.reduce((a, r) => a + (r.monthly_savings_usd || 0), 0), n: rs.length }])
  .map(d => ({ ...d, tip: `${d.name}: ${d.n} item(s), ${usd(d.value)}/month` }))
  .sort((a, b) => b.value - a.value);
bars(document.getElementById("byCategory"), cat);

const items = [];
sections.forEach(s => ((w[s.key] || {}).items || []).forEach(i => items.push({ name: i.name, value: i.monthly_cost_usd, tip: `${s.label}: ${i.name}, ${usd(i.monthly_cost_usd)}/month` })));
rs.forEach(r => items.push({ name: r.vm_name, value: r.monthly_savings_usd, tip: `VM rightsizing: ${r.vm_name} (CPU ${r.avg_cpu_7d_pct}%), save ${usd(r.monthly_savings_usd)}/month` }));
bars(document.getElementById("topItems"), items.sort((a, b) => b.value - a.value).slice(0, 8));

document.addEventListener("mousemove", e => {
  const row = e.target.closest && e.target.closest(".row");
  if (!row) { tip.style.opacity = 0; return; }
  tip.textContent = row.dataset.tip;
  tip.style.opacity = 1;
  const x = Math.min(e.clientX + 14, window.innerWidth - tip.offsetWidth - 8);
  tip.style.left = x + "px"; tip.style.top = (e.clientY + 14) + "px";
});

// Detail tables
function table(title, cols, rows, costKey, costLabel) {
  if (!rows.length) return `<div class="card"><h2>${title}</h2><div class="empty">Nothing found</div></div>`;
  const head = cols.map(c => `<th>${c[1]}</th>`).join("") + `<th class="num">${costLabel}</th>`;
  const body = rows.map(r => "<tr>" + cols.map(c => `<td>${esc(r[c[0]] ?? "")}</td>`).join("") + `<td class="num">${usd(r[costKey])}</td></tr>`).join("");
  return `<div class="card"><h2>${title} (${rows.length})</h2><div class="scroll"><table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div></div>`;
}
document.getElementById("tables").innerHTML =
  sections.map(s => table(s.label, s.cols, (w[s.key] || {}).items || [], "monthly_cost_usd", "Cost / month")).join("") +
  table("VMs to downsize", [["vm_name","VM"],["resource_group","Resource group"],["current_size","Current size"],["avg_cpu_7d_pct","Avg CPU %"],["recommendation","Action"]], rs, "monthly_savings_usd", "Save / month");

// Theme toggle (remembered per browser when possible)
const root = document.documentElement;
try { const t = localStorage.getItem("finops-theme"); if (t) root.dataset.theme = t; } catch (e) {}
document.getElementById("theme").addEventListener("click", () => {
  const dark = root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  root.dataset.theme = dark ? "light" : "dark";
  try { localStorage.setItem("finops-theme", root.dataset.theme); } catch (e) {}
});
</script>
</body>
</html>
"""


def write_dashboard(report: dict, path: str = "dashboard.html", open_browser: bool = True) -> str:
    """Write the dashboard HTML file and (optionally) open it in the default browser."""
    data = json.dumps(report).replace("</", "<\\/")
    html = TEMPLATE.replace("__REPORT_JSON__", data)
    out = Path(path).resolve()
    out.write_text(html, encoding="utf-8")
    if open_browser and not os.environ.get("FINOPS_NO_BROWSER"):
        webbrowser.open(out.as_uri())
    return str(out)

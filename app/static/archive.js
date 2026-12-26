"use strict";

const $ = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const seasons = JSON.parse($("#data").textContent);
const groups = all("[data-group]");
const first = seasons[0].year;
const last = seasons.at(-1).year;
const chart = $("#chart");
const statuses = ["nc", "dsq", "dns", "dnq", "dnpq", "dnp", "ex"];
const switchView = $("#switch-view");
let original = false;
const start = $("#start");
const end = $("#end");
const pressed = button => button.getAttribute("aria-pressed") === "true";
const press = (button, value) => button.setAttribute("aria-pressed", value);
const enabled = () => groups.filter(pressed).map(button => button.dataset.group);
const perRace = () => pressed($('[data-metric="race"]'));
const value = (s, keys) => keys.reduce((sum, key) => sum + s[key], 0) / (perRace() ? s.races : 1);
const format = n => n.toFixed(perRace() ? 2 : 0);
let range = seasons;
let page = 0;
let sortKey = "year";
let direction = -1;

function element(parent, tag, className, text = "") {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  parent.append(node);
  return node;
}

function draw() {
  const keys = enabled();
  const totals = range.map(s => value(s, keys));
  const peak = Math.max(...totals);
  const peakYears = range.filter((s, i) => totals[i] === peak);
  $("#peak").textContent = `Peak: ${format(peak)}${perRace() ? " / race" : ""} · ${peakYears.slice(0, 2).map(s => s.year).join(", ")}${peakYears.length > 2 ? " …" : ""}`;
  const averages = range.map(s => {
    const i = s.year - first;
    if (i < 4 || !pressed($("#trend"))) return null;
    return seasons.slice(i - 4, i + 1).reduce((sum, d) => sum + value(d, keys), 0) / 5;
  });
  const max = Math.max(peak, ...averages);
  const step = [0.1, 0.2, 0.5, 1, 2, 3, 4, 5, 10, 15, 20, 25, 30, 40, 50]
    .find(n => (perRace() || n >= 1) && n * 5 >= max);
  const ceiling = step * 5;
  chart.replaceChildren();
  const plot = element(chart, "div", "plot");
  for (let i = 0; i <= 5; i++) {
    const grid = element(plot, "div", "grid");
    grid.style.bottom = `${i * 20}%`;
    element(grid, "span", "", Number((step * i).toFixed(1)));
  }
  const tip = element(plot, "div", "tip");
  tip.hidden = true;
  tip.setAttribute("aria-hidden", "true");
  const points = [];
  const intervals = Math.min(range.length - 1, Math.max(1, Math.floor(plot.clientWidth / 57)));
  const ticks = new Set([0]);
  for (let i = 1; i <= intervals; i++) {
    ticks.add(Math.round(i * (range.length - 1) / intervals));
  }
  range.forEach((s, i) => {
    const x = 100 * (i + 0.5) / range.length;
    const bar = element(plot, "button", "bar");
    bar.tabIndex = i === 0 ? 0 : -1;
    const label = `${s.year} · ${format(totals[i])} DNFs${perRace() ? " per race" : ""}`;
    const lines = groups.filter(pressed).map(b =>
      `${b.textContent}: ${format(value(s, [b.dataset.group]))}`);
    if (averages[i] !== null) {
      lines.push(`5-year avg: ${averages[i].toFixed(2)}`);
      points.push(`${x},${100 - 100 * averages[i] / ceiling}`);
    }
    bar.setAttribute("aria-label", [label, ...lines, "Open season"].join(". "));
    for (const key of keys) {
      element(bar, "span", key).style.height = `${100 * value(s, [key]) / ceiling}%`;
    }
    if (ticks.has(i)) {
      const tick = element(plot, "span", "tick", s.year);
      tick.style.left = `${x}%`;
    }
    function show() {
      tip.hidden = false;
      tip.replaceChildren();
      element(tip, "b", "", label);
      lines.forEach(text => element(tip, "div", "", text));
      tip.style.left = `clamp(0px, calc(${x}% - ${tip.offsetWidth / 2}px), 100% - ${tip.offsetWidth}px)`;
    }
    bar.onpointerenter = bar.onfocus = show;
    bar.onpointerleave = bar.onblur = () => { tip.hidden = true; };
    bar.onclick = () => openSeason(s);
    bar.onkeydown = event => {
      const target = {ArrowLeft: i - 1, ArrowRight: i + 1, Home: 0, End: range.length - 1}[event.key];
      if (range[target]) {
        event.preventDefault();
        bar.tabIndex = -1;
        const next = plot.querySelectorAll(".bar")[target];
        next.tabIndex = 0;
        next.focus();
      }
    };
  });
  if (points.length) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 100 100");
    svg.setAttribute("preserveAspectRatio", "none");
    svg.setAttribute("aria-hidden", "true");
    const line = document.createElementNS(svg.namespaceURI, "polyline");
    line.setAttribute("points", points.length === 1 ? `0,${points[0].split(",")[1]} 100,${points[0].split(",")[1]}` : points.join(" "));
    line.setAttribute("vector-effect", "non-scaling-stroke");
    svg.append(line);
    plot.append(svg);
  }
}

function renderRows() {
  const rows = range.filter(s => String(s.year).includes($("#year").value.trim()));
  rows.sort((a, b) => direction * (a[sortKey] - b[sortKey]) || b.year - a.year);
  const body = $("tbody");
  body.replaceChildren();
  const size = original ? Number($("#length").value) : 10;
  const offset = page * size;
  rows.slice(offset, offset + size).forEach(s => {
    const row = element(body, "tr", "");
    const button = element(element(row, "td", ""), "button", "", `${s.year} ↗`);
    button.setAttribute("aria-label", `Open ${s.year} details`);
    row.onclick = () => openSeason(s);
    for (const n of [s.races, s.dnf, s.crashes, s.spins, s.other, s.average.toFixed(2), s.classified]) {
      element(row, "td", "", n);
    }
    if (original) {
      for (const key of statuses) element(row, "td", "", s[key]);
    }
  });
  $("#count").textContent = rows.length;
  $("#results").textContent = rows.length
    ? `${offset + 1}–${Math.min(rows.length, offset + size)} of ${rows.length} seasons`
    : "No seasons found in this range";
  $("#prev").disabled = !page;
  $("#next").disabled = offset + size >= rows.length;
}

function updateRange() {
  range = seasons.filter(s => s.year >= +start.value && s.year <= +end.value);
  $("#reset").hidden = range.length === seasons.length;
  $("#year").value = "";
  page = 0;
  draw();
  renderRows();
}

for (const s of seasons) {
  start.add(new Option(s.year, s.year));
  end.add(new Option(s.year, s.year));
}
end.value = last;
start.onchange = () => {
  if (+start.value > +end.value) end.value = start.value;
  updateRange();
};
end.onchange = () => {
  if (+end.value < +start.value) start.value = end.value;
  updateRange();
};
$("#reset").onclick = () => {
  start.value = first;
  end.value = last;
  updateRange();
};
for (const button of groups) {
  button.onclick = () => {
    press(button, !pressed(button));
    if (!enabled().length) groups.forEach(b => press(b, true));
    draw();
  };
}
$("#trend").onclick = event => {
  press(event.currentTarget, !pressed(event.currentTarget));
  draw();
};
for (const button of all("[data-metric]")) {
  button.onclick = () => {
    all("[data-metric]").forEach(b => press(b, b === button));
    draw();
  };
}
for (const key of statuses) {
  const header = element($("thead tr"), "th", "original-only");
  element(header, "button", "", key.toUpperCase()).dataset.key = key;
}
function sortBy(button) {
  direction = sortKey === button.dataset.key ? -direction : -1;
  sortKey = button.dataset.key;
  $("th[aria-sort]").removeAttribute("aria-sort");
  button.parentElement.setAttribute("aria-sort", direction === 1 ? "ascending" : "descending");
  page = 0;
  renderRows();
}
for (const button of all("[data-key]")) {
  button.onclick = () => sortBy(button);
}
$("#year").oninput = () => { page = 0; renderRows(); };
$("#length").onchange = () => { page = 0; renderRows(); };
$("#prev").onclick = () => { page--; renderRows(); };
$("#next").onclick = () => { page++; renderRows(); };

let pending;
async function openSeason(s) {
  pending?.abort();
  const dialog = $("#details");
  const list = $("#drivers");
  const query = $("#details input");
  $("#details h2").textContent = `${s.year} · ${s.dnf} DNFs`;
  $("#details p").textContent = `${s.races} races · ${s.crashes} crashes · ${s.spins} spins · ${s.other} other DNFs`;
  $("#statuses").textContent = [
    `${s.classified} classified`,
    ...statuses.filter(k => s[k]).map(k => `${s[k]} ${k.toUpperCase()}`),
  ].join(" · ");
  query.value = "";
  query.oninput = null;
  list.textContent = "Loading results…";
  $("#earlier").disabled = s === range[0];
  $("#later").disabled = s === range.at(-1);
  $("#earlier").onclick = () => openSeason(seasons[s.year - first - 1]);
  $("#later").onclick = () => openSeason(seasons[s.year - first + 1]);
  if (!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
  const controller = new AbortController();
  pending = controller;
  dialog.onclose = () => controller.abort();
  try {
    const response = await fetch(`/api/seasons/${s.year}/`, {signal: controller.signal});
    if (!response.ok) throw new Error();
    const {records} = await response.json();
    query.oninput = () => {
      list.replaceChildren();
      const term = query.value.toLowerCase().trim();
      for (const [round, race, driver, reason, group] of records) {
        if (![race, driver, reason, group].join(" ").toLowerCase().includes(term)) continue;
        const line = element(list, "div", "record");
        element(line, "span", "", `R${round} · ${race}`);
        element(line, "b", "", driver);
        element(line, "span", group, reason);
      }
      if (!list.childElementCount) list.textContent = "No matching results";
    };
    query.oninput();
  } catch (error) {
    if (!controller.signal.aborted) list.textContent = "Could not load results. Close and reopen to retry.";
  }
}

for (const dialog of all("dialog")) {
  dialog.onclick = event => {
    const rect = dialog.getBoundingClientRect();
    if (event.target === dialog && (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom)) dialog.close();
  };
}
const method = $("#methodology");
switchView.hidden = false;
switchView.onclick = () => { location.hash = original ? "archive" : "original"; };

function navigate() {
  const target = document.getElementById(location.hash.slice(1));
  const showOriginal = Boolean(target?.closest(".original-only"));
  if (original !== showOriginal) {
    original = showOriginal;
    document.body.classList.toggle("original", original);
    switchView.textContent = original ? "Return to current view" : "original pre-LLM view";
    page = 0;
    if (!original && statuses.includes(sortKey)) sortBy($('[data-key="year"]'));
    else renderRows();
    // The browser may have tried to scroll while the destination was hidden.
    target?.focus();
    target?.scrollIntoView();
  }
  if (location.hash === "#methodology") method.showModal();
  else method.close();
  const active = location.hash === "#archive" ? "#explorer" : location.hash || "#explorer";
  all(".navlink").forEach(link => link.classList.toggle("active", link.hash === active));
}
method.onclose = () => {
  if (location.hash === "#methodology") history.replaceState(null, "", location.pathname);
  navigate();
};
window.addEventListener("hashchange", navigate);
navigate();
updateRange();
new ResizeObserver(draw).observe(chart);

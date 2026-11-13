"use strict";

const $ = (id) => document.getElementById(id);
const state = { meta: null, club: null, shortlist: null, evidence: null, selected: 0, customWeights: false, clubRequest: 0, scoutRequest: 0, loading: false, brief: null };
const shortLabels = { output: "On-pitch output", league_strength: "League level", minutes_share: "Playing-time reliability", pred_growth_pct: "Resale upside", fee_m: "Estimated fee", risk: "Low minutes risk" };
const escapeHTML = (value) => String(value ?? "").replace(/[&<>"']/g, (s) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[s]));
const number = (value, digits = 1) => value === null || value === undefined || !Number.isFinite(Number(value)) ? "—" : Number(value).toLocaleString("en-GB", { minimumFractionDigits: digits, maximumFractionDigits: digits });
const percent = (value, digits = 0) => value === null || value === undefined || !Number.isFinite(Number(value)) ? "—" : `${number(Number(value) * 100, digits)}%`;
const signed = (value, digits = 1) => value === null || value === undefined || !Number.isFinite(Number(value)) ? "—" : `${Number(value) > 0 ? "+" : ""}${number(value, digits)}%`;
const euroM = (value) => value === null || value === undefined || !Number.isFinite(Number(value)) ? "—" : `€${number(value, Number(value) < 1 ? 2 : 1)}M`;
const growthClass = (n) => Number(n) >= 0 ? "growth-positive" : "growth-negative";
const dateLabel = (date) => date ? new Date(`${String(date).slice(0, 10)}T12:00:00`).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "1 Jul 2026";

async function api(path, options = {}) {
  const response = await fetch(path, { ...options, headers: { "Content-Type": "application/json", ...options.headers } });
  let data;
  try { data = await response.json(); } catch { throw new Error("The service returned an unreadable response. Check that the research pipeline and API are running."); }
  if (!response.ok) {
    const detail = data.detail;
    throw new Error(Array.isArray(detail) ? detail.map((x) => x.msg || String(x)).join(" · ") : detail || "The request could not be completed.");
  }
  return data;
}

function globalStatus(message = "", isError = false) {
  $("global-status").textContent = message;
  $("global-status").classList.toggle("error", isError);
}

function showView(view, focusTab = false) {
  for (const name of ["shortlist", "scenario", "evidence"]) {
    const active = view === name;
    $(`view-${name}`).hidden = !active;
    const tab = $(`tab-${name}`);
    tab.setAttribute("aria-selected", String(active));
    tab.tabIndex = active ? 0 : -1;
    tab.classList.toggle("active", active);
  }
  document.querySelectorAll(".nav-button").forEach((button) => button.classList.toggle("active", button.dataset.view === view));
  $("view-label").textContent = { shortlist: "Recruitment desk", scenario: "Scenario lab", evidence: "Research & evidence" }[view];
  if (focusTab) $(`tab-${view}`).focus();
}

function weightInputs() { return [...document.querySelectorAll(".weight-input")]; }
function updateWeightLabels() {
  const inputs = weightInputs();
  const total = inputs.reduce((sum, input) => sum + Number(input.value), 0);
  inputs.forEach((input) => $(`${input.id}-value`).textContent = total > 0 ? percent(Number(input.value) / total) : "0%");
  $("weight-source").textContent = state.customWeights ? "Custom priorities · displayed as shares of the total." : "Default weights from consistent AHP judgments.";
}

function renderWeights() {
  $("weight-controls").innerHTML = state.meta.criteria.map((criterion, i) => `<div class="weight-row"><label for="weight-${i}">${escapeHTML(shortLabels[criterion.key] || criterion.label)} <output id="weight-${i}-value" for="weight-${i}"></output></label><input class="weight-input" id="weight-${i}" type="range" min="0" max="100" step="0.1" value="${Number(state.meta.default_weights[i]) * 100}" aria-label="Relative importance of ${escapeHTML(shortLabels[criterion.key] || criterion.label)}"></div>`).join("");
  weightInputs().forEach((input) => input.addEventListener("input", () => { state.customWeights = true; updateWeightLabels(); markDirty(); }));
  updateWeightLabels();
}

function markDirty() {
  if (!state.loading) $("run-button").innerHTML = 'Update shortlist <span aria-hidden="true">↗</span>';
  if (state.shortlist) $("shortlist-status").textContent = "Brief changed. Update the shortlist to apply your current constraints and priorities.";
}

function renderClub() {
  const { style, needs = [], players = [], sell_candidates = [], loan_candidates = [] } = state.club;
  $("club-monogram").textContent = style.club.split(/\s+/).filter(Boolean).slice(0, 2).map((x) => x[0]).join("").toUpperCase();
  $("club-subtitle").textContent = `${number(style.games, 0)} league matches · ${number(players.length, 0)} players in the snapshot`;
  $("club-stats").innerHTML = [["FORMATION", style.formation || "Unknown"], ["POINTS / GAME", number(style.points_pg, 2)], ["GOALS FOR / GAME", number(style.goals_for_pg, 2)], ["GOALS AGAINST", number(style.goals_against_pg, 2)]].map(([label, value]) => `<div><dt>${label}</dt><dd>${escapeHTML(value)}</dd></div>`).join("");
  const order = new Map(state.meta.lines.map((line, i) => [line, i]));
  $("needs-grid").innerHTML = [...needs].sort((a, b) => (order.get(a.line) ?? 99) - (order.get(b.line) ?? 99)).map((need) => {
    const urgent = Number(need.need_score) >= 3;
    const ratio = need.starters_needed > 0 ? Math.min(1, need.regulars / need.starters_needed) : 1;
    const title = `${need.regulars} regular players for ${need.starters_needed} starting slots; ${need.regulars_aged_30_plus} regulars aged 30+; ${need.contracts_to_mid_2027} contracts ending by mid-2027. Need score ${need.need_score}.`;
    return `<button class="need-card${need.line === $("line-select").value ? " active" : ""}" data-line="${escapeHTML(need.line)}" type="button" title="${escapeHTML(title)}" aria-label="Scout ${escapeHTML(need.line)}. ${escapeHTML(title)}"><span class="need-title">${escapeHTML(need.line)}</span><span class="need-count"><span>${number(need.regulars, 0)}<small> / ${number(need.starters_needed, 0)}</small></span><span class="need-badge${urgent ? " high" : ""}">${urgent ? "PRIORITY" : Number(need.need_score) > 0 ? "REVIEW" : "COVERED"}</span></span><span class="need-track"><span style="width:${ratio * 100}%"></span></span></button>`;
  }).join("");
  $("needs-grid").querySelectorAll("button").forEach((button) => button.addEventListener("click", () => { $("line-select").value = button.dataset.line; renderClub(); markDirty(); showView("shortlist"); buildShortlist(); }));
  $("sell-list").innerHTML = sell_candidates.length ? sell_candidates.map((player) => `<div class="sell-card"><div><strong>${escapeHTML(player.name)}</strong><small>${escapeHTML(player.line)} · age ${number(player.age, 0)} · ${percent(player.minutes_share)} of minutes</small></div><div class="growth-negative">${signed(player.pred_growth_pct)}<small>predicted value change</small></div></div>`).join("") : '<p class="empty">No players meet this review rule in the club snapshot.</p>';
  $("loan-list").innerHTML = loan_candidates.length ? loan_candidates.map((player) => `<div class="sell-card"><div><strong>${escapeHTML(player.name)}</strong><small>${escapeHTML(player.line || player.sub_position)} · age ${number(player.age, 0)}</small></div><div>${percent(player.minutes_share)}<small>share of club minutes</small></div></div>`).join("") : '<p class="empty">No players meet this development-loan rule in the club snapshot.</p>';
}

async function loadClub() {
  const request = ++state.clubRequest;
  ++state.scoutRequest;
  state.shortlist = null;
  state.club = null;
  state.loading = true;
  document.body.classList.remove("loading");
  $("run-button").disabled = true;
  $("download-csv").disabled = true;
  $("needs-grid").innerHTML = '<p class="muted">Loading squad audit…</p>';
  $("candidates-body").innerHTML = '<tr><td colspan="6" class="empty">Loading the new club context…</td></tr>';
  $("filter-flow").innerHTML = "";
  $("candidate-detail").innerHTML = '<div class="empty-detail"><h2 id="detail-heading">Loading your club.</h2><p>The shortlist will be rebuilt for the new destination.</p></div>';
  $("scenario-content").innerHTML = '<div class="panel empty">Loading scenarios for the new club…</div>';
  $("sell-list").innerHTML = "";
  $("loan-list").innerHTML = "";
  globalStatus("Loading the squad audit and club context…");
  try {
    const club = await api(`/api/club/${encodeURIComponent($("club-select").value)}`);
    if (request !== state.clubRequest) return;
    state.club = club;
    renderClub();
    state.loading = false;
    $("run-button").disabled = false;
    globalStatus();
    await buildShortlist();
  } catch (error) {
    if (request !== state.clubRequest) return;
    state.loading = false;
    globalStatus(error.message, true);
    $("shortlist-status").textContent = "The club could not be loaded. Select another club or retry.";
  }
}

function currentBrief() {
  const body = { club_id: Number($("club-select").value), line: $("line-select").value, budget_m: Number($("budget").value), max_age: Number($("max-age").value), min_share: Number($("min-share").value) / 100 };
  if (state.customWeights) {
    const raw = weightInputs().map((input) => Number(input.value));
    const total = raw.reduce((a, b) => a + b, 0);
    if (total <= 0) throw new Error("Give at least one criterion a positive priority, or restore the AHP defaults.");
    body.weights = raw.map((weight) => weight / total);
  }
  return body;
}

async function buildShortlist() {
  if (!$("scout-form").reportValidity()) return;
  const request = ++state.scoutRequest;
  try {
    const brief = currentBrief();
    state.loading = true;
    document.body.classList.add("loading");
    $("run-button").disabled = true;
    $("run-button").textContent = "Calculating…";
    $("shortlist-status").textContent = "Applying constraints, comparing trade-offs and testing the smaller budget…";
    globalStatus();
    const result = await api("/api/shortlist", { method: "POST", body: JSON.stringify(brief) });
    if (request !== state.scoutRequest) return;
    state.shortlist = result;
    state.brief = brief;
    state.selected = 0;
    renderShortlist();
    renderScenario();
  } catch (error) {
    if (request !== state.scoutRequest) return;
    state.shortlist = null;
    globalStatus(error.message, true);
    $("shortlist-status").textContent = "The shortlist could not be updated. Adjust the brief and try again.";
    $("candidates-body").innerHTML = '<tr><td colspan="6" class="empty">No current shortlist is available.</td></tr>';
    $("filter-flow").innerHTML = "";
    $("download-csv").disabled = true;
    $("candidate-detail").innerHTML = '<div class="empty-detail"><h2 id="detail-heading">Rebuild the shortlist.</h2><p>Resolve the request error to inspect a current candidate.</p></div>';
    $("scenario-content").innerHTML = '<div class="panel empty">Rebuild the shortlist to view current scenarios.</div>';
  } finally {
    if (request === state.scoutRequest) {
      state.loading = false;
      document.body.classList.remove("loading");
      $("run-button").disabled = false;
      $("run-button").innerHTML = 'Build shortlist <span aria-hidden="true">↗</span>';
    }
  }
}

function renderShortlist() {
  const result = state.shortlist;
  const candidates = result.candidates || [];
  const weights = result.weights || {};
  $("download-csv").disabled = candidates.length === 0;
  const source = state.brief.weights ? "custom priorities" : "AHP priorities";
  $("shortlist-status").textContent = candidates.length ? `${candidates.length} candidates shown · ${state.brief.line} · ${euroM(state.brief.budget_m)} ceiling · ${source}${weights.cr === null || weights.cr === undefined || state.brief.weights ? "" : ` (consistency ratio ${percent(weights.cr, 2)})`}` : "No candidates meet all constraints. Try a higher fee ceiling, a broader age limit or a lower playing-time share.";
  const flow = { pool: "in pool", position: "position", age: "age", budget: "budget", regular_starter: "minutes", not_dominated: "non-dominated" };
  $("filter-flow").innerHTML = Object.entries(flow).filter(([key]) => result.filtered_out?.[key] !== undefined).map(([key, label]) => `<span>${number(result.filtered_out[key], 0)} ${label}</span>`).join("");
  $("candidates-body").innerHTML = candidates.length ? candidates.map((candidate, index) => `<tr class="${index === state.selected ? "selected" : ""}"><td><span class="rank-number">${number(candidate.rank_topsis ?? index + 1, 0).padStart(2, "0")}</span></td><td><button type="button" class="player-select" data-select="${index}" aria-label="Inspect ${escapeHTML(candidate.name)}"><strong>${escapeHTML(candidate.name)}</strong><small>${escapeHTML(candidate.club_name || candidate.league_id || "")} · ${number(candidate.age, 0)} yrs</small></button></td><td>${euroM(candidate.fee_m)}</td><td class="${growthClass(candidate.pred_growth_pct)}">${signed(candidate.pred_growth_pct)}</td><td><span class="risk-pill${Number(candidate.risk) >= 0.4 ? " elevated" : ""}">${percent(candidate.risk)}</span></td><td><span class="score">${number(candidate.topsis, 3)}</span><span class="score-meter"><i style="width:${Math.max(0, Math.min(100, Number(candidate.topsis) * 100))}%"></i></span></td></tr>`).join("") : '<tr><td colspan="6" class="empty">No feasible candidates for this brief.</td></tr>';
  $("candidates-body").querySelectorAll("button").forEach((button) => button.addEventListener("click", () => { state.selected = Number(button.dataset.select); renderShortlist(); }));
  renderDetail();
}

function renderDetail() {
  const player = state.shortlist?.candidates?.[state.selected];
  if (!player) {
    $("candidate-detail").innerHTML = '<div class="empty-detail"><h2 id="detail-heading">No feasible candidate.</h2><p>Relax one constraint and rebuild to see which alternatives become available.</p></div>';
    return;
  }
  const criteria = [
    ["Estimated transfer fee", euroM(player.fee_m), "Market-value proxy, before wages"],
    ["Predicted value change", signed(player.pred_growth_pct), "Valuation update within roughly a year"],
    ["Low minutes risk", percent(player.risk), "P(under 30% of destination minutes)"],
    ["On-pitch output", `${number(player.output, 0)} / 100`, "Percentile mix within position"],
    ["Playing-time share", percent(player.minutes_share), "Share of prior-year club minutes"],
    ["Alternative WSM rank", player.rank_wsm ? `#${number(player.rank_wsm, 0)}` : "—", `Weighted sum score ${number(player.wsm, 3)}`],
  ];
  const rankNote = player.rank_wsm === player.rank_topsis ? "TOPSIS and WSM give this player the same rank." : `The methods disagree: TOPSIS ranks this player #${player.rank_topsis}, while WSM ranks them #${player.rank_wsm}. Their normalization and trade-offs differ.`;
  const gapNote = Number.isFinite(Number(player.value_gap)) && player.value_gap !== null && player.value_gap !== undefined ? `The value-gap residual is ${number(player.value_gap, 3)} log10 units; negative values indicate a lower valuation than the performance-based model estimates.` : "The shortlist combines predicted upside with performance, league context, playing time, fee and transfer risk.";
  $("candidate-detail").innerHTML = `<div class="detail-header"><div><p class="eyebrow">THE EVIDENCE BEHIND THE CANDIDATE</p><h2 id="detail-heading">${escapeHTML(player.name)}</h2><p>${escapeHTML(player.club_name || player.league_id || "")} · ${escapeHTML(player.sub_position || state.brief.line)} · age ${number(player.age, 0)}</p></div><span class="detail-rank">TOPSIS #${number(player.rank_topsis, 0)}</span></div><dl class="detail-metrics">${criteria.map(([label, value, note]) => `<div class="detail-metric"><dt>${escapeHTML(label)}</dt><dd>${escapeHTML(value)}<small>${escapeHTML(note)}</small></dd></div>`).join("")}</dl><div class="detail-notes"><p>${escapeHTML(rankNote)}</p><p>${escapeHTML(gapNote)}</p><p>Low minutes risk is an estimated historical outcome probability. It does not measure injuries, tactical fit or whether the player is available.</p></div>`;
}

function renderScenario() {
  const result = state.shortlist;
  const first = result.candidates?.[0];
  const comparison = result.comparison || {};
  const reduced = comparison.candidates?.[0];
  const card = (label, budget, player, extra = "") => `<section class="panel scenario-card ${extra}"><p class="eyebrow">${label}</p><div class="scenario-budget">${euroM(budget)}</div><h3>Highest-ranked candidate</h3><div class="scenario-player">${player ? escapeHTML(player.name) : "No feasible candidate"}</div><p>${player ? `${euroM(player.fee_m)} estimated fee · ${percent(player.risk)} low minutes risk` : "The constraints exclude all candidates in this pool."}</p></section>`;
  const note = !first ? "The original brief has no feasible candidate. Relax a constraint in the recruitment desk." : !reduced ? "A 20% smaller ceiling leaves no feasible candidate. The brief needs to change." : comparison.leader_changed ? "The leader changes when the fee ceiling falls by 20%. TOPSIS normalizes within the eligible set, so a new leader can emerge even when the previous leader is still affordable." : "The same player leads under the 20% smaller ceiling. This only tests the fee constraint; uncertainty in the fee itself remains.";
  const sensitivity = Object.entries(result.sensitivity || {}).map(([key, entry]) => `<div class="sensitivity-item"><h3>${escapeHTML(shortLabels[key] || entry.label)} · current ${percent(entry.weight)}</h3>${entry.changes?.length ? entry.changes.slice(0, 6).map((change) => `<p class="change">At ~${percent(change.at_weight)}: ${escapeHTML(change.from)} → ${escapeHTML(change.to)}</p>`).join("") : '<p>No leader change on the evaluated weight grid.</p>'}${entry.changes?.length > 6 ? `<p>${entry.changes.length - 6} additional changes on the grid.</p>` : ""}</div>`).join("");
  $("scenario-content").innerHTML = `<div class="scenario-cards">${card("YOUR CURRENT BRIEF", state.brief.budget_m, first)}${card("SCENARIO / BUDGET −20%", comparison.reduced_budget_m ?? state.brief.budget_m * 0.8, reduced, "changed")}</div><div class="panel"><p class="scenario-foot">${escapeHTML(note)}</p></div><section class="panel evidence-wide"><div class="panel-heading"><div><p class="eyebrow">ONE PRIORITY AT A TIME</p><h2>When does the leader change?</h2></div></div><p class="panel-copy">Each criterion sweeps from 0% to 100%; the remaining weights keep their relative proportions. Thresholds are approximate grid points. Names can change at ties.</p><div class="sensitivity-list">${sensitivity || '<p class="empty">No sensitivity results are available for this brief.</p>'}</div></section>`;
}

function renderEvidence() {
  const { growth = {}, risk = {}, quality = {} } = state.evidence;
  const growthTest = growth.test || {};
  const riskTest = risk.test || {};
  const regression = growthTest.regression || [];
  const model = regression.find((row) => row.method === "pred_moneyball") || {};
  const age = regression.find((row) => row.method === "pred_age_curve") || {};
  const tops = growthTest.topk_mean || [];
  const picks = tops.find((row) => row.method.startsWith("Moneyball model")) || {};
  const agePicks = tops.find((row) => row.method === "Age curve baseline") || {};
  const riskMetrics = riskTest.metrics?.p_risk || {};
  const baselineRisk = riskTest.metrics?.p_baseline || {};
  const methodNames = { pred_zero: "No-change baseline", pred_age_curve: "Age curve baseline", pred_linear: "Ridge regression", pred_model: "Gradient boosting", pred_moneyball: "Moneyball ensemble" };
  const shownMethods = tops.filter((row) => /Moneyball model|Age curve baseline|Naive rating|Whole pool/.test(row.method));
  const period = (growthTest.years || []).join("–");
  const riskPeriod = (riskTest.seasons || []).join("–");
  const rows = quality.rows || {};
  const limitations = [
    ["Historical snapshot", `Recommendations use information for ${dateLabel(state.meta.snapshot_date)}. Market-value records end ${dateLabel(state.meta.data_end)}. They do not describe the current transfer market.`],
    ["Minutes are the risk label", "Failure means less than 30% of the buying club’s league minutes over the following 12 months. It is not a direct measure of financial loss or player quality."],
    ["Observed output is contextual", "On-pitch goal difference depends on teammates and opponents. Position-specific output and league context help comparison, but do not establish a causal player effect."],
    ["Missing outcomes and selection", "Only players in covered leagues with enough minutes and a valuation enter the pool. Some selected players have no observed follow-up value; results exclude their missing outcomes."],
    ["Market value is a proxy", "Transfermarkt estimates are not transaction prices. Fees, wages, injury information, contractual availability and scouting assessments need separate verification."],
    ["Priorities are judgments", "AHP weights and squad-need rules encode assumptions. TOPSIS and WSM can disagree, and the shortlist can change when the pool or priorities change."],
    ["Static player metadata", "Position, foot and height use source profile metadata rather than fully historical profiles. Squads use the last observed league club, not verified registrations. These limit strict point-in-time interpretation."],
  ];
  const cal = riskTest.calibration_quintiles || [];
  const metricRow = (label, value, highlight = false) => `<div class="metric-bar${highlight ? " highlight" : ""}"><div class="metric-bar-title"><span>${escapeHTML(label)}</span><strong>${percent(value, 1)}</strong></div><div class="bar-track"><span style="width:${Math.max(0, Math.min(100, Number(value || 0) * 100))}%"></span></div></div>`;
  $("evidence-content").innerHTML = `<div class="evidence-stats"><section class="panel evidence-stat"><p class="eyebrow">VALUE GROWTH / TEST ${escapeHTML(period)}</p><div class="value">${number(model.spearman, 3)} <small>rank correlation</small></div><p>Age curve baseline: ${number(age.spearman, 3)}. Higher is better.</p></section><section class="panel evidence-stat"><p class="eyebrow">TOP 50 / EACH TEST YEAR</p><div class="value">${percent(picks.hit_rate, 1)} <small>hit rate</small></div><p>A hit means at least 25% observed value growth. ${percent(picks.hit_rate_missing_as_miss, 1)} when missing outcomes count as misses.</p></section><section class="panel evidence-stat"><p class="eyebrow">MINUTES RISK / TEST ${escapeHTML(riskPeriod)}</p><div class="value">${number(riskMetrics.auc, 3)} <small>AUC</small></div><p>Prior-minutes baseline: ${number(baselineRisk.auc, 3)}. ${number(riskMetrics.n, 0)} evaluated transfers.</p></section></div>
    <div class="evidence-grid"><section class="panel"><div class="panel-heading"><div><p class="eyebrow">PREDICTIVE CHECK</p><h2>Can we rank future value growth?</h2></div></div><div class="table-wrap"><table class="evidence-table"><thead><tr><th scope="col">Method</th><th scope="col">MAE (log10)</th><th scope="col">Rank corr.</th></tr></thead><tbody>${regression.map((row) => `<tr class="${row.method === "pred_moneyball" ? "highlight" : ""}"><td>${escapeHTML(methodNames[row.method] || row.method)}</td><td>${number(row.MAE, 4)}</td><td>${number(row.spearman, 3)}</td></tr>`).join("")}</tbody></table></div><p class="table-note">Walk-forward evaluation. Each forecast trains on earlier snapshots whose outcomes are known by that forecast date. Lower MAE and higher correlation are better.</p></section><section class="panel"><div class="panel-heading"><div><p class="eyebrow">DECISION CHECK</p><h2>Does the shortlist beat simple rules?</h2></div></div><div class="metric-bars">${shownMethods.map((row) => metricRow(row.method.replace(" (ridge + boosting)", "").replace("Naive rating: (G+A)/90 per €1M", "Naive output / price rating"), row.hit_rate, row.method.startsWith("Moneyball"))).join("")}</div><p class="table-note">Affordable pool: age ≤26 and market value ≤€15M. Each method selects its top 50; the whole pool is the random-pick benchmark. Missing outcomes are excluded. The edge over the age baseline is modest: ${percent(picks.hit_rate, 1)} vs ${percent(agePicks.hit_rate, 1)}. Counting missing outcomes as misses gives ${percent(picks.hit_rate_missing_as_miss, 1)} vs ${percent(agePicks.hit_rate_missing_as_miss, 1)}.</p></section></div>
    <section class="panel evidence-wide"><div class="panel-heading"><div><p class="eyebrow">PROBABILITY CHECK</p><h2>Does estimated risk match observed low minutes?</h2></div></div><div class="table-wrap"><table class="evidence-table"><thead><tr><th scope="col">Risk group</th><th scope="col">Predicted</th><th scope="col">Observed</th><th scope="col">Transfers</th></tr></thead><tbody>${cal.map((row, index) => `<tr><td>Q${index + 1}${index === cal.length - 1 ? " · highest risk" : ""}</td><td>${percent(row.predicted, 1)}</td><td>${percent(row.observed, 1)}</td><td>${number(row.n, 0)}</td></tr>`).join("")}</tbody></table></div><p class="table-note">Brier score ${number(riskMetrics.brier, 3)} vs ${number(baselineRisk.brier, 3)} for the prior-minutes baseline (lower is better). Calibration is imperfect; a probability is an estimate, not a certainty.</p></section>
    <section class="panel evidence-wide"><div class="panel-heading"><div><p class="eyebrow">DATA AUDIT</p><h2>What is the evidence built on?</h2></div></div><p class="quality-line"><strong>${number(rows.players?.clean, 0)}</strong> player profiles · <strong>${number(rows.appearances?.clean, 0)}</strong> appearance rows · <strong>${number(rows.player_valuations?.clean, 0)}</strong> valuations · <strong>${number(quality.coverage?.length, 0)}</strong> covered domestic leagues.<br>Missing height: ${number(quality.players?.missing_height, 0)} profiles. Missing foot: ${number(quality.players?.missing_foot, 0)}. Source tables join on stable player, club and match IDs.</p></section>
    <section class="panel evidence-wide"><div class="panel-heading"><div><p class="eyebrow">READ BEFORE USING THE RANKING</p><h2>What the evidence cannot tell us</h2></div></div><div class="limitations">${limitations.map(([title, text]) => `<div class="limitation"><h3>${title}</h3><p>${escapeHTML(text)}</p></div>`).join("")}</div></section>`;
}

function exportCSV() {
  const candidates = state.shortlist?.candidates || [];
  if (!candidates.length) return;
  const keys = ["rank_topsis", "name", "club_name", "league_id", "age", "fee_m", "pred_growth_pct", "risk", "output", "minutes_share", "topsis", "rank_wsm", "wsm"];
  const cell = (value) => {
    let text = String(value ?? "");
    if (/^[=+@\t\r]/.test(text) || (text.startsWith("-") && !Number.isFinite(Number(text)))) text = `'${text}`;
    return `"${text.replace(/"/g, '""')}"`;
  };
  const csv = [keys, ...candidates.map((row) => keys.map((key) => row[key]))].map((row) => row.map(cell).join(",")).join("\r\n");
  const url = URL.createObjectURL(new Blob(["\ufeff", csv], { type: "text/csv;charset=utf-8" }));
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = `moneyball-shortlist-${String(state.meta.snapshot_date).slice(0, 10)}.csv`;
  anchor.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

document.querySelectorAll("[data-view]").forEach((button) => button.addEventListener("click", () => showView(button.dataset.view)));
document.querySelectorAll('[role="tab"]').forEach((tab) => tab.addEventListener("keydown", (event) => {
  const keys = ["ArrowLeft", "ArrowRight", "Home", "End"];
  if (!keys.includes(event.key)) return;
  event.preventDefault();
  const views = ["shortlist", "scenario", "evidence"];
  const index = views.indexOf(tab.dataset.view);
  const next = event.key === "Home" ? 0 : event.key === "End" ? 2 : (index + (event.key === "ArrowRight" ? 1 : -1) + 3) % 3;
  showView(views[next], true);
}));
$("scout-form").addEventListener("submit", (event) => { event.preventDefault(); buildShortlist(); });
$("club-select").addEventListener("change", loadClub);
$("line-select").addEventListener("change", () => { if (state.club) renderClub(); markDirty(); });
$("budget").addEventListener("input", markDirty);
$("max-age").addEventListener("input", markDirty);
$("min-share").addEventListener("input", () => { $("share-value").textContent = `${$("min-share").value}%`; markDirty(); });
$("reset-weights").addEventListener("click", () => { if (!state.meta) return; state.customWeights = false; renderWeights(); markDirty(); });
$("download-csv").addEventListener("click", exportCSV);

async function init() {
  try {
    state.meta = await api("/api/meta");
    $("snapshot-label").textContent = `Snapshot · ${dateLabel(state.meta.snapshot_date)}`;
    $("club-select").innerHTML = state.meta.clubs.map((club) => `<option value="${Number(club.club_id)}">${escapeHTML(club.name)}</option>`).join("");
    $("club-select").value = String(state.meta.default_club_id);
    if (!$("club-select").value && state.meta.clubs.length) $("club-select").selectedIndex = 0;
    $("club-select").disabled = false;
    $("line-select").innerHTML = state.meta.lines.map((line) => `<option>${escapeHTML(line)}</option>`).join("");
    $("line-select").value = "Central midfield";
    $("line-select").disabled = false;
    renderWeights();
    const evidenceLoad = api("/api/evidence").then((data) => { state.evidence = data; renderEvidence(); }).catch((error) => { $("evidence-content").innerHTML = `<div class="panel empty">${escapeHTML(error.message)}</div>`; });
    await loadClub();
    await evidenceLoad;
  } catch (error) {
    globalStatus(`${error.message} Reload this page after the API is ready.`, true);
  }
}

init();

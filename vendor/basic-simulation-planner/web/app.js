// Static Simulation Planner viewer. Plain canvas 2D; the server does all planning.
// World frame: x right, y up, metres. Heading psi: degrees clockwise from +y (screen up).
"use strict";

const $ = (id) => document.getElementById(id);
const canvas = $("canvas");
const ctx = canvas.getContext("2d");

const C = {                       // colours chosen to stand out on the light-blue rho map
  plan: "#ff7a00", localGoal: "#ff7a00", goal: "#e0007a", zero: "#6a1bb0", trail: "#111",
  inspected: "#00b3ff", window: "#333",
};

const S = {
  rec: null, defaults: null, step: 0, plan: 0, trace: null, traceIdx: null, expShown: 0,
  layerImg: null, layerKey: "", vehImgs: new Map(), view: { s: 8, ox: 40, oy: 600 },
  playing: false, selected: null,
};

// ---------- helpers ----------------------------------------------------------------------
const api = async (path, opts) => {
  const r = await fetch(path, opts);
  const body = r.headers.get("content-type")?.includes("json") ? await r.json() : await r.blob();
  if (!r.ok) throw new Error(body.error || r.statusText);
  return body;
};
const W2S = (x, y) => [S.view.ox + x * S.view.s, S.view.oy - y * S.view.s];
const S2W = (sx, sy) => [(sx - S.view.ox) / S.view.s, (S.view.oy - sy) / S.view.s];
const hueOfPsi = (psi) => `hsl(${(psi % 360 + 360) % 360}, 75%, 48%)`;
const fmt = (v, d = 2) => (v === null || v === undefined ? "—" : typeof v === "number" ? v.toFixed(d) : v);
const loadImg = (blob) => new Promise((ok, fail) => {
  const img = new Image(); img.onload = () => ok(img); img.onerror = fail; img.src = URL.createObjectURL(blob);
});

function setStatus(t, cls = "") { $("status").textContent = t; $("status").className = cls || "dim"; }

const SOURCE_NOTES = {
  worst: "Each cell gets its lowest ρ over all data headings and both axes (Fan Eq. 11). The planner " +
    "ignores heading: anything it allows is safe however the vehicle drives through it. " +
    "Layer: <b>worst ρ</b>, a fixed map.",
  heading: "Each cell is costed at the heading the vehicle actually drives through it (each axis " +
    "interpolated linearly between data headings, ψ mod 180). A cell unsafe at some headings can be " +
    "used at others. Layer: <b>ρ at the vehicle's heading</b>, which changes as the vehicle turns; " +
    "that is the map the planner sees for straight-ahead motion.",
};
const LAYER_NOTES = {
  rho_worst: "ρ worst over headings. Red < 1 (impassable), white = 1, blue > 1.",
  rho_vehicle: "ρ at the vehicle's current heading; follows playback (5° steps).",
  rho_psi: "ρ at a fixed heading ψ.",
  heading_dependent: "Purple: unsafe (ρ < τ_safe) on the worst map but safe at some heading. Only the heading-aware planner can use these.",
  lethal: "Black: forbidden at every heading at the current λ.",
  friction: "Friction μ; darker = lower. With the dynamic check on, turns with v²/R > min(μ g, a_y^T) are forbidden there.",
};

// ---------- setup ------------------------------------------------------------------------
async function init() {
  const s = await api("/api/scenarios");
  S.defaults = s.defaults;
  S.vehicle = s.vehicle;
  $("scenario").innerHTML = s.scenarios.map((n) => `<option>${n}</option>`).join("");
  $("scenario").value = s.scenarios.includes("wall_door") ? "wall_door" : s.scenarios[0];
  $("source").value = s.defaults.costfield.map_source;
  $("lam").value = s.defaults.costfield.risk_lambda;
  $("window").value = s.defaults.planner.window_m;
  $("escape").value = s.defaults.planner.escape_check_m;
  $("reverse").checked = s.defaults.planner.allow_reverse;
  $("geom").checked = s.defaults.costfield.geometric_check;
  $("geom-model").value = s.defaults.costfield.geometric_model;
  $("dyn").checked = s.defaults.costfield.dynamic_check;
  const layers = { rho_vehicle: "ρ at the vehicle's heading", ...s.layers };
  $("layer").innerHTML = `<option value="">none</option>` +
    Object.entries(layers).map(([k, v]) => `<option value="${k}">${k}: ${v}</option>`).join("");
  sourceChanged();
  updateLamNote();
  updateLatNote();
  resize();
}

function sourceChanged() {
  const src = $("source").value;
  $("source-note").innerHTML = SOURCE_NOTES[src];
  $("layer").value = src === "worst" ? "rho_worst" : "rho_vehicle";
  loadLayer();
}

function updateLatNote() {
  // Mirrors ssp/lattice.py turning_radii and ssp/costfield.py.
  const v = S.vehicle, kmh = S.defaults.vehicle.speed_kmh, on = $("geom").checked;
  const kin = $("geom-model").value === "kinematic";
  const R = kin ? v.R_kinematic_m : v.R_steady_state_m;
  const model = kin ? `1a: Ackermann at δ_max ${fmt(v.max_steer_bicycle_deg, 1)}°`
    : `1b: (L + K_us v²/g) / δ_max, K_us ${fmt(v.K_us_rad, 4)} rad at ${kmh} km/h`;
  const base = on ? R : S.defaults.lattice.free_turning_radius_m;
  const radii = [base, ...(v.R_dynamic_design_m > base || !on ? [v.R_dynamic_design_m] : [])];
  const geom = on
    ? `<b>Geometric on</b>: primitives are generated at R = ${fmt(R, 2)} m (model ${model}), and every cell is checked against it.`
    : `<b>Geometric off</b>: primitives are generated at R = ${fmt(base, 2)} m, tighter than the vehicle can steer (model ${model} needs ${fmt(R, 2)} m).`;
  const dyn = $("dyn").checked
    ? `<b>Dynamic on</b>: rejects cells where a_y = v²/R exceeds μ g (slide) or a_y^T = ${fmt(v.a_rollover_mps2, 2)} m/s² ` +
      `(roll over; static stability factor ${fmt(v.static_stability_factor, 2)}). At μ = ${v.design_mu}: R ≥ ${fmt(v.R_dynamic_design_m, 2)} m.`
    : `<b>Dynamic off</b>: friction and rollover are ignored.`;
  $("lat-note").innerHTML = `${geom}<br>${dyn}<br><span class="dim">Lattice radii: ${radii.map((r) => fmt(r, 2)).join(", ")} m. ` +
    `Mass, CG height and cornering stiffness are placeholders (config/vehicle.toml).</span>`;
}

function updateLamNote() {
  const cf = S.defaults.costfield;
  const lam = +$("lam").value;
  $("lam-val").textContent = lam.toFixed(2);
  const lethal = cf.tau_safe - lam * (cf.tau_safe - cf.tau_min);
  $("lam-note").textContent = `Forbidden below ρ = ${lethal.toFixed(2)}. Cells between that and ρ = ${cf.tau_safe} ` +
    `are allowed at up to (1 + ${cf.risk_weight})× the cost per metre. λ = 0: no risk.`;
}

// ---------- running ----------------------------------------------------------------------
async function runSim() {
  $("busy").hidden = false;
  setStatus("Running…");
  try {
    const rec = await api("/api/run", {
      method: "POST",
      body: JSON.stringify({
        scenario: $("scenario").value,
        compare_zero: $("compare").checked,
        overrides: {
          "costfield.map_source": $("source").value,
          "costfield.risk_lambda": +$("lam").value,
          "planner.window_m": +$("window").value,
          "planner.escape_check_m": +$("escape").value,
          "planner.allow_reverse": $("reverse").checked,
          "costfield.geometric_check": $("geom").checked,
          "costfield.geometric_model": $("geom-model").value,
          "costfield.dynamic_check": $("dyn").checked,
        },
      }),
    });
    S.rec = rec;
    S.step = 0; S.plan = 0; S.trace = null; S.traceIdx = null; S.selected = null;
    S.vehImgs = new Map(); S.layerKey = "";
    $("step").max = rec.steps.length - 1;
    $("step").value = 0;
    $("scenario-desc").textContent = rec.world.description;
    showMetrics();
    fitView();
    await setStep(0);
    await loadLayer();
    const m = rec.metrics;
    setStatus(`${rec.world.scenario}: ${m.outcome}, ${fmt(m.length_m, 1)} m, ${m.replans} plans, ${rec.wall_time_s.toFixed(1)} s`,
              m.success ? "ok" : "bad");
    $("inspect").innerHTML = "Click near an expanded node (a dot) in the search tree.";
    $("inspect").className = "small dim";
  } catch (e) {
    setStatus(`Run failed: ${e.message}`, "bad");
  } finally {
    $("busy").hidden = true;
  }
}

function showMetrics() {
  const m = S.rec.metrics, w = S.rec.world, cmp = S.rec.compare;
  const rows = [
    ["outcome", `<span class="${m.success ? "ok" : "bad"}">${m.outcome}</span>`],
    ["length / straight line", `${fmt(m.length_m, 1)} / ${fmt(m.straight_line_m, 1)} m`],
    ["time at speed", `${fmt(m.time_s_at_speed, 1)} s`],
    ["min true ρ (heading-aware)", fmt(m.min_rho_true, 3)],
    ["length at true ρ < 1", `${fmt(m.length_rho_true_lt_1_m, 2)} m`],
    ["length at true ρ < τ_safe", `${fmt(m.length_rho_true_lt_tau_safe_m, 2)} m`],
    ["length passable only by heading", `${fmt(m.exploit_length_m, 2)} m`],
    ["reverse length; gear changes", `${fmt(m.reverse_length_m, 1)} m; ${m.gear_changes}`],
    ["heading change", `${fmt(m.heading_change_deg, 0)}°`],
    ["replans; plan time mean / p95", `${m.replans}; ${fmt(m.plan_time_mean_s * 1000, 0)} / ${fmt(m.plan_time_p95_s * 1000, 0)} ms`],
    ["expansions mean / max", `${fmt(m.expansions_mean, 0)} / ${m.expansions_max}`],
    ["dead-end check; local goals rejected", `${S.rec.config.planner.escape_check_m > 0 ? `${S.rec.config.planner.escape_check_m} m` : "off"}; ${m.dead_ends_rejected}`],
    ["geometric check", w.checks.geometric_check
      ? `on: ${w.checks.geometric_model === "kinematic" ? "1a kinematic" : "1b steady-state"}, R ≥ ${fmt(w.checks.R_geom_m, 2)} m`
      : `off (model ${w.checks.geometric_model === "kinematic" ? "1a" : "1b"}: R ≥ ${fmt(w.checks.R_geom_m, 2)} m)`],
    ["dynamic check", `${w.checks.dynamic_check ? "on" : "off"}: a_y ≤ min(μ g, ${fmt(w.checks.a_rollover_mps2, 2)} m/s²)`],
    ["tightest turn; peak a_y", `${fmt(m.min_radius_driven_m, 2)} m; ${fmt(m.max_lateral_accel_mps2, 2)} m/s²`],
    ["length tighter than model / sliding / rolling over", `<span class="${m.length_tighter_than_model_m + m.length_slide_m + m.length_rollover_m > 0 ? "bad" : ""}">` +
      `${fmt(m.length_tighter_than_model_m, 1)} / ${fmt(m.length_slide_m, 1)} / ${fmt(m.length_rollover_m, 1)} m</span>`],
    ["lattice", `${w.lattice.primitives} primitives, R = ${w.lattice.turning_radii_m.map((r) => fmt(r, 2)).join(", ")} m`],
  ];
  if (cmp) {
    rows.push([`<b style="color:${C.zero}">λ = 0 run</b>`, `${cmp.outcome}, ${fmt(cmp.metrics.length_m, 1)} m, min ρ ${fmt(cmp.metrics.min_rho_true, 2)}`]);
  }
  $("metrics").innerHTML = `<table>${rows.map(([k, v]) => `<tr><td>${k}</td><td>${v}</td></tr>`).join("")}</table>`;
  $("metrics").hidden = false;
}

// ---------- layers -----------------------------------------------------------------------
async function loadLayer() {
  const name = $("layer").value;
  $("psi-row").hidden = name !== "rho_psi";
  $("layer-note").textContent = LAYER_NOTES[name] || "";
  drawLegend();
  if (!S.rec || !name) { S.layerImg = null; draw(); return; }
  let psi = +$("psi").value, reqName = name;
  if (name === "rho_vehicle") {
    reqName = "rho_psi";
    psi = (Math.round(S.rec.steps[S.step][2] / 5) * 5) % 180;
  }
  const key = `${reqName}:${reqName === "rho_psi" ? psi : ""}`;
  if (key === S.layerKey && S.layerImg) return;
  if (name === "rho_vehicle" && S.vehImgs.has(psi)) {
    S.layerImg = S.vehImgs.get(psi); S.layerKey = key; draw(); return;
  }
  const img = await loadImg(await api(`/api/layer?run=${S.rec.id}&name=${reqName}&psi=${psi}`));
  if (name === "rho_vehicle") S.vehImgs.set(psi, img);
  S.layerImg = img; S.layerKey = key;
  draw();
}

// ---------- stepping ---------------------------------------------------------------------
async function setStep(n, share = true) {
  if (!S.rec) return;
  S.step = Math.max(0, Math.min(n, S.rec.steps.length - 1));
  $("step").value = S.step;
  const p = S.rec.step_plan[S.step];
  if (p !== S.plan || !S.trace) await setPlan(p, false);
  if ($("layer").value === "rho_vehicle") await loadLayer();
  updateStepInfo();
  draw();
  if (share) sendStep();
}

async function setPlan(p, moveStep = true) {
  S.plan = p;
  S.selected = null;
  const t = await api(`/api/trace?run=${S.rec.id}&plan=${p}`);
  S.trace = t.expansions;
  S.traceIdx = new Map(S.trace.map((e, n) => [`${e[0]},${e[1]},${e[2]}`, n]));
  $("exp").max = S.trace.length;
  $("exp").value = S.trace.length;
  S.expShown = S.trace.length;
  $("exp-val").textContent = `${S.trace.length} / ${S.trace.length}`;
  if (moveStep) {
    S.step = S.rec.plans[p].step;
    $("step").value = S.step;
    if ($("layer").value === "rho_vehicle") await loadLayer();
    sendStep();
  }
  updateStepInfo();
  draw();
}

function updateStepInfo() {
  const pl = S.rec.plans[S.plan];
  const [x, y, psi] = S.rec.steps[S.step];
  let html = `Step ${S.step} / ${S.rec.steps.length - 1} · vehicle (${x.toFixed(1)}, ${y.toFixed(1)}) m, facing ψ ${psi.toFixed(1)}°<br>` +
    `Plan ${S.plan + 1} / ${S.rec.plans.length}: <b>${pl.status}</b> (${pl.status === "goal" ? "reaches the goal" : "exits the search window"}), ` +
    `${pl.prims.length} primitives${pl.reverse.some(Boolean) ? ` (${pl.reverse.filter(Boolean).length} reverse)` : ""}, ` +
    (pl.stats.committed ? "no search: following the plan that reached the goal" :
      `${pl.stats.expansions} expansions, ${(pl.stats.time_s * 1000).toFixed(0)} ms`) +
    (pl.rejected.length ? `<br><span class="warn">${pl.rejected.length} local goal${pl.rejected.length > 1 ? "s" : ""} rejected as dead ends (grey ✕); ` +
      `dead-end checks took ${(pl.stats.escape_time_s * 1000).toFixed(0)} ms</span>` : "");
  const sh = S.rec.compare?.shadow?.[S.plan];
  if (sh) {
    html += `<br><span style="color:${C.zero}">λ = 0 from here: ${sh.status}${sh.note ? ` (${sh.note})` : ""}` +
      `${sh.prims.length ? `, ${sh.prims.length} primitives` : ""}</span>`;
  }
  $("step-info").innerHTML = html;
}

// ---------- drawing ----------------------------------------------------------------------
function resize() {
  const r = canvas.getBoundingClientRect();
  canvas.width = r.width * devicePixelRatio;
  canvas.height = r.height * devicePixelRatio;
  ctx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
  draw();
}

function fitView() {
  const w = S.rec.world, r = canvas.getBoundingClientRect();
  if (r.width < 50 || r.height < 50) return;             // not laid out yet; the ResizeObserver refits
  S.userMoved = false;
  const Wm = w.cols * w.cell_m, Hm = w.rows * w.cell_m;
  S.view.s = Math.min((r.width - 40) / Wm, (r.height - 40) / Hm);
  S.view.ox = (r.width - Wm * S.view.s) / 2;
  S.view.oy = (r.height + Hm * S.view.s) / 2;
}

function polyline(pts, style, width, dash = null, outline = null) {
  const trace = () => {
    ctx.beginPath();
    pts.forEach(([x, y], n) => { const [sx, sy] = W2S(x, y); n ? ctx.lineTo(sx, sy) : ctx.moveTo(sx, sy); });
  };
  ctx.setLineDash(dash || []);
  if (outline) { trace(); ctx.strokeStyle = outline; ctx.lineWidth = width + 2.5; ctx.stroke(); }
  trace(); ctx.strokeStyle = style; ctx.lineWidth = width; ctx.stroke();
  ctx.setLineDash([]);
}

function primWorld(pid, i, j) {
  const res = S.rec.world.cell_m;
  return S.rec.world.prims[pid].map(([x, y]) => [(i + x) * res, (j + y) * res]);
}

function drawPlan(plan, colour, width) {
  plan.path.forEach((seg, n) => polyline(seg, colour, width, plan.reverse[n] ? [8, 5] : null, "rgba(0,0,0,0.65)"));
}

function diamond(x, y, r, fill, label) {
  const [sx, sy] = W2S(x, y);
  ctx.beginPath(); ctx.moveTo(sx, sy - r); ctx.lineTo(sx + r, sy); ctx.lineTo(sx, sy + r); ctx.lineTo(sx - r, sy); ctx.closePath();
  ctx.fillStyle = fill; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = "#000"; ctx.stroke();
  if (label) tag(sx + r + 4, sy, label, fill);
}

function cross(x, y, r) {
  const [sx, sy] = W2S(x, y);
  ctx.beginPath(); ctx.moveTo(sx - r, sy - r); ctx.lineTo(sx + r, sy + r); ctx.moveTo(sx - r, sy + r); ctx.lineTo(sx + r, sy - r);
  ctx.strokeStyle = "#000"; ctx.lineWidth = 4; ctx.stroke();
  ctx.strokeStyle = "#bbb"; ctx.lineWidth = 2; ctx.stroke();
}

function tag(sx, sy, text, colour) {
  ctx.font = "bold 12px system-ui, sans-serif";
  const w = ctx.measureText(text).width + 8;
  ctx.fillStyle = "rgba(255,255,255,0.9)"; ctx.fillRect(sx, sy - 9, w, 18);
  ctx.strokeStyle = colour; ctx.lineWidth = 1.5; ctx.strokeRect(sx, sy - 9, w, 18);
  ctx.fillStyle = "#000"; ctx.textBaseline = "middle"; ctx.fillText(text, sx + 4, sy);
}

function draw() {
  const r = canvas.getBoundingClientRect();
  ctx.clearRect(0, 0, r.width, r.height);
  if (!S.rec) return;
  const w = S.rec.world, res = w.cell_m;
  // Map extent and layer.
  const [x0, y0] = W2S(-res / 2, (w.rows - 0.5) * res);
  const wpx = w.cols * res * S.view.s, hpx = w.rows * res * S.view.s;
  ctx.fillStyle = "rgba(128,128,128,0.15)"; ctx.fillRect(x0, y0, wpx, hpx);
  if (S.layerImg) {
    ctx.imageSmoothingEnabled = false;
    ctx.globalAlpha = +$("opacity").value;
    ctx.drawImage(S.layerImg, x0, y0, wpx, hpx);
    ctx.globalAlpha = 1;
  }
  const plan = S.rec.plans[S.plan];
  // Search window.
  if ($("show-window").checked) {
    const [i, j] = plan.start, half = S.rec.config.planner.window_m / 2;
    const [a, b] = W2S(i * res - half, j * res + half);
    ctx.setLineDash([6, 4]); ctx.strokeStyle = C.window; ctx.lineWidth = 1;
    ctx.strokeRect(a, b, 2 * half * S.view.s, 2 * half * S.view.s); ctx.setLineDash([]);
  }
  // Search tree of the active plan.
  if ($("show-tree").checked && S.trace) {
    const n = S.expShown, mode = $("tree-colour").value;
    let gmax = 1e-9;
    for (let q = 0; q < n; q++) gmax = Math.max(gmax, S.trace[q][3]);
    for (let q = 0; q < n; q++) {
      const e = S.trace[q];
      if (e[5] < 0) continue;
      const col = mode === "order" ? `hsl(${240 - 240 * (q / Math.max(1, S.trace.length - 1))}, 75%, 45%)`
        : mode === "g" ? `hsl(${240 - 240 * (e[3] / gmax)}, 75%, 45%)` : hueOfPsi(w.headings_psi_deg[e[2]]);
      polyline(primWorld(e[8], e[5], e[6]), col, 1, e[9] ? [4, 3] : null);
    }
    ctx.fillStyle = "#222";
    for (let q = 0; q < n; q++) {
      const [sx, sy] = W2S(S.trace[q][0] * res, S.trace[q][1] * res);
      ctx.fillRect(sx - 1.5, sy - 1.5, 3, 3);
    }
    if (n > 0 && n < S.trace.length) {
      const e = S.trace[n - 1], [sx, sy] = W2S(e[0] * res, e[1] * res);
      ctx.strokeStyle = "#000"; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(sx, sy, 7, 0, 2 * Math.PI); ctx.stroke();
    }
  }
  // lambda = 0 comparison.
  const cmp = S.rec.compare;
  if (cmp) {
    polyline(cmp.steps, C.zero, 2.5, [10, 6]);
    const sh = cmp.shadow[S.plan];
    if (sh && sh.path.length) {
      drawPlan(sh, C.zero, 3);
      const t = sh.nodes[sh.nodes.length - 1];
      diamond(t[0] * res, t[1] * res, 7, C.zero, null);
    }
  }
  // Executed trail, local plan, local goals.
  if ($("show-trail").checked) polyline(S.rec.steps.slice(0, S.step + 1), C.trail, 2.5);
  if ($("show-plan").checked) {
    for (let p = 0; p < S.plan; p++) {                     // where earlier local goals were
      const t = S.rec.plans[p].nodes.at(-1), [sx, sy] = W2S(t[0] * res, t[1] * res);
      ctx.fillStyle = C.localGoal; ctx.globalAlpha = 0.6; ctx.beginPath(); ctx.arc(sx, sy, 3.5, 0, 2 * Math.PI); ctx.fill(); ctx.globalAlpha = 1;
    }
    for (const [ri, rj] of plan.rejected) cross(ri * res, rj * res, 6);   // local goals rejected as dead ends
    drawPlan(plan, C.plan, 3.5);
    const t = plan.nodes.at(-1);
    // When the plan reaches the goal, the local goal sits under the GOAL marker: no second label.
    if (plan.prims.length) diamond(t[0] * res, t[1] * res, 9, C.localGoal, plan.status === "goal" ? null : "local goal");
  }
  // Inspected edge.
  if (S.selected && S.selected.e[5] >= 0) {
    const e = S.selected.e;
    polyline(primWorld(e[8], e[5], e[6]), C.inspected, 4, e[9] ? [8, 5] : null, "#000");
  }
  // Global goal.
  const [gx, gy] = W2S(...w.goal_m);
  const tolPx = S.rec.config.planner.goal_tolerance_m * S.view.s;
  ctx.beginPath(); ctx.arc(gx, gy, Math.max(11, tolPx), 0, 2 * Math.PI);
  ctx.fillStyle = C.goal; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = "#fff"; ctx.stroke();
  ctx.lineWidth = 1.5; ctx.strokeStyle = "#000"; ctx.stroke();
  tag(gx + Math.max(11, tolPx) + 5, gy, "GOAL", C.goal);
  // Vehicle.
  const [vx, vy, vpsi] = S.rec.steps[S.step];
  drawVehicle(vx, vy, vpsi);
}

// Vehicle footprint: wheel envelope around the rear-axle reference point (vehicle.footprint).
function drawVehicle(x, y, psi) {
  const fp = S.rec.world.footprint, a = (psi * Math.PI) / 180;
  const f = [Math.sin(a), Math.cos(a)], l = [-Math.cos(a), Math.sin(a)];      // forward, left (world)
  const P = (u, v) => W2S(x + f[0] * u + l[0] * v, y + f[1] * u + l[1] * v);   // u forward, v left (m)
  const poly = (pts, fill, stroke, lw) => {
    ctx.beginPath(); pts.forEach((p, n) => (n ? ctx.lineTo(...p) : ctx.moveTo(...p))); ctx.closePath();
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }
  };
  const hw = fp.half_width_m;
  poly([P(-fp.rear_m, hw), P(fp.front_m, hw), P(fp.front_m, -hw), P(-fp.rear_m, -hw)], "rgba(255,255,255,0.85)", "#000", 1.5);
  // Wheels on both axles.
  const tr = fp.tire_radius_m, tw = fp.tire_width_m / 2, yW = fp.track_width_m / 2;
  for (const ax of [0, fp.wheelbase_m]) for (const side of [yW, -yW]) {
    poly([P(ax - tr, side + tw), P(ax + tr, side + tw), P(ax + tr, side - tw), P(ax - tr, side - tw)], "#333", null, 0);
  }
  // Front: a filled wedge on the front edge.
  poly([P(fp.front_m, hw * 0.8), P(fp.front_m + 0.5, 0), P(fp.front_m, -hw * 0.8)], "#e0007a", "#000", 1);
  // Reference point.
  const [sx, sy] = W2S(x, y);
  ctx.fillStyle = "#000"; ctx.beginPath(); ctx.arc(sx, sy, 2.5, 0, 2 * Math.PI); ctx.fill();
  if ((fp.front_m + fp.rear_m) * S.view.s < 12) {          // too small to read: add an arrow
    const [tx, ty] = P(4 / S.view.s * 3, 0);
    ctx.strokeStyle = "#000"; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(tx, ty); ctx.stroke();
  }
}

function gradient(stops) {
  return `<span class="bar" style="background:linear-gradient(90deg,${stops.join(",")})"></span>`;
}

function drawLegend() {
  const mode = $("tree-colour").value;
  const tree = {
    order: `${gradient(["hsl(240,75%,45%)", "hsl(120,75%,45%)", "hsl(0,75%,45%)"])} tree: expanded first (blue) → last (red)`,
    g: `${gradient(["hsl(240,75%,45%)", "hsl(120,75%,45%)", "hsl(0,75%,45%)"])} tree: low → high cost-to-come g`,
    heading: `${gradient([0, 60, 120, 180, 240, 300, 360].map((h) => `hsl(${h},75%,48%)`))} tree: node heading ψ 0° → 360° (hue = ψ)`,
  }[mode];
  const layer = $("layer").value;
  const rhoBar = ["#a50026", "#f46d43", "#fee090", "#ffffff", "#abd9e9", "#4575b4", "#313695"];
  const layerLine = layer.startsWith("rho") ? `${gradient(rhoBar)} ρ: 0 (red) · 1 (white) · ≥ 3.4 (blue)` : (LAYER_NOTES[layer] || "");
  $("legend").innerHTML = [
    layerLine,
    tree,
    `<b style="color:${C.plan}">━</b> local plan (dashed = reverse) · <b style="color:${C.localGoal}">◆</b> local goal (dots: earlier ones) · <b style="color:#999">✕</b> rejected dead end · ` +
    `<b style="color:${C.goal}">●</b> GOAL · <b>━</b> executed`,
    S.rec?.compare ? `<b style="color:${C.zero}">┅</b> λ = 0 full run · <b style="color:${C.zero}">━ ◆</b> λ = 0 local plan from the same spot` : "",
    `vehicle: wheel envelope, <b style="color:#e0007a">▶</b> front, dot = rear-axle reference · <b style="color:${C.inspected}">━</b> inspected edge`,
  ].filter(Boolean).join("<br>");
}

// ---------- inspector --------------------------------------------------------------------
async function inspectAt(sx, sy) {
  if (!S.trace) return;
  const [x, y] = S2W(sx, sy), res = S.rec.world.cell_m;
  let best = null, bd = Infinity;
  for (let q = 0; q < S.expShown; q++) {
    const e = S.trace[q], d = Math.hypot(e[0] * res - x, e[1] * res - y);
    if (d < bd) { bd = d; best = q; }
  }
  if (best === null || bd * S.view.s > 14) return;
  const e = S.trace[best];
  S.selected = { q: best, e };
  const psi = S.rec.world.headings_psi_deg;
  let html = `<b>Node (${e[0]}, ${e[1]}) cells = (${(e[0] * res).toFixed(1)}, ${(e[1] * res).toFixed(1)}) m, facing ψ ${psi[e[2]].toFixed(1)}°</b><br>` +
    `Expanded #${best + 1} · g = ${e[3].toFixed(3)} · h = ${e[4].toFixed(3)} · f = ${(e[3] + e[4]).toFixed(3)}`;
  if (e[5] < 0) { $("inspect").innerHTML = html + "<br>Start node of this plan."; $("inspect").className = "small"; draw(); return; }
  const parent = S.trace[S.traceIdx.get(`${e[5]},${e[6]},${e[7]}`)];
  const d = await api(`/api/edge?run=${S.rec.id}&i=${e[5]}&j=${e[6]}&k=${e[7]}&prim=${e[8]}&rev=${e[9]}` +
                      `&parent_prim=${parent ? parent[8] : -1}`);
  const ck = d.checks;
  const failsCheck = (r) => (ck.geometric_check && r.too_tight) || (ck.dynamic_check && r.over_accel);
  const failsOff = (r) => (!ck.geometric_check && r.too_tight) || (!ck.dynamic_check && r.over_accel);
  const rowClass = (r) => (r.lethal || failsCheck(r) ? "lethal" : failsOff(r) ? "would-fail" : "");
  const rows = d.rows.map((r) => r.inside ? `<tr class="${rowClass(r)}"><td>${r.k}</td><td>${r.x_m.toFixed(1)}</td><td>${r.y_m.toFixed(1)}</td>` +
    `<td>${r.psi_deg.toFixed(0)}</td><td>${r.rho_lg.toFixed(2)}</td><td>${r.rho_lr.toFixed(2)}</td><td>${r.rho_worst.toFixed(2)}</td><td><b>${r.rho.toFixed(2)}</b></td>` +
    `<td>${r.phi.toFixed(2)}</td><td>${r.mu.toFixed(2)}</td><td>${r.R_m === null ? "∞" : r.R_m.toFixed(2)}</td>` +
    `<td>${r.a_lat.toFixed(2)}</td><td>${r.a_lim.toFixed(2)}${r.a_lim_by === "rollover" ? "ᵀ" : ""}</td>` +
    `<td>${r.ds_m.toFixed(3)}</td><td>${r.term.toFixed(3)}</td><td>${r.running.toFixed(3)}</td></tr>`
    : `<tr class="lethal"><td>${r.k}</td><td colspan="15">off the map</td></tr>`).join("");
  const inside = d.rows.filter((r) => r.inside);
  const reasons = [
    d.rows.some((r) => !r.inside) && "leaves the map",
    inside.some((r) => r.lethal) && `ρ below τ_lethal ${d.tau_lethal.toFixed(2)}`,
    ck.geometric_check && inside.some((r) => r.too_tight) && `turn tighter than R = ${ck.R_geom_m.toFixed(2)} m (geometric)`,
    ck.dynamic_check && inside.some((r) => r.over_accel) && "a_y above the slide or rollover limit (dynamic)",
  ].filter(Boolean);
  const gParent = parent ? parent[3] : 0;
  html += `<p>Edge from (${e[5]}, ${e[6]}, facing ψ ${psi[e[7]].toFixed(1)}°): primitive ${d.prim.id}, ${d.reverse ? "<b>reverse</b>, " : ""}` +
    `${d.prim.is_arc ? `${d.prim.left_turn ? "left" : "right"} arc R ${d.prim.radius_m.toFixed(2)} m` : "straight"}, ${d.prim.length_m.toFixed(2)} m.<br>` +
    `One row per cell crossed. ψ is the heading of travel in that cell; ρ_lg and ρ_lr are interpolated to it. ` +
    `ρ is what the planner used (${S.rec.config.costfield.map_source === "worst" ? "the worst-heading value" : "min of ρ_lg, ρ_lr"}). ` +
    `term = ds · (1 + ${d.risk_weight} · φ(ρ)). R = turning radius in the cell, a_y = v²/R, ` +
    `a_lim = min(μ g, a_y^T) (ᵀ: rollover binds). Red: fails a check that is on; orange: would fail a check that is off.</p>` +
    `<div class="scroll"><table><tr><th>cell</th><th>x</th><th>y</th><th>ψ</th><th>ρ_lg</th><th>ρ_lr</th><th>ρ worst</th><th>ρ</th><th>φ</th><th>μ</th><th>R</th><th>a_y</th><th>a_lim</th><th>ds</th><th>term</th><th>Σ</th></tr>${rows}</table></div>` +
    `<p>Σ terms = <b>${d.raw_cost.toFixed(3)}</b> × multiplier ${d.turn_multiplier.toFixed(3)} ` +
    `(turn${d.reverse ? " × reverse" : ""}) = edge <b>${d.edge_cost.toFixed(3)}</b><br>` +
    `g(parent) ${gParent.toFixed(3)} + edge ${d.edge_cost.toFixed(3)} = <b>${(gParent + d.edge_cost).toFixed(3)}</b> ` +
    `(recorded g ${e[3].toFixed(3)})${d.valid ? "" : ` <span class="bad">edge invalid: ${reasons.join("; ")}</span>`}</p>`;
  $("inspect").innerHTML = html;
  $("inspect").className = "small";
  draw();
}

// ---------- linking panes and tabs -------------------------------------------------------
// dual.html loads this viewer twice (?pane=A, ?pane=B). With "Link" on, pan/zoom and the playback
// step are shared over a BroadcastChannel, so two ordinary tabs can link as well. The view is sent
// as the world point under the canvas centre plus the scale, so panes of different sizes line up.
// The step is shared as a step index: every run advances 0.1 m per step, so equal steps are equal
// distances driven.
const PANE = new URLSearchParams(location.search).get("pane");
const ME = Math.random().toString(36).slice(2);
const chan = "BroadcastChannel" in window ? new BroadcastChannel("ssp-link") : null;
const linked = () => chan !== null && $("link").checked;

function sendView() {
  if (!linked() || !S.rec) return;
  const r = canvas.getBoundingClientRect();
  const [cx, cy] = S2W(r.width / 2, r.height / 2);
  chan.postMessage({ from: ME, type: "view", cx, cy, s: S.view.s });
}

function sendStep() {
  if (linked() && S.rec) chan.postMessage({ from: ME, type: "step", step: S.step });
}

if (chan) chan.onmessage = async ({ data: m }) => {
  if (m.from === ME || !linked() || !S.rec) return;
  if (m.type === "view") {
    const r = canvas.getBoundingClientRect();
    S.view.s = m.s; S.view.ox = r.width / 2 - m.cx * m.s; S.view.oy = r.height / 2 + m.cy * m.s;
    S.userMoved = true;
    draw();
  } else if (m.type === "step") {
    await setStep(m.step, false);
  }
};

if (PANE) {
  $("pane-label").textContent = ` · pane ${PANE}`;
  $("pane-link").textContent = "Single pane";
  $("pane-link").href = "./";
  $("link").checked = true;
  document.title = `Pane ${PANE} · Static Simulation Planner`;
}
if (!chan) $("link").disabled = true;
$("toggle-side").onclick = () => document.body.classList.toggle("no-side");
$("link").onchange = () => { sendView(); sendStep(); };

// ---------- events -----------------------------------------------------------------------
$("run").onclick = runSim;
$("source").onchange = sourceChanged;
$("lam").oninput = updateLamNote;
for (const id of ["geom", "geom-model", "dyn"]) $(id).onchange = updateLatNote;
$("step").oninput = (e) => setStep(+e.target.value);
$("exp").oninput = (e) => {
  S.expShown = +e.target.value;
  $("exp-val").textContent = `${S.expShown} / ${S.trace ? S.trace.length : 0}`;
  draw();
};
$("prev-plan").onclick = () => S.rec && setPlan(Math.max(0, S.plan - 1));
$("next-plan").onclick = () => S.rec && setPlan(Math.min(S.rec.plans.length - 1, S.plan + 1));
$("layer").onchange = loadLayer;
$("psi").oninput = (e) => { $("psi-val").textContent = e.target.value; };
$("psi").onchange = loadLayer;
$("opacity").oninput = draw;
for (const id of ["show-tree", "show-plan", "show-trail", "show-window"]) $(id).onchange = draw;
$("tree-colour").onchange = () => { drawLegend(); draw(); };
$("play").onclick = () => {
  S.playing = !S.playing;
  $("play").textContent = S.playing ? "⏸" : "▶";
  const tick = async () => {
    if (!S.playing || !S.rec) return;
    if (S.step >= S.rec.steps.length - 1) { $("play").click(); return; }
    await setStep(S.step + +$("speed").value);
    setTimeout(tick, 60);
  };
  tick();
};
$("prmmviz").onclick = async () => {
  if (!S.rec) return;
  try {
    const r = await api(`/api/prmmviz?run=${S.rec.id}`, { method: "POST", body: "{}" });
    $("prmmviz-out").textContent = `Sent ${r.sent} cells as path "${r.name}".`;
  } catch (e) { $("prmmviz-out").textContent = e.message; }
};
let drag = null;
canvas.addEventListener("pointerdown", (e) => { drag = { x: e.clientX, y: e.clientY, moved: false }; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener("pointermove", (e) => {
  if (!drag) return;
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
  if (Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true;
  if (drag.moved) { S.view.ox += dx; S.view.oy += dy; drag.x = e.clientX; drag.y = e.clientY; S.userMoved = true; draw(); sendView(); }
});
canvas.addEventListener("pointerup", (e) => {
  const r = canvas.getBoundingClientRect();
  if (drag && !drag.moved) inspectAt(e.clientX - r.left, e.clientY - r.top);
  drag = null;
});
canvas.addEventListener("wheel", (e) => {
  e.preventDefault();
  const r = canvas.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top;
  const k = Math.exp(-e.deltaY * 0.0015);
  S.view.ox = mx - (mx - S.view.ox) * k; S.view.oy = my - (my - S.view.oy) * k; S.view.s *= k;
  S.userMoved = true;
  draw();
  sendView();
}, { passive: false });
new ResizeObserver(() => { resize(); if (S.rec && !S.userMoved) { fitView(); draw(); } }).observe(canvas);
init().catch((e) => setStatus(`Could not reach the server: ${e.message}`, "bad"));

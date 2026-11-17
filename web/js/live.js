// The Live page: controls, price chart, ticker, exploration meter, event feed and the
// forced price cut. The simulation itself runs in a Web Worker (js/worker.js + js/model.js);
// if the browser cannot start one, the same code runs in the page instead.
(function () {
  "use strict";

  var $ = function (id) { return document.getElementById(id); };
  var els = {
    chart: $("live-chart"), ceiling: $("live-ceiling"), play: $("live-play"), reset: $("live-reset"),
    speed: $("live-speed"), cut: $("live-cut"), cutChart: $("live-cut-chart"), cutNote: $("live-cut-note"),
    meter: $("live-meter"), meterText: $("live-meter-text"), feed: $("live-feed"), note: $("live-note"),
    shoppers: $("tick-shoppers"), cutSummary: $("live-cut-summary"), cutRounds: $("live-cut-rounds"),
    cutDetails: $("live-cut-details")
  };
  if (!els.chart) return;

  var market = null, engine = null;
  var state = { t: 0, running: false, settled: null, cut: null, ceiling: null, marks: {} };
  var hist = { t: [], a: [], b: [] };
  var MAX_POINTS = 1200;

  // ------------------------------------------------------------------ helpers
  function css(name) { return getComputedStyle(document.documentElement).getPropertyValue(name).trim(); }
  function fmtRounds(n) {
    if (n >= 1e6) return (n / 1e6).toFixed(2) + "M";
    if (n >= 1e3) return Math.round(n / 1e3) + "K";
    return String(Math.round(n));
  }
  function price(p) { return p.toFixed(2); }
  function setTick(name, text) {
    var el = document.querySelector('[data-tick="' + name + '"]');
    if (el) el.textContent = text;
  }
  function log(text) {
    var li = document.createElement("li"), r = document.createElement("span");
    r.className = "feed-round"; r.textContent = "R" + fmtRounds(state.t);
    var body = document.createElement("span"); body.textContent = text;
    li.appendChild(r); li.appendChild(body);
    els.feed.insertBefore(li, els.feed.firstChild);
    while (els.feed.children.length > 14) els.feed.removeChild(els.feed.lastChild);
  }
  function ceilingName(c) {
    return c === null ? "no ceiling" : "a ceiling at " + price(market.grid[c]);
  }

  // ------------------------------------------------------------------ engine (worker, or in-page fallback)
  function startEngine(onMessage) {
    try {
      var w = new Worker("js/worker.js");
      var api = { send: function (m) { w.postMessage(m); } };
      w.onmessage = function (e) { onMessage(e.data); };
      w.onerror = function () {                       // e.g. opened straight from a folder
        w.terminate();
        var local = inPage(onMessage);
        api.send = local.send;
        boot();
      };
      return api;
    } catch (e) {
      return inPage(onMessage);
    }
  }
  function inPage(onMessage) {
    var runner = new window.PCS.Runner(function (m) { setTimeout(function () { onMessage(m); }, 0); });
    return { send: function (m) { runner.handle(m); } };
  }

  // ------------------------------------------------------------------ charts
  function sizeCanvas(canvas) {
    var ratio = window.devicePixelRatio || 1, w = canvas.clientWidth, h = canvas.clientHeight;
    if (canvas.width !== Math.round(w * ratio) || canvas.height !== Math.round(h * ratio)) {
      canvas.width = Math.round(w * ratio); canvas.height = Math.round(h * ratio);
    }
    var ctx = canvas.getContext("2d");
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.clearRect(0, 0, w, h);
    return { ctx: ctx, w: w, h: h };
  }

  // Text and line sizes follow the chart's width, so a big chart gets big labels and a
  // phone-sized chart keeps them compact.
  function scaleFor(w) {
    var f = Math.max(11, Math.min(15, Math.round(w / 70)));
    return { font: f, small: Math.max(10, f - 2), line: w < 520 ? 1.8 : 2.2 };
  }

  // The price range the chart shows. Under a ceiling, prices above it cannot happen, so the
  // chart zooms in on the prices that can, instead of leaving most of its height empty.
  function priceRange() {
    var g = market.grid, step = g[1] - g[0];
    var lo = g[0] - step;
    var hi = state.ceiling === null ? g[g.length - 1] + step
                                    : Math.max(g[state.ceiling], market.benchmarks.p_n) + 1.5 * step;
    if (hi - lo < 5 * step) hi = lo + 5 * step;
    return { lo: lo, hi: hi };
  }

  // A round gap between axis numbers (0.01, 0.02, 0.05, ...) that gives at most maxTicks numbers.
  function niceStep(span, maxTicks) {
    var steps = [0.01, 0.02, 0.05, 0.1, 0.2, 0.5];
    for (var i = 0; i < steps.length; i++) if (span / steps[i] <= maxTicks) return steps[i];
    return 1;
  }

  // Reference lines (competitive price, monopoly price, ceiling) and their labels. Labels sit in
  // the right margin on a wide chart and inside the chart on a narrow one, and are nudged apart
  // when two lines are close together so they never overlap.
  function drawReferences(ctx, refs, x0, x1, f, inside, yMin, yMax) {
    var gap = f * 1.3, i;
    refs.sort(function (a, b) { return a.y - b.y; });
    refs.forEach(function (r) { r.ly = inside ? r.y - f * 0.8 : r.y; });
    for (i = 1; i < refs.length; i++) if (refs[i].ly - refs[i - 1].ly < gap) refs[i].ly = refs[i - 1].ly + gap;
    for (i = refs.length - 1; i >= 0; i--) {                       // keep the labels on the chart
      var cap = (i === refs.length - 1 ? yMax : refs[i + 1].ly - gap);
      if (refs[i].ly > cap) refs[i].ly = cap;
      if (refs[i].ly < yMin) refs[i].ly = yMin;
    }
    ctx.save();
    ctx.font = f + "px " + css("--font-mono"); ctx.textBaseline = "middle";
    refs.forEach(function (r) {
      ctx.strokeStyle = r.color; ctx.lineWidth = 1.3; ctx.setLineDash(r.dash);
      ctx.beginPath(); ctx.moveTo(x0, r.y); ctx.lineTo(x1, r.y); ctx.stroke();
    });
    ctx.setLineDash([]);
    refs.forEach(function (r) {
      if (inside) {
        var w = ctx.measureText(r.label).width;
        ctx.fillStyle = css("--panel"); ctx.fillRect(x1 - w - 8, r.ly - f * 0.65, w + 8, f * 1.3);
        ctx.fillStyle = r.color; ctx.textAlign = "right"; ctx.fillText(r.label, x1 - 3, r.ly);
      } else {
        ctx.fillStyle = r.color; ctx.textAlign = "left"; ctx.fillText(r.label, x1 + 8, r.ly);
      }
    });
    ctx.restore();
  }

  function drawSeries(ctx, xs, ys, X, Y, color, dash, width) {
    if (!xs.length) return;
    ctx.save();
    ctx.strokeStyle = color; ctx.lineWidth = width || 1.8; ctx.setLineDash(dash); ctx.lineJoin = "round";
    ctx.beginPath();
    for (var i = 0; i < xs.length; i++) { if (i) ctx.lineTo(X(xs[i]), Y(ys[i])); else ctx.moveTo(X(xs[i]), Y(ys[i])); }
    ctx.stroke();
    ctx.restore();
  }

  function drawChart() {
    if (!market) return;
    var c = sizeCanvas(els.chart), ctx = c.ctx;
    var narrow = c.w < 520, s = scaleFor(c.w), f = s.font, mono = css("--font-mono");
    // margins grow with the text size, so labels always have room
    var left = Math.round(f * 4.6), right = narrow ? 10 : Math.round(f * 8.4);
    var top = Math.round(f * 1.2), bottom = Math.round(f * 3.6);
    var plotW = c.w - left - right, plotH = c.h - top - bottom;
    var range = priceRange(), lo = range.lo, hi = range.hi, g = market.grid;
    var xmax = Math.max(state.t, 200000);
    var X = function (t) { return left + plotW * t / xmax; };
    var Y = function (p) { return top + plotH * (hi - p) / (hi - lo); };
    var muted = css("--muted"), border = css("--border");

    // price axis: as many round numbers as the height comfortably holds
    var step = niceStep(hi - lo, Math.max(3, Math.min(8, Math.floor(plotH / (f * 2.6)))));
    var decimals = step < 0.1 ? 2 : 1;
    ctx.font = f + "px " + mono; ctx.fillStyle = muted; ctx.strokeStyle = border; ctx.lineWidth = 1;
    ctx.textAlign = "right"; ctx.textBaseline = "middle";
    for (var n = Math.ceil(lo / step - 1e-9); n * step <= hi + 1e-9; n++) {
      var p = n * step;
      ctx.beginPath(); ctx.moveTo(left, Y(p)); ctx.lineTo(c.w - right, Y(p)); ctx.stroke();
      ctx.fillText(p.toFixed(decimals), left - 7, Y(p));
    }
    ctx.save();
    ctx.translate(Math.round(f * 0.75), top + plotH / 2); ctx.rotate(-Math.PI / 2);
    ctx.textAlign = "center"; ctx.fillText("price", 0, 0);
    ctx.restore();

    // rounds axis: more numbers on a wide chart, fewer on a narrow one
    var ticks = Math.max(2, Math.min(6, Math.floor(plotW / (f * 9))));
    ctx.textBaseline = "top";
    for (var k = 0; k <= ticks; k++) {
      ctx.textAlign = k === 0 ? "left" : k === ticks ? "right" : "center";
      ctx.fillText(fmtRounds(xmax * k / ticks), X(xmax * k / ticks), c.h - bottom + Math.round(f * 0.6));
    }
    ctx.textAlign = "center";
    ctx.fillText("rounds played", left + plotW / 2, c.h - bottom + Math.round(f * 2.1));

    var b = market.benchmarks, refs = [];
    refs.push({ y: Y(b.p_n), color: css("--nash"), dash: [2, 3], label: narrow ? "competitive price" : "competitive" });
    if (b.p_m <= hi) refs.push({ y: Y(b.p_m), color: css("--mono-line"), dash: [2, 3], label: narrow ? "monopoly price" : "monopoly" });
    if (state.ceiling !== null) refs.push({ y: Y(g[state.ceiling]), color: css("--ceiling"), dash: [8, 3, 2, 3], label: "ceiling" });
    drawReferences(ctx, refs, left, c.w - right, f, narrow, top + f * 0.7, top + plotH - f * 0.7);
    if (b.p_m > hi) {                 // zoomed in under a low ceiling: say where the monopoly price is
      ctx.save();
      ctx.font = s.small + "px " + mono; ctx.fillStyle = css("--mono-line");
      ctx.textAlign = "left"; ctx.textBaseline = "top";
      ctx.fillText("↑ monopoly price " + b.p_m.toFixed(2) + " is above this chart", left + 6, top + 4);
      ctx.restore();
    }

    drawSeries(ctx, hist.t, hist.b, X, Y, css("--firm-b"), [6, 4], s.line);
    drawSeries(ctx, hist.t, hist.a, X, Y, css("--firm-a"), [], s.line);
  }

  // ------------------------------------------------------------------ the forced price cut
  // Everything about one test, worked out once: prices with and without the cut, round by
  // round (round 0 = the round before the cut, round 1 = the cut itself).
  function cutStory(r) {
    var g = market.grid;
    var withA = [r.before[0]].concat(r.withCut.map(function (x) { return x[0]; }));
    var withB = [r.before[1]].concat(r.withCut.map(function (x) { return x[1]; }));
    var noA = [r.before[0]].concat(r.without.map(function (x) { return x[0]; }));
    var noB = [r.before[1]].concat(r.without.map(function (x) { return x[1]; }));
    var n = withA.length, i, j;
    // The settled pattern repeats every L rounds (L = 1 for one steady price).
    var L = 1;
    for (; L < n - 1; L++) {
      var ok = true;
      for (j = 1; j + L < n; j++) if (noA[j] !== noA[j + L] || noB[j] !== noB[j + L]) { ok = false; break; }
      if (ok) break;
    }
    // Back to normal: from some round on, the prices follow the settled pattern again, either in
    // step with it or shifted by a few rounds (the cut can leave a cycle out of rhythm).
    var back = -1, shifted = false;
    for (i = 2; i < n && back < 0; i++) {
      for (var o = 0; o < L; o++) {
        var same = true;
        for (j = i; j < n; j++) {
          var k = 1 + ((j - 1 + o) % L);
          if (withA[j] !== noA[k] || withB[j] !== noB[k]) { same = false; break; }
        }
        if (same) { back = i; shifted = o !== 0; break; }
      }
    }
    // The punishment: the first unbroken stretch after the cut where Firm B is below normal.
    var lowB = [];
    for (i = 0; i < n; i++) lowB.push(false);
    for (i = 2; i < n && (back < 0 || i < back); i++) { if (withB[i] < noB[i]) lowB[i] = true; else break; }
    var cutPrice = g[withA[1]], overshoot = false, punished = false;
    for (i = 2; i < n; i++) {
      if (g[withA[i]] < cutPrice - 1e-9 && g[withB[i]] < cutPrice - 1e-9) overshoot = true;
      if (i <= 4 && lowB[i]) punished = true;
    }
    return { g: g, withA: withA, withB: withB, noA: noA, noB: noB, n: n, lowB: lowB, back: back, shifted: shifted,
             cycle: L, punished: punished, overshoot: overshoot, paid: r.payoffChange > 0 };
  }

  // A plain-words note for each round of the test.
  function roundNote(st, i) {
    var g = st.g, A = st.withA, B = st.withB, nA = st.noA, nB = st.noB;
    if (i === 0) return "Normal: both firms at their settled prices.";
    if (i === 1) return "Firm A is forced to cut to " + price(g[A[1]]) + " (it would have charged " + price(g[nA[1]]) +
                        "). Firm B hasn't seen the cut yet, so it does what it normally does.";
    if (st.back > 0 && i >= st.back) {
      if (i > st.back) return "Following the normal pattern.";
      return st.shifted ? "Back to the normal repeating pattern, just a few rounds out of step with before. The cut is forgotten."
                        : "Back to the normal pattern: the cut is forgotten.";
    }
    var dA = g[A[i]] - g[nA[i]], dB = g[B[i]] - g[nB[i]], bits = [];
    var prevALow = g[A[i - 1]] < g[nA[i - 1]] - 1e-9, prevBLow = g[B[i - 1]] < g[nB[i - 1]] - 1e-9;
    if (dB < -1e-9) bits.push(st.lowB[i] ? (prevALow ? "Firm B is below normal: it's hitting back for Firm A's cut" : "Firm B keeps its price below normal")
                                         : "Firm B is below where it would have been");
    else if (dB > 1e-9) bits.push("Firm B is above normal");
    if (dA < -1e-9) bits.push(prevBLow ? "Firm A cuts in reply: the price war bounces back" : "Firm A is still below normal");
    else if (dA > 1e-9) bits.push("Firm A is above normal");
    if (!bits.length) bits.push("Both are at their normal prices this round");
    var note = bits.join(". ") + ".";
    if (g[A[i]] < g[A[1]] - 1e-9 && g[B[i]] < g[A[1]] - 1e-9) note += " Both are now below the cut price (overshooting).";
    var upA = A[i] > A[i - 1], downA = A[i] < A[i - 1], upB = B[i] > B[i - 1], downB = B[i] < B[i - 1];
    if ((upA && downB) || (downA && upB)) note += " They move in opposite directions because each reacts to last round's prices from its own side.";
    else if (upA && upB) note += " Both are climbing back up.";
    return note;
  }

  function drawCut() {
    var c = sizeCanvas(els.cutChart), ctx = c.ctx;
    if (!state.cut || !market || state.cut.skipped) { els.cutChart.hidden = !!(state.cut && state.cut.skipped); return; }
    els.cutChart.hidden = false;
    var st = cutStory(state.cut), g = st.g, n = st.n;
    var narrow = c.w < 520, s = scaleFor(c.w), f = s.font, mono = css("--font-mono");
    var left = Math.round(f * 4.2), right = Math.round(f * 1.2), top = Math.round(f * 2.4), bottom = Math.round(f * 3.4);
    var plotW = c.w - left - right, plotH = c.h - top - bottom;
    var all = [];
    for (var i = 0; i < n; i++) all.push(g[st.withA[i]], g[st.withB[i]], g[st.noA[i]], g[st.noB[i]]);
    var stepP = g[1] - g[0], lo = Math.min.apply(null, all) - stepP * 0.8, hi = Math.max.apply(null, all) + stepP * 0.8;
    var X = function (k) { return left + plotW * k / (n - 1); };
    var Y = function (p) { return top + plotH * (hi - p) / (hi - lo); };
    var colW = plotW / (n - 1);

    // shaded rounds: the cut (red) and the rounds where Firm B is below normal (amber)
    ctx.save();
    ctx.globalAlpha = 0.16; ctx.fillStyle = css("--ceiling");
    ctx.fillRect(X(1) - colW / 2, top, colW, plotH);
    ctx.fillStyle = css("--amber");
    for (i = 2; i < n; i++) if (st.lowB[i]) ctx.fillRect(X(i) - colW / 2, top, colW, plotH);
    ctx.restore();

    // price axis
    ctx.font = s.small + "px " + mono; ctx.fillStyle = css("--muted"); ctx.strokeStyle = css("--border"); ctx.lineWidth = 1;
    ctx.textAlign = "right"; ctx.textBaseline = "middle";
    var tick = niceStep(hi - lo, 5);
    for (var q = Math.ceil(lo / tick - 1e-9); q * tick <= hi + 1e-9; q++) {
      ctx.beginPath(); ctx.moveTo(left, Y(q * tick)); ctx.lineTo(c.w - right, Y(q * tick)); ctx.stroke();
      ctx.fillText((q * tick).toFixed(2), left - 6, Y(q * tick));
    }
    // rounds axis
    ctx.textBaseline = "top"; ctx.textAlign = "center";
    var every = narrow ? 3 : 1;
    for (i = 0; i < n; i++) {
      var lab = i === 0 ? "before" : i === 1 ? "cut" : "+" + (i - 1);
      if (i <= 1 || (i - 1) % every === 0) {
        ctx.fillStyle = i === 1 ? css("--ceiling") : css("--muted");
        ctx.fillText(lab, X(i), top + plotH + 6);
      }
    }
    ctx.fillStyle = css("--muted");
    ctx.fillText("rounds after the cut", left + plotW / 2, top + plotH + Math.round(f * 1.7));

    // what would have happened without the cut: thin grey lines
    var idx = []; for (i = 0; i < n; i++) idx.push(i);
    var px = function (arr) { return arr.map(function (k) { return g[k]; }); };
    drawSeries(ctx, idx, px(st.noB), X, Y, css("--mono-line"), [2, 3], 1.2);
    drawSeries(ctx, idx, px(st.noA), X, Y, css("--mono-line"), [2, 3], 1.2);
    // what did happen
    drawSeries(ctx, idx, px(st.withB), X, Y, css("--firm-b"), [6, 4], s.line + 0.6);
    drawSeries(ctx, idx, px(st.withA), X, Y, css("--firm-a"), [], s.line + 0.6);
    function dots(arr, color, square) {
      ctx.save(); ctx.fillStyle = color;
      arr.forEach(function (k, j) {
        var x = X(j), y = Y(g[k]), r = square ? 3.2 : 3.6;
        ctx.beginPath();
        if (square) ctx.rect(x - r, y - r, 2 * r, 2 * r); else ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fill();
      });
      ctx.restore();
    }
    dots(st.withB, css("--firm-b"), true);
    dots(st.withA, css("--firm-a"), false);

    // labels on the key moments, with a backing so they stay readable over the lines
    function tag(text, x, y, color, align) {
      ctx.save(); ctx.font = "600 " + s.small + "px " + mono;
      var w = ctx.measureText(text).width + 8, h = s.small + 6;
      var bx = align === "right" ? x - w : align === "center" ? x - w / 2 : x;
      bx = Math.max(2, Math.min(bx, c.w - w - 2));
      var by = Math.max(2, Math.min(y - h / 2, c.h - h - 2));
      ctx.fillStyle = css("--panel"); ctx.globalAlpha = 0.92; ctx.fillRect(bx, by, w, h);
      ctx.globalAlpha = 1; ctx.fillStyle = color; ctx.textBaseline = "middle"; ctx.textAlign = "left";
      ctx.fillText(text, bx + 4, by + h / 2); ctx.restore();
    }
    // a tag goes below its point, or above it when the point is near the bottom of the chart
    function near(p) { var y = Y(p); return y + f * 1.3 > top + plotH - f ? y - f * 1.3 : y + f * 1.3; }
    tag("A cuts to " + price(g[st.withA[1]]), X(1) + 8, near(g[st.withA[1]]), css("--firm-a"), "left");
    var minI = -1;
    for (i = 2; i < n; i++) if (st.lowB[i] && (minI < 0 || st.withB[i] < st.withB[minI])) minI = i;
    if (minI > 0) tag("B hits back: " + price(g[st.withB[minI]]), X(minI) + 8, near(g[st.withB[minI]]), css("--firm-b"), "left");
    if (st.back > 0) tag(narrow ? "normal" : "back to normal", X(st.back), top - f * 1.1, css("--muted"), "center");
    tag("forced cut", X(1), top - f * 1.1, css("--ceiling"), "center");
  }

  function showCutStory() {
    var r = state.cut;
    els.cutSummary.innerHTML = ""; els.cutRounds.innerHTML = ""; els.cutDetails.hidden = true;
    if (!r || r.skipped) return;
    var st = cutStory(r), g = st.g;
    var pills = [
      [st.punished ? "Punished: yes" : "Punished: no", st.punished ? "pill-yes" : "pill-no"],
      [st.overshoot ? "Overshooting: yes" : "Overshooting: no", st.overshoot ? "pill-yes" : "pill-no"],
      [st.back > 0 ? "Back to normal: after " + (st.back - 1) + " rounds" + (st.shifted ? " (out of step)" : "") : "Back to normal: not within 15 rounds", "pill-info"],
      [st.paid ? "Did the cut pay off? Yes" : "Did the cut pay off? No", st.paid ? "pill-no" : "pill-yes"]
    ];
    pills.forEach(function (p) {
      var sp = document.createElement("span"); sp.className = "pill " + p[1]; sp.textContent = p[0];
      els.cutSummary.appendChild(sp);
    });
    for (var i = 0; i < st.n; i++) {
      var tr = document.createElement("tr");
      if (i === 1) tr.className = "row-cut"; else if (st.lowB[i]) tr.className = "row-punish";
      [i === 0 ? "before" : i === 1 ? "cut" : "+" + (i - 1), price(g[st.withA[i]]), price(g[st.withB[i]]), roundNote(st, i)]
        .forEach(function (v, j) { var td = document.createElement("td"); td.textContent = v; if (j === 3) td.className = "note-cell"; tr.appendChild(td); });
      els.cutRounds.appendChild(tr);
    }
    els.cutDetails.hidden = false;
  }

  // ------------------------------------------------------------------ messages from the engine
  function onMessage(m) {
    if (m.type === "tick") {
      state.t = m.t;
      hist.t.push(m.t); hist.a.push(m.priceA); hist.b.push(m.priceB);
      if (hist.t.length > MAX_POINTS) thin();
      setTick("round", fmtRounds(m.t));
      setTick("firm-a", price(m.priceA)); setTick("firm-b", price(m.priceB));
      setTick("gain", m.gain.toFixed(2));
      showExploring(m.exploring);
      showShoppers((m.priceA + m.priceB) / 2);
      [[0.5, "50%"], [0.1, "10%"], [0.01, "1%"]].forEach(function (x) {
        if (m.exploring < x[0] && !state.marks[x[1]]) {
          state.marks[x[1]] = true;
          log("Random choices are down to " + x[1] + " of rounds; the programs mostly use what they learned.");
        }
      });
      drawChart();
    } else if (m.type === "settled") {
      state.t = m.t; state.running = false; state.settled = m;
      setTick("firm-a", price(m.priceA)); setTick("firm-b", price(m.priceB)); setTick("gain", m.gain.toFixed(2));
      showShoppers((m.priceA + m.priceB) / 2);
      log("Prices settled: Firm A " + price(m.priceA) + ", Firm B " + price(m.priceB) +
          (m.cycleLength > 1 ? " on average (a repeating pattern of " + m.cycleLength + " rounds)" : "") +
          ". Profit gain " + m.gain.toFixed(2) + " (0 = competition, 1 = monopoly).");
      log(m.cycleLength > 1
        ? "Pattern: the firms take turns in a " + m.cycleLength + "-round cycle instead of holding one price. See \"What the patterns mean\" below."
        : Math.abs(m.priceA - m.priceB) > 1e-9
          ? "Pattern: each firm holds one steady price, but not the same one. See \"What the patterns mean\" below."
          : "Pattern: both firms hold the same steady price. See \"What the patterns mean\" below.");
      if (m.roundsPerSecond) log("Speed check: about " + (m.roundsPerSecond / 1e6).toFixed(1) + " million rounds per second of computing.");
      els.note.textContent = "SETTLED";
      els.cut.disabled = false;
      els.cutNote.textContent = "Prices have settled. Force Firm A to cut its price for one round.";
      syncButtons();
    } else if (m.type === "cut") {
      state.cut = m.result;
      var r = m.result, g = market.grid;
      if (r.skipped) {
        els.cutNote.textContent = "No cut to test: Firm A is already at its most profitable price for this round.";
        log("Forced cut: nothing to test, Firm A is already at its best one-round price.");
      } else {
        var st = cutStory(r);
        var text = "Firm A was forced to cut from " + price(g[st.noA[1]]) + " to " + price(g[r.cut]) + ". " +
          (st.punished ? "Firm B hit back by cutting too (a punishment). " : "Firm B did not hit back. ") +
          (st.overshoot ? "Both prices fell below the cut price (overshooting). " : "") +
          (st.back > 0 ? "Prices were back to normal after " + (st.back - 1) + " rounds" + (st.shifted ? ", though the repeating pattern ended up a few rounds out of step. " : ". ")
                       : "Prices were not back to normal within 15 rounds. ") +
          (r.payoffChange > 0 ? "The cut paid off for Firm A." : "The cut did not pay off for Firm A.");
        els.cutNote.textContent = text;
        log("Forced cut. " + text);
      }
      drawCut(); showCutStory();
    }
  }

  function thin() {                       // keep the chart light: average neighbouring points
    ["t", "a", "b"].forEach(function (k) {
      var src = hist[k], out = [];
      for (var i = 0; i + 1 < src.length; i += 2) out.push(k === "t" ? src[i + 1] : (src[i] + src[i + 1]) / 2);
      hist[k] = out;
    });
  }

  function showExploring(e) {
    var pct = e * 100;
    var text = pct >= 10 ? pct.toFixed(0) + "%" : pct >= 0.1 ? pct.toFixed(1) + "%" : "under 0.1%";
    setTick("explore", text);
    els.meter.style.width = Math.max(pct, 0.5) + "%";
    els.meterText.textContent = text + " of rounds are random tries";
  }

  function showShoppers(avg) {
    var extra = (avg - market.benchmarks.p_n) / market.benchmarks.p_n * 100;
    els.shoppers.textContent = "SHOPPERS PAY " + (extra >= 0 ? "+" : "") + extra.toFixed(0) + "% VS COMPETITION";
  }

  // ------------------------------------------------------------------ controls
  function syncButtons() {
    els.play.textContent = state.running ? "Pause" : (state.settled ? "Run again" : "Play");
  }

  function reset() {
    var v = els.ceiling.value;
    state = { t: 0, running: false, settled: null, cut: null, ceiling: v === "none" ? null : Number(v), marks: {} };
    hist = { t: [], a: [], b: [] };
    els.feed.innerHTML = "";
    els.cut.disabled = true;
    els.cutNote.textContent = "Available once prices settle.";
    els.note.textContent = "PAUSED";
    els.shoppers.textContent = "";
    ["round", "firm-a", "firm-b", "gain"].forEach(function (n) { setTick(n, "—"); });
    showExploring(1);
    var seed = Math.floor(Math.random() * 1e9);
    engine.send({ type: "init", market: market, opts: { ceiling: state.ceiling, seed: seed } });
    engine.send({ type: "speed", perTick: Number(els.speed.value) });
    log("Ready: two programs, " + ceilingName(state.ceiling) + ". Press Play.");
    drawChart(); drawCut(); showCutStory(); syncButtons();
  }

  function boot() { if (market && engine) reset(); }

  els.play.addEventListener("click", function () {
    if (state.settled) reset();
    state.running = !state.running;
    engine.send({ type: state.running ? "play" : "pause" });
    els.note.textContent = state.running ? "RUNNING" : "PAUSED";
    if (state.running && state.t === 0) log("Learning started. At first every price is a random try.");
    syncButtons();
  });
  els.reset.addEventListener("click", reset);
  els.ceiling.addEventListener("change", reset);
  els.speed.addEventListener("change", function () { engine.send({ type: "speed", perTick: Number(els.speed.value) }); });
  els.cut.addEventListener("click", function () { engine.send({ type: "cut" }); });
  // "What do these patterns mean?" scrolls to the guide (a #link would switch pages instead)
  document.querySelectorAll("[data-scroll]").forEach(function (b) {
    b.addEventListener("click", function () {
      var target = document.getElementById(b.getAttribute("data-scroll"));
      if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });
  window.addEventListener("resize", function () { drawChart(); drawCut(); });
  window.addEventListener("hashchange", function () { setTimeout(function () { drawChart(); drawCut(); }, 0); });
  new MutationObserver(function () { drawChart(); drawCut(); })
    .observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

  // ------------------------------------------------------------------ start
  fetch("data/market.json").then(function (r) { return r.json(); }).then(function (data) {
    market = data;
    data.ceilings.forEach(function (c) {
      if (c.index === null) return;
      var o = document.createElement("option");
      o.value = String(c.index); o.textContent = price(c.price) + " (grid point " + c.index + ")";
      els.ceiling.appendChild(o);
    });
    engine = startEngine(onMessage);
    boot();
  }).catch(function () {
    els.note.textContent = "COULD NOT LOAD THE MARKET DATA";
    els.cutNote.textContent = "Open the site through a web server (see the README), not straight from a folder.";
  });
})();

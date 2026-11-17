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
    shoppers: $("tick-shoppers")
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

  function refLine(ctx, y, x0, x1, color, dash, label, inside) {
    ctx.save();
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = 1.2; ctx.setLineDash(dash);
    ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke();
    ctx.setLineDash([]); ctx.font = "11px " + css("--font-mono");
    if (inside) { ctx.textAlign = "right"; ctx.textBaseline = "bottom"; ctx.fillText(label, x1 - 2, y - 3); }
    else { ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillText(label, x1 + 6, y); }
    ctx.restore();
  }

  function drawSeries(ctx, xs, ys, X, Y, color, dash) {
    if (!xs.length) return;
    ctx.save();
    ctx.strokeStyle = color; ctx.lineWidth = 1.8; ctx.setLineDash(dash); ctx.lineJoin = "round";
    ctx.beginPath();
    for (var i = 0; i < xs.length; i++) { if (i) ctx.lineTo(X(xs[i]), Y(ys[i])); else ctx.moveTo(X(xs[i]), Y(ys[i])); }
    ctx.stroke();
    ctx.restore();
  }

  function drawChart() {
    if (!market) return;
    var c = sizeCanvas(els.chart), ctx = c.ctx;
    var narrow = c.w < 520;
    var left = 50, right = narrow ? 10 : 92, top = 12, bottom = 40;
    var g = market.grid, lo = g[0] - 0.03, hi = g[g.length - 1] + 0.03;
    var xmax = Math.max(state.t, 200000);
    var X = function (t) { return left + (c.w - left - right) * t / xmax; };
    var Y = function (p) { return top + (c.h - top - bottom) * (hi - p) / (hi - lo); };
    var muted = css("--muted"), border = css("--border");

    ctx.font = "11px " + css("--font-mono"); ctx.fillStyle = muted; ctx.strokeStyle = border; ctx.lineWidth = 1;
    ctx.textAlign = "right"; ctx.textBaseline = "middle";
    for (var p = 1.5; p < hi; p += 0.1) {
      ctx.beginPath(); ctx.moveTo(left, Y(p)); ctx.lineTo(c.w - right, Y(p)); ctx.stroke();
      ctx.fillText(p.toFixed(1), left - 6, Y(p));
    }
    ctx.textBaseline = "top";
    var ticks = narrow ? 2 : 4;
    for (var k = 0; k <= ticks; k++) {
      ctx.textAlign = k === 0 ? "left" : k === ticks ? "right" : "center";
      ctx.fillText(fmtRounds(xmax * k / ticks), X(xmax * k / ticks), c.h - bottom + 6);
    }
    ctx.textAlign = "center";
    ctx.fillText("rounds played", left + (c.w - left - right) / 2, c.h - bottom + 22);
    ctx.save();
    ctx.translate(8, top + (c.h - top - bottom) / 2); ctx.rotate(-Math.PI / 2);
    ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("price", 0, 0);
    ctx.restore();

    refLine(ctx, Y(market.benchmarks.p_n), left, c.w - right, css("--nash"), [2, 3], narrow ? "competitive price" : "competitive", narrow);
    refLine(ctx, Y(market.benchmarks.p_m), left, c.w - right, css("--mono-line"), [2, 3], narrow ? "monopoly price" : "monopoly", narrow);
    if (state.ceiling !== null) refLine(ctx, Y(g[state.ceiling]), left, c.w - right, css("--ceiling"), [8, 3, 2, 3], "ceiling", narrow);

    drawSeries(ctx, hist.t, hist.b, X, Y, css("--firm-b"), [6, 4]);
    drawSeries(ctx, hist.t, hist.a, X, Y, css("--firm-a"), []);
  }

  function drawCut() {
    var c = sizeCanvas(els.cutChart), ctx = c.ctx;
    if (!state.cut || !market) return;
    var r = state.cut, g = market.grid, left = 34, right = 8, top = 8, bottom = 22;
    var a = [g[r.before[0]]].concat(r.withCut.map(function (x) { return g[x[0]]; }));
    var b = [g[r.before[1]]].concat(r.withCut.map(function (x) { return g[x[1]]; }));
    var all = a.concat(b), lo = Math.min.apply(null, all) - 0.03, hi = Math.max.apply(null, all) + 0.03;
    var X = function (i) { return left + (c.w - left - right) * i / (a.length - 1); };
    var Y = function (p) { return top + (c.h - top - bottom) * (hi - p) / (hi - lo); };
    ctx.font = "10px " + css("--font-mono"); ctx.fillStyle = css("--muted");
    ctx.textAlign = "right"; ctx.textBaseline = "middle";
    ctx.fillText(hi.toFixed(2), left - 4, top + 4); ctx.fillText(lo.toFixed(2), left - 4, c.h - bottom - 4);
    ctx.save();
    ctx.strokeStyle = css("--ceiling"); ctx.lineWidth = 1; ctx.setLineDash([2, 3]);
    ctx.beginPath(); ctx.moveTo(X(1), top); ctx.lineTo(X(1), c.h - bottom); ctx.stroke();
    ctx.restore();
    ctx.textBaseline = "top";
    ctx.textAlign = "left"; ctx.fillStyle = css("--ceiling"); ctx.fillText("the cut", X(1) - 4, c.h - bottom + 5);
    ctx.textAlign = "right"; ctx.fillStyle = css("--muted"); ctx.fillText("15 rounds later", c.w - right, c.h - bottom + 5);
    var idx = a.map(function (_, i) { return i; });
    drawSeries(ctx, idx, b, X, Y, css("--firm-b"), [6, 4]);
    drawSeries(ctx, idx, a, X, Y, css("--firm-a"), []);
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
        var answer = g[r.withCut[1][1]], was = g[r.before[1]], back = -1;
        for (var i = 1; i < r.withCut.length; i++) {
          if (r.withCut[i][0] === r.without[i][0] && r.withCut[i][1] === r.without[i][1]) { back = i; break; }
        }
        var text = "Firm A cut from " + price(g[r.before[0]]) + " to " + price(g[r.cut]) + ". Firm B answered with " +
          price(answer) + (answer < was - 1e-9 ? " (a punishment)" : " (no punishment)") + ". " +
          (back > 0 ? "Prices were back to normal after " + back + " rounds. " : "Prices were not back to normal within 15 rounds. ") +
          (r.payoffChange > 0 ? "The cut paid off for Firm A." : "The cut did not pay off for Firm A.");
        els.cutNote.textContent = text;
        log("Forced cut. " + text);
      }
      drawCut();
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
    drawChart(); drawCut(); syncButtons();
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

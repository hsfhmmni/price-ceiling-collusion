// The market and the two Q-learning pricing programs, in JavaScript, for the live simulator.
//
// This is the same model as the Python code (model/agent.py, model/impulse.py), written again
// so it can run in a web browser. It is for watching ONE run; the article's results come from
// the Python experiments. A test (tests/test_web_model.py) feeds both versions the same choices
// and checks they end up with the same numbers.
//
// The price grid and the profit table are NOT written here: they are read from
// web/data/market.json, which the Python model writes, so the two cannot drift apart.
//
// Works in three places: a web page (window.PCS), a Web Worker (self.PCS) and Node (require).
(function (root) {
  "use strict";

  // A small, fast random-number generator ("mulberry32"). The same seed gives the same run.
  function makeRandom(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // market: the contents of web/data/market.json
  // opts:   { ceiling: grid index or null, memory: 1 or 0, seed: whole number,
  //           alpha, delta, beta, stableRounds } (the last four default to the article's settings)
  function Sim(market, opts) {
    opts = opts || {};
    var s = market.settings;
    this.grid = market.grid;
    this.m = market.grid.length;
    this.bench = market.benchmarks;
    this.ceiling = opts.ceiling === undefined ? null : opts.ceiling;
    this.nAllowed = this.ceiling === null ? this.m : this.ceiling + 1;     // ceiling by removal
    this.memory = opts.memory === undefined ? s.memory_k : opts.memory;
    this.alpha = opts.alpha === undefined ? s.alpha : opts.alpha;
    this.delta = opts.delta === undefined ? s.delta : opts.delta;
    this.beta = opts.beta === undefined ? s.beta : opts.beta;
    this.stableRounds = opts.stableRounds === undefined ? s.stable_rounds : opts.stableRounds;
    this.seed = opts.seed === undefined ? 1 : opts.seed;
    this.random = makeRandom(this.seed);

    var m = this.m, i, j;
    this.profit = new Float64Array(m * m * 2);          // profit[(a1 * m + a2) * 2 + firm]
    for (i = 0; i < m; i++) for (j = 0; j < m; j++) {
      this.profit[(i * m + j) * 2] = market.profit[i][j][0];
      this.profit[(i * m + j) * 2 + 1] = market.profit[i][j][1];
    }
    this.nStates = this.memory === 1 ? m * m : 1;
    this.q = new Float64Array(2 * this.nStates * m);    // q[(firm * nStates + state) * m + price]
    this.greedy = new Int8Array(2 * this.nStates);      // greedy[firm * nStates + state]
    this._startTables();

    this.t = 0;                 // rounds played
    this.stable = 0;            // rounds in a row with no change to any best price
    this.converged = false;
    this.state = this._state(this._randomPrice(), this._randomPrice());
  }

  Sim.prototype._randomPrice = function () { return Math.floor(this.random() * this.nAllowed); };
  Sim.prototype._state = function (a1, a2) { return this.memory === 1 ? a1 * this.m + a2 : 0; };

  // Starting scores: as if the rival picked an allowed price at random, forever.
  Sim.prototype._startTables = function () {
    var m = this.m, n = this.nAllowed, a, b, s, v0, v1;
    for (a = 0; a < n; a++) {
      v0 = 0; v1 = 0;
      for (b = 0; b < n; b++) {
        v0 += this.profit[(a * m + b) * 2];          // firm A charges a, rival b
        v1 += this.profit[(b * m + a) * 2 + 1];      // firm B charges a, rival b
      }
      v0 = v0 / n / (1 - this.delta);
      v1 = v1 / n / (1 - this.delta);
      for (s = 0; s < this.nStates; s++) {
        this.q[s * m + a] = v0;
        this.q[(this.nStates + s) * m + a] = v1;
      }
    }
    for (s = 0; s < 2 * this.nStates; s++) this.greedy[s] = this._best(s);
  };

  // Best allowed price in one row of the table (row = firm * nStates + state); lowest wins ties.
  Sim.prototype._best = function (row) {
    var base = row * this.m, best = 0, bestVal = this.q[base], a;
    for (a = 1; a < this.nAllowed; a++) if (this.q[base + a] > bestVal) { bestVal = this.q[base + a]; best = a; }
    return best;
  };

  Sim.prototype._max = function (row) {
    var base = row * this.m, v = this.q[base], a;
    for (a = 1; a < this.nAllowed; a++) if (this.q[base + a] > v) v = this.q[base + a];
    return v;
  };

  // One round of learning once both prices are chosen: update both tables, then move on.
  Sim.prototype.update = function (a1, a2) {
    var m = this.m, S = this.nStates, s = this.state;
    var next = this._state(a1, a2);
    var r1 = this.profit[(a1 * m + a2) * 2], r2 = this.profit[(a1 * m + a2) * 2 + 1];
    var next1 = this._max(next), next2 = this._max(S + next);     // read both before writing
    var i1 = s * m + a1, i2 = (S + s) * m + a2;
    this.q[i1] = (1 - this.alpha) * this.q[i1] + this.alpha * (r1 + this.delta * next1);
    this.q[i2] = (1 - this.alpha) * this.q[i2] + this.alpha * (r2 + this.delta * next2);
    var g1 = this._best(s), g2 = this._best(S + s);
    if (g1 !== this.greedy[s] || g2 !== this.greedy[S + s]) {
      this.greedy[s] = g1; this.greedy[S + s] = g2; this.stable = 0;
    } else {
      this.stable += 1;
    }
    this.state = next;
    this.t += 1;
    if (this.stable >= this.stableRounds) this.converged = true;
  };

  Sim.prototype.exploring = function () { return Math.exp(-this.beta * this.t); };

  // Play up to n rounds (stops early once prices have settled). Returns averages over those rounds.
  Sim.prototype.step = function (n) {
    var done = 0, sumA = 0, sumB = 0, sumProfit = 0, eps, a1, a2, m = this.m;
    while (done < n && !this.converged) {
      eps = Math.exp(-this.beta * this.t);
      a1 = this.random() < eps ? this._randomPrice() : this.greedy[this.state];
      a2 = this.random() < eps ? this._randomPrice() : this.greedy[this.nStates + this.state];
      sumA += this.grid[a1]; sumB += this.grid[a2];
      sumProfit += (this.profit[(a1 * m + a2) * 2] + this.profit[(a1 * m + a2) * 2 + 1]) / 2;
      this.update(a1, a2);
      done += 1;
    }
    if (done === 0) return { rounds: 0 };
    return { rounds: done, priceA: sumA / done, priceB: sumB / done, gain: this.gain(sumProfit / done) };
  };

  // Profit gain: 0 = competition, 1 = monopoly.
  Sim.prototype.gain = function (profit) {
    return (profit - this.bench.pi_n) / (this.bench.pi_m - this.bench.pi_n);
  };

  // With no more random choices, the two programs repeat a pattern of prices. Find it.
  Sim.prototype.cycle = function () {
    var seen = {}, actions = [], s = this.state, a1, a2;
    while (seen[s] === undefined) {
      seen[s] = actions.length;
      a1 = this.greedy[s]; a2 = this.greedy[this.nStates + s];
      actions.push([a1, a2]);
      s = this._state(a1, a2);
    }
    return actions.slice(seen[s]);
  };

  // Settled outcome: average price of each firm and the profit gain over the repeating pattern.
  Sim.prototype.settled = function () {
    var c = this.cycle(), m = this.m, pa = 0, pb = 0, pi = 0, i;
    for (i = 0; i < c.length; i++) {
      pa += this.grid[c[i][0]]; pb += this.grid[c[i][1]];
      pi += (this.profit[(c[i][0] * m + c[i][1]) * 2] + this.profit[(c[i][0] * m + c[i][1]) * 2 + 1]) / 2;
    }
    return { cycle: c, priceA: pa / c.length, priceB: pb / c.length, gain: this.gain(pi / c.length) };
  };

  // Firm A's most profitable allowed price this round, given firm B's price (lowest if tied).
  Sim.prototype.bestResponse = function (rival) {
    var best = 0, bestVal = this.profit[rival * 2], a, v;
    for (a = 1; a < this.nAllowed; a++) {
      v = this.profit[(a * this.m + rival) * 2];
      if (v > bestVal) { bestVal = v; best = a; }
    }
    return best;
  };

  Sim.prototype._play = function (state, rounds, first) {
    var path = [], s = state, t, a1, a2;
    for (t = 0; t <= rounds; t++) {
      if (t === 0 && first) { a1 = first[0]; a2 = first[1]; }
      else { a1 = this.greedy[s]; a2 = this.greedy[this.nStates + s]; }
      path.push([a1, a2]);
      s = this._state(a1, a2);
    }
    return path;
  };

  // The punishment test: firm A is forced to cut its price for one round, then both programs
  // follow what they learned. Nothing is learned during the test. Same rule as model/impulse.py.
  Sim.prototype.forcedCut = function (rounds) {
    rounds = rounds === undefined ? 15 : rounds;
    var c = this.cycle(), prev = c[c.length - 1];
    var state = this._state(prev[0], prev[1]);
    var without = this._play(state, rounds, null);
    var rival = without[0][1], cut = this.bestResponse(rival);
    var skipped = cut === without[0][0];
    var withCut = skipped ? without : this._play(state, rounds, [cut, rival]);
    var change = 0, d = 1, t, m = this.m;
    for (t = 0; t <= rounds; t++) {
      change += d * (this.profit[(withCut[t][0] * m + withCut[t][1]) * 2] -
                     this.profit[(without[t][0] * m + without[t][1]) * 2]);
      d *= this.delta;
    }
    return { skipped: skipped, cut: cut, before: prev, withCut: withCut, without: without, payoffChange: change };
  };

  // ------------------------------------------------------------------ runner
  // Drives a Sim in small chunks and reports progress by calling post(message).
  // The same runner works inside a Web Worker or, if workers are unavailable, in the page.
  function Runner(post) {
    this.post = post;
    this.sim = null;
    this.market = null;
    this.perTick = 2000;
    this.running = false;
    this.timer = null;
  }

  Runner.prototype.handle = function (msg) {
    if (msg.type === "init") {
      this.stop();
      this.market = msg.market || this.market;
      this.sim = new Sim(this.market, msg.opts);
      this.started = 0; this.busy = 0;
      this.post({ type: "ready", t: 0, exploring: 1, seed: this.sim.seed, ceiling: this.sim.ceiling });
    } else if (msg.type === "speed") {
      this.perTick = msg.perTick;
    } else if (msg.type === "play") {
      if (this.sim && !this.sim.converged && !this.running) { this.running = true; this.loop(); }
    } else if (msg.type === "pause") {
      this.stop();
    } else if (msg.type === "cut") {
      if (this.sim && this.sim.converged) this.post({ type: "cut", result: this.sim.forcedCut(15) });
    }
  };

  Runner.prototype.stop = function () {
    this.running = false;
    if (this.timer !== null) { clearTimeout(this.timer); this.timer = null; }
  };

  Runner.prototype.loop = function () {
    if (!this.running) return;
    var self = this, sim = this.sim, t0 = Date.now();
    var r = sim.step(this.perTick);
    this.busy += Date.now() - t0;
    this.post({ type: "tick", t: sim.t, exploring: sim.exploring(), priceA: r.priceA, priceB: r.priceB, gain: r.gain });
    if (sim.converged) {
      this.running = false;
      var s = sim.settled();
      this.post({ type: "settled", t: sim.t, priceA: s.priceA, priceB: s.priceB, gain: s.gain,
                  cycleLength: s.cycle.length, roundsPerSecond: this.busy > 0 ? sim.t / (this.busy / 1000) : null });
      return;
    }
    this.timer = setTimeout(function () { self.loop(); }, 16);
  };

  var api = { Sim: Sim, Runner: Runner, makeRandom: makeRandom };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.PCS = api;
})(typeof self !== "undefined" ? self : this);

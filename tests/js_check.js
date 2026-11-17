// Used by tests/test_web_model.py. Reads a job from standard input:
//   { "ceiling": grid index or null, "memory": 1 or 0, "start": [a1, a2], "actions": [[a1, a2], ...] }
// feeds those choices to the JavaScript model and prints what it ends up with.
const fs = require("fs");
const path = require("path");
const PCS = require(path.join(__dirname, "..", "web", "js", "model.js"));
const market = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "web", "data", "market.json"), "utf8"));
const job = JSON.parse(fs.readFileSync(0, "utf8"));

const sim = new PCS.Sim(market, { ceiling: job.ceiling, memory: job.memory, seed: 1 });
sim.state = sim._state(job.start[0], job.start[1]);
for (const [a1, a2] of job.actions) sim.update(a1, a2);

const cut = sim.forcedCut(15);
console.log(JSON.stringify({
  q: Array.from(sim.q),
  greedy: Array.from(sim.greedy),
  state: sim.state,
  cycle: sim.cycle(),
  settled: sim.settled(),
  cut: { skipped: cut.skipped, cut: cut.cut, withCut: cut.withCut, without: cut.without, payoffChange: cut.payoffChange },
}));

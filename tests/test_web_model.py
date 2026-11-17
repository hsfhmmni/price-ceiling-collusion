"""The website's JavaScript model must agree with the Python model (analysis plan, section 9).

Both are fed the same fixed sequence of price choices and must end with the same tables, the
same best prices, the same repeating pattern and the same punishment test. Needs Node.js; the
test is skipped where Node is not installed.
"""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from model import agent, export_web, impulse, simulate

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js is not installed")

MARKET = json.loads(export_web.OUT.read_text(encoding="utf-8"))
PROFITS = np.array(MARKET["profit"])            # the same rounded table the website uses
S = MARKET["settings"]
M = len(MARKET["grid"])


def python_side(ceiling, memory, start, actions):
    """Apply the choices with the update rule of model/agent.py, written out step by step."""
    n = M if ceiling is None else ceiling + 1
    n_states = M * M if memory == 1 else 1
    q = agent.initial_q(PROFITS, n, n_states, S["delta"])
    state = start[0] * M + start[1] if memory == 1 else 0
    for a1, a2 in actions:
        nxt = a1 * M + a2 if memory == 1 else 0
        best1, best2 = q[0, nxt, :n].max(), q[1, nxt, :n].max()
        q[0, state, a1] = (1 - S["alpha"]) * q[0, state, a1] + S["alpha"] * (PROFITS[a1, a2, 0] + S["delta"] * best1)
        q[1, state, a2] = (1 - S["alpha"]) * q[1, state, a2] + S["alpha"] * (PROFITS[a1, a2, 1] + S["delta"] * best2)
        state = nxt
    greedy = np.argmax(q[:, :, :n], axis=2)      # lowest index wins ties, as in the agent
    return q, greedy, state


@pytest.mark.parametrize("ceiling,memory", [(None, 1), (9, 1), (None, 0), (5, 0)])
def test_javascript_matches_python(ceiling, memory):
    rng = np.random.RandomState(7)
    n = M if ceiling is None else ceiling + 1
    start = [int(x) for x in rng.randint(0, n, 2)]
    actions = rng.randint(0, n, size=(30000, 2)).tolist()
    job = {"ceiling": ceiling, "memory": memory, "start": start, "actions": actions}
    out = subprocess.run([NODE, str(ROOT / "tests" / "js_check.js")], input=json.dumps(job),
                         capture_output=True, text=True, check=True)
    js = json.loads(out.stdout)

    q, greedy, state = python_side(ceiling, memory, start, actions)
    assert np.allclose(np.array(js["q"]).reshape(q.shape), q, rtol=0, atol=1e-9)
    assert np.array_equal(np.array(js["greedy"]).reshape(greedy.shape), greedy)
    assert js["state"] == state

    cycle = simulate.find_cycle(greedy, state, M, memory)
    assert js["cycle"] == cycle.tolist()
    test = impulse.impulse_response(greedy, cycle, PROFITS, ceiling, memory, S["delta"], 15)[0]
    assert js["cut"]["skipped"] == test.skipped
    assert js["cut"]["without"] == test.without_cheat.tolist()
    assert js["cut"]["withCut"] == test.with_cheat.tolist()
    assert js["cut"]["payoffChange"] == pytest.approx(test.payoff_change, abs=1e-9)


def test_a_full_javascript_run_settles_above_competition():
    """One whole learning run in JavaScript converges and prices end above the competitive price."""
    script = (
        "const PCS=require('./web/js/model.js');"
        "const m=JSON.parse(require('fs').readFileSync('./web/data/market.json','utf8'));"
        "const s=new PCS.Sim(m,{seed:12345});while(!s.converged&&s.t<2e7)s.step(100000);"
        "console.log(JSON.stringify({t:s.t,converged:s.converged,settled:s.settled()}));"
    )
    out = subprocess.run([NODE, "-e", script], capture_output=True, text=True, check=True, cwd=ROOT)
    r = json.loads(out.stdout)
    assert r["converged"] and 2e5 < r["t"] < 2e7
    assert r["settled"]["priceA"] > MARKET["benchmarks"]["p_n"]
    assert 0.3 < r["settled"]["gain"] <= 1.05

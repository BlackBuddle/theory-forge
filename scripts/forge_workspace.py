#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (c) 2026 BlackBuddle
"""Reproducible experiment lab & harness-agnostic 2-wave workspace scaffolder for /theory-forge v2.1."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
SAFE_SLUG_RE = re.compile(r"[^A-Za-z0-9_-]+")


def sanitize_slug(raw: str) -> str:
    cleaned = SAFE_SLUG_RE.sub("_", raw.strip().lower()).strip("_-")
    if not cleaned:
        raise ValueError(f"Invalid slug: {raw!r}")
    return cleaned


def _render_locked_spec(
    *,
    project_dir: Path,
    out_dir: Path,
    slug: str,
    mode: str,
    goal: str,
    today_iso: str,
) -> str:
    return f"""<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->
# Locked Experiment Spec — `/theory-forge` ({mode})

- **Date**: `{today_iso}`
- **Slug**: `{slug}`
- **Mode**: `{mode}` (`apply` = proven engineering theory | `invent` = paper/patent-grade novel formulation)
- **Project Dir**: `{project_dir}`
- **Workspace Dir**: `{out_dir}`
- **Goal**: {goal}

---

## 1. Canonical Form ($x, u, y, w, \\mathcal{{C}}, J$)

| Symbol | Role | Domain / Dimensions | SI Units / Data Type | Notes |
|---|---|---|---|---|
| $x$ | System state / latent representation | $\\mathbb{{R}}^{{n_x}}$ | `<fill SI / dtype>` | Initial state $x_0$, state evolution |
| $u$ | Control / algorithmic decision / parameters | $\\mathbb{{R}}^{{n_u}}$ | `<fill SI / dtype>` | Action, gain, schedule, or estimator output |
| $y$ | Observable measurement / output | $\\mathbb{{R}}^{{n_y}}$ | `<fill SI / dtype>` | Quantized / sampled observation |
| $w$ | Disturbance / noise / adversarial input | $\\mathbb{{R}}^{{n_w}}$ | `<fill SI / dtype>` | Thermal, load burst, drift, quantization error |
| $\\mathcal{{C}}$ | Hard feasible & safety constraint set | $g(x, u) \\le 0$ | Hard bounds | Latency `p99`, RAM, rail/torque/safety limits |
| $J(x, u, w)$ | Primary objective functional | Scalar (`higher`/`lower`) | `<fill unit>` | Exact metric maximized or minimized |

---

## 2. Fundamental Limit Gap Table (`KS-U1` Guard)

| Metric | Current Simple Baseline | Theoretical Fundamental Limit (Law / Bound) | Measured Gap | Action (`KEEP` / `DROP`) |
|---|---|---|---|---|
| Primary metric $J$ | `<measured baseline>` | `<Shannon / CRLB / Little's Law / Nyquist / Big-O>` | `<gap %>` | `<KEEP if structural gap else DROP>` |
| Tail latency (`p99`) | `<ms>` | `<RT / SLA ceiling ms>` | `<margin ms>` | `<KEEP/DROP>` |
| Peak memory / state | `<KB>` | `<RAM / Flash / cache cap KB>` | `<margin KB>` | `<KEEP/DROP>` |
| Precision floor | `float64` ref | `float32` / `Q(m.n)` (`<= max_quant_drop_rel`) | `<LSB / %>` | `<KEEP/DROP>` |

> **Anti-Theory-Slop Law (`KS-U1`)**: If the gap between the strong simple baseline and the fundamental limit is already within project requirements, **`DROP` immediately** and do not invent complexity.

---

## 3. SI Units, Complexity & Numerical Budget

| Budget Dimension | Requirement | Hard Kill-Switch Limit | Verification Tool |
|---|---|---|---|
| Dimensional consistency | Every equation term matches SI units | Zero dimensional mismatch | Manual + `check_invariants.py` (`KS-INV-SCALE`) |
| Time complexity | $O(\\cdot)$ worst-case per step | `max_latency_ratio <= 1.5`, `max_p99_ratio <= 2.0` | `probe_gate.py` (`KS-BUDGET-LATENCY`, `KS-BUDGET-P99`) |
| Space complexity | $O(\\cdot)$ peak heap/stack | `max_mem_ratio <= 1.5` | `probe_gate.py` (`KS-BUDGET-MEM`) |
| Numerical precision | `float32` or fixed-point `Q(m.n)` | `max_quant_drop_rel <= 0.05`, `max_lsb <= 2.0` | `probe_gate.py` (`KS-QUANT`) + `check_equivalence.py` |
| Numerical safety | No `NaN`/`Inf`, no uncaught exceptions | 0 failures under extreme fuzz | `probe_gate.py` (`KS-NUMERICS`) + `check_invariants.py` |

---

## 4. Three Falsifiable Predictions

1. **Prediction P1 (Primary Metric Win)**: Across `min_seeds >= 10` paired seeds against the strong simple baseline, the candidate improves $J$ by at least `<target %>` with both Student-$t$ and Bootstrap 95% `ci_low > 0` and Wilcoxon $p < 0.05$. **Kill condition**: Any CI crossing `0` or Wilcoxon $p \\ge 0.05$ (`KS-BASELINE-CI`, `KS-WILCOXON`).
2. **Prediction P2 (Non-Ideality & Quantization Survival)**: Under `float32` / `Q(m.n)` quantization and perturbation stress sweeps (`+15%` parameter drift, elevated noise/burst load), candidate degradation stays within `<= 5%` of float64 and never loses to baseline beyond `stress_max_drop_rel`. **Kill condition**: `KS-QUANT` or `KS-STRESS` failure.
3. **Prediction P3 (Structural Invariant & Cross-Language Port Fidelity)**: Analytical derivatives (gradient/Jacobian), conservation/monotonicity/scaling invariants, and target-language port equivalence all pass (`max_abs_err <= 1e-5`, `max_rel_err <= 1e-4`). **Kill condition**: Any `KS-INV-*` or `KS-EQ-*` failure.

---

## 5. Strong Simple Baseline Contract (No Strawman)

- **Baseline Algorithm**: `<name exact standard method: e.g., Tuned PID+FF, LRU, Ridge/OLS, Wiener/EMA, HashMap>`
- **Equal-Budget Parity**: Same DOF, sample count, bit-width, memory cap, and tuning effort as candidate.
- **Tuning Protocol**: Baseline hyperparameters are tuned fairly on the same validation seeds (never crippled).
- **Artifact Outputs**:
  - Probe harness: `{out_dir / 'probe_template.py'}`
  - Quantitative gate input: `{out_dir / 'results.json'}`
  - Equivalence golden vectors: `{out_dir / 'golden.jsonl'}`
"""


def _render_probe_template(*, scripts_dir: Path, slug: str, mode: str, goal: str) -> str:
    scripts_dir_lit = repr(str(scripts_dir))
    goal_lit = repr(goal)
    return f"""#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (c) 2026 BlackBuddle
\"\"\"Reproducible /theory-forge probe harness for '{slug}' ({mode}).

Goal: {goal}

Replace baseline_fn / candidate_fn / invariant checks below with the real bottleneck probe.
Outputs written next to this script:
  - results.json   (validated by probe_gate.py --input results.json)
  - golden.jsonl   (validated by check_equivalence.py --golden golden.jsonl --target ...)
Exposes get_invariants() for check_invariants.py --module <this_file>.
\"\"\"
from __future__ import annotations

import json
import math
import os
import random
import sys
from pathlib import Path
from typing import Any

WORKSPACE_DIR = Path(__file__).resolve().parent
_ENV_SCRIPTS = os.environ.get("THEORY_FORGE_SCRIPTS")
SCRIPTS_DIR = Path(_ENV_SCRIPTS) if _ENV_SCRIPTS else Path({scripts_dir_lit})
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_invariants  # noqa: E402
import probe_gate  # noqa: E402

GOAL = {goal_lit}
N_SEEDS = 12
SIGNAL_LEN = 128


def _generate_case(seed: int, noise_std: float = 0.65, drift: float = 0.0) -> dict[str, Any]:
    rng = random.Random(10_000 + seed)
    truth = [math.sin(0.06 * t + 0.3 * seed) * (1.0 + drift) for t in range(SIGNAL_LEN)]
    obs = [v + rng.gauss(0.0, noise_std) for v in truth]
    return {{"seed": seed, "truth": truth, "obs": obs, "noise_var": noise_std * noise_std}}


def baseline_fn(case: dict[str, Any]) -> list[float]:
    \"\"\"Strong simple baseline: 3-tap causal moving average.\"\"\"
    obs = case["obs"]
    out: list[float] = []
    acc = 0.0
    for i, val in enumerate(obs):
        acc += val
        if i >= 3:
            acc -= obs[i - 3]
            out.append(acc / 3.0)
        else:
            out.append(acc / (i + 1))
    return out


def candidate_fn(case: dict[str, Any], *, quantize_f32: bool = False) -> list[float]:
    \"\"\"Candidate formulation: Kalata steady-state 2-state (position+velocity) alpha-beta Kalman filter.\"\"\"
    obs = case["obs"]
    sigma_a = 0.008
    sigma_z = math.sqrt(max(1e-6, case.get("noise_var", 0.4225)))
    # Tracking index lambda = sigma_a * dt^2 / sigma_z (dt = 1) -> exact steady-state Kalata gains:
    lam = sigma_a / sigma_z
    r_k = (4.0 + lam - math.sqrt(8.0 * lam + lam * lam)) / 4.0
    alpha = 1.0 - r_k * r_k
    beta = 2.0 * (2.0 - alpha) - 4.0 * math.sqrt(max(1e-12, 1.0 - alpha))

    pos = 0.5 * (obs[0] + obs[1]) if len(obs) > 1 else obs[0]
    vel = 0.0
    out: list[float] = []
    if quantize_f32:
        q32 = probe_gate.quantize_float32
        for val in obs:
            pred_pos = pos + vel
            resid = val - pred_pos
            pos = q32(pred_pos + alpha * resid)
            vel = q32(vel + beta * resid)
            out.append(pos)
    else:
        for val in obs:
            pred_pos = pos + vel
            resid = val - pred_pos
            pos = pred_pos + alpha * resid
            vel = vel + beta * resid
            out.append(pos)
    return out


def rmse_score(pred: list[float], case: dict[str, Any]) -> float:
    truth = case["truth"]
    mse = sum((p - t) ** 2 for p, t in zip(pred, truth)) / len(truth)
    return math.sqrt(mse)


# --- Analytical kernel & invariants for check_invariants.py ---

def _energy_objective(x: list[float]) -> float:
    return 0.5 * (x[0] * x[0] + 2.0 * x[1] * x[1]) + 0.25 * math.sin(x[0] * x[1])


def _energy_grad(x: list[float]) -> list[float]:
    c = 0.25 * math.cos(x[0] * x[1])
    return [x[0] + c * x[1], 2.0 * x[1] + c * x[0]]


def _state_map(x: list[float]) -> list[float]:
    return [0.8 * x[0] + 0.2 * x[1], -0.1 * x[0] + 0.9 * x[1]]


def _state_jac(_x: list[float]) -> list[list[float]]:
    return [[0.8, 0.2], [-0.1, 0.9]]


def _safe_saturation(x: float) -> float:
    clamped = max(-50.0, min(50.0, float(x)))
    return math.tanh(clamped)


def _orthogonal_step(v: list[float]) -> list[float]:
    c, s = math.cos(0.4), math.sin(0.4)
    return [c * v[0] - s * v[1], s * v[0] + c * v[1]]


def get_invariants() -> list[dict[str, Any]]:
    \"\"\"Return invariant checks consumed by check_invariants.py --module.\"\"\"
    pts = [[0.5, -0.4], [-1.1, 0.8], [0.2, 1.3]]
    return [
        check_invariants.check_finite_diff_gradient(_energy_objective, _energy_grad, pts),
        check_invariants.check_finite_diff_jacobian(_state_map, _state_jac, pts),
        check_invariants.check_bounds_and_fuzz(
            _safe_saturation,
            [0.0, 1e-300, -1e-300, 1e100, -1e100],
            lower=-1.0,
            upper=1.0,
        ),
        check_invariants.check_monotonicity(_safe_saturation, [-5.0, -1.0, 0.0, 1.0, 5.0], direction="nondecreasing"),
        check_invariants.check_conservation(_orthogonal_step, pts, lambda v: v[0] ** 2 + v[1] ** 2, tol=1e-9),
        check_invariants.check_scaling_homogeneity(_state_map, pts, [0.5, 2.0, 5.0], degree=1.0, tol=1e-6),
    ]


def run_probe() -> dict[str, Any]:
    cases = [_generate_case(seed) for seed in range(N_SEEDS)]
    bm = probe_gate.benchmark_callables(
        baseline_fn,
        candidate_fn,
        cases,
        score_fn=rmse_score,
        warmup=2,
    )
    quant_scores = [rmse_score(candidate_fn(c, quantize_f32=True), c) for c in cases]

    stress_high_noise = [_generate_case(100 + s, noise_std=1.10) for s in range(6)]
    stress_drift = [_generate_case(200 + s, noise_std=0.75, drift=0.20) for s in range(6)]
    stress_cases = [
        {{
            "name": "high_noise_1.7x",
            "baseline": [rmse_score(baseline_fn(c), c) for c in stress_high_noise],
            "candidate": [rmse_score(candidate_fn(c), c) for c in stress_high_noise],
        }},
        {{
            "name": "gain_drift_+20%",
            "baseline": [rmse_score(baseline_fn(c), c) for c in stress_drift],
            "candidate": [rmse_score(candidate_fn(c), c) for c in stress_drift],
        }},
    ]

    results_payload: dict[str, Any] = {{
        "higher_is_better": False,
        "min_seeds": 10,
        "min_improvement_rel": 0.05,
        "require_wilcoxon": True,
        "wilcoxon_alpha": 0.05,
        "baseline_scores": bm["baseline_scores"],
        "candidate_scores": bm["candidate_scores"],
        "baseline_latency_ms": bm["baseline_latency_ms"],
        "candidate_latency_ms": bm["candidate_latency_ms"],
        "max_latency_ratio": 1.5,
        "baseline_p99_ms": bm["baseline_p99_ms"],
        "candidate_p99_ms": bm["candidate_p99_ms"],
        "max_p99_ratio": 2.0,
        "baseline_mem_kb": max(1.0, bm["baseline_mem_kb"]),
        "candidate_mem_kb": max(1.0, bm["candidate_mem_kb"]),
        "max_mem_ratio": 1.5,
        "quantized_scores": quant_scores,
        "max_quant_drop_rel": 0.05,
        "stress_cases": stress_cases,
        "stress_max_drop_rel": 0.0,
    }}

    results_path = WORKSPACE_DIR / "results.json"
    results_path.write_text(json.dumps(results_payload, indent=2), encoding="utf-8")

    golden_path = WORKSPACE_DIR / "golden.jsonl"
    golden_lines: list[str] = []
    for idx, case in enumerate(cases):
        rec = {{
            "id": f"seed_{{case['seed']}}",
            "input": {{"obs": case["obs"], "noise_var": case["noise_var"]}},
            "output": candidate_fn(case),
            "latency_ms": bm["candidate"]["latencies_ms"][idx],
        }}
        golden_lines.append(json.dumps(rec))
    golden_path.write_text("\\n".join(golden_lines) + "\\n", encoding="utf-8")

    gate_res = probe_gate.evaluate_gate(
        baseline_scores=results_payload["baseline_scores"],
        candidate_scores=results_payload["candidate_scores"],
        higher_is_better=results_payload["higher_is_better"],
        min_seeds=results_payload["min_seeds"],
        min_improvement_rel=results_payload["min_improvement_rel"],
        require_wilcoxon=results_payload["require_wilcoxon"],
        wilcoxon_alpha=results_payload["wilcoxon_alpha"],
        baseline_latency_ms=results_payload["baseline_latency_ms"],
        candidate_latency_ms=results_payload["candidate_latency_ms"],
        max_latency_ratio=results_payload["max_latency_ratio"],
        baseline_p99_ms=results_payload["baseline_p99_ms"],
        candidate_p99_ms=results_payload["candidate_p99_ms"],
        max_p99_ratio=results_payload["max_p99_ratio"],
        baseline_mem_kb=results_payload["baseline_mem_kb"],
        candidate_mem_kb=results_payload["candidate_mem_kb"],
        max_mem_ratio=results_payload["max_mem_ratio"],
        quantized_scores=results_payload["quantized_scores"],
        max_quant_drop_rel=results_payload["max_quant_drop_rel"],
        stress_cases=results_payload["stress_cases"],
        stress_max_drop_rel=results_payload["stress_max_drop_rel"],
    )
    inv_res = check_invariants.run_invariant_suite(get_invariants())
    return {{"gate": gate_res, "invariants": inv_res}}


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    outcome = run_probe()
    print(outcome["gate"]["markdown"])
    print()
    print(outcome["invariants"]["markdown"])
    passed = outcome["gate"]["verdict"] == "PASS" and outcome["invariants"]["verdict"] == "PASS"
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
"""


def _render_decision_card(
    *,
    project_dir: Path,
    out_dir: Path,
    slug: str,
    mode: str,
    goal: str,
    today_iso: str,
) -> str:
    return f"""<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->
# Stage 4 Decision Card (User Approval Required) — `{slug}`

- **Date**: `{today_iso}` | **Mode**: `{mode}`
- **Target Project**: `{project_dir}`
- **Experiment Workspace**: `{out_dir}`
- **Goal**: {goal}
- **Adversarial Judge Independence Tier**: `<[Tier 1: Cross-Family Isolated Judge] | [Tier 2: Same-Family Isolated Subagent] | [Tier 3: Single-Session Self-Audit — Reduced Independence]>`

---

## 1. Quantitative Verification Summary

| Metric / Gate | Strong Simple Baseline | Surviving Candidate | Delta / Verdict | Evidence |
|---|---|---|---|---|
| Primary Metric ($J$) | `<value>` | `<value>` | `<+-%>`, 95% CI `[<low>, <high>]` | `probe_gate.py` |
| Wilcoxon Signed-Rank | — | `p = <value>` | `<PASS / REJECT>` (`n >= 10`) | `probe_gate.py` |
| Mean / `p99` Latency Ratio | `1.00x` | `<mean>x` / `<p99>x` | `<PASS / REJECT>` | `probe_gate.py` |
| Peak Memory Ratio | `1.00x` | `<ratio>x` | `<PASS / REJECT>` | `probe_gate.py` |
| Quantization (`float32`/`Q(m.n)`) | — | drop `<%>` | `<PASS / REJECT>` | `KS-QUANT` |
| Worst Stress Margin | — | `<case: +-%>` | `<PASS / REJECT>` | `KS-STRESS` |
| Mathematical / Physical Invariants | — | `<passed/total>` | `<PASS / REJECT>` | `check_invariants.py` |
| Target-Language Port Equivalence | — | `max_abs=<val>`, `LSB=<val>` | `<PASS / N/A>` | `check_equivalence.py` |
| Wave 2 Adversarial Audit | — | `Blocker=<0>` / `Major=<n>` | `<PASS / REJECT>` | `reports/wave2_judge.md` |

---

## 2. Complexity-Adjusted ROI

| Evaluation Axis | Keep Simple Baseline | Adopt Candidate Theory | Notes |
|---|---|---|---|
| Primary Metric Gain | `0%` (baseline) | `<+% / delta>` | Resolves true bottleneck? |
| Implementation & Maintenance Footprint | Low (`0` added LOC) | `<added LOC / modules / deps>` | Debugging & onboarding cost |
| Runtime / Hardware Margin | `<margin>` | `<margin>` | Real-time (`Hz`) / RAM / power impact |
| Runtime Fallback Safety | N/A | `<feature flag / clamp / Safe Baseline Fallback>` | Operational risk |
| **Complexity-Adjusted ROI Verdict** | Baseline | **`<High / Medium / Low (Recommend DROP)>`** | Anti-Theory-Slop judgment |

---

## 3. Rejected Alternatives & Kill-Switch Reasons

- `<Candidate B>`: `<Rejection reason — e.g., KS-BASELINE-CI, KS-QUANT, KS-U5 prior-art collision>`
- `<Candidate C>`: `<Rejection reason>`

---

## 4. User Decision Options (Approval Required Before Production Edits)

- **Option A (Recommended if gates & ROI pass)**: Port the winning candidate into production with the Safe Baseline Fallback circuit-breaker and run `check_equivalence.py` + real-target benchmarks.
- **Option B (Conservative / `DROP`)**: Complexity-adjusted ROI is insufficient or operational risk is too high; keep the tuned simple baseline and archive this study as a dead end.
- **Option C (Scoped Re-Probe — Max 1 Refinement)**: Tighten `<specific constraint / quantization / hardware stress>` and run one bounded refinement pass before deciding.

> **Approval Gate**: Reply with Option A, B, or C (present this card in the user's language). No production files, firmware flashing, or live/hardware actuation will proceed without explicit user confirmation.
"""


def _render_wave1_inventor(
    *,
    project_dir: Path,
    out_dir: Path,
    scripts_dir: Path,
    slug: str,
    mode: str,
    goal: str,
) -> str:
    spec_path = out_dir / "locked_spec.md"
    probe_path = out_dir / "probe_template.py"
    results_path = out_dir / "results.json"
    golden_path = out_dir / "golden.jsonl"
    report_path = out_dir / "reports" / "wave1_inventor.md"
    return f"""<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->
# Wave 1 Brief — `theory-inventor` (Theory Formulation & Quantitative Probe)

## Execution Guidance (Harness-Agnostic)
- Run with a strong mathematical and coding reasoning model (in an isolated subagent/session if your harness supports it, or sequentially in your current session).
- Check `harness-profile.md` if present for your local subagent/shell conventions.

## Scope & Strict Ownership
- **Mode**: `{mode}` | **Goal**: {goal}
- **Project Dir (read-only)**: `{project_dir}`
- **Locked Spec (read first)**: `{spec_path}`
- **Owned Writable Files ONLY**:
  - `{probe_path}`
  - `{results_path}`
  - `{golden_path}`
  - `{report_path}`
- **DO NOT** edit any production source files in `{project_dir}` (hold production edits and hardware/destructive actions for explicit user approval).

## Context & Execution Budget
- Search with `rg`/`grep` first; limit file reads to `<=15` targeted slices (never dump whole directories).
- Finish within ~15–20 turns and `<150K` context.
- Every candidate MUST compete against the strong equal-budget simple baseline in `{spec_path}`.
- If the simple baseline already meets requirements within margin, return `DROP` honestly (`KS-U1`).

## Required Executable Verification Commands
```bash
python "{probe_path}"
python "{scripts_dir / 'probe_gate.py'}" --input "{results_path}"
python "{scripts_dir / 'check_invariants.py'}" --module "{probe_path}"
```

## Deliverable Format (Write to `{report_path}`)
- Line 1: `STATUS: DONE` (or `FAILED` / `APPROVAL_REQUIRED`)
- Line 2: `EVIDENCE: Executable Sandbox — <exact probe_gate + check_invariants verdicts>`
- Concise summary (in the user's language): surviving candidate(s), exact `probe_gate.py` & `check_invariants.py` numbers, rejected candidates (`KS-*`), and any open risks classified as `Blocker / Major / Nit`.
"""


def _render_wave1_prior_art(
    *,
    project_dir: Path,
    out_dir: Path,
    slug: str,
    mode: str,
    goal: str,
) -> str:
    spec_path = out_dir / "locked_spec.md"
    report_path = out_dir / "reports" / "wave1_prior_art.md"
    return f"""<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->
# Wave 1 Brief — `prior-art-killer` (Prior Art, DOI/arXiv & Patent Audit)

## Execution Guidance (Harness-Agnostic)
- Run with a web-search-capable research model (in parallel with `theory-inventor` if your harness supports isolated subagents, or sequentially).
- Check `harness-profile.md` if present for your local subagent conventions.

## Scope & Strict Read-Only Rule
- **Mode**: `{mode}` | **Goal**: {goal}
- **Project Dir (read-only)**: `{project_dir}`
- **Locked Spec**: `{spec_path}`
- **Writable File ONLY**: `{report_path}` (no edits to code or probes).

## Audit Budget & Verification Rules
- Search with `rg`/`grep` first, keep file reads to `<=15` targeted slices (never dump whole directories), finish within ~15–20 turns and `<150K` context.
- Use live web search to verify academic papers (`DOI` / `arXiv`), RFC/IEEE/ISO standards, open-source libraries, and patent claims. **Never fabricate or cite unverified DOIs/URLs.**
- Mode-specific ruling:
  - In **`invent`** mode: exact equivalence or disguised variable substitution $v = f(u)$ matching published prior art is a **`Blocker`** (`KS-U5`).
  - In **`apply`** mode: identify battle-tested textbook/paper algorithms and known pitfalls/failure modes so we reuse proven theory instead of reinventing a fragile variant.
- Cite real files/URLs, classify findings as **`Blocker / Major / Nit`**, omit generic praise, and if no real `Blocker`/`Major` exists exit in 3 lines with `PASS (0 Blocker)`.

## Deliverable Format (Write to `{report_path}`)
- Line 1: `STATUS: DONE` (or `FAILED`)
- Line 2: `EVIDENCE: Literature Audit — <live web search queries & verified URLs/DOIs>`
- Severity-classified (`Blocker / Major / Nit`) prior-art findings in the user's language.
"""


def _render_wave2_judge(
    *,
    project_dir: Path,
    out_dir: Path,
    scripts_dir: Path,
    slug: str,
    mode: str,
    goal: str,
) -> str:
    spec_path = out_dir / "locked_spec.md"
    probe_path = out_dir / "probe_template.py"
    results_path = out_dir / "results.json"
    golden_path = out_dir / "golden.jsonl"
    inv_report = out_dir / "reports" / "wave1_inventor.md"
    art_report = out_dir / "reports" / "wave1_prior_art.md"
    report_path = out_dir / "reports" / "wave2_judge.md"
    return f"""<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->
# Wave 2 Brief — `theory-judge` (Independent Read-Only Adversarial Audit)

## Execution & 3-Tier Independence Rule (Harness-Agnostic)
- **Tier 1 (Recommended)**: Execute in a fresh, zero-history, strictly `read-only` session on a **different model family** from `theory-inventor` (e.g., Claude judging Gemini/GPT, or Gemini/GPT judging Claude).
- **Tier 2 (Isolated Same-Family)**: If only one model family is available, run in a fresh zero-history read-only subagent passing only the evidence files below (never the inventor's reasoning trace).
- **Tier 3 (Single-Session Fallback)**: Only if isolated execution is unavailable; you MUST stamp `[Tier 3: Single-Session Self-Audit — Reduced Independence]` on the report and `decision_card.md`.

## Scope & Strict Read-Only Boundary
- **Mode**: `{mode}` | **Goal**: {goal}
- **Strictly `read-only`**: NEVER modify code, tests, or probe outputs. Write ONLY the final report to `{report_path}`.
- **Target Evidence Files (bounded read scope)**:
  1. `{spec_path}`
  2. `{probe_path}`
  3. `{results_path}`
  4. `{golden_path}` (inspect header/sample lines only)
  5. `{inv_report}` and `{art_report}`
  6. Referenced gate harnesses in `{scripts_dir}` (only if needed)
  7. Project context in `{project_dir}` (via targeted `rg`/`grep` slices only)

## Audit Context & Severity Rules
- Search with `rg`/`grep` first, keep file reads to `<=15` targeted slices (never dump whole directories), finish within ~15–20 turns and `<150K` context.
- Hunt ruthlessly for:
  1. **Disguised variable substitutions ($v = f(u)$)** reducing the "novel" formulation to linear OLS/CS/classic transforms (`KS-U5`).
  2. **Strawman baselines** (crippled DOF, missing normalization, untuned baseline hyperparameters, `KS-U2`).
  3. **Hidden explosions**: dynamic-range overflow, tail `p99` spikes, hidden $O(N^2)$ loops, fixed-point saturation, or RAM growth (`KS-U3`).
  4. **Unmodeled real-world non-idealities**: noise placement before vs after nonlinear stages, sensor/transport delay, parameter drift, adversarial inputs (`KS-U4`).
  5. **Complexity-Adjusted ROI**: flag "Theory-Slop" where marginal gain does not justify maintenance debt (`KS-U1`).
- Cite exact files/line ranges/numbers, classify strictly as **`Blocker / Major / Nit`**, omit generic praise, and if no real `Blocker`/`Major` exists exit in 3 lines with `PASS (0 Blocker)`.

## Deliverable Format (Write to `{report_path}`)
- Line 1: `STATUS: DONE` (or `FAILED`)
- Line 2: `INDEPENDENCE_TIER: Tier 1 | Tier 2 | Tier 3`
- Line 3: `EVIDENCE: Adversarial Audit — <audited files & reproduced numeric checks>`
- Final Verdict (`PASS (0 Blocker)` or `REJECT (<N> Blocker)`), severity ledger (`Blocker / Major / Nit`), and concise A/B recommendation (in the user's language) for Stage 4 `decision_card.md`.
"""


def init_workspace(
    *,
    project_dir: Path,
    slug: str,
    mode: str,
    goal: str,
    out_dir: Path | None = None,
    force: bool = False,
) -> dict[str, Any]:
    if mode not in ("apply", "invent"):
        raise ValueError(f"Unsupported mode {mode!r}; expected 'apply' or 'invent'")
    safe_slug = sanitize_slug(slug)
    proj = project_dir.resolve()
    today = dt.date.today()
    today_compact = today.strftime("%Y%m%d")
    today_iso = today.isoformat()

    target_dir = out_dir.resolve() if out_dir is not None else (proj / "experiments" / f"tf_{today_compact}_{safe_slug}")
    prompts_dir = target_dir / "prompts"
    reports_dir = target_dir / "reports"

    files_to_write: dict[Path, str] = {
        target_dir / "locked_spec.md": _render_locked_spec(
            project_dir=proj,
            out_dir=target_dir,
            slug=safe_slug,
            mode=mode,
            goal=goal,
            today_iso=today_iso,
        ),
        target_dir / "probe_template.py": _render_probe_template(
            scripts_dir=SCRIPTS_DIR,
            slug=safe_slug,
            mode=mode,
            goal=goal,
        ),
        target_dir / "decision_card.md": _render_decision_card(
            project_dir=proj,
            out_dir=target_dir,
            slug=safe_slug,
            mode=mode,
            goal=goal,
            today_iso=today_iso,
        ),
        prompts_dir / "wave1_inventor.md": _render_wave1_inventor(
            project_dir=proj,
            out_dir=target_dir,
            scripts_dir=SCRIPTS_DIR,
            slug=safe_slug,
            mode=mode,
            goal=goal,
        ),
        prompts_dir / "wave1_prior_art.md": _render_wave1_prior_art(
            project_dir=proj,
            out_dir=target_dir,
            slug=safe_slug,
            mode=mode,
            goal=goal,
        ),
        prompts_dir / "wave2_judge.md": _render_wave2_judge(
            project_dir=proj,
            out_dir=target_dir,
            scripts_dir=SCRIPTS_DIR,
            slug=safe_slug,
            mode=mode,
            goal=goal,
        ),
    }

    if not force:
        existing = [p for p in files_to_write if p.exists()]
        if existing:
            raise FileExistsError(
                f"Workspace already contains files ({existing[0]}). Pass --force or choose a new --slug/--out-dir."
            )

    prompts_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    for path, content in files_to_write.items():
        path.write_text(content, encoding="utf-8")

    return {
        "workspace_dir": str(target_dir),
        "slug": safe_slug,
        "mode": mode,
        "files": [str(p) for p in files_to_write],
    }


def _run_checked(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    if proc.returncode != 0:
        raise AssertionError(
            f"Command failed (rc={proc.returncode}): {cmd}\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    return proc


def run_self_test() -> int:
    # End-to-end integrated self-test inside an isolated temporary directory
    if str(SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_DIR))
    import probe_gate  # noqa: E402

    with tempfile.TemporaryDirectory(prefix="tf_ws_selftest_") as tmp:
        tmp_root = Path(tmp)
        fake_project = tmp_root / "sample_repo"
        fake_project.mkdir(parents=True, exist_ok=True)

        # 1. Run CLI init
        p_init = _run_checked(
            [
                sys.executable,
                str(Path(__file__).resolve()),
                "init",
                "--project-dir",
                str(fake_project),
                "--slug",
                "kalman-filter-demo",
                "--mode",
                "invent",
                "--goal",
                "Reduce RMSE under high sensor noise within float32 budget",
            ]
        )
        init_meta = json.loads(p_init.stdout)
        ws = Path(init_meta["workspace_dir"])
        expected_rel = [
            "locked_spec.md",
            "probe_template.py",
            "decision_card.md",
            "prompts/wave1_inventor.md",
            "prompts/wave1_prior_art.md",
            "prompts/wave2_judge.md",
        ]
        for rel in expected_rel:
            fp = ws / rel
            assert fp.is_file(), f"Missing generated file: {fp}"
            assert fp.stat().st_size > 100, f"Generated file unexpectedly small: {fp}"

        # Verify key sections & standalone harness-agnostic contracts in generated markdown files
        spec_txt = (ws / "locked_spec.md").read_text(encoding="utf-8")
        assert "Canonical Form" in spec_txt and "Fundamental Limit Gap" in spec_txt and "Falsifiable Predictions" in spec_txt
        w1_inv = (ws / "prompts" / "wave1_inventor.md").read_text(encoding="utf-8")
        w2_jdg = (ws / "prompts" / "wave2_judge.md").read_text(encoding="utf-8")
        dec_txt = (ws / "decision_card.md").read_text(encoding="utf-8")
        assert "<150K" in w1_inv and "<=15" in w1_inv and "Harness-Agnostic" in w1_inv
        assert "Tier 1" in w2_jdg and "Tier 3" in w2_jdg and "Blocker / Major / Nit" in w2_jdg
        assert "Independence Tier" in dec_txt and "Option A" in dec_txt

        # 2. Execute generated probe_template.py via subprocess
        _run_checked([sys.executable, str(ws / "probe_template.py")], cwd=tmp_root)
        results_json = ws / "results.json"
        golden_jsonl = ws / "golden.jsonl"
        assert results_json.is_file() and golden_jsonl.is_file()

        # 3. Validate results.json through probe_gate.py --input
        p_gate = _run_checked(
            [sys.executable, str(SCRIPTS_DIR / "probe_gate.py"), "--input", str(results_json), "--json"]
        )
        gate_data = json.loads(p_gate.stdout)
        assert gate_data["verdict"] == "PASS", gate_data

        # 4. Validate probe_template.py invariants through check_invariants.py --module
        p_inv = _run_checked(
            [sys.executable, str(SCRIPTS_DIR / "check_invariants.py"), "--module", str(ws / "probe_template.py"), "--json"]
        )
        inv_data = json.loads(p_inv.stdout)
        assert inv_data["verdict"] == "PASS" and inv_data["passed_count"] == 6, inv_data

        # 5. Simulate independent float32 target port recomputing Kalata alpha-beta filter from rec["input"]
        target_jsonl = ws / "target.jsonl"
        target_lines: list[str] = []
        for line in golden_jsonl.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            inp = rec["input"]
            obs = inp["obs"]
            q32 = probe_gate.quantize_float32
            sigma_z = math.sqrt(max(1e-6, float(inp["noise_var"])))
            lam = 0.008 / sigma_z
            r_k = (4.0 + lam - math.sqrt(8.0 * lam + lam * lam)) / 4.0
            alpha = q32(1.0 - r_k * r_k)
            beta = q32(2.0 * (2.0 - alpha) - 4.0 * math.sqrt(max(1e-12, 1.0 - alpha)))
            pos = q32(0.5 * (obs[0] + obs[1]) if len(obs) > 1 else obs[0])
            vel = q32(0.0)
            q_out: list[float] = []
            for z in obs:
                pred = q32(pos + vel)
                resid = q32(q32(z) - pred)
                pos = q32(pred + alpha * resid)
                vel = q32(vel + beta * resid)
                q_out.append(pos)
            target_lines.append(
                json.dumps(
                    {
                        "id": rec["id"],
                        "output": q_out,
                        "latency_ms": float(rec["latency_ms"]) * 1.05,
                    }
                )
            )
        target_jsonl.write_text("\n".join(target_lines) + "\n", encoding="utf-8")

        p_eq = _run_checked(
            [
                sys.executable,
                str(SCRIPTS_DIR / "check_equivalence.py"),
                "--golden",
                str(golden_jsonl),
                "--target",
                str(target_jsonl),
                "--abs-tol",
                "1e-5",
                "--rel-tol",
                "1e-4",
                "--q-frac-bits",
                "15",
                "--max-lsb",
                "2.0",
                "--max-latency-ratio",
                "1.5",
                "--json",
            ]
        )
        eq_data = json.loads(p_eq.stdout)
        assert eq_data["verdict"] == "PASS", eq_data

    print("FORGE_WORKSPACE_SELF_TEST_PASS=END_TO_END (init + probe + gate + invariants + equivalence)")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="/theory-forge v2.1 experiment workspace scaffolder")
    parser.add_argument("--self-test", action="store_true", help="Run integrated end-to-end self-test")
    subparsers = parser.add_subparsers(dest="command")

    p_init = subparsers.add_parser("init", help="Initialize a reproducible experiment workspace")
    p_init.add_argument("--project-dir", required=True, help="Target project root directory")
    p_init.add_argument("--slug", required=True, help="Short experiment slug (e.g. kalman-filter)")
    p_init.add_argument("--mode", required=True, choices=["apply", "invent"], help="Theory-forge mode")
    p_init.add_argument("--goal", required=True, help="Concise optimization or invention goal")
    p_init.add_argument("--out-dir", default=None, help="Optional custom workspace output directory")
    p_init.add_argument("--force", action="store_true", help="Allow overwriting existing template files")

    args = parser.parse_args()
    if args.self_test:
        return run_self_test()

    if args.command == "init":
        meta = init_workspace(
            project_dir=Path(args.project_dir),
            slug=args.slug,
            mode=args.mode,
            goal=args.goal,
            out_dir=Path(args.out_dir) if args.out_dir else None,
            force=bool(args.force),
        )
        print(json.dumps(meta, ensure_ascii=False, indent=2))
        return 0

    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

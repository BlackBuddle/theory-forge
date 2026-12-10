---
name: theory-forge
description: Purpose-driven first-principles theory discovery, canonical limit-gap audit, multi-seed falsification, and verified code integration (/theory-forge [apply|invent] <target/goal>). Maps any software, distributed, optimization, signal, control, physics/EM/device, or statistical bottleneck to high-level theory, falsifies via executable probes and cross-family audits, and implements approved winners with equivalence checks.
argument-hint: "[apply|invent] <대상 프로젝트/모듈 또는 목표>"
disable-model-invocation: true
---
<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->

# `/theory-forge` v2.0 — Purpose-Driven First-Principles Theory Discovery, Falsification & Integration Engine

Turn structural ceilings in **any** software, systems, or cyber-physical codebase into mathematically and physically verified code upgrades. Start from the **code's actual purpose and fundamental theoretical limit gap**, never from "insert fancy math for its own sake."

---

## 1. Core Laws & Architecture Overview

1. **Purpose & Fundamental Limit First (No Regex Toy Scans, No Theory-Slop)**:
   - Extract the **Canonical Problem Form** $(x, u, y, w, \mathcal{C}, J)$ from real architecture, hot loops, and runtime profiles—never grep for `for` loops or `PID` as a substitute for problem understanding.
   - Measure or bound the **Fundamental Limit Gap** (Little's Law/Kingman `p99`, Belady MIN, Shannon-Hartley, CRLB, Bode/Nyquist, $\Omega(n\log n)$, Johnson-Nyquist thermal floor). If headroom `< 20%`, or a plain bugfix/index/cache solves it, or a tuned simple baseline already meets SLA -> **`DROP` immediately (`KS-U1`)**.
2. **Domain-Agnostic 7-Family Lens**:
   - Treats all 7 disciplines equally: **(A) Software Systems / Distributed / Networking**, **(B) Optimization / Algorithms / OR**, **(C) Signal / InfoTheory / Comms**, **(D) Control / Dynamical Systems**, **(E) Physics / EM / Semiconductor Devices**, **(F) Statistics / Numerical / Probabilistic Inference**, **(G) AI / ML / RL / LLM Systems**.
3. **Mode Split (`apply` vs `invent`)**:
   - **`apply` (default — Production Engineering Upgrade)**: Adopt proven, peer-reviewed SOTA theory to break a verified bottleneck. Existing papers/standards are an **asset** (verify exact modern formulas via `search_web`). Pass bar: multi-seed `probe_gate.py` win (`Student-t` 95% CI + `Bootstrap` 95% CI + `Wilcoxon p < 0.05`) + `check_invariants.py` + **Complexity-Adjusted ROI** (reject `>400 LOC` exotic code for `<5%` gain!).
   - **`invent` (Novelty / Paper / Patent Breakthrough)**: Synthesize a genuinely new formulation or cross-domain isomorphism. Adds **`KS-U5`** (mandatory `prior-art-killer` DOI/arXiv/patent audit + cross-family `claude-opus-5-5-high` disguised variable-change $v = f(u)$ & rank/DOF ceiling audit).

---

## 2. Bundled Engineering Toolset & Reference Pack

All paths below are relative to this skill directory (`<SKILL_DIR>` = `<path-to-installed-theory-forge-skill>`):

### Executable Python 3 Stdlib Engines (`scripts/`)
- **`scripts/forge_workspace.py`**: Scaffolds `<project>/experiments/tf_<YYYYMMDD>_<slug>/` (`locked_spec.md`, `probe_template.py`, `decision_card.md`, `prompts/wave1_inventor.md`, `prompts/wave1_prior_art.md`, `prompts/wave2_opus_judge.md`).
  - Run: `python "<SKILL_DIR>/scripts/forge_workspace.py" init --project-dir "<proj>" --slug "<slug>" --mode <apply|invent> --goal "<goal>"`
- **`scripts/probe_gate.py`**: Quantitative falsification & benchmarking harness (`quantize_float32`, `quantize_fixed`, `wilcoxon_signed_rank_p`, `bootstrap_ci_95`, 2-pass `benchmark_callables` for `p50/p95/p99` latency + `tracemalloc` peak RAM, `evaluate_gate` enforcing `KS-SEEDS`, `KS-NUMERICS`, `KS-BASELINE-CI`, `KS-WILCOXON`, `KS-BUDGET-LATENCY`, `KS-BUDGET-P99`, `KS-BUDGET-MEM`, `KS-QUANT`, `KS-STRESS`).
  - Run: `python "<SKILL_DIR>/scripts/probe_gate.py" --input "<results.json>"`
- **`scripts/check_invariants.py`**: Numerical & physical invariant falsifier (`check_finite_diff_gradient`, `check_finite_diff_jacobian`, `check_bounds_and_fuzz`, `check_monotonicity`, `check_conservation`, `check_scaling_homogeneity`, enforcing `KS-INV-GRAD`, `KS-INV-JAC`, `KS-INV-FUZZ`, `KS-INV-BOUNDS`, `KS-INV-MONO`, `KS-INV-CONSERVE`, `KS-INV-SCALE`).
  - Run: `python "<SKILL_DIR>/scripts/check_invariants.py" --module "<probe.py>"`
- **`scripts/check_equivalence.py`**: Cross-language reference-to-target porting verifier comparing Golden JSONL vectors against target JSONL or `--exec "<cmd>"` (`max_abs_err`, `max_rel_err`, `RMSE`, `Q`-format LSB error, `latency_ratio`, enforcing `KS-EQ-NAN`, `KS-EQ-MISSING`, `KS-EQ-ABS`, `KS-EQ-REL`, `KS-EQ-LSB`, `KS-EQ-LATENCY`).
  - Run: `python "<SKILL_DIR>/scripts/check_equivalence.py" --golden "<golden.jsonl>" --target "<target.jsonl>" [--q-frac-bits N]`

### On-Demand Reference Pack (`references/`) — Strict Selective-Read Token Rule
- **NEVER bulk-read all `references/` (~26K tokens) or `scripts/*.py` (~32K tokens)**: First locate the exact heading with `rg -n "^## |^### " "<SKILL_DIR>/references/<file>"`, then `read_file` **ONLY the 1 relevant domain subsection (`StartLine`/`EndLine`, ~50–120 lines = ~1.5K tokens, ~85–90% savings)**. Invoke `scripts/*.py` via CLI (`--help`/flags) rather than reading their source.
- **Stage 0 & 1**: `references/canonical-reduction.md` (Canonical Form $(x,u,y,w,\mathcal{C},J)$, 7-domain Fundamental Limit Gap tables, `DROP` rule, live `search_web` grounding).
- **Stage 2 & 3**: `references/falsification-protocol.md` (`apply`/`invent` contract, `KS-U1`..`KS-U5` + 22 script `KS-*` gates, Complexity-Adjusted ROI rubric, domain add-ons including AI/ML/RL, Max-1 Refinement / Permanent Kill).
- **Stage 3 (Multi-Agent Waves — `invent` or high-risk `apply` ONLY)**: `references/wave-prompts.md` (2-Wave `spawn_task.py` launch + zero-token doorbell recipe, 4 battle-tested role templates including `claude-opus-5-5-high` read-only judge).
- **Stage 4 & 5**: `references/target-porting.md` (MCU C `Q`-format, Rust `no_std`/SIMD, ROS 2 RT, JVM/Node/Python porting playbooks, mandatory **Safe Baseline Fallback** circuit-breaker, Golden Vector equivalence, `E3` hardware lock gate, win/dead-end knowledge archival).

---

## 3. Six-Stage Falsification-First Pipeline

Parse `$ARGUMENTS` for optional leading mode (`apply` default | `invent`) and `<target/goal>`.

### Stage 0 — Canonical Reduction & Fundamental-Limit Gap (`direct` or `bottleneck-profiler`)
1. Read target architecture (`GEMINI.md`, `openspec/`, core modules, benchmarks) with `rg`/`fd` and bounded `read_file` slices.
2. Consult `references/canonical-reduction.md`: formulate the 6-tuple $(x, u, y, w, \mathcal{C}, J)$, measure/record the current baseline, and bound the **Fundamental Limit**.
3. If Headroom `< 20%`, or a simple bugfix/index/parameter tune solves the issue -> **STOP and report `DROP (KS-U1)`** in Korean. Never invent complexity.

### Stage 1 — Multi-Disciplinary Synthesis, Live Literature Grounding & Locked Spec
1. Scaffold an isolated lab via `scripts/forge_workspace.py init ...` (keeps target production files untouched).
2. Map the Canonical Form across relevant disciplines (no domain bias) and verify exact modern formulas/assumptions via `search_web` (no fabricated DOIs or stale textbook memory).
3. Lock `locked_spec.md` with: `2–3` candidate formulations, **mandatory strong equal-budget simple baseline(s)**, exact units/complexity/precision targets, and **3 falsifiable predictions**.

### Stage 2 — Executable Sandbox Lab (`E2` Numerical + Invariant Verification)
1. Implement the digital twin/workload harness and candidates in `probe_template.py` (generating `results.json` and `golden.jsonl`).
2. Run **both** `scripts/probe_gate.py --input results.json` (`min_seeds >= 10`, Student-$t$ + Bootstrap 95% CI, Wilcoxon `p < 0.05`, `p99`/RAM budget, `float32`/`Q`-format quantization, perturbation stress sweeps) **and** `scripts/check_invariants.py --module <probe.py>` (gradients/Jacobians, conservation, monotonicity, scaling, extreme fuzzing).
3. Any `REJECT` from either gate blocks promotion automatically.

### Stage 3 — Adversarial Cross-Family Falsification & Max-1 Refinement
1. Apply `references/falsification-protocol.md` (universal `KS-U1`..`KS-U5`, Complexity-Adjusted ROI, and domain add-ons for SW/Distributed, Control, or Physics/EM/Devices).
2. **Wave Escalation** (ask user scale approval first per Rule 8 before launching `separate-chat` waves):
   - In **`invent`** mode (or high-risk irreversible **`apply`** touching safety/control/concurrency/wire protocols), launch the 2-Wave `spawn_task.py` panel from `references/wave-prompts.md`:
     - Wave 1: `theory-inventor` (`gemini-4-carbon-high`) + `prior-art-killer` (`gemini-4-neon-high`).
     - Wave 2: `theory-judge` (`claude-opus-5-5-high`, `read-only`, `<150K`, `<=15 read_file`) hunting disguised variable changes $v=f(u)$, strawman baselines, unmodeled non-idealities, and ROI traps.
3. **Max-1 Refinement Rule**: If a `Blocker` leaves a narrower valid regime, allow at most **1** focused refinement pass + re-verification. If it still fails -> **`KILL` permanently** and log the negative result in Stage 5.

### Stage 4 — `NEEDS_USER` Decision Card -> Porting -> Equivalence & Real-Target `E2`/`E3`
1. Stop before editing any production file. Present `decision_card.md` in concise Korean: Fundamental Limit vs Current Baseline vs Winning Candidate (95% CI, Wilcoxon $p$, `p99`/RAM delta, stress margin, Complexity-Adjusted ROI) and A/B options (e.g., *Full Theory* vs *Closed-Form/LUT Approximation* vs *Keep Baseline*).
2. Wait for explicit user approval (`STATUS: NEEDS_USER`).
3. Upon approval, follow `references/target-porting.md`:
   - Write/update a concise `openspec/` change for multi-file or interface contracts (invoke `taste-recall` if architectural).
   - Implement in target language (`C`/`C++`/`Rust`/`Java`/`TS`/`Python`/`ROS 2`) with a mandatory **Safe Baseline Fallback** circuit-breaker (`NaN`/bound/deadline overrun -> atomic fallback to simple baseline).
   - Verify reference-vs-target numerical parity via `scripts/check_equivalence.py` (`E2`) and run real-target Before/After benchmarks (`E2`). Hold real hardware actuation, circuit power-on, or MCU flashing under `STATUS: NEEDS_USER` + `--lock hw-<target>` (`E3`).

### Stage 5 — Institutional Memory Loop
- Archive both **proven wins** and **killed dead-ends** concisely in `<project>/docs/research/` (and optionally `<AI_WIKI_DIR>/` only with user consent) so future sessions reuse validated canonical mappings and never repeat refuted theories.

---

## 4. Reporting & Safety Rules

- Deliver all user-facing reports, decision cards, and A/B trade-offs in concise Korean (Rule 7 공문체) with clickable `file:///` links and exact `E0`–`E3` tags.
- Never silently overwrite production code without Stage 4 approval, never fabricate citations/DOIs, and strictly obey Global Safety Rules 1–3.

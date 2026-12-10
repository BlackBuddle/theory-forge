---
name: theory-forge
description: "Purpose-driven first-principles theory discovery, canonical limit-gap audit, multi-seed falsification, and verified code integration (/theory-forge [--setup] [apply|invent] <target/goal>). Maps any software, distributed, optimization, signal, control, physics/EM/device, statistical, or AI/ML bottleneck to high-level theory, falsifies via bundled zero-dependency Python probes and independent adversarial judging, and ports approved winners with equivalence checks. Standalone, harness-agnostic, on-demand only (0 B always-on)."
argument-hint: "[--setup] [apply|invent] <target project/module or goal>"
disable-model-invocation: true
---
<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->

# `/theory-forge` v2.1 — Purpose-Driven First-Principles Theory Discovery, Falsification & Integration Engine

Turn structural ceilings in **any** software, systems, AI/ML, or cyber-physical codebase into mathematically and physically verified code upgrades. Start from the **code's actual purpose and fundamental theoretical limit gap**, never from "insert fancy math for its own sake."

---

## 0. First-Run Harness Adaptation (Optional Local Overlay)

Check whether `harness-profile.md` exists alongside this `SKILL.md`:
- **If `harness-profile.md` exists** (and `--setup` / `--reconfigure` was NOT passed): read it (`<= 50` lines), apply the user's saved harness bindings (subagent/multi-model judging setup, shell, repo guideline paths, response language), and proceed directly to Section 1.
- **If `harness-profile.md` does NOT exist (first run)** OR the user passes `--setup` / `--reconfigure`:
  1. Ask ONE concise question (in the user's language) before running Stage 0:
     - **`[1] Optimize for my harness now`**: Inspect your current agent harness and workspace (read-only) using your active model, then save a local gitignored `harness-profile.md` overlay tailored to your setup (including how your harness runs isolated subagents or a different-family judge model in Stage 3).
     - **`[2] Use generic standalone mode`**: Skip optimization, record `mode: standalone` in `harness-profile.md` so this prompt is not repeated, and proceed immediately.
  2. **When `[1]` is chosen** (always run on the user's current active model; never modify upstream `SKILL.md`, `references/`, or `scripts/` so `git pull` and `verify_manifest.py` remain intact):
     - Perform a bounded **read-only** scan of the environment: active agent platform & available tools (native subagents, separate sessions, different model families for Stage 3 judging, web search, shell OS), existing project guideline/spec docs (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `docs/`), test/benchmark runners, and preferred response language. **Never inspect `.env`, credentials, keys, or secrets.**
     - Show a concise preview of the proposed `harness-profile.md` (`<= 50` lines) and write it only after user confirmation.
     - Resume the user's requested `/theory-forge` task immediately afterward.
  3. **When `[2]` is chosen**: write a 3-line `harness-profile.md` (`mode: standalone`, `onboarding: skipped`) and proceed directly to Section 1.

---

## 1. Core Laws & Architecture Overview

1. **Purpose & Fundamental Limit First (No Regex Toy Scans, No Theory-Slop)**:
   - Extract the **Canonical Problem Form** $(x, u, y, w, \mathcal{C}, J)$ from real architecture, hot loops, and runtime profiles—never grep for `for` loops or `PID` as a substitute for problem understanding.
   - Measure or bound the **Fundamental Limit Gap** (Little's Law/Kingman `p99`, Belady MIN, Shannon-Hartley, CRLB, Bode/Nyquist, $\Omega(n\log n)$, Johnson-Nyquist thermal floor). If headroom `< 20%`, or a plain bugfix/index/cache solves it, or a tuned simple baseline already meets SLA -> **`DROP` immediately (`KS-U1`)**.
2. **Domain-Agnostic 7-Family Lens**:
   - Treats all 7 disciplines equally: **(A) Software Systems / Distributed / Networking**, **(B) Optimization / Algorithms / OR**, **(C) Signal / InfoTheory / Comms**, **(D) Control / Dynamical Systems**, **(E) Physics / EM / Semiconductor Devices**, **(F) Statistics / Numerical / Probabilistic Inference**, **(G) AI / ML / RL / LLM Systems**.
3. **Mode Split (`apply` vs `invent`)**:
   - **`apply` (default — Production Engineering Upgrade)**: Adopt proven, peer-reviewed SOTA theory to break a verified bottleneck. Existing papers/standards are an **asset** (verify exact modern formulas via live web search). Pass bar: multi-seed `probe_gate.py` win (`Student-t` 95% CI + `Bootstrap` 95% CI + `Wilcoxon p < 0.05`) + `check_invariants.py` + **Complexity-Adjusted ROI** (reject `>400 LOC` exotic code for `<5%` gain).
   - **`invent` (Novelty / Paper / Patent Breakthrough)**: Synthesize a genuinely new formulation or cross-domain isomorphism. Adds **`KS-U5`** (mandatory `prior-art-killer` DOI/arXiv/patent audit + independent adversarial judge checking disguised variable changes $v = f(u)$ and rank/DOF ceilings).

---

## 2. Bundled Engineering Toolset & Reference Pack

Resolve all paths below relative to the directory containing this `SKILL.md`:

### Executable Python 3 Stdlib Engines (`scripts/`)
- **`scripts/forge_workspace.py`**: Scaffolds `<project>/experiments/tf_<YYYYMMDD>_<slug>/` (`locked_spec.md`, `probe_template.py`, `decision_card.md`, `prompts/wave1_inventor.md`, `prompts/wave1_prior_art.md`, `prompts/wave2_judge.md`).
  ```bash
  python scripts/forge_workspace.py init --project-dir "<project>" --slug "<slug>" --mode <apply|invent> --goal "<goal>"
  ```
- **`scripts/probe_gate.py`**: Quantitative falsification & benchmarking harness (`quantize_float32`, `quantize_fixed`, `wilcoxon_signed_rank_p`, `bootstrap_ci_95`, 2-pass `p50/p95/p99` latency + `tracemalloc` peak RAM, `evaluate_gate` enforcing `KS-SEEDS`, `KS-NUMERICS`, `KS-BASELINE-CI`, `KS-WILCOXON`, `KS-BUDGET-LATENCY`, `KS-BUDGET-P99`, `KS-BUDGET-MEM`, `KS-QUANT`, `KS-STRESS`).
  ```bash
  python scripts/probe_gate.py --input "<results.json>"
  ```
- **`scripts/check_invariants.py`**: Numerical & physical invariant falsifier (`check_finite_diff_gradient`, `check_finite_diff_jacobian`, `check_bounds_and_fuzz`, `check_monotonicity`, `check_conservation`, `check_scaling_homogeneity`, enforcing `KS-INV-GRAD`, `KS-INV-JAC`, `KS-INV-FUZZ`, `KS-INV-BOUNDS`, `KS-INV-MONO`, `KS-INV-CONSERVE`, `KS-INV-SCALE`).
  ```bash
  python scripts/check_invariants.py --module "<probe.py>"
  ```
- **`scripts/check_equivalence.py`**: Cross-language reference-to-target porting verifier comparing Golden JSONL vectors against target JSONL or `--exec "<cmd>"` (`max_abs_err`, `max_rel_err`, `RMSE`, `Q`-format LSB error, `latency_ratio`, enforcing `KS-EQ-NAN`, `KS-EQ-MISSING`, `KS-EQ-ABS`, `KS-EQ-REL`, `KS-EQ-LSB`, `KS-EQ-LATENCY`).
  ```bash
  python scripts/check_equivalence.py --golden "<golden.jsonl>" --target "<target.jsonl>" [--q-frac-bits N]
  ```

### On-Demand Reference Pack (`references/`) — Selective-Read Token Rule
- **NEVER bulk-read all `references/` (~26K tokens) or `scripts/*.py` (~32K tokens)**: First locate the exact heading with `rg -n "^## |^### " references/<file>` (or `grep -nE "^## |^### "`), then read **ONLY the 1 relevant domain subsection (~50–120 lines = ~1.5K tokens, ~85–90% savings)**. Invoke `scripts/*.py` via CLI (`--help`/flags) rather than reading their source.
- **Stage 0 & 1**: `references/canonical-reduction.md` (Canonical Form $(x,u,y,w,\mathcal{C},J)$, 7-domain Fundamental Limit Gap tables, `DROP` rule, live web literature grounding).
- **Stage 2 & 3**: `references/falsification-protocol.md` (`apply`/`invent` contract, `KS-U1`..`KS-U5` + 22 script `KS-*` gates, Complexity-Adjusted ROI rubric, domain add-ons including AI/ML/RL, Max-1 Refinement / Permanent Kill).
- **Stage 3 (Adversarial Judging — `invent` or high-risk `apply`)**: `references/wave-prompts.md` (harness-agnostic 3-tier independence protocol + 4 role prompt templates: `bottleneck-profiler`, `theory-inventor`, `prior-art-killer`, `theory-judge`).
- **Stage 4 & 5**: `references/target-porting.md` (MCU C `Q`-format, Rust `no_std`/SIMD, ROS 2 RT, JVM/Go/Node/Python porting playbooks, mandatory **Safe Baseline Fallback** circuit-breaker, Golden Vector equivalence, hardware/live-cutover safety gate, win/dead-end archival).

---

## 3. Six-Stage Falsification-First Pipeline

Parse arguments for optional `--setup`, optional leading mode (`apply` default | `invent`), and `<target/goal>`.

### Stage 0 — Canonical Reduction & Fundamental-Limit Gap
1. Inspect whichever orientation docs already exist in the target repository (e.g., `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `docs/`), core modules, and benchmarks using targeted search (`rg`/`grep`) and bounded file slices (`<= 15` slices).
2. Consult `references/canonical-reduction.md`: formulate the 6-tuple $(x, u, y, w, \mathcal{C}, J)$, measure/record the current baseline, and bound the **Fundamental Limit**.
3. If Headroom `< 20%`, or a simple bugfix/index/parameter tune solves the issue -> **STOP and report `DROP (KS-U1)`** in the user's language. Never invent complexity.

### Stage 1 — Multi-Disciplinary Synthesis, Live Literature Grounding & Locked Spec
1. Scaffold an isolated lab via `scripts/forge_workspace.py init ...` (keeps target production files completely untouched).
2. Map the Canonical Form across relevant disciplines (no domain bias) and verify exact modern formulas/assumptions via live web search (never fabricate DOIs or rely on stale parametric memory).
3. Lock `locked_spec.md` with: `2–3` candidate formulations, **mandatory strong equal-budget simple baseline(s)**, exact units/complexity/precision targets, and **3 falsifiable predictions**.

### Stage 2 — Executable Sandbox Lab (Numerical + Invariant Verification)
1. Implement the digital twin/workload harness and candidates in `probe_template.py` (generating `results.json` and `golden.jsonl`).
2. Run **both** `scripts/probe_gate.py --input results.json` (`min_seeds >= 10`, Student-$t$ + Bootstrap 95% CI, Wilcoxon `p < 0.05`, `p99`/RAM budget, `float32`/`Q`-format quantization, perturbation stress sweeps) **and** `scripts/check_invariants.py --module <probe.py>` (gradients/Jacobians, conservation, monotonicity, scaling, extreme fuzzing).
3. Any `REJECT` (non-zero exit code) from either gate blocks promotion automatically—never argue around a failing script in prose.

### Stage 3 — Independent Adversarial Falsification & Max-1 Refinement
1. Apply `references/falsification-protocol.md` (universal `KS-U1`..`KS-U5`, Complexity-Adjusted ROI, and domain add-ons).
2. **3-Tier Adversarial Independence Ladder** (for `invent` mode or high-risk irreversible `apply`; consult `references/wave-prompts.md` and `harness-profile.md` if configured; ask the user before spawning paid multi-session runs):
   - **Tier 1 (Recommended — Cross-Family Isolated Judge)**: Run `prompts/wave2_judge.md` in a strictly read-only, zero-history session on a **different model family** from the inventor (e.g., Claude judging Gemini/GPT, or Gemini/GPT judging Claude) to eliminate single-family blind spots.
   - **Tier 2 (Same-Family Isolated Subagent)**: If only one model family is available, run `prompts/wave2_judge.md` in a **fresh, zero-history read-only subagent or separate session** using your harness's native subagent mechanism, passing only `locked_spec.md`, `probe_template.py`, `results.json`, and `reports/` (never the inventor's reasoning trace).
   - **Tier 3 (Single-Session Fallback)**: Only if your harness cannot spawn isolated subagents/sessions, execute the 5-vector audit from `prompts/wave2_judge.md` directly, and **explicitly stamp `[Tier 3: Single-Session Self-Audit — Reduced Independence]`** on `decision_card.md`.
3. **Max-1 Refinement Rule**: If a `Blocker` leaves a narrower valid regime, allow at most **1** focused refinement pass + re-verification without relaxing locked seeds or thresholds. If it still fails -> **`KILL` permanently** and archive the negative result in Stage 5.

### Stage 4 — User Approval Decision Card -> Porting -> Equivalence & Real-Target Check
1. **STOP before editing any production file.** Present `decision_card.md` concisely in the user's language: Fundamental Limit vs Current Baseline vs Winning Candidate (95% CI, Wilcoxon $p$, `p99`/RAM delta, stress margin, Complexity-Adjusted ROI, Judge Independence Tier) and A/B/C options (*Adopt* vs *Keep Baseline / DROP* vs *Scoped Extra Probe*).
2. Wait for explicit user approval.
3. Upon approval, follow `references/target-porting.md`:
   - Implement in the target language (`C`/`C++`/`Rust`/`Java`/`Go`/`TS`/`Python`/`ROS 2`) with a mandatory **Safe Baseline Fallback** circuit-breaker (`NaN`/bound/deadline overrun -> atomic fallback to simple baseline).
   - Verify reference-vs-target numerical parity via `scripts/check_equivalence.py` and run real-target Before/After benchmarks.
   - **Hardware / Live-Cutover Safety Gate**: Halt and obtain explicit user confirmation before flashing MCUs, energizing circuits, commanding physical actuators, or running irreversible production migrations; never run concurrent tasks against the same exclusive hardware target.

### Stage 5 — Institutional Memory Loop
- Archive both **proven wins** and **killed dead-ends** concisely in `<project>/docs/research/<YYYY-MM-DD>-<slug>-{theory-record,dead-ends}.md` (plus any optional knowledge store configured in `harness-profile.md` only with user consent) so future sessions reuse validated canonical mappings and never repeat refuted theories.

---

## 4. Self-Contained Safety, Evidence & Reporting Guardrails

- **Evidence Tiers**: Label claims accurately as **(1) Static Analysis** (code/paper inspection), **(2) Executable Sandbox** (`probe_gate.py`, `check_invariants.py`, `check_equivalence.py`, `--mode sim` exiting `0`), or **(3) Real-Target Verification** (live production traffic or real hardware after user sign-off). Deductions remain unverified hypotheses until executable gates pass.
- **Safety Gate**: Never overwrite production source files, touch secrets/`.env`, push externally, flash firmware, or actuate physical hardware without explicit user approval.
- **Citation Integrity**: Record only DOIs, arXiv IDs, RFC numbers, patent IDs, and URLs directly observed in live web search output—never fabricate citations.
- **Reporting**: Deliver all user-facing reports, decision cards, and A/B trade-offs concisely in the **user's language**, citing exact file paths and measured numbers.

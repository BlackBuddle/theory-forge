<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->
# Falsification Protocol, Anti-Theory-Slop Rubric & Kill-Switches

Use this specification in **Stage 1** and **Stage 2** to subject every candidate theory to programmatic falsification (`scripts/probe_gate.py`, `scripts/check_invariants.py`), complexity-adjusted ROI filtering, and adversarial cross-examination before touching production code.

Related references: [canonical-reduction.md](canonical-reduction.md) | [wave-prompts.md](wave-prompts.md) | [target-porting.md](target-porting.md)

---

## 1. `apply` vs `invent` Mode Falsification Contract

Both modes enforce identical statistical, numerical, resource-budget, and non-ideality stress gates. They diverge strictly on how prior literature and algebraic equivalence are treated.

| Contract Dimension | `apply` Mode (Default Engineering Upgrade) | `invent` Mode (Novel Paper / Patent Formulation) |
|---|---|---|
| **Primary Objective** | Solve a verified Stage 0 bottleneck reliably with minimal maintenance debt. | Discover and prove a genuinely non-isomorphic mathematical formulation or cross-domain theorem. |
| **Role of Prior Literature** | **Asset**: Peer-reviewed textbook/SOTA methods (`S3-FIFO`, `BBRv3`, `CBF-QP`, `LQR`, `ACI`, `CRDT`) are preferred over bespoke equations. | **Adversary**: Any equivalent theorem in papers (`DOI`/`arXiv`), `RFC`s, or patents is a **`Blocker`** (`KS-U5`). |
| **Variable-Change Isomorphism ($v = f(u)$)** | Allowed and encouraged if transforming variables simplifies code or stabilizes numerics. | **`Blocker` (`KS-U5`)**: Static re-parameterizations ($v_i = e^{\beta u_i}$, affine/log rescaling) reducing to classical OLS, CS, Vieta, or Jensen inequalities kill the novelty claim. |
| **Mandatory Automated Gates** | `scripts/probe_gate.py` + `scripts/check_invariants.py` + Stage 4 `scripts/check_equivalence.py`. | All `apply` scripts **+** live `prior-art-killer` audit **+** cross-family `claude-opus-5-5-high` `theory-judge`. |
| **Fallback When `KS-U5` Fails** | N/A (`KS-U5` skipped). | Kill the novelty claim immediately; ask user (`STATUS: NEEDS_USER`) whether to pivot to `apply` mode using the discovered prior art or abort. Never rename known math with exotic labels. |

### 1.1 Equal-Budget Baseline Fairness Law (Zero Strawman Tolerance)

A probe win is invalid (`Blocker`) if any baseline is crippled. Every Stage 1 probe MUST obey five fairness invariants:

1. **Equal Degrees of Freedom & Resource Budget**: Match measurement count ($2M$ vs $2M$, never $2M$ vs $M$), RAM bits (`bits/key` including metadata/ghost queues), packet byte size, or CPU/cycle budget across candidate and baseline.
2. **True Physical Energy & Dynamic-Range Accounting**: Normalize energy where physical power is dissipated (e.g., wire current $\sum I_i^2$ *before* a logarithmic/TIA stage—never normalize post-log digital variance while ignoring a $350\times$ pre-log current dynamic-range explosion).
3. **Zero Oracle Leaks**: Neither candidate nor baseline may read ground-truth sparsity $K$, true noise variance $\sigma^2$, future arrivals, or horizon length $T$ unless estimated causally online inside the timed budget.
4. **Calibrated Physical Baselines**: Never evaluate a baseline on a mismatched physical channel without standard affine/gain calibration to manufacture a fake gap.
5. **Mandatory Simple Feature Control (`invent` & Nonlinear `apply`)**: Whenever a candidate introduces a nonlinear scalar feature $\phi_\beta(u)$ (e.g., `Log-Sum-Exp` / exponential moment), include the simplest low-order algebraic control (e.g., linear $\sum u_i$ + quadratic $\sum u_i^2$ power sum) at equal DOF. If $\phi(u) = u^2$ wins or ties, drop the exotic framing.

---

## 2. Universal Kill-Switches (`KS-U1`..`KS-U5`) & 1:1 Script ID Mapping

Every candidate MUST clear `KS-U1`..`KS-U4` (plus `KS-U5` in `invent` mode) to reach Stage 3 (`decision_card.md`), and MUST clear all `check_equivalence.py` IDs in Stage 4 (`target-porting.md`).

### 2.1 Master Kill-Switch Alignment Matrix

| Universal Gate | Script / Enforcement Engine | Exact Kill-Switch ID | Pass Criterion (Hard Rejection Threshold) |
|---|---|---|---|
| **`KS-U1` Purpose & Headroom** | Stage 0 Audit (`locked_spec.md`) | *(Pre-Probe `DROP`)* | Headroom `>= 20%`, non-hygiene root cause, and simple baseline fails `J_SLA`. Otherwise `DROP`. |
| **`KS-U2` Fair Multi-Seed Win** | `scripts/probe_gate.py` | `KS-SEEDS` | Contiguous pre-registered paired seeds `min_seeds >= 10` (`0..N-1`); zero seed cherry-picking. |
| **`KS-U2` Fair Multi-Seed Win** | `scripts/probe_gate.py` | `KS-BASELINE-CI` | Paired 95% confidence interval on primary metric delta vs strongest equal-budget simple baseline satisfies `ci_low > 0`. |
| **`KS-U2` Fair Multi-Seed Win** | `scripts/probe_gate.py` | `KS-WILCOXON` | Paired Wilcoxon signed-rank test confirms non-parametric dominance (`p < 0.05`, median delta `> 0`), blocking outlier-skewed mean wins. |
| **`KS-U3` Numerics, Invariants & Budget** | `scripts/probe_gate.py` | `KS-NUMERICS` | Zero `NaN`, `Inf`, numerical overflow/underflow, singular matrix crash, or solver non-convergence across all runs. |
| **`KS-U3` Numerics, Invariants & Budget** | `scripts/probe_gate.py` | `KS-BUDGET-LATENCY` | Mean / `p50` runtime (or cycle/FLOP count) strictly `<= max_latency_ms` and within locked baseline multiplier. |
| **`KS-U3` Numerics, Invariants & Budget** | `scripts/probe_gate.py` | `KS-BUDGET-P99` | Tail `p99` (and `p999` for systems) latency strictly `<= max_p99_ms`; zero tail spike regression hidden behind mean improvements. |
| **`KS-U3` Numerics, Invariants & Budget** | `scripts/probe_gate.py` | `KS-BUDGET-MEM` | Peak state + scratch memory strictly `<= max_mem_bytes` (including lookup tables, ghost queues, and solver workspaces). |
| **`KS-U3` Numerics, Invariants & Budget** | `scripts/check_invariants.py` | `KS-INV-GRAD` | Analytical gradient $\nabla f(x)$ matches central finite differences within tolerance ($\|\nabla f - \nabla_{\text{FD}} f\| \le \varepsilon$). |
| **`KS-U3` Numerics, Invariants & Budget** | `scripts/check_invariants.py` | `KS-INV-JAC` | Analytical Jacobian $J_F(x)$ matches finite-difference Jacobian in every entry and sign (zero transposed/dropped cross-terms). |
| **`KS-U3` Numerics, Invariants & Budget** | `scripts/check_invariants.py` | `KS-INV-FUZZ` | Survives randomized property fuzzing across zero, duplicate, extreme-ratio, empty, full, and adversarial boundary inputs. |
| **`KS-U3` Numerics, Invariants & Budget** | `scripts/check_invariants.py` | `KS-INV-BOUNDS` | Hard output/state constraints ($u \in \mathcal{U}$, $p \in [0,1]$, CBF $h(x) \ge 0$, rail $\pm V_{\text{rail}}$) hold at 100% of steps. |
| **`KS-U3` Numerics, Invariants & Budget** | `scripts/check_invariants.py` | `KS-INV-MONO` | Theoretical monotonicity, convexity, submodularity, Lyapunov decay $\Delta V \le 0$, or semilattice inflation holds across sampled pairs. |
| **`KS-U3` Numerics, Invariants & Budget** | `scripts/check_invariants.py` | `KS-INV-CONSERVE` | Conservation laws (energy, mass, charge, flow balance, probability simplex $\sum p_i = 1$, symplectic volume) hold over rollout horizon. |
| **`KS-U3` Numerics, Invariants & Budget** | `scripts/check_invariants.py` | `KS-INV-SCALE` | SI dimensional homogeneity and affine/unit scaling invariance or equivariance hold across multi-decade input scaling. |
| **`KS-U4` Non-Ideality Survival** | `scripts/probe_gate.py` | `KS-QUANT` | Metric win and `KS-NUMERICS` survive target precision quantization (`float32`, `Q(m.n)` fixed-point, or $B$-bit ADC/wire quantization). |
| **`KS-U4` Non-Ideality Survival** | `scripts/probe_gate.py` | `KS-STRESS` | Candidate retains graceful degradation (no catastrophic collapse below baseline) across parameter drift $\pm\delta$, burst load, delay $\tau$, and realistic noise placement. |
| **`KS-U5` Novelty & Anti-Isomorphism** | Wave 1 `prior-art-killer` + Wave 2 `theory-judge` (`invent` only) | *(Adversarial Audit `Blocker`)* | Zero disguised variable change $v = f(u)$ collapsing to known linear/polynomial methods; Fisher rank / DOF ceiling respected; zero `E1` colliding `DOI`/`arXiv`/`RFC`/patent theorems. |
| **Stage 4 Porting Equivalence** | `scripts/check_equivalence.py` | `KS-EQ-NAN` | Zero `NaN`/`Inf` in target binary/service outputs across all golden and adversarial vectors. |
| **Stage 4 Porting Equivalence** | `scripts/check_equivalence.py` | `KS-EQ-MISSING` | 100% vector ID coverage between `golden.jsonl` and target output (zero dropped/crashed cases). |
| **Stage 4 Porting Equivalence** | `scripts/check_equivalence.py` | `KS-EQ-ABS` | Worst-case absolute error $\max \|y_{\text{target}} - y_{\text{golden}}\|_\infty \le \varepsilon_{\text{abs}}$. |
| **Stage 4 Porting Equivalence** | `scripts/check_equivalence.py` | `KS-EQ-REL` | Worst-case relative error $\max \frac{\|y_{\text{target}} - y_{\text{golden}}\|}{\max(\|y_{\text{golden}}\|, \tau_0)} \le \varepsilon_{\text{rel}}$. |
| **Stage 4 Porting Equivalence** | `scripts/check_equivalence.py` | `KS-EQ-LSB` | Fixed-point `Q(m.n)` / quantized integer output matches bit-true quantized reference within $\le k_{\max}\text{ LSB}$. |
| **Stage 4 Porting Equivalence** | `scripts/check_equivalence.py` | `KS-EQ-LATENCY` | Ported production binary/service `p50`/`p99`/`WCET` latency satisfies real target toolchain budget. |

### 2.2 Required CLI Execution Sequence in Stage 1/2

```powershell
# 1. Verify mathematical, differential, conservation, and fuzz invariants first (E2 exit 0)
python "<SKILL_DIR>/scripts/check_invariants.py" --input "<FORGE_DIR>/invariants_report.json"

# 2. Verify multi-seed CI, Wilcoxon, budgets, quantization, and stress survival (E2 exit 0)
python "<SKILL_DIR>/scripts/probe_gate.py" --input "<FORGE_DIR>/probe_results.json"
```
A non-zero exit code from either script is an automatic **`REJECT`**. Agents may never argue around a failing `probe_gate.py` or `check_invariants.py` exit code in prose.

---

## 3. Complexity-Adjusted ROI Rubric (Anti-Theory-Slop Decision Matrix)

Passing `KS-BASELINE-CI` (`ci_low > 0`) proves statistical non-zero improvement, **not** engineering value. A 500-LOC exotic operator that beats a 20-LOC tuned simple baseline by `2.4%` introduces high cognitive load, fragile hyperparameters, and subtle edge-case bugs ("Theory-Slop").

Evaluate every surviving candidate on $\Delta J_{\text{rel,low}}$ (the **lower 95% confidence bound** of relative improvement over the tuned simple baseline) against implementation footprint:

| Complexity Tier | Code & Dependency Footprint | Latency & Memory Cost vs Baseline | Sensitive Hyperparameters | Minimum Required `ci_low` Gain ($\Delta J_{\text{rel,low}}$) | Verdict |
|---|---|---|---|---|---|
| **Tier 1 — Surgical Drop-In** | `<= 40 LOC`, 0 external deps | `<= 1.05x` `p99`, `<= 1.05x` RAM | `0–1` self-normalized param | **`>= 3%`** (or eliminates class of bugs/allocations) | **PASS** |
| **Tier 2 — Bounded Module** | `41–150 LOC`, stdlib / existing deps only | `<= 1.20x` `p99`, `<= 1.15x` RAM (within hard SLA) | `<= 2` bounded params with robust defaults | **`>= 10%`** (or **`>= 5%`** near `<30%` fundamental headroom) | **PASS** |
| **Tier 3 — Heavy Solver / Framework** | `151–400 LOC` or embedded QP / factor-graph / sketching library | Within hard `KS-BUDGET-*` ceilings + mandatory runtime fallback | `<= 3` params with automated calibration | **`>= 20%`** **OR** unlocks hard invariant (`CBF` safety, `CRDT` partition convergence, `1-alpha` conformal guarantee) impossible for baseline | **CONDITIONAL (`A/B` User Gate)** |
| **Tier 4 — Theory-Slop** | **`> 400 LOC`** (e.g., 500-LOC bespoke math replacing 20-LOC baseline) | Any overhead | `>= 3` fragile params or narrow regime win | **`< 5%` unconditionally REJECTED**; `5–20%` rejected unless unlocking a provably impossible hard safety/consistency invariant | **AUTOMATIC `REJECT`** |

### Three Non-Negotiable Anti-Slop Rules
1. **Single-Point Regime Wins Are Rejects**: If a candidate wins at `SNR = 10 dB` (or `rho = 0.72`) with a hand-picked $\beta = 1.8$, but loses to the simple baseline at `SNR = 20–30 dB` (or `rho < 0.6` and `rho > 0.85`), reject it unless an online parameter estimator beats the baseline **across the entire operational sweep** under one locked codebase.
2. **Ablation Isolation**: Every multi-part candidate (e.g., `Nonlinear Sketch + Custom Decoder + Post-Filter`) must run component ablations using the exact same downstream solver so gains from standard ridge/regularization are not misattributed to the exotic operator.
3. **Maintenance Cost Tie-Breaker**: When two candidates have overlapping 95% confidence intervals, select the lower-Tier (fewer LOC, fewer hyperparameters, better conditioning $\kappa$) candidate every time.

---

## 4. Domain-Specific Kill-Switch Add-Ons

Attach the checklist(s) matching the problem's Canonical Form domains directly into `probe_template.py` (`KS-STRESS`, `KS-QUANT`, `KS-BUDGET-*`) and `check_invariants.py` (`KS-INV-*`).

### 4.1 Software & Distributed Systems Add-On
- **Tail Spike Dominance (`KS-BUDGET-P99`)**: Assert both `p99` and `p999` latency under bursty arrivals ($c_a^2 \ge 4$). Reject batching, background compaction, or global rehash algorithms that lower mean latency by `30%` while doubling `p999`.
- **GC & Allocator Churn (`KS-BUDGET-MEM`, `KS-BUDGET-P99`)**: Measure total bytes allocated per request/tick, not only steady-state RSS. High short-lived object churn triggers stop-the-world or concurrent GC stalls in `Java`/`Go`/`TS`/`Python`.
- **Crash, Partition, Reorder & Duplicate Safety (`KS-INV-FUZZ`, `KS-INV-MONO`, `KS-STRESS`)**:
  - Distributed state merges MUST pass out-of-order, duplicated, and partitioned message delivery fuzzing (`a ⊔ (b ⊔ a) == b ⊔ a`).
  - Reject wall-clock timestamp `LWW` whenever causal ordering under NTP skew (`+-50 ms`) is required.
- **Adversarial Workload Degeneracy (`KS-INV-FUZZ`, `KS-STRESS`)**:
  - Test hash-flooding collisions, sequential table-scan cache pollution (`20–50%` one-hit wonders), skewed hot-key contention (`Zipf alpha >= 1.2`), and unbounded tombstone/queue growth under sustained `1.5x` overload.

### 4.2 Control & Dynamical Systems Add-On
- **Lyapunov / Frequency-Domain Stability Margin (`KS-INV-MONO`, `KS-STRESS`)**:
  - Nonlinear/time-domain controllers: verify empirical discrete-time Lyapunov decrease $V(x_{k+1}) - V(x_k) \le -\alpha(\|x_k\|) + \gamma(\|w_k\|)$ across randomized initial states $x_0 \in \mathcal{X}_0$.
  - Linearized loops: enforce gain margin `>= 6 dB`, phase margin `>= 35 deg`, and peak sensitivity $\|S\|_\infty \le 2.0\text{ (6 dB)}$ (Bode waterbed check).
- **Discretization Period $T_s$, Jitter & Delay $\tau$ (`KS-STRESS`, `KS-BUDGET-LATENCY`)**:
  - Simulate continuous-time plant dynamics at sub-step resolution (`dt_sim <= T_s / 10`, RK4) while holding controller commands via Zero-Order Hold (`ZOH`) at actual $T_s$ with `+-20%` scheduling jitter and `1–3` steps of sensor/actuator delay $\tau$.
  - Check explicitly for high-frequency chattering or sign-flipping control torque ($\sum \|u_k - u_{k-1}\|$) in `SMC` / `CBF-QP` loops.
- **Actuator Saturation & Anti-Windup (`KS-INV-BOUNDS`, `KS-STRESS`)**:
  - Clamp control inputs to true hardware limits $u_{\min} \le u \le u_{\max}$ (and slew rate $|\dot{u}| \le \dot{u}_{\max}$) *inside the plant simulator*. Verify zero integrator/observer windup or overshoot recovery collapse after large step disturbances.
- **Hard Safety Invariant & QP Infeasibility (`KS-INV-BOUNDS`, `KS-NUMERICS`)**:
  - Verify `CBF` safety set $h(x_t) \ge 0$ at 100% of sub-steps. Inject conflicting constraints where the nominal `CBF-QP` becomes infeasible and verify deterministic slack relaxation + transition to `E-Stop` / safe braking fallback without `NaN` or solver exception.

### 4.3 Physics, Electromagnetics & Semiconductor/Devices Add-On
- **SI Dimensional Homogeneity (`KS-INV-SCALE`)**:
  - Every summed term $A + B$ must share identical SI base dimensions ($\text{kg}^a \text{m}^b \text{s}^c \text{A}^d \text{K}^e$). Every argument to $\exp(\cdot), \ln(\cdot), \sin(\cdot)$ must be strictly dimensionless (`[1]`, normalized by physical scale such as $V_T = k_B T / q$ or $Z_0$).
- **Energy, Power & Charge Conservation (`KS-INV-CONSERVE`)**:
  - Passive models must satisfy $\int_{t_0}^{t_1} u(t)^\top y(t)\,dt \ge E(x(t_1)) - E(x(t_0))$ (zero free-energy generation). Kirchhoff node current sums ($\sum I = 0$) and charge integration must balance within machine tolerance.
- **Temperature Drift & Per-Device Process Spread (`KS-STRESS`)**:
  - Sweep operating temperature $\Delta T$ (e.g., $-20^\circ\text{C}\dots +85^\circ\text{C}$) AND **independent per-node/per-component tolerances**: diode saturation current $I_S(T)$ (`~2x` per `7–10 K` + `+-20%` device spread), MOSFET threshold $V_{th}$ (`+-15 mV` mismatch), $R/C$ (`+-1%` to `+-10%`). Never assume all distributed senders share an identical temperature or $I_S$!
- **Rail Saturation ($\pm V_{\text{rail}}$) & Slew Limits (`KS-INV-BOUNDS`, `KS-QUANT`)**:
  - Clip physical voltages/currents at true supply rails $\pm V_{\text{rail}}$ and op-amp output compliance limits. Enforce fair physical wire-power budgets when exponential encodings ($e^{\beta u}$) expand peak-to-average current ratio.
- **Parasitics ($R_s, C_p, L_{\text{trace}}$) (`KS-STRESS`)**:
  - Include series Ohmic resistance $R_s$ (which turns exponential diode I-V linear at $I R_s \gg V_T$), shunt capacitance $C_p$ (limiting rise time $\tau_{RC} = R_f C_p$), and trace inductance/crosstalk coupling where symbol time $T_{\text{sym}}$ approaches $5 \tau_{RC}$ or electrical length $> \lambda/10$.
- **Pre- vs Post-Nonlinearity Noise Injection (`KS-STRESS`)**:
  - Inject physical thermal ($4k_B T R \Delta f$) and shot ($2qI\Delta f$) noise **before** nonlinear compression stages (e.g., additive current noise in $Z$-space at the `TIA` summing node) **and** ADC thermal/quantization noise **after** the nonlinearity. Testing post-log AWGN alone is a `Blocker`.
- **Physical Rating, ESD & EMC Boundary (`E3` Gate)**:
  - Check peak/RMS current against wire/junction ratings, power dissipation $P = V I \le P_{\max}(T_A)$, reverse-bias breakdown $V_{\text{BR}}$, ESD clamping capacitance, and common-mode emission limits. Any schematic edit or energization halts at `STATUS: NEEDS_USER` + `--lock hw-<target>`.

### 4.4 Numerical Analysis & Statistical Inference Add-On
- **Non-Parametric Outlier Guard (`KS-WILCOXON`)**:
  - Heavy-tailed loss distributions (queue delays, ill-conditioned inverses, burst losses) produce volatile sample means. Require **both** paired bootstrap/t 95% `ci_low > 0` (`KS-BASELINE-CI`) **and** paired Wilcoxon signed-rank pass (`KS-WILCOXON`).
- **`float32` / `Q(m.n)` Overflow, Underflow & Cancellation (`KS-QUANT`, `KS-NUMERICS`)**:
  - Test target precision explicitly inside `probe_template.py`. Enforce max-shifted `Log-Sum-Exp` ($m + \ln\sum e^{z_i - m}$ with $m = \max_i z_i$), `log1p`/`expm1` near zero, `QR`/`SVD`/`Cholesky` instead of $A^\top A$, and explicit `Q(m.n)` accumulator bit-width checks (`int64_t` intermediate for `Q15.16` products).
- **Gradient & Jacobian Sign/Structure Verification (`KS-INV-GRAD`, `KS-INV-JAC`)**:
  - Compare every analytical derivative, adjoint, EKF measurement Jacobian $H_k$, or Lie-group tangent update against central finite differences $\frac{f(x + h e_j) - f(x - h e_j)}{2h}$ ($h \approx 10^{-6}$) across random non-axis-aligned points.
- **Multiple-Testing & Seed Hygiene (`KS-SEEDS`, `KS-BASELINE-CI`)**:
  - Fix evaluation seeds (`0..N-1`, `N >= 10`) in `locked_spec.md` before tuning. Tune hyperparameters on disjoint calibration seeds (`100..104`). If screening $M > 1$ candidate variants simultaneously against the baseline, apply Holm-Bonferroni $\alpha / (M - k + 1)$ correction to prevent winner's-curse false positives.

### 4.5 AI, ML, RL & LLM Systems Add-On
- **Strict Split & Temporal Leakage Guard (`Blocker`)**:
  - Enforce strict train/validation/test separation (and chronological walk-forward splits for time-series/logs; entity/user-disjoint splits for grouped data). Normalizers, tokenizers, PCA/whitening, and conformal calibration quantiles MUST be fit on training/calibration splits only—any test-set leakage invalidates the probe immediately.
- **OOD, Domain Shift & Calibration Collapse (`KS-STRESS`, `KS-QUANT`)**:
  - Evaluate out-of-distribution shift slices (unseen domains, noisy prompts/sensors, shifted class priors) and calibration (`ECE` / Brier score) alongside accuracy/reward. A model that improves in-distribution score by `+5%` while collapsing on OOD or doubling `ECE` is `REJECT`.
- **Sim2Real & Dynamics Perturbation Survival (RL / Embodied AI, `KS-STRESS`)**:
  - Any RL/learned policy must survive $\pm 15\text{–}30\%$ physical parameter randomization (mass, friction, delay, sensor noise) and beat a tuned classical baseline (`PID`/`LQR`/`MPC`) under equal observation/actuation budgets; never deploy unguarded policies without a classical safety filter (`CBF` / Safe Baseline Fallback).
- **Inference Cost-Latency-VRAM Pareto & Simple Heuristic Control (`KS-BUDGET-LATENCY`, `KS-BUDGET-P99`, `KS-BUDGET-MEM`, `KS-U1`)**:
  - Measure wall-clock `TTFT`/`TPOT`/`p99`, peak VRAM/RAM, and token/dollar cost per request against the simplest viable baseline (rule/regex/`BM25`/linear/small model). Never deploy a heavy neural/LLM component when a deterministic rule or `10x` cheaper model meets `J_SLA`.

---

## 5. Max-1 Refinement Loop & Permanent `KILL` Rule

When `probe_gate.py`, `check_invariants.py`, `prior-art-killer`, or `theory-judge` raises one or more `Blocker` findings, follow deterministic triage—never enter open-ended trial-and-error loops.

### 5.1 Two-Branch `Blocker` Triage

| `Blocker` Root Cause | Allowed Refinements | Action |
|---|---|---|
| **Structural Falsification**: Headroom `< 20%` (`KS-U1`), Fisher/DOF/Shannon ceiling violation, disguised linear/polynomial variable change beaten across regimes (`KS-U5`), 100% prior-art collision in `invent` mode, or Complexity Tier 4 (`< 5%` gain for `> 400 LOC`). | **`0` (Immediate Kill)** | **Permanent `KILL`** (or explicit user-approved downgrade from `invent` to `apply` if existing SOTA solves the engineering bottleneck). |
| **Narrowable Scope or Stabilizable Formulation Defect**: Grand multi-regime claim fails, *but* adversarial audit identifies one mathematically watertight sub-proposition (e.g., narrowing full $N \to 2M$ recovery down to anonymous collision-multiplicity discrimination under majorization $x \succ y$), OR a missing numerical stabilizer / anti-windup clamp / calibration term caused the failure. | **Max `1` Bounded Loop (`retry = 1/1`)** | Update `locked_spec.md` with the narrowed theorem + **all** newly required baselines/non-idealities, re-run `check_invariants.py` + `probe_gate.py` on fixed held-out seeds. |

### 5.2 Rules Governing the Single Refinement Loop (`retry = 1/1`)
1. **Tighten, Never Loosen**: The refinement loop must incorporate **every** missing baseline and physical non-ideality exposed by Wave 2 (e.g., adding the $\sum u^2$ quadratic baseline, pre-log TIA current noise, and independent per-node $I_S/T$ drift).
2. **Immutable Seeds & Thresholds**: Evaluation seeds (`KS-SEEDS`), significance levels (`KS-BASELINE-CI`, `KS-WILCOXON`), and latency/memory budgets (`KS-BUDGET-*`) in `locked_spec.md` cannot be relaxed during refinement.
3. **Hard Terminal Stop**: If **any** `probe_gate.py` / `check_invariants.py` check fails or a `Blocker` remains after `retry = 1/1`, execute **Permanent `KILL`**.

### 5.3 Mandatory Negative-Result Archival on `KILL`
Never discard a killed theory silently. Before exiting Stage 2, write a concise negative-result entry to `<PROJECT_DIR>/docs/research/<YYYY-MM-DD>-<slug>-dead-ends.md` (template in [target-porting.md](target-porting.md#42-stage-5-institutional-memory-win--dead-end-archival-templates)) recording:
1. Exact equation / candidate tested.
2. Specific `KS-*` ID or `theory-judge` `Blocker` (`B1..`) that falsified it, with exact `E2` baseline vs candidate numbers.
3. Root mechanism of failure (e.g., pre-log current dynamic range, Bode waterbed peak, GC churn, disguised Vieta isomorphism).
4. Explicit **"Do Not Retry Unless `<broken constraint or hardware assumption changes>`"** guard for future `deja` / `AI Wiki` lookups.

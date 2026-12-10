<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->
# Multi-Agent 2-Wave Falsification Dispatch & Role Prompt Templates

Use this reference when executing `/theory-forge` via independent `/dispatch` worker conversations (`<AGY_SPAWN_TASK>` / `spawn_task.py`). Every prompt template enforces `<150K` context caps, bounded `<= 15` `read_file` slices, `Blocker / Major / Nit` severity ledgers, `E1`/`E2` citations, and 100% domain-agnostic adversarial rigor.

Related references: [canonical-reduction.md](canonical-reduction.md) | [falsification-protocol.md](falsification-protocol.md) | [target-porting.md](target-porting.md)

---

## 1. Exact 2-Wave `spawn_task.py` Orchestration Recipe

### 1.1 Pre-Flight Scale Gate & Workspace Initialization
1. **Quota & Scale Approval (Global Rule 8)**:
   - Before spawning multi-chat waves (`invent` mode or high-risk irreversible `apply` mode), state the exact chat count (`2–3` workers), models (`Carbon High`, `Neon High`, `Opus 5.5 High`), and expected wall-clock time (`~5–12 min`), and obtain user approval if not already authorized.
   - **Hard Concurrency Cap**: Never run more than **`1`** concurrent `claude-opus-5-5-high` worker. Keep `theory-judge` strictly `read-only` (writes only its own `--report-path`).
2. **Initialize the Forge Workspace**:
   ```powershell
   python "<SKILL_DIR>/scripts/forge_workspace.py" init `
     --project-dir "<PROJECT_DIR>" `
     --slug "<slug>" `
     --mode <apply|invent> `
     --goal "<measurable target objective>"
   ```
   Generated workspace tree (under `<FORGE_DIR>`, e.g., `<PROJECT_DIR>\.tmp\theory-forge\<slug>`):
   - `locked_spec.md` — Stage 0 6-Tuple Canonical Form $(x, u, y, w, \mathcal{C}, J)$, Fundamental Limit Gap, locked baselines, and hard resource budgets.
   - `probe_template.py` — Paired multi-seed (`min_seeds >= 10`) benchmark + non-ideality stress harness emitting JSON for `scripts/probe_gate.py` and `scripts/check_invariants.py`.
   - `decision_card.md` — Stage 3 Korean Before/After summary table + `STATUS: NEEDS_USER` approval card.
   - `prompts/wave1_inventor.md` — Populated Role 2 prompt (`theory-inventor`).
   - `prompts/wave1_prior_art.md` — Populated Role 3 prompt (`prior-art-killer`).
   - `prompts/wave2_opus_judge.md` — Populated Role 4 prompt (`theory-judge`).

### 1.2 Optional Stage 0 Dispatch (`bottleneck-profiler`)
For single-module bottlenecks, run Stage 0 directly in the coordinator chat. For wide multi-module codebases where repo exploration would pollute coordinator context, spawn Role 1 first:

```powershell
python "<AGY_SPAWN_TASK>" launch `
  --task-id "tf-<slug>-prof" `
  --project "<PROJECT_NAME>" `
  --summary "Stage 0 병목 정규환원 및 이론적 한계 격차 산출" `
  --model gemini-4-hydrogen-high `
  --prompt-file "<FORGE_DIR>\prompts\stage0_profiler.md" `
  --report-path "<PROJECT_DIR>\.tmp\reports\tf-<slug>-prof.md"

python "<AGY_SPAWN_TASK>" watch "tf-<slug>-prof" --mode all --auto-archive
```
*Model selection*: Use `gemini-4-hydrogen-high` for multi-module architecture + profiling synthesis, or `gemini-4-neon-medium` for bounded 1–2 file profiling. If `tf-<slug>-prof.md` reports `DROP` (`Headroom < 20%` or simple baseline meets SLA), **stop immediately**—do not launch Wave 1.

### 1.3 Wave 1 Parallel Launch + Zero-Token Doorbell (`theory-inventor` + `prior-art-killer`)
Once `locked_spec.md` is frozen, launch Wave 1 workers in parallel and wait via a single backgrounded `watch --mode all --auto-archive` doorbell (never poll in a loop):

```powershell
# 1. Launch Wave 1A: Multi-candidate formulation + fair baselines + E2 probe_gate & check_invariants
python "<AGY_SPAWN_TASK>" launch `
  --task-id "tf-<slug>-inv" `
  --project "<PROJECT_NAME>" `
  --summary "후보 이론 수식화 및 공정 베이스라인 다중 시드 E2 검증" `
  --model gemini-4-carbon-high `
  --spec "<FORGE_DIR>\locked_spec.md" `
  --prompt-file "<FORGE_DIR>\prompts\wave1_inventor.md" `
  --report-path "<PROJECT_DIR>\.tmp\reports\tf-<slug>-inv.md" `
  --retryable

# 2. Launch Wave 1B: Live search_web prior-art & SOTA assumption audit
python "<AGY_SPAWN_TASK>" launch `
  --task-id "tf-<slug>-pa" `
  --project "<PROJECT_NAME>" `
  --summary "실시간 문헌·특허 선행기술 충돌 및 가정 반증 감사" `
  --model gemini-4-neon-high `
  --spec "<FORGE_DIR>\locked_spec.md" `
  --prompt-file "<FORGE_DIR>\prompts\wave1_prior_art.md" `
  --report-path "<PROJECT_DIR>\.tmp\reports\tf-<slug>-pa.md"

# 3. Zero-token doorbell: wakes coordinator once BOTH Wave 1 chats finish; archives ONLY STATUS: DONE chats
python "<AGY_SPAWN_TASK>" watch "tf-<slug>-inv" "tf-<slug>-pa" --mode all --auto-archive
```

### 1.4 Wave 1 -> Wave 2 Short-Circuit Check
Before spending `claude-opus-5-5-high` quota on Wave 2, inspect `tf-<slug>-inv.md` and `tf-<slug>-pa.md`:
- If `tf-<slug>-inv` failed `scripts/probe_gate.py` or `scripts/check_invariants.py` on **all** candidates (`0` survivors) -> **skip Wave 2**, archive the negative result, and report `DROP`/`KILL` to the user.
- In routine `apply` mode (low-risk, reversible module, textbook SOTA verified by `tf-<slug>-pa` with `0 Blocker` and clean `probe_gate.py` Tier 1/2 win) -> **skip Wave 2** and proceed directly to Stage 3 `decision_card.md`.
- In `invent` mode (or high-stakes/irreversible `apply` architecture/hardware commitments) -> **proceed to Wave 2**.

### 1.5 Wave 2 Launch + Zero-Token Doorbell (`theory-judge` — Cross-Family Adversarial Audit)

```powershell
python "<AGY_SPAWN_TASK>" launch `
  --task-id "tf-<slug>-judge" `
  --project "<PROJECT_NAME>" `
  --summary "교차 모델 적대적 수식·동형·비이상성·ROI 심판" `
  --model claude-opus-5-5-high `
  --spec "<FORGE_DIR>\locked_spec.md" `
  --prompt-file "<FORGE_DIR>\prompts\wave2_opus_judge.md" `
  --report-path "<PROJECT_DIR>\.tmp\reports\tf-<slug>-judge.md"

python "<AGY_SPAWN_TASK>" watch "tf-<slug>-judge" --mode all --auto-archive
```

### 1.6 Retry, Refinement & Escalation Rules

| Worker Outcome | Allowed Retry / Escalation | Mandatory Coordinator Action |
|---|---|---|
| `STATUS: FAILED` (syntax error, import typo, tool crash) | Max **`1`** retry (`--retry 1`) | Re-launch failed Wave 1 task once with exact traceback. If `--retry 1` also fails, stop and surface error to user (`STATUS: FAILED`). |
| `STATUS: DONE` with **`0 Blocker`** across `probe_gate.py`, `check_invariants.py`, `prior-art-killer`, and `theory-judge` | `0` retries needed | Populate `decision_card.md` and pause at Stage 3 (`STATUS: NEEDS_USER`) with Korean Before/After table. |
| `STATUS: DONE` with **Structural `Blocker`** (DOF/rank ceiling violated, `KS-U5` linear/polynomial isomorphism beaten everywhere, `Headroom < 20%`, Tier 4 ROI `< 5%`) | **`0` retries (Permanent `KILL`)** | Archive tombstone to `<PROJECT_DIR>/docs/research/<YYYY-MM-DD>-<slug>-dead-ends.md` and report falsification cleanly in Korean. |
| `STATUS: DONE` with **Narrowable `Blocker`** (`theory-judge` isolates 1 survivable sub-lemma + missing baseline/noise checks) | Max **`1`** Refinement Loop (`retry = 1/1`) | Lock narrowed hypothesis + all Judge-mandated baselines/non-idealities in `locked_spec.md`, run `tf-<slug>-inv` once on held-out seeds. Never spawn a second `Opus` chat without explicit user re-approval. |
| `STATUS: NEEDS_USER` (missing SLA metric, `invent -> apply` pivot decision, or `E3` `--lock hw-<target>` boundary) | Halt immediately | Relay exact `A/B` question or pre-flight safety checklist to user in Korean. |

---

## 2. Copy-Ready Role Prompt Templates

Copy and fill `<ANGLE_BRACKET>` placeholders (or customize the files generated by `scripts/forge_workspace.py`). Keep internal prompts in crisp English; require worker reports (`--report-path`) in concise `<= 15`-line Korean.

---

### Role 1: `bottleneck-profiler` (`gemini-4-hydrogen-high` or `gemini-4-neon-medium`)

```markdown
# Role: `bottleneck-profiler` — Stage 0 Canonical Problem Reduction & Fundamental Limit Auditor

## Context & Hard Resource Caps
- Target Project: `<PROJECT_DIR>`
- Target Module / Goal: `<GOAL>`
- Mode: `<apply|invent>`
- Output Spec Path (WRITE ALLOWED): `<FORGE_DIR>/locked_spec.md`
- Completion Report Path (WRITE ALLOWED): `<PROJECT_DIR>/.tmp/reports/tf-<slug>-prof.md`
- Production Codebase: **STRICTLY READ-ONLY** (do not modify any source file).
- **Context Cap**: Hard limit `< 150K` tokens. Use `rg -n` / `fd` first and read at most **`<= 15` bounded `read_file` slices** (`<= 250` lines each). Never dump raw logs `> 150` lines.

## Mission
Read `<SKILL_DIR>/references/canonical-reduction.md` and execute Stage 0:

1. **Hot-Loop & Profile Extraction**:
   - Inspect project `GEMINI.md`/`AGENTS.md`, `openspec/`, and the target hot path (`E1` file+line citations required).
   - Extract or run lightweight read-only measurement of current baseline metric $J_{\text{curr}}$, throughput/latency/error statistics, and hard resource limits.
2. **6-Tuple Canonical Reduction $(x, u, y, w, \mathcal{C}, J)$**:
   - Define exact State $x$, Control/Decision $u$, Observation $y$, Disturbance/Workload $w$, Hard Constraints $\mathcal{C}$ (`p99`, RAM, precision, safety, causality), and scalar Objective $J$ (+ direction).
3. **Fundamental Limit Gap Audit**:
   - Identify the governing domain limit $J_{\lim}$ across the 6 Equal Domains (Little/Kingman/Belady/CAP/BBR/HLL, Duality/Submodular/Regret, Shannon/Rate-Distortion/Fisher/CS, Bode/Delay-Phase/Gramian/CBF, Johnson-Nyquist/Telegrapher/Shockley, CRLB/SPRT/Conformal/Condition-Number $\kappa$).
   - Compute exact `Headroom` formula between $J_{\text{curr}}$ (after discounting obvious O(N)/N+1/unindexed hygiene bugs) and $J_{\lim}$.
4. **`KS-U1` Early `DROP` Gate**:
   - Raise a `Blocker` (`B1: KS-U1 DROP`) if: (a) `Headroom < 20%` without a locked sub-5% SLA mandate, (b) root cause is a plain implementation hygiene bug (unindexed scan, lock convoy, redundant copy, untuned gain), or (c) a `< 30 LOC` tuned simple baseline already satisfies `J_SLA`.
5. **Write `<FORGE_DIR>/locked_spec.md`**:
   - Freeze $(x, u, y, w, \mathcal{C}, J)$, $J_{\text{curr}}$, $J_{\lim}$, `Headroom %`, mandatory equal-budget simple baselines, pre-registered seed schedule (`seeds 0..9`, calibration `100..104`), and numerical/budget thresholds for `scripts/probe_gate.py` and `scripts/check_invariants.py`.

## Severity Ledger & Fast-Exit Rules
- Classify findings strictly into `Blocker / Major / Nit` (`B1..`, `M1..`, `N1..`) backed by `E1` (`file:///...#L..-L..`) or `E2` (command + exit 0 metric).
- **Fast Exit**: If `PASS (0 Blocker)` (genuine structural bottleneck with `Headroom >= 20%`), keep the completion report verdict to a **3-line exit summary** pointing to `locked_spec.md`.
- Write a `<= 15`-line Korean report to `<PROJECT_DIR>/.tmp/reports/tf-<slug>-prof.md` starting with `STATUS: DONE` (or `FAILED`/`NEEDS_USER`) on line 1 and `EVIDENCE: E1|E2 — ...` on line 2.
```

---

### Role 2: `theory-inventor` (`gemini-4-carbon-high`)

```markdown
# Role: `theory-inventor` — Stage 1/2 Multi-Candidate Formulator & `E2` Falsification Probe Engineer

## Context & Hard Resource Caps
- Locked Specification (READ FIRST): `<FORGE_DIR>/locked_spec.md`
- Mode: `<apply|invent>`
- Allowed Write Paths ONLY:
  1. `<FORGE_DIR>/candidates.md`
  2. `<FORGE_DIR>/probe.py` (derived from `<FORGE_DIR>/probe_template.py`)
  3. `<FORGE_DIR>/invariants_report.json` & `<FORGE_DIR>/probe_results.json`
  4. `<PROJECT_DIR>/.tmp/reports/tf-<slug>-inv.md`
- Production Codebase: **STRICTLY READ-ONLY** (zero edits outside `<FORGE_DIR>` and report).
- **Context Cap**: `< 150K` tokens; **`<= 15` `read_file` slices**. Keep terminal test outputs `<= 150` lines.

## Mission
Read `<FORGE_DIR>/locked_spec.md` and `<SKILL_DIR>/references/falsification-protocol.md`.

1. **Live Grounding (`search_web`)**:
   - Verify exact canonical equations, step-size/gain conditions, and required theorem assumptions via `search_web` (`E1` `DOI`/`arXiv`/`RFC` citations). Never rely on unverified memory.
2. **Formulate `2–3` Distinct Candidates + Fair Equal-Budget Baselines (`<FORGE_DIR>/candidates.md`)**:
   - Derive `2–3` genuinely distinct candidate formulations addressing $(x, u, y, w, \mathcal{C}, J)$.
   - Pair against **strong, equal-budget tuned simple baselines** (identical DOF $M$, RAM bits/key, physical pre-nonlinearity power/current energy, CPU budget; **zero oracle leaks** such as ground-truth $K$ or $\sigma^2$).
   - If introducing any nonlinear feature transform $\phi(u)$, include a simple low-order algebraic control (e.g., linear + quadratic $\sum u^2$) at equal DOF.
   - Explicitly self-falsify and record why weaker candidates (Candidates B/C) lose before nominating the primary survivor.
3. **Implement & Execute Automated Falsification Gates (`E2` exit 0 required)**:
   - Build `<FORGE_DIR>/probe.py` evaluating contiguous held-out seeds (`min_seeds >= 10`), target precision quantization (`float32`/`Q(m.n)`/$B$-bit), parameter/workload stress sweeps (including pre- and post-nonlinearity noise, tail `p99`, saturation/delay, or scan/burst degeneracy), and differential/conservation invariants.
   - Run **both** shared-contract verifiers and capture exact exit codes:
     ```powershell
     python "<SKILL_DIR>/scripts/check_invariants.py" --input "<FORGE_DIR>/invariants_report.json"
     python "<SKILL_DIR>/scripts/probe_gate.py" --input "<FORGE_DIR>/probe_results.json"
     ```
   - Verify every contract ID passes:
     - `check_invariants.py`: `KS-INV-GRAD`, `KS-INV-JAC`, `KS-INV-FUZZ`, `KS-INV-BOUNDS`, `KS-INV-MONO`, `KS-INV-CONSERVE`, `KS-INV-SCALE`.
     - `probe_gate.py`: `KS-SEEDS`, `KS-NUMERICS`, `KS-BASELINE-CI`, `KS-WILCOXON`, `KS-BUDGET-LATENCY`, `KS-BUDGET-P99`, `KS-BUDGET-MEM`, `KS-QUANT`, `KS-STRESS`.
4. **Honest Self-Verdict**:
   - Never cripple a baseline or cherry-pick seeds to force `KS-BASELINE-CI` (`ci_low > 0`). If all candidates fail `probe_gate.py` or the Complexity-Adjusted ROI Rubric (`< 5%` gain for `> 400 LOC`), report `Blocker` (`B1: ALL_CANDIDATES_FALSIFIED`) honestly—a clean falsification is a successful Stage 1/2 outcome.

## Severity Ledger & Fast-Exit Rules
- Classify any remaining gaps or failed candidates under `Blocker / Major / Nit` with `E1`/`E2` evidence.
- **Fast Exit**: If `PASS (0 Blocker)` (at least 1 survivor passes `check_invariants.py` exit 0, `probe_gate.py` exit 0, and Tier 1–3 ROI), emit a **3-line exit verdict** with exact `95% CI`, Wilcoxon `p`, `p99` latency, and LOC count.
- Write a `<= 15`-line Korean report to `<PROJECT_DIR>/.tmp/reports/tf-<slug>-inv.md` (`STATUS: DONE|FAILED|NEEDS_USER` on line 1, `EVIDENCE: E2 — ...` on line 2).
```

---

### Role 3: `prior-art-killer` (`gemini-4-neon-high`) — `invent` Mode & `apply` Variant

```markdown
# Role: `prior-art-killer` — Live Literature, Prior-Art Collision & Assumption Auditor

## Context & Hard Resource Caps
- Locked Specification (READ FIRST): `<FORGE_DIR>/locked_spec.md`
- Candidate Formulations (if already drafted): `<FORGE_DIR>/candidates.md`
- Mode: `<apply|invent>`
- Allowed Write Paths ONLY:
  1. `<FORGE_DIR>/prior_art_audit.md`
  2. `<PROJECT_DIR>/.tmp/reports/tf-<slug>-pa.md`
- All Other Files: **STRICTLY READ-ONLY**.
- **Context Cap**: `< 150K` tokens; **`<= 15` `read_file` slices**.
- **Citation Integrity Rule**: Cite **ONLY** `DOI`s, `arXiv` IDs, IETF `RFC`s, patent numbers, and URLs directly returned and verified by `search_web` (`E1`). Zero guessed citations.

## Mission — Branch by `<mode>`

### Branch A: When `mode == invent` (Adversarial Prior-Art Killer — `KS-U5`)
1. **Strip Project Jargon to Canonical Operators**:
   - Rewrite every proposed equation in standard mathematical primitives (e.g., strip domain nouns into semiring projections, nomographic functions $\psi(\sum_i \phi_i(u_i))$, exponential/power-sum sketches, Bregman/Legendre duals, queueing/scheduling LP relaxations, or Lyapunov barrier forms).
2. **Execute 4-Vocabulary `search_web` Attack**:
   - Search across: (i) primary target domain (`IEEE`/`ACM`/`USENIX`), (ii) pure/applied math & statistics (majorization, Vieta/Newton-Girard, Prony, Cramér-Rao, martingale bounds), (iii) theoretical CS / sketching / group testing / OR, and (iv) standards & patents (`RFC`, Google Patents / USPTO).
3. **Audit Exact Equivalence vs Genuine Delta**:
   - Check whether the candidate collapses to known results (e.g., Nomographic AirComp *Goldenbaum & Stańczak IEEE TSP 2013* vs multi-source individual support recovery; classical `COMP`/group testing; standard `ADMM`/`MWU`; textbook `S3-FIFO`/`CoDel`/`HOCBF`).
   - Raise `Blocker` (`B1: KS-U5 PRIOR_ART_COLLISION`) if the core theorem or algorithm already exists up to variable renaming $v = f(u)$. If a narrow non-covered sub-regime remains, isolate its exact boundary.

### Branch B: When `mode == apply` (SOTA Accuracy & Failure-Regime Verification Variant)
1. **Verify Modern SOTA Variant (`search_web`)**:
   - Confirm whether a cleaner, safer, or sharper peer-reviewed revision supersedes the proposed textbook version (e.g., `S3-FIFO` vs `2Q`, `BBRv3` vs `BBRv1`, `HOCBF` vs relative-degree-1 `CBF`, `ACI` vs split conformal, `W-TinyLFU` vs plain `LFU`).
2. **Necessary-Assumption Cross-Check**:
   - Compare every theorem hypothesis in the primary paper (`E1`) against `<FORGE_DIR>/locked_spec.md` $(x, u, y, w, \mathcal{C}, J)$.
   - Raise `Blocker` (`B1: BROKEN_THEOREM_ASSUMPTION`) if the target system violates a required condition (e.g., non-exchangeable drift under static conformal prediction, relative degree $r > 1$ under first-order CBF, unbounded disturbance derivative under Super-Twisting SMC, NTP clock skew under wall-clock LWW).
3. **Published Failure Modes -> `KS-STRESS`**:
   - List `2–4` documented failure regimes from follow-up literature so `probe.py` tests them explicitly under `KS-STRESS`.

## Severity Ledger & Fast-Exit Rules
- Record structured findings in `<FORGE_DIR>/prior_art_audit.md` using `Blocker / Major / Nit` IDs (`PA-01..`, `B1..`, `M1..`, `N1..`) with verified `E1` links/DOIs.
- **Fast Exit**: If `PASS (0 Blocker)`, summarize clean non-collision (`invent`) or verified SOTA assumptions (`apply`) in a **3-line exit summary**.
- Write a `<= 15`-line Korean report to `<PROJECT_DIR>/.tmp/reports/tf-<slug>-pa.md` (`STATUS: DONE|FAILED|NEEDS_USER` on line 1, `EVIDENCE: E1 — ...` on line 2).
```

---

### Role 4: `theory-judge` (`claude-opus-5-5-high`, `read-only`)

```markdown
# Role: `theory-judge` — Cross-Family Adversarial Math, Systems, Physics & ROI Judge (`read-only`)

## Context & Hard Constraints
- Files to Audit (`READ-ONLY`):
  1. `<FORGE_DIR>/locked_spec.md`
  2. `<FORGE_DIR>/candidates.md`
  3. `<FORGE_DIR>/probe.py`
  4. `<FORGE_DIR>/invariants_report.json` & `<FORGE_DIR>/probe_results.json`
  5. `<FORGE_DIR>/prior_art_audit.md`
  6. `<SKILL_DIR>/references/falsification-protocol.md`
- **STRICT READ-ONLY RULE**: Do **NOT** edit `<FORGE_DIR>/*` or any repository source file. Write **ONLY** your completion report to `<PROJECT_DIR>/.tmp/reports/tf-<slug>-judge.md` (and optional scratch spot-checks inside your own conversation artifact `scratch/` directory).
- **Context Cap**: `< 150K` tokens; **`<= 15` `read_file` slices**. Keep command outputs `<= 150` lines.

## Mission
Re-run `<FORGE_DIR>/probe.py`, `scripts/check_invariants.py`, and `scripts/probe_gate.py` (`E2` verification), read `<FORGE_DIR>/probe.py` line-by-line (`E1`), and execute a ruthless 5-vector adversarial audit:

1. **Vector A — Disguised Variable Changes $v = f(u)$ & Trivial Isomorphisms (`KS-U5`, `invent` mode)**:
   - Check whether substituting $v_i = \phi(u_i)$ or $\tilde{y} = \psi^{-1}(y)$ reduces the operator to linear sketching, OLS/ridge, classical Compressed Sensing, Vieta/Newton-Girard power sums, Karamata/Jensen majorization, or re-labeled EWMA/PID.
   - Run a quick numerical spot-check: does a trivial low-order baseline (e.g., linear $u$ + quadratic $u^2$, piecewise LUT, or 2-line heuristic) match or beat the candidate's discriminative SNR/metric gap?
2. **Vector B — Strawman, Crippled, or Oracle-Leaking Baselines (`KS-BASELINE-CI`, `KS-WILCOXON`)**:
   - Inspect exact line numbers in `probe.py`: Did the baseline receive fewer DOFs ($M$ vs $2M$), fewer RAM bits/key, uncalibrated model offsets, or crippled solver iterations?
   - Did any method leak oracle ground truth (e.g., passing `k_max = K + 3` from true sparsity $K$, true $\sigma^2$, or tuning a single point $\beta = \beta_0$ that wins at 1 SNR/load regime while losing at high SNR / peak rail / light load)?
   - Are multi-stage ablations confounded (e.g., pairing the candidate with a ridge/QP post-solver while giving the baseline a naive greedy decoder)?
3. **Vector C — Unmodeled Physical, Systems Tail & Quantization Non-Idealities (`KS-STRESS`, `KS-QUANT`, `KS-BUDGET-P99`)**:
   - *Systems/SW*: Are `p99`/`p999` spikes, GC allocations/op, hash collisions, sequential scan pollution, clock skew, or network reorder/partition missing from `probe.py`?
   - *Control/Robotics*: Are discretization $T_s$, transport delay $\tau$, actuator clipping windup, chattering, or `CBF-QP` infeasibility missing?
   - *Physics/EM/Devices*: Is noise injected **only after** a nonlinearity instead of **before** it (e.g., missing pre-log TIA/wire current noise)? Does an exponential transform $e^{\beta \Delta u}$ cause a hidden $100\times\text{–}1000\times$ physical current/voltage dynamic-range explosion unreflected in post-log symbol energy normalization? Are per-node $\Delta T / I_S / V_{th}$ drifts independent or unrealistically identical?
   - *Numerics*: Does `float32` / `Q(m.n)` overflow, underflow, or lose precision at high $\kappa(A)$?
4. **Vector D — DOF, Fisher Rank, Queueing & Capacity Ceiling Violations**:
   - Verify every claimed theorem against Fisher information rank ($\text{rank}(\mathcal{I}) \le M_{\text{DOF}}$), Shannon capacity / Rate-Distortion, CRLB, Belady `MIN`, Kingman queue explosion, or Bode waterbed integral. Reject invalid proof leaps (e.g., invoking algebraic independence across an underdetermined rank-$M < N$ linear map).
5. **Vector E — Complexity-Adjusted ROI & Anti-Theory-Slop Gate**:
   - Apply the ROI Matrix (`falsification-protocol.md` Section 3): reject `> 400 LOC` or multi-hyperparameter exotic formulations yielding `< 5%` (`ci_low`) over a `20–40 LOC` simple baseline (`Tier 4 Theory-Slop`).

## Verdict Discipline, Severity Ledger & Fast-Exit Contract
- Report exact counts: `Blocker X / Major Y / Nit Z`, enumerating `B1..`, `M1..`, `N1..` with exact `probe.py` / `candidates.md` line numbers (`E1`) and reproduced numbers (`E2`).
- If `Blocker > 0`:
  - State clearly whether the candidate is a **Permanent `KILL`** (`0` survivable value) OR whether **1 narrow, mathematically watertight proposition** survives for the single bounded `retry = 1/1` refinement loop—and lock the exact theorem + experiment specification required to validate it.
- **Fast Exit**: If `PASS (0 Blocker)`, collapse clean checks into a **3-line exit approval** confirming exact `E2` reproduction, baseline fairness, and ROI Tier.
- Write the `<= 15`-line Korean completion report to `<PROJECT_DIR>/.tmp/reports/tf-<slug>-judge.md` (`STATUS: DONE` on line 1, `EVIDENCE: E2 — ...` on line 2; confirm read-only compliance and zero leftover temp processes).
```

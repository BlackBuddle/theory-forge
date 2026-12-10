<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->
# Production Target Porting, Safe Fallback & Equivalence Playbook

Use this playbook in **Stage 4** (after user approval of `decision_card.md` at Stage 3) and **Stage 5** to translate a Python `probe.py` winner into deterministic, zero-regression production code verified via `scripts/check_equivalence.py`.

Related references: [canonical-reduction.md](canonical-reduction.md) | [falsification-protocol.md](falsification-protocol.md) | [wave-prompts.md](wave-prompts.md)

---

## 1. Four Target Stack Porting Playbooks

Never port Python/NumPy idioms literally into resource-constrained, real-time, or high-concurrency runtimes. Enforce the stack-specific invariants below.

### 1.1 Embedded MCU C/C++ (`STM32` Cortex-M4F/M7 / `ATmega` AVR)

1. **Precision & Fixed-Point `Q(m.n)` Scaling**:
   - **FPU MCUs (`STM32F4/G4/H7`)**: Use explicit `float` (`32-bit`, `f` literal suffixes: `1.0f`, `expf`, `logf`, `fmaf`) and compile with `-Wdouble-promotion` so accidental `float64` promotion never triggers software emulation (`10–40x` cycle stall).
   - **Compiler Flag Trap**: Never compile safety guards with `-ffast-math` / `-ffinite-math-only` unless `NaN`/`Inf` checks inspect raw IEEE-754 integer bits (`(bit_cast_u32(x) & 0x7F800000U) == 0x7F800000U`), because `-ffinite-math-only` optimizes `isnan(x)` to `false`!
   - **FPU-less / Integer DSP (`ATmega328P`, `Cortex-M0+`)**: Use signed fixed-point `Q(m.n)` (`int16_t` `Q1.14` or `int32_t` `Q15.16`):
     - Choose integer bits $m \ge \lceil \log_2(\max |x_{\text{worst}}|) \rceil + 1$ from Stage 2 `KS-INV-BOUNDS` / `KS-STRESS` extrema; resolution floor is $\Delta = 2^{-n}$ (`SNR_max = 6.02 n + 1.76 dB`).
     - Multiply via widened accumulator with round-to-nearest and saturation:
       ```c
       static inline int32_t q15_16_mul_sat(int32_t a, int32_t b) {
           int64_t prod = ((int64_t)a * (int64_t)b + (1LL << 15)) >> 16;
           if (prod > INT32_MAX) return INT32_MAX;
           if (prod < INT32_MIN) return INT32_MIN;
           return (int32_t)prod;
       }
       ```
2. **Zero Dynamic Memory Allocation**:
   - Ban `malloc`, `calloc`, `realloc`, `new`, `std::vector`, `std::function`, C++ exceptions (`-fno-exceptions`), and RTTI (`-fno-rtti`).
   - Allocate all solver workspaces statically or in caller-owned fixed structs (`typedef struct { float buf[MAX_N]; } tf_workspace_t;`), and enforce `-Wstack-usage=512` on ISR paths.
3. **Transcendental Approximations (`exp`, `ln`, `atan2`, `sin/cos`, `1/sqrt`)**:
   - Replace `libm` calls inside tight ISRs with: (a) `.rodata` flash **LUT** ($2^k + 1$ entries in flash, never RAM, with linear interpolation), (b) degree-3..5 minimax **Chebyshev / Remez** polynomials evaluated via Horner's rule (`fmaf`), or (c) fixed-iteration integer **CORDIC** (`12–16` shifts) for trig/phase/magnitude on `ATmega`/`M0+`.
   - Always apply max-shift stabilization ($m = \max_i z_i$) before `exp`/LUT evaluation in `Log-Sum-Exp` or softmax decoders.
4. **Worst-Case Execution Time (`WCET`) & ISR Jitter**:
   - Eliminate data-dependent unbounded `while` loops: every iterative solver (`QP`, `OMP`, Newton step) MUST have a compile-time constant `MAX_ITER` (`<= 8..16`) with deterministic early-exit or fallback.
   - Benchmark worst-case cycles on target via `DWT->CYCCNT` (ARM) or hardware Timer1 (`TCNT1` on AVR). Keep ISR execution `<= 25%` of sampling period $T_s$ and use DMA ping-pong buffers to eliminate sample-arrival jitter.

---

### 1.2 Rust (`std` & Embedded `no_std`)

1. **`#![no_std]` Kernel Separation & Zero-Allocation Hot Loops**:
   - Place the pure mathematical/algorithmic kernel in a `#![no_std]` module/crate (using `core`, `libm`, `fixed::types::I16F16`, or `heapless::Vec<T, N>`).
   - Pass `&mut Workspace` into `step(&mut self, input: &Input, ws: &mut Workspace) -> Output`. Zero `Vec::with_capacity`, `Box::new`, `String`, or `Arc` clones inside the per-tick path.
2. **Checked/Saturating Arithmetic & Branchless/SIMD Guards**:
   - Use explicit `checked_add` / `saturating_add` / `saturating_mul` on integer counters, timestamps, and `Q`-format paths so `release` builds never silently wrap around on adversarial bursts.
   - **Rust `clamp` `NaN` Trap**: `f32::NAN.clamp(min, max)` returns `NaN`! Always check `!x.is_finite()` *before* `.clamp(min, max)` so the Safe Baseline Fallback catches non-finite values.
   - Structure inner inner-product / peeling / sketch loops over fixed-size chunks (`slice.chunks_exact(8)`) with branchless `select` patterns and `f32::mul_add` to unlock LLVM auto-vectorization (`AVX2` / `NEON`) without `unsafe`. Forbid `unwrap()` / `expect()` / unchecked indexing `arr[i]` in production kernels.
3. **Verification & `Criterion` Benchmarks**:
   - Encode `check_invariants.py` properties (`KS-INV-BOUNDS`, `KS-INV-MONO`, `KS-INV-CONSERVE`, `KS-INV-SCALE`) as `proptest` suites (`cargo test`).
   - Benchmark with `Criterion` (`std::hint::black_box`) asserting `p50`/`p99` ns/op and verify `0` heap allocations per call using a test-only counting `#[global_allocator]`.

---

### 1.3 ROS 2 (`rclcpp` / `rclpy`)

1. **Real-Time Executor & Pure-Core Isolation**:
   - Decouple math from middleware: implement the theory in a pure C++17/20 or Rust library (`include/<pkg>/core_solver.hpp` with **zero** `rclcpp` dependencies), wrapped by a thin `rclcpp_lifecycle::LifecycleNode`.
   - Never run `> 50 Hz` control, estimation, or safety-filter (`CBF-QP`, `MPC`, `SMC`, `EKF`) hot loops in pure `rclpy` (Python GIL + GC stalls cause `10–50 ms` phase-margin collapses). Keep `rclpy` for slow planning/diagnostics, or bind a C++/Rust core via `pybind11`/`PyO3`.
   - Pin control nodes to `StaticSingleThreadedExecutor` (or RT thread with pre-allocated messages, `mlockall`, and zero dynamic parameter callbacks in the control tick).
2. **QoS, `TF2`, `REP-103` Frames & Strict SI Units**:
   - **QoS**: High-rate sensor topics MUST use `rclcpp::SensorDataQoS()` (`BEST_EFFORT`, `KEEP_LAST(1)`)—`RELIABLE` with deep queues injects invisible multi-sample transport delay $\tau$ under Wi-Fi/bus loss! Attach QoS `deadline` callbacks on command/sensor topics to trigger zero-velocity / baseline fallback on stale data.
   - **Frames & Units (`REP-103`)**: Enforce right-handed `FLU` (`x` forward, `y` left, `z` up) and SI units (`m`, `rad`, `s`, `m/s`, `rad/s`, `N`, `N·m`) at every boundary; normalize quaternions (`|q| = 1`, check hemisphere sign) and guard `tf2::BufferCore::lookupTransform` with explicit zero-wait timeout (`tf2::TimePointZero`) + staleness check `(now - tf.stamp) <= tau_max`.
3. **Isolated `--mode sim` (`E2`) Gate Before Real Hardware (`E3`)**:
   - Configure per-project `.env` isolation (`ROS_DOMAIN_ID`, `GZ_PARTITION`, `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`) so parallel tests never cross-talk.
   - Pass automated `--mode sim` closed-loop tests (`E2` exit 0) injecting realistic sensor noise, `1–2` cycle delay $\tau$, actuator clipping, and node-drop watchdog recovery before requesting real-robot `E3` approval.

---

### 1.4 Backend / Desktop / Mobile Services (`Java` / `TypeScript` / `Python` / `Go`)

1. **GC & Heap-Churn Elimination on `p99`-Critical Paths**:
   - **`Java`**: Use primitive arrays (`double[]`, `long[]`), pre-allocated ring/arena buffers (`ThreadLocal` or object pool), zero autoboxing (`Double`/`Long`) or `Stream` lambda allocations on hot endpoints; verify `B/op` via `JMH -prof gc`.
   - **`Go`**: Pass pre-allocated scratch slices into solver structs, use `sync.Pool` for request-scoped workspaces, verify `0 allocs/op` via `go test -bench . -benchmem` and `-gcflags="-m"` escape analysis.
   - **`TypeScript` (Node / Web / Mobile)**: Store sketch counters, queues, and vectors in `Float64Array` / `Int32Array` / `Uint8Array` typed arrays; avoid per-event object literals, `Array.map/filter` chains, and spread copies that cause V8/Hermes GC frame drops (`> 16.6 ms` UI budget).
   - **`Python`**: Vectorize over pre-allocated `NumPy` `out=` buffers, compile tight loops with `Numba` `@njit(cache=True)` / Cython, or bind C++/Rust (`PyO3`); never run pure-Python per-element loops over `> 10^3` items on latency-SLO paths.
2. **Lock-Free / Sharded State & Bounded Backpressure**:
   - Eliminate global locks on hot data structures (use `2^k` cache/sketch shards, SPSC/bounded MPSC ring buffers, or atomic CAS).
   - Cap every queue explicitly (`max_inflight`); shed excess load immediately (`HTTP 429` / `gRPC RESOURCE_EXHAUSTED` / fast fallback) rather than allowing unbounded Kingman `p99` queue buildup.
3. **3-State Feature-Flag Rollout (`OFF` -> `SHADOW` -> `ACTIVE`)**:
   - **`OFF`**: 100% simple baseline.
   - **`SHADOW`**: Production returns the simple baseline response while executing the ported theory inside a bounded time/CPU budget and logging `(metric_delta, latency_us, fallback_tripped)` on live traffic.
   - **`ACTIVE`**: Production serves the new theory with the **Safe Baseline Fallback** circuit-breaker armed.
4. **`p99` & Memory Regression Gate**:
   - Block merge unless concurrent load benchmarks confirm `p50`, `p99`, `p999`, and peak RSS/heap churn stay within `locked_spec.md` (`KS-BUDGET-LATENCY`, `KS-BUDGET-P99`, `KS-BUDGET-MEM`).

---

## 2. Mandatory Safe Baseline Fallback Pattern (Runtime Circuit-Breaker)

Every Stage 4 production deployment MUST keep the proven `< 30 LOC` simple baseline compiled alongside the new theory behind an atomic $O(1)$ runtime circuit-breaker. An exotic solver failure in production must degrade gracefully to baseline quality—never crash, hang, or emit `NaN`/unbounded commands.

### 2.1 Circuit-Breaker State Machine & Trip Triggers

```text
[ACTIVE (Theory)] --(Trip: NaN/Inf | Bound/Invariant Breach | Solver Fail | Deadline Overrun)--> [TRIPPED_FALLBACK (Simple Baseline)]
       ^                                                                                                   |
       +-----------------(Optional Cooldown Expiry & Healthy Probe; NEVER auto-reset on E3 safety HW)------+
```

Check four conditions in $O(1)$ on **every** call:
1. **`ERR_NONFINITE`**: Any output or internal state element is `NaN` or `Inf` (bit-level check on C/C++).
2. **`ERR_INVARIANT_OR_BOUNDS`**: Output violates hard constraint $u \notin \mathcal{U}$, safety barrier $h(x) < -\varepsilon_{\text{tol}}$, or solver exits unconverged (`status != CONVERGED`).
3. **`ERR_DEADLINE`**: Execution duration exceeds `budget_us` for `>= M` consecutive calls (or single hard RT tick overrun).
4. **`ERR_INPUT_OOD`**: Stale observation timestamp ($\Delta t > \tau_{\max}$) or input norm outside calibrated physical/statistical envelope.

### 2.2 Reference Production Implementation Pattern

#### Portable C / Embedded / Rust-Equivalent Pattern
```c
typedef enum {
    TF_OK = 0,
    TF_ERR_NONFINITE = 1,
    TF_ERR_BOUNDS = 2,
    TF_ERR_SOLVER = 3,
    TF_ERR_DEADLINE = 4,
    TF_ERR_INPUT_OOD = 5
} tf_reason_t;

static inline int tf_is_finite_f32(float x) {
    union { float f; uint32_t u; } v = { x };
    return ((v.u & 0x7F800000U) != 0x7F800000U); /* Safe even under -ffast-math */
}

float tf_step_guarded(tf_ctx_t *ctx, const tf_input_t *in, uint32_t now_us) {
    const float u_safe = tf_simple_baseline_step(&ctx->base_state, in); /* O(1) shadow-tracked */

    if (ctx->cooldown_remaining > 0U) {
        if (!ctx->latch_permanent) { ctx->cooldown_remaining--; }
        return u_safe;
    }
    if ((now_us - in->timestamp_us) > ctx->max_age_us) {
        tf_trip_fallback(ctx, TF_ERR_INPUT_OOD, 0U, 0.0f);
        return u_safe;
    }

    const uint32_t t0 = tf_clock_us();
    float u_cand = 0.0f;
    const int solver_ok = tf_theory_step(&ctx->theory_state, in, &ctx->ws, &u_cand);
    const uint32_t elapsed_us = tf_clock_us() - t0;

    if (!tf_is_finite_f32(u_cand)) {
        tf_trip_fallback(ctx, TF_ERR_NONFINITE, elapsed_us, u_cand);
        return u_safe;
    }
    if (!solver_ok) {
        tf_trip_fallback(ctx, TF_ERR_SOLVER, elapsed_us, u_cand);
        return u_safe;
    }
    if (u_cand < ctx->u_min || u_cand > ctx->u_max || !tf_invariant_ok(&ctx->theory_state, u_cand)) {
        tf_trip_fallback(ctx, TF_ERR_BOUNDS, elapsed_us, u_cand);
        return u_safe;
    }
    if (elapsed_us > ctx->budget_us && (++ctx->overrun_streak >= ctx->max_overrun_streak)) {
        tf_trip_fallback(ctx, TF_ERR_DEADLINE, elapsed_us, u_cand);
        return u_safe;
    }
    if (elapsed_us <= ctx->budget_us) { ctx->overrun_streak = 0U; }
    return u_cand;
}
```

#### Structured Telemetry Requirements on Trip
`tf_trip_fallback(...)` MUST:
1. Reset or resynchronize `ctx->theory_state` from `ctx->base_state` so stale corrupted state never leaks on recovery.
2. Increment an atomic counter (`theory_forge_fallback_total{slug, reason}`).
3. Emit a **rate-limited** structured log event (`1/sec` token bucket to prevent log-storm cascading failures!) containing `reason`, `elapsed_us`, `bad_value`, and `input_summary`.

---

## 3. Golden Vector Equivalence Protocol (`scripts/check_equivalence.py`)

No ported C/C++/Rust/Java/Go/TS module is done (`E2`) until it passes bit/tolerance-bounded equivalence against the approved Stage 1/2 Python reference across identical golden vectors.

### 3.1 Three-Step End-to-End Equivalence Pipeline

1. **Step 1 — Export Stratified `golden.jsonl` from Approved Python Probe**:
   Generate `>= 200` deterministic input/output vectors covering all three strata:
   - `nominal` (`~60%`): Multi-seed operating inputs across the Stage 1 test distribution (`seeds 0..9`).
   - `boundary` (`~25%`): Zero inputs, full capacity, exact rail limits ($\pm V_{\text{rail}}, u_{\min}, u_{\max}$), $K=0$ and $K=K_{\max}$ sparsity, high condition number $\kappa(A)$, minimum quantum step.
   - `adversarial_fuzz` (`~15%`): Equal-amplitude collisions ($u_i = u_j$), subnormal numbers (`1e-38`), stale timestamps / OOD spikes (verifying both Python reference and ported target trip the **Safe Baseline Fallback** identically!).

   **`golden.jsonl` & `target.jsonl` Record Schema** (aligned 1:1 with `scripts/check_equivalence.py`):
   ```json
   {"id": "vec_0042", "input": {"u": [0.75, 0.75, 0.0]}, "output": [0.7498, 0.7501, 0.0], "latency_ms": 0.0142}
   ```
   ```json
   {"id": "vec_0042", "output": [0.74979, 0.75012, 0.0], "latency_ms": 0.0150}
   ```
   *(For bare-metal `STM32`/`ATmega` firmware, convert `golden.jsonl` into a `const` C header `golden_vectors.h` and execute the exact firmware C kernel under host unit test `-m32`/`float32` + QEMU/Renode cycle-accurate harness to emit `target.jsonl`. When using `--exec`, `check_equivalence.py` strips `"output"` and `"latency_ms"` before feeding inputs to the target so echo cheating is impossible.)*

2. **Step 2 — Run Target Binary / Service Test Harness**:
   Execute the compiled target (`cargo test`, `ctest`, `go test`, `JMH`/JUnit, `vitest`, or firmware simulator) over the inputs from `golden.jsonl` with release optimizations enabled (`-O2`/`--release`) and write `target.jsonl` (or run directly via `--exec`).

3. **Step 3 — Execute `scripts/check_equivalence.py` (`E2` Exit 0 Required)**:
   ```powershell
   python "<SKILL_DIR>/scripts/check_equivalence.py" `
     --golden "<FORGE_DIR>/golden.jsonl" `
     --target "<FORGE_DIR>/target.jsonl" `
     --abs-tol <eps_abs> `
     --rel-tol <eps_rel> `
     --q-frac-bits <frac_bits> `
     --max-lsb <k_lsb> `
     --max-latency-ratio <ratio_cap>
   ```

### 3.2 `check_equivalence.py` Kill-Switch Reference & Tolerance Defaults

| Kill-Switch ID | Verification Check | Recommended Default Threshold by Target Precision |
|---|---|---|
| `KS-EQ-NAN` | Zero `NaN` or `Inf` anywhere in target `output` or `latency_ms` (including `adversarial_fuzz`, where circuit-breaker must output finite safe baseline). | **`0` occurrences** (strict across all stacks) |
| `KS-EQ-MISSING` | Exact 1:1 set equality of vector `id`s (`len(target) == len(golden)`, matching output vector lengths, zero skipped/duplicate vectors). | **`0` missing / duplicate IDs** |
| `KS-EQ-ABS` | Triggered when combined element tolerance $|y_{\text{target},i} - y_{\text{golden},i}| \le \varepsilon_{\text{abs}} + \varepsilon_{\text{rel}}|y_{\text{golden},i}|$ is breached and $\max_i |y_{\text{target},i} - y_{\text{golden},i}| > \varepsilon_{\text{abs}}$. | `float64`: `1e-10` \| `float32`: `1e-5` \| LUT/Chebyshev: locked approx bound (e.g., `5e-4`) |
| `KS-EQ-REL` | Triggered when combined tolerance is breached and $\max_i \frac{|y_{\text{target},i} - y_{\text{golden},i}|}{\max(|y_{\text{golden},i}|, \varepsilon_{\text{abs}}, 10^{-12})} > \varepsilon_{\text{rel}}$. | `float64`: `1e-9` \| `float32`: `1e-4` \| `Q15.16`: `2e-3` |
| `KS-EQ-LSB` | Fixed-point `Q(m.n)` discrepancy $\max_i |y_{\text{target},i} - y_{\text{golden},i}| \cdot 2^{\text{q\_frac\_bits}} \le k_{\max}\text{ LSB}$ when `--q-frac-bits` is provided. | Exact integer match: `0 LSB` \| FMA/rounding order diff: `<= 1..2 LSB` |
| `KS-EQ-LATENCY` | Mean target/golden `latency_ms` ratio strictly within `--max-latency-ratio` (fails closed if golden provides `latency_ms` and target omits it). | Default `<= 1.5x` (or tighter per `locked_spec.md`) |

---

## 4. Physical & Destructive `E3` Boundary + Stage 5 Institutional Memory

### 4.1 Physical, Hardware & Destructive `E3` Boundary (Global Rules 1–3 & 8)

Passing `check_equivalence.py` and `--mode sim` earns **`E2`**. Never cross automatically from `E2` into physical hardware actuation, firmware flashing, circuit power-on, or destructive live-data cutover.

1. **Mandatory `STATUS: NEEDS_USER` Hold Before `E3`**:
   Halt and present a concise Korean pre-flight card whenever the next step involves:
   - Flashing an MCU (`st-flash`, `openocd`, `avrdude`, `esptool`, `probe-rs`).
   - Commanding physical motors, actuators, drones, mobile bases, heaters, or power supplies.
   - Energizing modified analog/RF/wired-bus circuits or changing voltage/current/thermal protection limits.
   - Executing irreversible production DB migrations or flipping feature flags from `SHADOW` to `100% ACTIVE` on live external traffic.
2. **Pre-Flight Safety Checklist (Include in `NEEDS_USER` Prompt)**:
   - Safe Baseline Fallback verified on adversarial golden vectors (`KS-EQ-NAN` = 0).
   - Hardware current/torque/voltage limiters and physical `E-Stop` armed.
   - One-command rollback binary/flag ready.
3. **Exclusive Hardware Lock on `/dispatch` Execution**:
   Whenever an authorized worker accesses a physical serial port, SWD probe, CAN/wired bus, or robot controller, launch `spawn_task.py` with an exclusive resource lock:
   ```powershell
   python "<AGY_SPAWN_TASK>" launch ... --lock "hw-<target>"
   ```
   (Examples: `--lock hw-stm32-bus0`, `--lock hw-ur5-arm`, `--lock hw-can0`.) Never run two workers against the same physical target concurrently.

---

### 4.2 Stage 5 Institutional Memory (Win & Dead-End Archival Templates)

Close every `/theory-forge` cycle by writing a compact, high-signal engineering record so future sessions (`deja` MCP, `openspec/`, `taste-recall`) inherit both proven wins and falsified dead ends without re-spending compute.

#### Template A — Proven Win Record (`<PROJECT_DIR>/docs/research/<YYYY-MM-DD>-<slug>-theory-record.md`)
```markdown
# Theory Record: <Title> (`<apply|invent>`)

- **Date / Status**: `<YYYY-MM-DD>` | `DEPLOYED (<E2|E3>)`
- **Production Files**: [`<basename>`](file:///<abs_path>#L1-L50)
- **Canonical 6-Tuple**: $x=\dots,\; u=\dots,\; y=\dots,\; w=\dots,\; \mathcal{C}=\dots,\; J=\dots$
- **Fundamental Limit & Headroom**: $J_{\lim} = \dots$ (`<Law Name>`); Pre-upgrade $J_{\text{base}} = \dots$ (`Headroom = XX%`).
- **Winning Formulation & Primary Source**: `<Equation + verified DOI/arXiv/RFC>`
- **Paired Verification Ledger (`N >= 10` seeds)**:
  - Primary Metric Delta: `<base -> cand>` (`95% CI: [+a, +b]`, Wilcoxon `p = ...`)
  - Resource Cost: `p50/p99 = ...`, `RAM = ...`, `LOC = ...` (ROI Tier `<T1|T2|T3>`)
  - Equivalence Gate: `check_equivalence.py` PASS (`abs <= ...`, `rel <= ...`, `lsb <= ...`, `WCET <= ...`)
- **Safe Fallback & Telemetry**: Circuit-breaker metric `<metric_name>`; trips on `NaN/Inf`, `<bound>`, `><budget_us>`.
- **Valid Operating Envelope (Re-Open Triggers)**: Valid while `<assumptions>`. Re-evaluate if `<workload/SNR/delay crosses threshold>`.
```

#### Template B — Falsified Dead-End Tombstone (`<PROJECT_DIR>/docs/research/<YYYY-MM-DD>-<slug>-dead-ends.md`)
```markdown
# Falsified Dead-End Ledger: <Slug>

## Rejected Candidate: `<Name / Equation>`
- **Date / Mode**: `<YYYY-MM-DD>` | `<apply|invent>`
- **Killed By**: `<KS-ID or Judge Blocker B1..>` (`E2` command: `<exact probe/gate command>`)
- **Failure Mechanism**: `<1-2 crisp sentences: e.g., Disguised linear sketch on v_i = exp(beta u_i) with 350x pre-log TIA current explosion; lost to equal-DOF 2M linear CS + quadratic sum(u^2) at 20-30 dB SNR and under +-15K per-node diode drift.>`
- **Baseline vs Candidate Numbers**: Baseline `<metric>` vs Candidate `<metric>` (`95% CI: [...]`).
- **Do Not Retry Unless**: `<exact physical constraint, DOF budget, or workload law changes>`.
```

#### Template C — Opt-In Cross-Project `AI Wiki` Card (`<AI_WIKI_DIR>/...`)
When a Stage 2 falsification or Stage 4 port reveals a **reusable cross-project law** (e.g., a recurring disguised isomorphism trap, an `-ffast-math` `NaN` guard pattern, or a domain limit check), ask the user (`A/B` opt-in) before creating a concise `< 25`-line card in `<AI_WIKI_DIR>/` tagged `[theory-forge, <domain>, <pattern>]` linking back to the project record. Never write to `AI Wiki` without explicit user opt-in.

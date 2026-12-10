<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->
# Canonical Problem Reduction & Fundamental Limit Gap Analysis

Use this protocol in **Stage 0** before proposing any theory or launching multi-agent waves. Replace keyword matching with structural extraction into the **6-Tuple Canonical Form** $(x, u, y, w, \mathcal{C}, J)$ and a quantitative **Fundamental Limit Gap** audit across all 6 engineering domains.

Related references: [falsification-protocol.md](falsification-protocol.md) | [wave-prompts.md](wave-prompts.md) | [target-porting.md](target-porting.md)

---

## 1. Stage 0 Extraction Protocol: Codebase to Canonical Form

Naive keyword scanning (matching `"queue"` to queueing theory or `"filter"` to Kalman filtering) creates maintenance debt ("Theory-Slop") because it ignores degrees of freedom, constraint tightness, and workload statistics. Stage 0 abstracts the real execution bottleneck into first-principles mathematics in four deterministic steps.

### 1.1 Four-Step Extraction Pipeline

1. **Locate the True Hot Loop (`<= 15` targeted file slices)**:
   - Read whichever orientation docs already exist in the repository (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `docs/`) first.
   - Use `rg -n` / `grep` to isolate the exact decision kernel: request router, cache eviction path, query planner, consensus state machine, packet encoder, solver inner loop, or discrete-time ISR/control step.
2. **Anchor on Empirical Runtime Profiles (Never Static Guesses)**:
   - Collect or compute real operating numbers: throughput $\lambda$, utilization $\rho$, `p50`/`p99`/`p999` latency, service-time coefficient of variation $c_s^2$, cache miss ratio, bytes/key, allocations/op, condition number $\kappa(A)$, SNR/ADC counts, or cycle count (`WCET`).
3. **Reduce to the 6-Tuple Canonical Form $(x, u, y, w, \mathcal{C}, J)$**:

| Symbol | Component | Exact Engineering Question | Concrete Examples Across Domains |
|---|---|---|---|
| $x \in \mathcal{X}$ | **State** | What minimal internal variables evolve across steps/time $t$? | Inflight RPC count + queue backlog; cache resident keys + frequency bits; replica semilattice state; active sparse vector $s \in \mathbb{R}^N$; pose $(R,p) \in SE(3)$; node voltages/charges; posterior $(\hat{\theta}_t, \Sigma_t)$. |
| $u \in \mathcal{U}$ | **Control / Decision** | What exact degrees of freedom can our code choose at each step? | Admission/concurrency limit; eviction victim; batch size / index probe order; $2M$-DOF packet projection; actuator torque/PWM; bias current; step size $\eta_t$ or stopping decision. |
| $y \in \mathcal{Y}$ | **Observation** | What noisy, delayed, partial, or quantized signals reach the policy? | Sampled RTT & ACK rate; key hash stream; 12-bit ADC voltage $Q_\Delta(h(x)+v)$; delayed IMU/encoder reading; streaming residual norm. |
| $w \in \mathcal{W}$ | **Disturbance / Workload** | What exogenous stochastic or adversarial process drives failure? | Zipfian lookups polluted by sequential table scans; burst arrivals ($c_a^2 \gg 1$); packet reorder/partition; thermal/shot noise; component drift $\tilde{\beta} = \beta(1+\delta)$; external load step. |
| $\mathcal{C}$ | **Hard Constraints** | Which physical, safety, algebraic, or resource bounds are inviolable? | `p99 <= 15 ms`; metadata `<= 2 bits/key`; zero heap allocation; semilattice commutativity/idempotence; `float32`/`Q15.16` range; rail $\pm V_{\text{rail}}$; CBF safety $h(x) \ge 0$; causal non-anticipativity. |
| $J$ | **Objective Functional** | What exact scalar metric (and direction) defines win vs loss? | Minimize `p99` tail latency; minimize miss ratio; maximize sparse recovery F1 at fixed $2M$ DOF; minimize tracking RMS; minimize sample count at Type-I error $\alpha \le 0.01$. |

4. **Initialize the Locked Workspace**:
   When Stage 0 passes the Headroom Gate (Section 3), freeze $(x, u, y, w, \mathcal{C}, J)$, baseline rules, and theoretical limits using `scripts/forge_workspace.py`:
   ```bash
   python scripts/forge_workspace.py init \
     --project-dir "<PROJECT_DIR>" \
     --slug "<slug>" \
     --mode <apply|invent> \
     --goal "<one-line measurable objective>"
   ```
   This generates `locked_spec.md`, `probe_template.py`, `decision_card.md`, `prompts/wave1_inventor.md`, `prompts/wave1_prior_art.md`, and `prompts/wave2_judge.md`. Populate `locked_spec.md` completely before executing any Stage 1 probe.

### 1.2 Side-by-Side Worked Canonical Reductions

#### Worked Example A — Distributed Backend / Storage Cache & Admission Loop
- **Code Context**: Go multi-tenant metadata service where a `sync.Mutex`-guarded `LRU` cache (`C_cap = 10^6` keys) suffers `p99 = 142 ms` spikes whenever analytical jobs run sequential range scans alongside OLTP point reads.
- **6-Tuple Reduction**:
  - $x_t$: Resident cache key set $S_t$ ($|S_t| \le C_{\text{cap}}$), per-key metadata bits, and DB worker queue depth $Q_t$.
  - $u_t$: Cache insertion/eviction policy $\pi_{\text{cache}}$ and adaptive DB concurrency limit $L_{\max,t} \in [8, 128]$.
  - $y_t$: Request key hash $k_t$, DB execution RTT $\tau_t$, and queue wait time $W_{q,t}$.
  - $w_t$: Composite request stream mixing stationary Zipf($\alpha=0.95$) OLTP reads with periodic one-hit sequential scan bursts ($20\%$ of traffic).
  - $\mathcal{C}$: `p99 <= 20 ms`, per-key metadata `<= 3 bits`, lock-free / sharded read path, zero OOM under 10x burst (`HTTP 429` shedding allowed above overload threshold).
  - $J$: Minimize steady-state + scan-burst miss ratio $m(\pi)$ and end-to-end `p99` read latency.

#### Worked Example B — Cyber-Physical / Multi-Source Bus Codec on MCU
- **Code Context**: Embedded `STM32` telemetry bus packing $K \le 4$ simultaneously firing event amplitudes $u \in \mathbb{R}_+^N$ ($N=64$) into a single fixed-duration packet of $2M = 16$ scalar measurements decoded within `50 us`.
- **6-Tuple Reduction**:
  - $x$: Sparse active source support $S \subset \{1,\dots,N\}$ ($|S| = K$) and positive amplitudes $u_S \in [u_{\min}, u_{\max}]^K$.
  - $u_{\text{enc/dec}}$: Encoder measurement operator $\mathcal{A}: \mathbb{R}^N \to \mathbb{R}^{2M}$ and non-iterative MCU decoder $\mathcal{D}: \mathbb{R}^{2M} \to \hat{u}$.
  - $y$: 12-bit ADC quantized samples $y = Q_{12}(\mathcal{A}(u; w_{\text{pre}}) + w_{\text{post}})$ clipped to $\pm V_{\text{rail}}$.
  - $w$: Pre-amplifier thermal/shot current noise $w_{\text{pre}}$, post-amplifier ADC noise $w_{\text{post}}$, and node temperature/saturation-current drift ($\Delta T \in [-20, +40]\,\text{K}$).
  - $\mathcal{C}$: Fixed packet DOF $2M = 16$, line current dynamic range within $\pm V_{\text{rail}}$ / TIA compliance, `float32` arithmetic, zero `malloc`, `WCET <= 50 us` at `168 MHz`.
  - $J$: Maximize exact support recovery F1 and minimize amplitude MSE across `SNR in [10, 30] dB`.

---

## 2. Fundamental Limit Gap Table Across All 7 Equal Domains

Before selecting any candidate formulation, compute the theoretical floor or ceiling $J_{\lim}$ governing the 6-tuple. Software/distributed/database systems carry equal rigor and priority with optimization, communications, control, physics/devices, and statistics.

### Domain A — Software Systems, Distributed State & Networking

| Bottleneck Archetype | Fundamental Limit / Impossibility Law | Exact Formula / Bound | Candidate Theories | Mandatory Simple Baseline |
|---|---|---|---|---|
| Concurrency sizing & throughput plateau | **Little's Law** & **Universal Scalability Law (USL)** | $L = \lambda W$; $C(N) = \frac{N}{1 + \sigma(N-1) + \kappa N(N-1)}$ | Adaptive concurrency (`Vegas` / `Gradient2`), lock striping, actor sharding | Tuned fixed worker pool + bounded FIFO |
| Tail latency (`p99`/`p999`) explosion under load | **Kingman's `G/G/1` Queue Bound** | $\mathbb{E}[W_q] \approx \left(\frac{\rho}{1-\rho}\right)\!\left(\frac{c_a^2 + c_s^2}{2}\right)\tau_s$ | `CoDel` sojourn-time shedding, `SRPT`/size-class isolation, hedged requests | Static FIFO + fixed timeout |
| Cache miss ratio under Zipf + scan pollution | **Belady's `MIN` Offline Lower Bound** | $m(\pi_{\text{online}}) \ge m(\text{MIN})$ (evict furthest-in-future key on recorded trace) | **S3-FIFO** (10% small + 90% main + ghost FIFO), **W-TinyLFU**, `ARC` | Sharded `LRU` or `Clock` with equal RAM budget |
| Geo-replicated state & partition behavior | **`CAP` / `FLP` Impossibility / `PACELC`** | Async consensus cannot guarantee `1-RTT` safety + liveness with 1 crash (`FLP`); if **P** then **A** vs **C**, **E**lse **L**atency vs **C**onsistency | State/Delta **CRDTs** (join-semilattice $(S, \sqcup)$), Hybrid Logical Clocks (`HLC`), `Raft` lease reads | Single-leader DB lock or wall-clock `LWW` |
| WAN / RPC throughput & bufferbloat | **`BBR` Bandwidth-Delay Product (Kleinrock Optimal Point)** | $\text{Inflight}^* = \text{BDP} = \text{BtlBw} \times \text{RTprop}$; excess inflight adds queue delay without throughput gain | **BBRv3** pacing, `AIMD` + `ECN`, token-bucket pacing, `RLNC`/Fountain FEC | Fixed window + blind exponential backoff |
| High-cardinality telemetry, dedup & heavy hitters | **Streaming Sketch Space-Error Lower Bounds** | Distinct count: $\Omega(\varepsilon^{-2} + \log N)$ bits (`HLL` $\text{SE} \approx \frac{1.04}{\sqrt{m}}$); Point query (`CMS`): $w = \lceil \frac{e}{\varepsilon}\rceil, d = \lceil \ln\frac{1}{\delta}\rceil$ | **HyperLogLog++**, **Count-Min Sketch**, **Xor/Ribbon/Cuckoo filters**, `KLL` / `DDSketch` quantiles | Exact `HashMap` / `HashSet` / reservoir sample |
| Coordination-free concurrent mutations | **Join-Semilattice Algebraic Laws** | Merge $\sqcup$ MUST satisfy commutativity ($a\sqcup b = b\sqcup a$), associativity, idempotence ($a\sqcup a = a$) | `OR-Set`, `Pn-Counter`, causal `Delta-CRDT` anti-entropy | Read-modify-write overwrites (loses concurrent updates) |

**Concrete Backend/Systems Code Gap Calculation (Python Trace Audit for Cache + Tail Queue)**:
```python
# Compute Belady MIN cache lower bound + Kingman waiting-time floor from production trace
from collections import defaultdict, deque
import heapq

def belady_min_miss_ratio(trace_keys: list[int], capacity: int) -> float:
    next_uses: dict[int, deque[int]] = defaultdict(deque)
    for idx, k in enumerate(trace_keys):
        next_uses[k].append(idx)
    resident: set[int] = set()
    heap: list[tuple[int, int]] = []  # (-next_idx, key) max-heap for furthest future use
    INF = len(trace_keys) + 1
    misses = 0
    for k in trace_keys:
        next_uses[k].popleft()
        nxt = next_uses[k][0] if next_uses[k] else INF
        if k not in resident:
            misses += 1
            if len(resident) >= capacity:
                while True:
                    _, victim = heapq.heappop(heap)
                    if victim in resident:
                        resident.remove(victim)
                        break
            resident.add(k)
        heapq.heappush(heap, (-nxt, k))
    return misses / max(len(trace_keys), 1)

def kingman_mean_wait_ms(arrival_hz: float, service_ms: list[float], ca2: float) -> float:
    n = len(service_ms)
    mean_s = sum(service_ms) / n
    var_s = sum((x - mean_s) ** 2 for x in service_ms) / max(n - 1, 1)
    cs2 = var_s / (mean_s ** 2)
    rho = arrival_hz * (mean_s / 1000.0)
    if rho >= 1.0:
        return float("inf")
    return (rho / (1.0 - rho)) * 0.5 * (ca2 + cs2) * mean_s
```
*Interpretation*: If production `LRU` has `miss_ratio = 0.42` while `belady_min_miss_ratio` on the exact same trace yields `0.21`, `Headroom = (0.42 - 0.21)/0.42 = 50%` (proceed to `S3-FIFO`/`W-TinyLFU`). If `belady_min_miss_ratio = 0.38`, `Headroom = 9.5% < 20%` -> **`DROP` eviction math** (working set exceeds RAM; increase cache capacity or shard keys).

---

### Domain B — Optimization, Algorithms & Operations Research

| Bottleneck Archetype | Fundamental Limit / Optimality Certificate | Exact Formula / Bound | Candidate Theories | Mandatory Simple Baseline |
|---|---|---|---|---|
| Constrained resource allocation, routing, packing | **Lagrangian Strong/Weak Duality Gap** | $p^* \ge d^* = \sup_{\lambda \ge 0, \nu} \inf_x \mathcal{L}(x,\lambda,\nu)$; KKT gap $\eta = \frac{J(x) - d^*}{\max(1, |d^*|)}$ | **LP / QP / SOCP / MILP**, ADMM, min-cost max-flow, column generation | Sorted greedy / round-robin heuristic |
| Subset / feature / replica / sensor selection | **Nemhauser-Wolsey Submodular Ceiling** | Monotone submodular $\max_{|S|\le K} f(S)$: poly-time approx $\le 1 - 1/e \approx 0.632$ (unless curvature $\kappa_f < 1$) | **Lazy Greedy (CELF)** submodular maximization, matroid intersection | Top-$K$ independent marginal score |
| Indexing, join ordering & external-memory scan | **Comparison & I/O Complexity Lower Bounds** | In-RAM sort/join: $\Omega(N \log N)$; External I/O: $\Omega\!\left(\frac{N}{B}\log_{M/B}\frac{N}{B}\right)$ block transfers | **Worst-Case Optimal Joins (`WCOJ`)**, LSM fractional cascading, B-epsilon trees, `A*` consistent heuristics | Nested-loop / hash join / binary search |
| Online irrevocable decisions (caching, lease, scaling) | **Competitive Ratio Lower Bound** | $c = \sup_\sigma \frac{\text{ALG}(\sigma)}{\text{OPT}_{\text{offline}}(\sigma)}$ (deterministic ski-rental $\ge 2$, randomized $\ge \frac{e}{e-1} \approx 1.582$) | Primal-dual online algorithms, learning-augmented ski-rental | Static threshold timer |
| Sequential decision under unknown payoffs | **Minimax Regret Floor** | Experts: $R_T \ge \Omega(\sqrt{T \ln N})$; $K$-armed bandits: $R_T \ge \Omega(\sqrt{KT})$ (or $\Omega(\sum_{\Delta_i>0}\frac{\ln T}{\Delta_i})$) | **UCB1**, **Thompson Sampling**, **EXP3 / MWU**, contextual `LinUCB` | $\varepsilon$-greedy or static round-robin |

**Concrete Backend/OR Code Gap Calculation (LP Relaxation Dual Certificate for Task Batch Scheduling)**:
```python
# Measure exact optimality headroom of a greedy scheduler via LP relaxation lower bound
import numpy as np
from scipy.optimize import linprog

def scheduling_duality_headroom(cost_matrix: np.ndarray, cap: np.ndarray, greedy_cost: float) -> float:
    # cost_matrix: (n_jobs, m_workers); assign each job i to fractional workers j s.t. worker load <= cap
    n, m = cost_matrix.shape
    c = cost_matrix.reshape(-1)
    A_eq = np.zeros((n, n * m))
    for i in range(n):
        A_eq[i, i * m : (i + 1) * m] = 1.0
    b_eq = np.ones(n)
    A_ub = np.zeros((m, n * m))
    for j in range(m):
        A_ub[j, j :: m] = 1.0
    res = linprog(c, A_ub=A_ub, b_ub=cap, A_eq=A_eq, b_eq=b_eq, bounds=(0.0, 1.0), method="highs")
    dual_lb = float(res.fun)  # Guaranteed lower bound d* <= p*_integer <= greedy_cost
    return (greedy_cost - dual_lb) / max(greedy_cost, 1e-12)
```

---

### Domain C — Signal Processing, Information Theory & Communications

| Bottleneck Archetype | Fundamental Limit / Conservation Law | Exact Formula / Bound | Candidate Theories | Mandatory Simple Baseline |
|---|---|---|---|---|
| Noisy link throughput / packet bit-budget | **Shannon-Hartley Capacity & Finite-Blocklength (Polyanskiy-Poor-Verdú)** | $C = B\log_2(1 + \text{SNR})$; finite blocklength $n$: $R \approx C - \sqrt{\frac{V}{n}}Q^{-1}(\varepsilon)$ | **LDPC**, Polar codes, `GF(2^m)` Reed-Solomon, unequal error protection (`UEP`) | Uncoded modulation + CRC / 1-bit parity |
| Lossy telemetry / tensor / embedding compression | **Shannon Rate-Distortion Function $R(D)$** | Gaussian MSE floor: $R(D) \ge \frac{1}{2}\log_2\!\left(\frac{\sigma^2}{D}\right)$ bits/sample ($D \ge \sigma^2 2^{-2R}$) | Predictive delta + **ANS / arithmetic entropy coding**, vector quantization, wavelets | Fixed-width uniform quantization |
| Correlated multi-node sensor/log shipping | **Slepian-Wolf Distributed Source Limit** | $R_1 \ge H(X_1|X_2),\; R_2 \ge H(X_2|X_1),\; R_1+R_2 \ge H(X_1,X_2)$ | Syndrome distributed coding, causal pre-whitening innovation $(I - B)\eta$ | Independent per-stream `gzip`/`zstd` |
| Sparse multi-source packing ($N \to M$ compression) | **Fisher Information Rank & CS Measurement Floor** | $\text{rank}(\mathcal{I}(\theta)) \le M_{\text{DOF}}$; exact $K$-sparse support needs $M \ge C \cdot K \ln(N/K)$ | **Compressed Sensing (`OMP`, `LASSO`, `AMP`)**, Quantitative Group Testing, **Maslov/Tropical (`LSE` $\oplus_\beta$)** | Time-sliced `TDMA` or linear projection + top-$K$ |
| Discrete-time sampling & spectral estimation | **Nyquist-Shannon & Cramér-Rao Frequency Bound** | $f_s > 2 f_{\max}$; $\text{Var}(\hat{f}) \ge \frac{12}{(2\pi)^2 \text{SNR}\cdot N(N^2-1) T_s^2}$ | **Kalman / Wiener filter**, matched filter, `STFT` / Hilbert phase, `ESPRIT`/`MUSIC` | Moving average / zero-crossing counter |

**Concrete Codec/Signal Gap Calculation (Rate-Distortion & CS Measurement Floor Check)**:
```python
import math
import numpy as np

def rate_distortion_headroom(signal: np.ndarray, current_bits_per_sample: float, target_mse: float) -> float:
    var = float(np.var(signal))
    r_min = max(0.0, 0.5 * math.log2(max(var, 1e-15) / max(target_mse, 1e-15)))
    return (current_bits_per_sample - r_min) / max(current_bits_per_sample, 1e-12)

def cs_dof_feasibility_ratio(n_kinds: int, k_active: int, m_measurements: int) -> float:
    # Necessary asymptotic order: m >= 2 * k * ln(n / k) for stable noisy sparse recovery
    m_floor = 2.0 * k_active * math.log(max(n_kinds / max(k_active, 1), 1.0001))
    return m_measurements / max(m_floor, 1e-9)  # Ratio < 1.0 signals hard DOF deficit
```

---

### Domain D — Control Theory & Dynamical Systems

| Bottleneck Archetype | Fundamental Limit / Structural Law | Exact Formula / Bound | Candidate Theories | Mandatory Simple Baseline |
|---|---|---|---|---|
| Disturbance rejection vs high-frequency noise peak | **Bode's Sensitivity Integral (Waterbed Effect)** | $\int_0^\infty \ln|S(j\omega)|\,d\omega = \pi \sum_{\text{Re}(p_k)>0} \text{Re}(p_k) \ge 0$ | **$H_\infty$ loop shaping**, Disturbance Observer (**DOB**), 2-DOF feedforward + feedback | Tuned **PID + velocity/accel feedforward** |
| Fast tracking under sensor/compute/network delay | **Delay & Sampling Phase-Margin Ceiling** | Phase lag $\Delta\phi(\omega_c) = \omega_c\!\left(\tau + \frac{T_s}{2}\right) < \phi_m \implies \omega_{c,\max} \approx \frac{\pi/2 - \phi_m}{\tau + T_s/2}$ | **Smith Predictor**, receding-horizon **MPC** with delay state augmentation, **EKF** prediction | Detuned `PI`/`PID` |
| Minimum actuation effort to reach target state | **Controllability / Observability Gramian Floor** | $E_{\min}(x_0 \to x_f) = \Delta x^\top W_c(T)^{-1}\Delta x$, $\sigma_{\min}(W_c) > 0$ | **LQR / LQG**, Pontryagin minimum-energy trajectory, input-constrained **MPC** | Trapezoidal profile + independent `PID` |
| Unmodeled friction, payload shift & disturbances | **Lyapunov Dissipation & Matched Uncertainty Bound** | $\dot{V}(x) \le -\alpha(\|x\|)$; matched disturbance $|d(t)| \le D_{\max}, |\dot{d}(t)| \le L$ | **Super-Twisting Sliding Mode Control (SMC)**, adaptive backstepping, **DOB** | `PID` with anti-windup clamp |
| Hard collision, torque, thermal, or joint safety | **Nagumo Forward Invariance (`CBF`)** | $\sup_{u \in \mathcal{U}} \left[L_f h(x) + L_g h(x) u + \alpha(h(x))\right] \ge 0 \implies h(x(t)) \ge 0$ | **CBF-QP safety filter**, **CLF-CBF-QP**, **Port-Hamiltonian** passivity, **$SO(3)/SE(3)$** geometric control | Post-hoc hard clamp or reactive `E-Stop` |

**Concrete Control Loop Ceiling Check (Delay-Limited Crossover Bandwidth vs Desired Settling Time)**:
```python
import math

def max_achievable_bandwidth_rad_s(sample_period_s: float, transport_delay_s: float, min_phase_margin_deg: float = 45.0) -> float:
    # Maximum open-loop crossover frequency before delay + ZOH hold erodes phase margin below target
    available_phase_rad = math.radians(90.0 - min_phase_margin_deg)
    effective_delay_s = transport_delay_s + 0.5 * sample_period_s
    return available_phase_rad / max(effective_delay_s, 1e-9)
```
*Interpretation*: If $T_s = 10\text{ ms}$ and $\tau = 25\text{ ms}$, $\omega_{c,\max} \approx 26.2\text{ rad/s}$ (`4.2 Hz`). Demanding a `20 Hz` closed-loop disturbance rejection bandwidth violates causality (`Headroom = 0`) unless sensor rate $1/T_s$ increases or feedforward sensor preview is added to $y$.

---

### Domain E — Physics, Electromagnetics & Semiconductor/Device Theory

| Bottleneck Archetype | Fundamental Physical Limit | Exact Formula / Bound | Candidate Theories | Mandatory Simple Baseline |
|---|---|---|---|---|
| Sensor / analog front-end sensitivity floor | **Johnson-Nyquist Thermal & Shot Noise** | $v_{n,\text{rms}} = \sqrt{4 k_B T R \Delta f}$; $i_{\text{shot,rms}} = \sqrt{2 q I_{\text{DC}} \Delta f}$ | Virtual-ground **TIA** + matched filtering, chopper stabilization, differential lock-in detection | Single-ended RC low-pass + raw ADC read |
| High-speed trace / multi-drop wired bus integrity | **Telegrapher's Equations, Reflection & Crosstalk** | $Z_0 = \sqrt{\frac{R'+j\omega L'}{G'+j\omega C'}},\; \Gamma = \frac{Z_L - Z_0}{Z_L + Z_0},\; v_p = \frac{1}{\sqrt{L'C'}}$ | Source/load **$Z_0$ impedance matching**, differential signaling (`CMRR`), pre-emphasis equalization | Unterminated GPIO / lumped-RC wire model |
| Nonlinear analog compression & current-mode compute | **Shockley Diode Law & Subthreshold Translinear Principle** | $I = I_S\!\left(e^{\frac{V - I R_s}{n V_T}} - 1\right),\; V_T = \frac{k_B T}{q}$; loop $\prod_{\text{CW}} I_k = \prod_{\text{CCW}} I_k$; `TIA` $f_{-3\text{dB}} \approx \sqrt{\frac{\text{GBWP}}{2\pi R_f C_{\text{in}}}}$ | **Translinear Gilbert/log-domain circuits**, temperature-compensated ratiometric pair (PTAT/reference diode), Preisach hysteresis inverse | Uncompensated piecewise-linear LUT |
| Coupled mechanical, thermal & electro-magnetic plant | **Lagrangian / Hamiltonian Conservation & Passivity** | $\frac{d}{dt}\frac{\partial \mathcal{L}}{\partial \dot{q}} - \frac{\partial \mathcal{L}}{\partial q} = \tau - \frac{\partial \mathcal{R}}{\partial \dot{q}}$; $\dot{H} = u^\top y - P_{\text{diss}} \le u^\top y$ | **Lagrangian / Port-Hamiltonian** dynamics, Stribeck friction observer, lumped-RC Fourier thermal observer | Static empirical table / constant damping |

**Concrete Hardware/Firmware Noise Floor Check (RTI Thermal + Shot Noise vs ADC LSB)**:
```python
import math

K_B = 1.380649e-23  # J/K
Q_E = 1.602176634e-19  # C

def rti_noise_vs_adc_lsb(temp_k: float, r_feedback_ohm: float, bw_hz: float, i_dc_amp: float, v_fs: float, adc_bits: int) -> dict[str, float]:
    i_thermal2 = 4.0 * K_B * temp_k * bw_hz / r_feedback_ohm
    i_shot2 = 2.0 * Q_E * abs(i_dc_amp) * bw_hz
    v_out_noise_rms = math.sqrt(i_thermal2 + i_shot2) * r_feedback_ohm
    lsb_volts = v_fs / (2 ** adc_bits)
    return {"v_noise_rms": v_out_noise_rms, "adc_lsb": lsb_volts, "noise_in_lsbs": v_out_noise_rms / lsb_volts}
```
*Interpretation*: If `noise_in_lsbs = 4.8 LSB`, upgrading from a 12-bit to a 16-bit software spline/filter cannot recover sub-thermal resolution without narrowing $\Delta f$ (integration time) or redesigning $R_f$.

---

### Domain F — Statistics, Numerical Analysis & Probabilistic Inference

| Bottleneck Archetype | Fundamental Limit / Theorem | Exact Formula / Bound | Candidate Theories | Mandatory Simple Baseline |
|---|---|---|---|---|
| Parameter estimation variance from noisy samples | **Cramér-Rao Lower Bound (`CRLB`)** | $\text{Cov}(\hat{\theta}) \succeq \mathcal{I}(\theta)^{-1},\quad \mathcal{I}_{ij} = \mathbb{E}\!\left[\frac{\partial \ln p}{\partial \theta_i}\frac{\partial \ln p}{\partial \theta_j}\right]$ | Maximum Likelihood (**MLE**), MAP / empirical Bayes, Huber robust M-estimation | Sample mean / unweighted `OLS` |
| Finite-sample risk bound & tail guarantee | **Hoeffding / Empirical Bernstein Concentration** | $P(|\bar{X}-\mu| \ge \varepsilon) \le 2\exp\!\left(-\frac{2n\varepsilon^2}{(b-a)^2}\right)$; Bernstein scales with $\hat{\sigma}^2$ when $\hat{\sigma} \ll b-a$ | **Empirical Bernstein bounds**, Catoni's M-estimator | Asymptotic Gaussian $\bar{X} \pm 1.96 s/\sqrt{n}$ |
| Sequential A/B testing & anomaly stopping without peeking inflation | **Wald's `SPRT` & Ville's Anytime `e-Value` Inequality** | $\mathbb{E}_{H_1}[N] \ge \frac{(1-\beta)\ln\frac{1-\beta}{\alpha} + \beta\ln\frac{\beta}{1-\alpha}}{D_{\text{KL}}(P_1 \| P_0)}$; $P_{H_0}(\exists t: E_t \ge 1/\alpha) \le \alpha$ | **Mixture SPRT (`mSPRT`)**, **e-processes / betting martingales**, `CUSUM` | Fixed-horizon $t$-test (or invalid repeated $p$-value peeking) |
| Calibrated uncertainty intervals on black-box models | **Conformal Prediction Finite-Sample Coverage** | Under exchangeability: $1-\alpha \le P(Y_{n+1} \in \hat{C}(X_{n+1})) \le 1-\alpha + \frac{1}{n+1}$ | **Split Conformal Prediction**, **Adaptive Conformal Inference (`ACI`)** for distribution shift | Parametric Gaussian interval or raw softmax score |
| Ill-conditioned linear solves, ODE drift & fixed-point error | **Condition Number Amplification & IEEE-754 / `Q`-Format Floor** | $\frac{\|\delta x\|}{\|x\|} \le \kappa(A)\frac{\|\delta b\|}{\|b\|}$, lost digits $\approx \log_{10}\kappa(A)$; `float32` $\varepsilon = 2^{-24}$, `Q(m.n)` $\sigma_q^2 = \frac{2^{-2n}}{12}$ | **QR / Cholesky** (avoiding $A^\top A$), **Incomplete Cholesky / Jacobi preconditioning**, **Symplectic integrators**, `Log-Sum-Exp` max-shift, Kahan summation | Normal equations `(A.T @ A)\(A.T @ b)` / forward Euler / raw `float32` sum |

**Concrete Numerical Precision Floor Check (Condition Number vs Datatype Machine Epsilon)**:
```python
import numpy as np

def numerical_precision_headroom(A: np.ndarray, dtype=np.float32) -> dict[str, float]:
    kappa = float(np.linalg.cond(A.astype(np.float64)))
    eps = float(np.finfo(dtype).eps)
    worst_rel_err = min(1.0, kappa * eps)
    # Normal equations square kappa -> kappa^2 * eps
    normal_eq_rel_err = min(1.0, (kappa ** 2) * eps)
    return {"kappa": kappa, "qr_rel_floor": worst_rel_err, "normal_eq_rel_floor": normal_eq_rel_err}
```

---

### Domain G — AI, Machine Learning, RL & LLM Systems

| Bottleneck Archetype | Fundamental Limit / Theorem | Exact Formula / Bound | Candidate Theories | Mandatory Simple Baseline |
|---|---|---|---|---|
| Long-context sequence inference memory & latency | **Attention Quadratic Scaling vs State-Space / Memory-Bandwidth Roofline** | Dense attention $O(L^2 d)$ compute + $O(L)$ KV-cache HBM traffic; decode ceiling $\text{tok/s} \le \frac{\text{BW}_{\text{HBM}}}{\text{Bytes}_{\text{weights+KV}}}$ | **Linear / State-Space Models (`Mamba`/`S4`, $O(L)$)**, **KV-Cache compression/eviction** (`H2O`/`SnapKV`), **Speculative Decoding**, **Low-Rank (`SVD`/`LoRA`)** & **Quantization (`INT8`/`INT4`/`AWQ`)** | Standard `FP16` dense inference / sliding-window truncation |
| Sequential control / decision policy under stochastic dynamics | **Bellman Optimality & Sample-Complexity / Sim2Real Generalization Gap** | $V^*(s) = \max_a [r(s,a) + \gamma \mathbb{E} V^*(s')]$; off-policy extrapolation error grows with support shift $D_{\text{TV}}(\pi \| \pi_\beta)$ | **Model-Based RL + `MPC` (`TD-MPC`)**, **Max-Entropy RL (`SAC`/`PPO`/`TD3`)**, **Conservative Offline RL (`CQL`/`IQL`)**, **Preference Opt (`DPO`/`GRPO`)**, **Domain Randomization** | Tuned classical controller (`PID`/`LQR`/`MPC`) or Behavioral Cloning (`BC`) |
| Vector retrieval & hybrid RAG recall-latency trade-off | **Approximate Nearest-Neighbor Recall-Latency Pareto & Intrinsic Dimension** | Sub-linear graph traversal $O(\log N)$ degrades as intrinsic dimension $d_{\text{eff}}$ rises; multi-rank fusion upper-bounded by oracle rerank `NDCG@k` | **`HNSW` / `IVF-PQ`**, **Hybrid Lexical+Dense Reciprocal Rank Fusion (`BM25` + Dense `RRF`)**, **Cross-Encoder two-stage reranking**, **Matryoshka/Binary quantization** | Exact `BM25` or brute-force cosine on small corpus |
| Model routing, cascading & cost-accuracy optimization | **Cost-Accuracy Pareto Frontier (Lagrangian Dual)** | $\min_\pi \mathbb{E}[\text{cost}(\pi(x))] \text{ s.t. } \mathbb{E}[\text{acc}(\pi(x))] \ge 1 - \epsilon$ | **Confidence-calibrated Cascade / Router**, **Selective Prediction (Abstention)**, **Knowledge Distillation** | Single strong model OR fixed rule/small-model baseline |
| Overconfident predictions & distribution shift | **Proper Scoring Rules & Calibration Error Floor (`ECE` / Brier)** | $\text{Brier} = \text{Calibration} - \text{Resolution} + \text{Uncertainty}$; $\text{ECE} = \sum_b \frac{|B_b|}{n}|\text{acc}(B_b)-\text{conf}(B_b)|$ | **Temperature Scaling**, **Deep Ensembles / MC-Dropout**, **Split Conformal / `ACI`** | Uncalibrated raw softmax / argmax |

---

## 3. Headroom Calculation & Mandatory `DROP` Rule (`KS-U1`)

Compute theoretical headroom between the **best simple baseline** $J_{\text{base}}$ (or current hygiene-cleaned code $J_{\text{curr}}$) and the domain's fundamental limit $J_{\lim}$:

- **For minimization objectives** ($J_{\text{curr}} \ge J_{\lim} > 0$, e.g., latency, miss ratio, MSE, sample count, bytes):
  $$\text{Headroom} = \frac{J_{\text{curr}} - J_{\lim}}{J_{\text{curr}}}$$
- **For maximization objectives** ($0 < J_{\text{curr}} \le J_{\lim}$, e.g., throughput, channel rate, hit ratio, submodular utility):
  $$\text{Headroom} = \frac{J_{\lim} - J_{\text{curr}}}{J_{\lim}}$$
- **For unbounded/signed objectives** (e.g., log-likelihood, reward with baseline anchor $J_{\text{trivial}}$):
  $$\text{Headroom} = \frac{|J_{\lim} - J_{\text{curr}}|}{|J_{\lim} - J_{\text{trivial}}|}$$

### Hard `DROP` Criteria (Stage 0 Exit Without Theory Escalation)

Execute an immediate **`DROP`** (`KS-U1`) and stop `/theory-forge` whenever **any** of the following holds:

1. **`Headroom < 20%`**: Current performance is already within `20%` of the physical, queueing, information-theoretic, or numerical limit $J_{\lim}$ (exception: user explicitly locked a narrow sub-5% competitive SLA in `locked_spec.md`, such as codec bit-rate standards or HFT kernel budgets).
2. **Implementation Hygiene Root Cause**: Profiling reveals the gap comes from an N+1 query, missing DB index, lock convoy, debug serialization in hot loop, synchronous disk flush, redundant memory copy, or untuned PID gain. Apply the plain engineering fix directly; never mask hygiene bugs behind advanced theory.
3. **Simple Baseline Satisfies `J_SLA`**: A clean `< 30 LOC` tuned simple baseline (`LRU`, `HashMap`, `PID + FF`, `QR` solve, bounded thread pool) already achieves $J_{\text{base}} \le J_{\text{SLA}}$ within all constraints $\mathcal{C}$.
4. **Zero Controllable Leverage**: The dominant delay or error term sits outside $u \in \mathcal{U}$ (e.g., external third-party webhook latency, saturated PCIe bus, sensor quantization coarser than signal amplitude) and problem boundaries cannot be widened.

---

## 4. Live Literature Grounding Protocol (`apply` & `invent`)

LLM parametric memory routinely conflates versions, drops necessary stability hypotheses, and hallucinates constants. Every Stage 1/2 candidate MUST be grounded via live web search queries before freezing equations in `locked_spec.md` or `probe_template.py`.

### 4.1 Grounding in `apply` Mode (SOTA Accuracy & Assumption Verification)
1. **Verify Exact Modern Formulation**:
   - Search primary venues (`DOI`, `arXiv`, `RFC`, `SOSP/OSDI/NSDI/SIGCOMM/VLDB`, `IEEE TAC/TIT/TSP`, `Automatica`, official author reference repos).
   - Examples of subtle version traps that live web search prevents:
     - *Caching*: **S3-FIFO** (Yang et al., *SOSP 2023*) requires `10%` small FIFO, `90%` main FIFO, a ghost queue of capacity equal to main, and lazy 2-bit saturating frequency counters—omitting the ghost queue collapses scan resistance.
     - *Networking*: **BBRv3** (*IETF CCWG draft*) adds explicit loss-rate & ECN headroom ceilings absent in `BBRv1` (which caused severe shallow-buffer loss).
     - *Control*: **CBF-QP** (Ames et al.) requires relative degree $r = 1$ ($L_g h(x) \ne 0$); position constraints under torque control have $r = 2$ and require **Exponential / High-Order CBF (`HOCBF`)**, otherwise $L_g h(x) \equiv 0$ leaves $u$ unconstrained until collision!
     - *Sliding Mode*: **Super-Twisting SMC** (Levant) guarantees finite-time convergence only when disturbance derivative $|\dot{d}(t)| \le L$ is Lipschitz-bounded (fails on discontinuous step disturbances without observer pairing) with gains $k_1 > 1.5\sqrt{L}, k_2 > 1.1 L$.
     - *Statistics*: Split **Conformal Prediction** requires exchangeability; non-stationary time series require **Adaptive Conformal Inference (`ACI`)** (Gibbs & Candès, *NeurIPS 2021*) updating $\alpha_{t+1} = \alpha_t + \gamma(\alpha - \text{err}_t)$.
2. **Extract Assumptions into Executable Invariants**:
   - Copy every theorem hypothesis (convexity, Lipschitz constant $L$, exchangeability, relative degree $r$, positive-definite inertia, semilattice idempotence) into `locked_spec.md` and encode it directly into `scripts/check_invariants.py` (`KS-INV-*`).

### 4.2 Grounding in `invent` Mode (De-Jargoned Prior-Art & Isomorphism Search)
1. **De-Jargon to Canonical Mathematical Operators**:
   - Strip project nouns before searching. Translate `"dual Maslov-Kirchhoff bus packet"` into `"log-sum-exp measurement + linear measurement sparse recovery"` AND `"nomographic over-the-air computation"` AND `"power sum exponential sketching"`.
2. **Four-Vocabulary Web Search Sweep**:
   - **(i) Target Engineering Domain**: e.g., IEEE Comms / Systems / Control / Solid-State Circuits.
   - **(ii) Pure & Applied Mathematics**: e.g., Tropical/Maslov semirings, Bregman/Legendre-Fenchel duality, Karamata majorization, Vieta/Newton-Girard symmetric polynomials, Prony's method.
   - **(iii) Theoretical CS / OR / Statistics**: e.g., quantitative group testing, heavy-hitter sketching, online convex optimization, martingale `e-values`.
   - **(iv) Standards & Patents**: IETF `RFC`s, IEEE standards, Google Patents / USPTO claims.
3. **Strict Citation Integrity**:
   - Record only `DOI`s, `arXiv` IDs, `RFC` numbers, patent IDs, and URLs directly observed in live web search output. Never fabricate or guess bibliographic metadata.

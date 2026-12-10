<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->

<div align="center">

<img src="assets/icon.svg" width="120" height="120" alt="theory-forge icon">

<h1>theory-forge</h1>

<p>Standalone, harness-agnostic first-principles theory discovery, multi-seed statistical/invariant falsification, and verified code porting for Claude Code · Codex · Cursor · Antigravity · Gemini CLI</p>

<p>
<a href="#at-a-glance">At a Glance</a> ·
<a href="#first-run-harness-adaptation">Harness Adaptation</a> ·
<a href="#six-stage-falsification-first-pipeline">Pipeline</a> ·
<a href="#bundled-python-falsification-engines">4 Engines</a> ·
<a href="#installation">Installation</a> ·
<a href="#code-fingerprint-and-integrity">Integrity</a>
</p>

<p><a href="README.md">한국어</a> · <b>English</b></p>

<p>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-AGPL--3.0-684299" alt="License: AGPL-3.0"></a>
<a href="SKILL.md"><img src="https://img.shields.io/badge/version-2.1.0-684299" alt="Version 2.1.0"></a>
<a href="#at-a-glance"><img src="https://img.shields.io/badge/always--on-0%20B-684299" alt="0 B always-on"></a>
<a href="#requirements"><img src="https://img.shields.io/badge/python-3.11%2B%20stdlib-684299" alt="Python 3.11+ stdlib"></a>
<a href="#installation"><img src="https://img.shields.io/badge/standalone-harness--agnostic-684299" alt="Standalone harness-agnostic"></a>
<a href="MANIFEST.sha256"><img src="https://img.shields.io/badge/integrity-SHA--256-684299" alt="SHA-256 Manifest"></a>
<a href="https://www.threads.com/@kimkyuho_98"><img src="https://img.shields.io/badge/follow-%40kimkyuho__98-000000?logo=threads&amp;logoColor=white" alt="Threads @kimkyuho_98"></a>
<a href="https://github.com/sponsors/BlackBuddle"><img src="https://img.shields.io/badge/sponsor-BlackBuddle-684299?logo=githubsponsors&amp;logoColor=white" alt="GitHub Sponsors"></a>
</p>

</div>

`/theory-forge` v2.1 is a **zero-dependency, standalone** skill and Python verification suite that reduces structural bottlenecks in software, distributed systems, optimization, signal/comms, control, physics/EM/devices, and AI/ML codebases into a **Canonical Problem Form $(x, u, y, w, \mathcal{C}, J)$** and **Fundamental Limit Gap**, promoting only candidates that survive 4 stdlib Python falsification engines and independent adversarial judging. Configured with `disable-model-invocation: true`, it uses **`0 B`** of always-on context.

> [!TIP]
> If this skill helps with bottleneck analysis and theory falsification, leaving a **⭐ Star** in the top right is much appreciated.

## At a Glance

- **Zero External Harness Dependencies (Drop-In Standalone)**: Works immediately after `git clone` with no private orchestrator, hardcoded model IDs, or fixed directories. Automatically discovers whichever repo docs exist (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `docs/`).
- **Optional First-Run Harness Adaptation**: On first run, asks whether to inspect your current harness using your active model and generate a local gitignored `harness-profile.md` overlay (capturing your native subagent/multi-model judging setup, shell, and test commands)—or proceed in generic standalone mode.
- **Fundamental Limit First (`KS-U1`, Zero Theory-Slop)**: Bounds headroom against fundamental limits (Little's Law/Kingman `p99`, Belady MIN, Shannon-Hartley, CRLB, Bode/Nyquist, $\Omega(n\log n)$, Johnson-Nyquist thermal floor). If headroom is `< 20%` or a plain bugfix/index/tuning meets SLA, it exits immediately with **`DROP (KS-U1)`**.
- **7 Equal Domain Lenses**: Treats **(A)** Software/Distributed/Networking, **(B)** Optimization/Algorithms/OR, **(C)** Signal/InfoTheory/Comms, **(D)** Control/Dynamical Systems, **(E)** Physics/EM/Semiconductor Devices, **(F)** Statistics/Numerics/Inference, and **(G)** AI/ML/RL/LLM Systems equally.
- **Mode Split (`apply` vs `invent`)**:
  - `apply` *(default)*: Adopts peer-reviewed SOTA theory to break production ceilings, gated by multi-seed 95% CI, Wilcoxon `p < 0.05`, invariants, and **Complexity-Adjusted ROI**.
  - `invent`: Explores novel formulations or cross-domain isomorphisms, adding `KS-U5` (prior-art DOI/arXiv/patent audit + disguised variable-change $v=f(u)$ and rank/DOF ceiling judging).
- **Harness-Agnostic 3-Tier Judging Independence (Stage 3)**: Cross-family isolated session (`Tier 1`) -> same-family fresh read-only subagent (`Tier 2`) -> single-session fallback (`Tier 3`, stamped with an explicit reduced-independence badge).
- **4 Zero-Dependency Python Engines**: Deterministic CLI enforcement across 22+ `KS-*` gates; agents cannot argue around a non-zero `REJECT` exit code in prose.
- **Selective-Read Token Discipline**: Lists headings in `references/` to read only the single relevant domain subsection (~1.5K tokens instead of ~26K).

## First-Run Harness Adaptation

On the first run of `/theory-forge`, it asks one quick question before Stage 0:

1. **`[1] Optimize for my harness now`**: Uses your own active model to inspect your environment in read-only mode (agent platform, shell, existing repo docs, native subagent / cross-family model judging capabilities, test/benchmark tools, preferred language), shows a preview, and writes a local gitignored **`harness-profile.md`** inside the skill folder.
2. **`[2] Use generic standalone mode`**: Writes a minimal `mode: standalone` profile so future runs never prompt again.

- Upstream `SKILL.md`, `references/`, and `scripts/` remain untouched, keeping `git pull` conflict-free and `verify_manifest.py --verify` passing.
- Run `/theory-forge --setup` anytime to refresh your local harness profile.

## Six-Stage Falsification-First Pipeline

```mermaid
flowchart LR
    S0["Stage 0: Canonical Reduction & Limit Gap"] -->|"Headroom <20% / Simple Fix"| DR["DROP (KS-U1)"]
    S0 -->|"Headroom >=20%"| S1["Stage 1: Literature Grounding & locked_spec"]
    S1 --> S2["Stage 2: Sandbox Probe (probe_gate + check_invariants)"]
    S2 -->|"REJECT"| R1{"Max-1 Refinement"}
    S2 -->|"PASS"| S3["Stage 3: 3-Tier Adversarial Judge (KS-U1..U5 & ROI)"]
    S3 -->|"Blocker"| R1
    R1 -->|"Fail Again"| KL["Permanent KILL → docs/research Archive"]
    S3 -->|"PASS"| S4["Stage 4: User Approval Card → Port & check_equivalence"]
    S4 --> S5["Stage 5: Institutional Memory Loop"]
```

## Bundled Python Falsification Engines

| Script | Verification Scope | Enforced Kill-Switch IDs |
|---|---|---|
| [`scripts/forge_workspace.py`](scripts/forge_workspace.py) | Scaffolds isolated lab (`experiments/tf_<YYYYMMDD>_<slug>/`), `locked_spec.md`, `probe_template.py`, `decision_card.md`, and harness-agnostic 2-Wave prompts | Production isolation, pre-registered spec lock & 3-tier independence badge |
| [`scripts/probe_gate.py`](scripts/probe_gate.py) | Multi-seed (`>=10`) paired Student-$t$/Bootstrap 95% CI, Wilcoxon signed-rank (`p < 0.05`), 2-pass `p50`/`p95`/`p99` latency + `tracemalloc` peak RAM, `float32`/`Q(m.n)` quantization, stress sweeps | `KS-SEEDS`, `KS-NUMERICS`, `KS-BASELINE-CI`, `KS-WILCOXON`, `KS-BUDGET-LATENCY`, `KS-BUDGET-P99`, `KS-BUDGET-MEM`, `KS-QUANT`, `KS-STRESS` |
| [`scripts/check_invariants.py`](scripts/check_invariants.py) | Central finite-difference gradients & Jacobians, bounds/fuzzing, monotonicity/Lyapunov decay, conservation laws, SI scaling homogeneity | `KS-INV-GRAD`, `KS-INV-JAC`, `KS-INV-FUZZ`, `KS-INV-BOUNDS`, `KS-INV-MONO`, `KS-INV-CONSERVE`, `KS-INV-SCALE` |
| [`scripts/check_equivalence.py`](scripts/check_equivalence.py) | Reference (`golden.jsonl`) vs target binary/service (`C`/`Rust`/`C++`/`Go`/`TS`/`ROS 2`) max abs/rel error, RMSE, `Q`-format LSB error, latency ratio | `KS-EQ-NAN`, `KS-EQ-MISSING`, `KS-EQ-ABS`, `KS-EQ-REL`, `KS-EQ-LSB`, `KS-EQ-LATENCY` |

## Installation

Clone into your agent's skills directory—zero environment variables or external orchestrators required.

### Claude Code

```bash
git clone https://github.com/BlackBuddle/theory-forge.git ~/.claude/skills/theory-forge
```

### Codex

```bash
git clone https://github.com/BlackBuddle/theory-forge.git ~/.codex/skills/theory-forge
```

### Antigravity

```bash
git clone https://github.com/BlackBuddle/theory-forge.git ~/.gemini/config/skills/theory-forge
```

### Other Agents (Cursor · Gemini CLI · Custom Harnesses)

Clone into your project or global skills folder and register [`SKILL.md`](SKILL.md).

## Requirements

| Component | Requirement |
|---|---|
| Skill & 4 falsification engines | Python 3.11+ (standard library only, `0` third-party packages) |
| Stage 3 adversarial judging (`Tier 1–3`) | Runs standalone in a single session; isolated subagents / a second model family unlock `Tier 1–2` |

## Quick Start

### 1. Run Built-In Self-Tests on All 4 Engines

```bash
python scripts/forge_workspace.py --self-test
python scripts/probe_gate.py --self-test
python scripts/check_invariants.py --self-test
python scripts/check_equivalence.py --self-test
```

### 2. Scaffold an Isolated Experiment Lab

```bash
python scripts/forge_workspace.py init \
  --project-dir /path/to/project \
  --slug queue-p99 \
  --mode apply \
  --goal "Reduce bursty tail p99 latency within 2 MB peak RAM"
```

### 3. Agent Invocation Examples

```text
/theory-forge apply Analyze p99 latency and convergence ceiling of the path planner loop
/theory-forge invent Explore noise-resilient modulation schemes for 2-wire packet communication
/theory-forge --setup   # Re-run local harness adaptation (harness-profile.md)
```

## Repository Structure

| Path | Purpose |
|---|---|
| [`assets/icon.svg`](assets/icon.svg) | Repository vector icon (`128×128`) |
| [`SKILL.md`](SKILL.md) | First-run harness adaptation, 6-stage pipeline, `apply`/`invent` contract, 3-tier judging ladder |
| [`scripts/`](scripts/) | 4 zero-dependency Python 3 stdlib falsification engines |
| [`references/canonical-reduction.md`](references/canonical-reduction.md) | Canonical form $(x, u, y, w, \mathcal{C}, J)$ extraction & 7-domain limit tables |
| [`references/falsification-protocol.md`](references/falsification-protocol.md) | `KS-U1`..`KS-U5` + 22 script kill-switches, Complexity-Adjusted ROI rubric, domain add-ons |
| [`references/kill-switches.md`](references/kill-switches.md) | Quick Kill-Switch index |
| [`references/wave-prompts.md`](references/wave-prompts.md) | Harness-agnostic 3-tier judging protocol & 4 role prompt templates |
| [`references/target-porting.md`](references/target-porting.md) | MCU C `Q`-format, Rust `no_std`/SIMD, ROS 2 RT, JVM/Go/Node/Python porting & Safe Baseline Fallback |
| [`README.md`](README.md) | Korean documentation |
| [`README.en.md`](README.en.md) | English documentation |
| [`verify_manifest.py`](verify_manifest.py) | SHA-256 manifest generator (`--write`) and verifier (`--verify`) (auto-skips local `harness-profile.md`) |
| [`MANIFEST.sha256`](MANIFEST.sha256) | Full-repository SHA-256 code-fingerprint manifest |
| [`LICENSE`](LICENSE) | GNU Affero General Public License v3.0 (`AGPL-3.0-or-later`) |

## Code Fingerprint and Integrity

Every distributed file carries `SPDX-License-Identifier: AGPL-3.0-or-later` and is checksummed in `MANIFEST.sha256`. Cross-platform line endings are pinned via `.gitattributes` (`* text=auto eol=lf`), and local `harness-profile.md` overlays are excluded automatically.

```bash
python verify_manifest.py --verify
```

Expected output: `MANIFEST_OK repo=BlackBuddle/theory-forge files=...` with exit code `0`.

## Related Standalone Skill (Optional)

- **[ethos-forge](https://github.com/BlackBuddle/ethos-forge)**: Standalone non-dogmatic decomposition philosophy, counterfactual A/B, and hard `Slop Gate` architecture framing skill.

## Sponsor and License

- **Sponsor**: If this skill helps your workflow, you can support ongoing development via [GitHub Sponsors](https://github.com/sponsors/BlackBuddle).
- **License**: Copyright (c) 2026 BlackBuddle. Licensed under **GNU AGPL-3.0-or-later** ([LICENSE](LICENSE)). If you distribute a modified version or provide it as a network service, you must release the full source under the same license and preserve copyright and SPDX notices.

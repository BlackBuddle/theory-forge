<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->

<div align="center">

<img src="assets/icon.svg" width="120" height="120" alt="theory-forge 아이콘">

<h1>theory-forge</h1>

<p>목적 기반 제1원리 이론 탐색 · 다중 시드 반증 · 검증 포팅을 자동화하는 Claude Code · Codex · Antigravity 스킬 및 Python 검증 엔진</p>

<p>
<a href="#한눈에-보기">한눈에 보기</a> ·
<a href="#6단계-반증-우선-파이프라인">파이프라인</a> ·
<a href="#번들-python-반증-엔진-4종">반증 엔진 4종</a> ·
<a href="#설치">설치</a> ·
<a href="#빠른-시작">빠른 시작</a> ·
<a href="#코드-지문-및-무결성-검증">코드 지문</a>
</p>

<p>한국어 · <a href="#english">English</a></p>

<p>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-AGPL--3.0-684299" alt="License: AGPL-3.0"></a>
<a href="SKILL.md"><img src="https://img.shields.io/badge/version-2.0.0-684299" alt="Version 2.0.0"></a>
<a href="#한눈에-보기"><img src="https://img.shields.io/badge/always--on-0%20B-684299" alt="0 B always-on"></a>
<a href="#요구-사항"><img src="https://img.shields.io/badge/python-3.11%2B%20stdlib-684299" alt="Python 3.11+ stdlib"></a>
<a href="#설치"><img src="https://img.shields.io/badge/Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-skill-684299" alt="Claude Code, Codex, Antigravity skill"></a>
<a href="MANIFEST.sha256"><img src="https://img.shields.io/badge/integrity-SHA--256-684299" alt="SHA-256 Manifest"></a>
<a href="https://www.threads.com/@kimkyuho_98"><img src="https://img.shields.io/badge/follow-%40kimkyuho__98-000000?logo=threads&amp;logoColor=white" alt="Threads @kimkyuho_98"></a>
<a href="https://github.com/sponsors/BlackBuddle"><img src="https://img.shields.io/badge/sponsor-BlackBuddle-684299?logo=githubsponsors&amp;logoColor=white" alt="GitHub Sponsors"></a>
</p>

</div>

`/theory-forge` v2.0은 소프트웨어·분산 시스템·최적화·신호·제어·물리·전자기·반도체 소자·AI/ML 코드의 구조적 병목을 **정준 문제 형식 $(x, u, y, w, \mathcal{C}, J)$**과 **이론적 한계 간극(Fundamental Limit Gap)**으로 환원한 뒤, Python 표준 라이브러리 반증 엔진 4종(`E2`)과 이종 모델 심판을 통과한 해법만 프로덕션 코드로 승격합니다. `disable-model-invocation: true`로 상시 컨텍스트 **`0 B`**를 유지합니다.

> 병목 분석과 이론 검증에 도움이 된다면 우측 상단 **Star**를 남겨 주시면 큰 힘이 됩니다.

## 한눈에 보기

- **목적·이론적 한계 우선 (`KS-U1`, Theory-Slop 차단)**: Little's Law/Kingman `p99`, Belady MIN, Shannon-Hartley, CRLB, Bode/Nyquist, $\Omega(n\log n)$, Johnson-Nyquist 열잡음 바닥 등 근본 한계 대비 개선 여력이 `< 20%`이거나 단순 버그 수정·인덱스·튜닝으로 해결 가능하면 Stage 0에서 즉시 **`DROP (KS-U1)`** 합니다.
- **도메인 중립 7대 학문 렌즈**: `(A)` 소프트웨어·분산·네트워킹, `(B)` 최적화·알고리즘·OR, `(C)` 신호·정보이론·통신, `(D)` 제어·동역학, `(E)` 물리·전자기·반도체 소자, `(F)` 통계·수치해석·확률추론, `(G)` AI/ML/RL/LLM 시스템을 동등하게 다룹니다.
- **`apply` / `invent` 이원화**:
  - `apply` *(기본)*: 피어리뷰 SOTA 이론을 도입해 실무 병목을 돌파합니다(다중 시드 CI + Wilcoxon `p < 0.05` + 불변식 + **복잡도 대비 ROI** 검증).
  - `invent`: 신규 수식·교차 도메인 동형 사상을 탐색하며 `KS-U5`(DOI/arXiv/특허 선행연구 감사 및 위장 변수치환 $v=f(u)$·랭크 상한 심판)를 추가 강제합니다.
- **외부 의존성 0개 반증 엔진 4종**: `scripts/*.py`가 22종 이상의 기계적 Kill-Switch(`KS-*`)를 결정론적으로 실행하며, 불합격(`REJECT`) 결과를 산문으로 우회하는 것을 금지합니다.
- **선택적 읽기(Selective-Read) 토큰 절감**: 약 `26K` 토큰의 `references/` 전체를 읽지 않고 `rg -n "^## |^### "`로 해당 도메인 절(~1.5K 토큰)만 슬라이스 열람합니다.

## 6단계 반증 우선 파이프라인

```mermaid
flowchart LR
    S0["Stage 0: 정준 환원·한계 간극"] -->|"여력 <20% / 단순수정"| DR["DROP (KS-U1)"]
    S0 -->|"여력 >=20%"| S1["Stage 1: 문헌 검증·locked_spec 고정"]
    S1 --> S2["Stage 2: 샌드박스 프로브 (probe_gate + check_invariants)"]
    S2 -->|"REJECT"| R1{"Max-1 Refinement"}
    S2 -->|"PASS"| S3["Stage 3: 이종 적대적 심판 (KS-U1..U5 · ROI)"]
    S3 -->|"Blocker"| R1
    R1 -->|"재실패"| KL["Permanent KILL → 실패 아카이브"]
    S3 -->|"PASS"| S4["Stage 4: NEEDS_USER 결정 카드 → 포팅·check_equivalence (E2/E3)"]
    S4 --> S5["Stage 5: 성공·기각 지식 기록"]
```

## 번들 Python 반증 엔진 4종

| 스크립트 | 검증 범위 | 강제 Kill-Switch ID |
|---|---|---|
| [`scripts/forge_workspace.py`](scripts/forge_workspace.py) | 격리 실험실(`experiments/tf_<YYYYMMDD>_<slug>/`), `locked_spec.md`, `probe_template.py`, `decision_card.md`, 2-Wave 프롬프트 생성 | 프로덕션 무오염 · 스펙 사전 잠금 |
| [`scripts/probe_gate.py`](scripts/probe_gate.py) | 다중 시드(`>=10`) Paired Student-$t$/Bootstrap 95% CI, Wilcoxon signed-rank(`p < 0.05`), 2-pass `p50`/`p95`/`p99` 지연·`tracemalloc` 피크 RAM, `float32`/`Q(m.n)` 양자화, 섭동 스트레스 스윕 | `KS-SEEDS`, `KS-NUMERICS`, `KS-BASELINE-CI`, `KS-WILCOXON`, `KS-BUDGET-LATENCY`, `KS-BUDGET-P99`, `KS-BUDGET-MEM`, `KS-QUANT`, `KS-STRESS` |
| [`scripts/check_invariants.py`](scripts/check_invariants.py) | 중심 유한차분 그래디언트·야코비안, 경계·무작위 퍼징, 단조성/Lyapunov 감소, 보존 법칙, SI 차원 스케일링 | `KS-INV-GRAD`, `KS-INV-JAC`, `KS-INV-FUZZ`, `KS-INV-BOUNDS`, `KS-INV-MONO`, `KS-INV-CONSERVE`, `KS-INV-SCALE` |
| [`scripts/check_equivalence.py`](scripts/check_equivalence.py) | 참조 구현(`golden.jsonl`) 대 타겟 언어(`C`/`Rust`/`C++`/`TS`/`ROS 2` 등) 최대 절대·상대 오차, RMSE, `Q`-format LSB 오차, 지연 배율 검증 | `KS-EQ-NAN`, `KS-EQ-MISSING`, `KS-EQ-ABS`, `KS-EQ-REL`, `KS-EQ-LSB`, `KS-EQ-LATENCY` |

## 설치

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

### 선택 환경변수 및 자리표시자

- `SKILL.md`의 `<SKILL_DIR>`를 실제 설치 경로로 지정합니다.
- 2-Wave 멀티에이전트 실행 시 `AGY_SPAWN_TASK` 환경변수에 `spawn_task.py` 경로를 지정하면 `forge_workspace.py`가 실행 명령을 자동 채워 줍니다.

## 요구 사항

| 항목 | 필요 조건 |
|---|---|
| 스킬 및 반증 엔진 4종 | Python 3.11 이상 (표준 라이브러리만 사용, 외부 패키지 `0`개) |
| 선택 2-Wave 이종 심판 | `/dispatch` 및 `spawn_task.py` (`invent` 또는 고위험 `apply` 전용) |

## 빠른 시작

### 1. 번들 반증 엔진 4종 자체 검증 (`E2`)

```bash
python scripts/forge_workspace.py --self-test
python scripts/probe_gate.py --self-test
python scripts/check_invariants.py --self-test
python scripts/check_equivalence.py --self-test
```

### 2. 격리 실험 워크스페이스 초기화

```bash
python scripts/forge_workspace.py init \
  --project-dir /path/to/project \
  --slug queue-p99 \
  --mode apply \
  --goal "Reduce bursty tail p99 latency within 2 MB peak RAM"
```

### 3. 에이전트 호출 예시

```text
/theory-forge apply 경로 계획 루프의 p99 지연 및 수렴 속도 한계 분석
/theory-forge invent 저전력 2선식 패킷 통신의 잡음 내성 극대화 변조 구조 탐색
```

## 저장소 구조

| 경로 | 역할 |
|---|---|
| [`assets/icon.svg`](assets/icon.svg) | 저장소 벡터 아이콘 (`128×128`) |
| [`SKILL.md`](SKILL.md) | 6단계 파이프라인, `apply`/`invent` 규약, 선택적 읽기 토큰 규칙 |
| [`scripts/`](scripts/) | Python 3 stdlib 반증 엔진 4종 (`forge_workspace`, `probe_gate`, `check_invariants`, `check_equivalence`) |
| [`references/canonical-reduction.md`](references/canonical-reduction.md) | 정준 형식 $(x, u, y, w, \mathcal{C}, J)$ 추출법 및 7대 도메인 이론 한계표 |
| [`references/falsification-protocol.md`](references/falsification-protocol.md) | `KS-U1`..`KS-U5` + 22종 스크립트 Kill-Switch 매핑, 복잡도 대비 ROI 매트릭스, 도메인 애드온 |
| [`references/kill-switches.md`](references/kill-switches.md) | Kill-Switch 빠른 색인 |
| [`references/wave-prompts.md`](references/wave-prompts.md) | 2-Wave `spawn_task.py` 레시피 및 4종 역할(`bottleneck-profiler`, `theory-inventor`, `prior-art-killer`, `theory-judge`) 프롬프트 |
| [`references/target-porting.md`](references/target-porting.md) | MCU C `Q`-format, Rust `no_std`/SIMD, ROS 2 RT, JVM/Node/Python 포팅 및 Safe Baseline Fallback 가이드 |
| [`verify_manifest.py`](verify_manifest.py) | `MANIFEST.sha256` 생성(`--write`) 및 무결성 검증(`--verify`) 도구 |
| [`MANIFEST.sha256`](MANIFEST.sha256) | 전 파일 SHA-256 코드 지문 매니페스트 |
| [`LICENSE`](LICENSE) | GNU Affero General Public License v3.0 (`AGPL-3.0-or-later`) |

## 코드 지문 및 무결성 검증

모든 파일은 `SPDX-License-Identifier: AGPL-3.0-or-later` 헤더와 `MANIFEST.sha256` SHA-256 해시로 무결성을 보장하며, `.gitattributes`(`* text=auto eol=lf`)로 OS 간 줄바꿈 해시 변조를 방지합니다.

```bash
python verify_manifest.py --verify
```

정상 검증 시 `MANIFEST_OK repo=BlackBuddle/theory-forge files=...`와 함께 종료 코드 `0`을 반환합니다.

## 후원 및 라이선스

- **후원**: 이 스킬이 워크플로우에 도움이 된다면 [GitHub Sponsors](https://github.com/sponsors/BlackBuddle)로 후원을 남길 수 있습니다.
- **라이선스**: Copyright (c) 2026 BlackBuddle. 본 저장소는 **GNU AGPL-3.0-or-later** ([LICENSE](LICENSE))를 따릅니다. 수정본을 배포하거나 네트워크 서비스로 제공할 때는 전체 소스 코드를 동일 라이선스로 공개해야 하며, 원저작자 표시와 SPDX 헤더를 유지해야 합니다.

## English

`theory-forge` v2.0 is an on-demand (`0 B` always-on) first-principles theory discovery, executable falsification, and verified code-porting engine for Claude Code, Codex, and Antigravity.

- **Limit-gap first & 7 equal domains**: Reduces bottlenecks across Software/Distributed, Optimization, Signal/Comms, Control, Physics/EM/Devices, Statistics/Numerics, and AI/ML/RL into a Canonical Problem Form $(x, u, y, w, \mathcal{C}, J)$, immediately dropping problems with `< 20%` theoretical headroom or simple-fix causes (`KS-U1`).
- **4 zero-dependency Python 3.11+ falsification engines**: Enforces multi-seed paired Student-$t$/Bootstrap 95% CI, Wilcoxon signed-rank (`p < 0.05`), `p99`/RAM budgets, `float32`/`Q(m.n)` quantization, stress sweeps (`probe_gate.py`), numerical/physical invariants (`check_invariants.py`), cross-language golden equivalence (`check_equivalence.py`), and isolated 2-Wave cross-family judging (`forge_workspace.py`).
- **Integrity & license**: Every file carries `SPDX-License-Identifier: AGPL-3.0-or-later` and is verified via `python verify_manifest.py --verify` against `MANIFEST.sha256`. Licensed under GNU AGPL-3.0-or-later (Copyright (c) 2026 BlackBuddle).
- If this skill helps with bottleneck analysis and theory falsification, leaving a **Star** is much appreciated.

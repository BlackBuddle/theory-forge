<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->

<div align="center">

<img src="assets/icon.svg" width="120" height="120" alt="theory-forge 아이콘">

<h1>theory-forge</h1>

<p>목적 기반 제1원리 이론 탐색 · 다중 시드 반증 · 검증 포팅을 수행하는 독립형 AI 코딩 스킬 및 Python 검증 엔진 (Claude Code · Codex · Cursor · Antigravity · Gemini CLI)</p>

<p>
<a href="#한눈에-보기">한눈에 보기</a> ·
<a href="#최초-실행-시-내-하네스-자동-최적화">하네스 최적화</a> ·
<a href="#6단계-반증-우선-파이프라인">파이프라인</a> ·
<a href="#번들-python-반증-엔진-4종">반증 엔진 4종</a> ·
<a href="#설치">설치</a> ·
<a href="#코드-지문-및-무결성-검증">코드 지문</a>
</p>

<p><b>한국어</b> · <a href="README.en.md">English</a></p>

<p>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-AGPL--3.0-684299" alt="License: AGPL-3.0"></a>
<a href="SKILL.md"><img src="https://img.shields.io/badge/version-2.1.0-684299" alt="Version 2.1.0"></a>
<a href="#한눈에-보기"><img src="https://img.shields.io/badge/always--on-0%20B-684299" alt="0 B always-on"></a>
<a href="#요구-사항"><img src="https://img.shields.io/badge/python-3.11%2B%20stdlib-684299" alt="Python 3.11+ stdlib"></a>
<a href="#설치"><img src="https://img.shields.io/badge/standalone-harness--agnostic-684299" alt="Standalone harness-agnostic"></a>
<a href="MANIFEST.sha256"><img src="https://img.shields.io/badge/integrity-SHA--256-684299" alt="SHA-256 Manifest"></a>
<a href="https://www.threads.com/@kimkyuho_98"><img src="https://img.shields.io/badge/follow-%40kimkyuho__98-000000?logo=threads&amp;logoColor=white" alt="Threads @kimkyuho_98"></a>
<a href="https://github.com/sponsors/BlackBuddle"><img src="https://img.shields.io/badge/sponsor-BlackBuddle-684299?logo=githubsponsors&amp;logoColor=white" alt="GitHub Sponsors"></a>
</p>

</div>

`/theory-forge` v2.1은 소프트웨어·분산 시스템·최적화·신호·제어·물리·전자기·반도체 소자·AI/ML 코드의 구조적 병목을 **정준 문제 형식 $(x, u, y, w, \mathcal{C}, J)$**과 **이론적 한계 간극(Fundamental Limit Gap)**으로 환원한 뒤, Python 표준 라이브러리 반증 엔진 4종과 독립 적대적 심판을 통과한 해법만 프로덕션 코드로 승격하는 **완전 독립형(Zero-Dependency)** 스킬입니다. `disable-model-invocation: true`로 상시 컨텍스트 **`0 B`**를 유지합니다.

> [!TIP]
> 병목 분석과 이론 검증에 도움이 된다면 우측 상단 **⭐ Star**를 남겨 주시면 큰 힘이 됩니다.

## 한눈에 보기

- **외부 하네스 의존성 0개 (Drop-In Standalone)**: 별도 오케스트레이터·특정 모델 ID·개인 디렉터리 없이 `git clone` 직후 바로 동작하며, 프로젝트에 이미 있는 문서(`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `docs/`)를 자동 탐색합니다.
- **최초 실행 시 내 하네스 맞춤형 최적화(선택)**: 처음 호출할 때 현재 사용 중인 하네스와 모델로 로컬 오버레이(`harness-profile.md`, gitignored)를 만들어 서브에이전트·이종 모델 심판·테스트 환경을 본인 구조에 맞게 최적화할지 묻습니다.
- **목적·이론적 한계 우선 (`KS-U1`, Theory-Slop 차단)**: Little's Law/Kingman `p99`, Belady MIN, Shannon-Hartley, CRLB, Bode/Nyquist, $\Omega(n\log n)$, Johnson-Nyquist 열잡음 바닥 등 근본 한계 대비 개선 여력이 `< 20%`이거나 단순 버그 수정·인덱스·튜닝으로 해결 가능하면 Stage 0에서 즉시 **`DROP (KS-U1)`** 합니다.
- **도메인 중립 7대 학문 렌즈**: `(A)` 소프트웨어·분산·네트워킹, `(B)` 최적화·알고리즘·OR, `(C)` 신호·정보이론·통신, `(D)` 제어·동역학, `(E)` 물리·전자기·반도체 소자, `(F)` 통계·수치해석·확률추론, `(G)` AI/ML/RL/LLM 시스템을 동등하게 다룹니다.
- **`apply` / `invent` 이원화**:
  - `apply` *(기본)*: 피어리뷰 SOTA 이론을 도입해 실무 병목을 돌파합니다(다중 시드 CI + Wilcoxon `p < 0.05` + 불변식 + **복잡도 대비 ROI** 검증).
  - `invent`: 신규 수식·교차 도메인 동형 사상을 탐색하며 `KS-U5`(DOI/arXiv/특허 선행연구 감사 및 위장 변수치환 $v=f(u)$·랭크 상한 심판)를 추가 강제합니다.
- **하네스 중립 3단 독립 심판 계층 (Stage 3)**: 이종 모델 격리 세션(`Tier 1`) → 동일 패밀리 격리 서브에이전트(`Tier 2`) → 단일 세션 폴백(`Tier 3`, 강등 경고 표기 강제) 순으로 확증 편향을 차단합니다.
- **외부 패키지 0개 반증 엔진 4종**: `scripts/*.py`가 22종 이상의 기계적 Kill-Switch(`KS-*`)를 결정론적으로 실행하며, 불합격(`REJECT`) 결과를 산문으로 우회하는 것을 금지합니다.
- **선택적 읽기(Selective-Read) 토큰 절감**: 약 `26K` 토큰의 `references/` 전체를 읽지 않고 필요한 도메인 절(~1.5K 토큰)만 슬라이스 열람합니다.

## 최초 실행 시 내 하네스 자동 최적화

설치 후 `/theory-forge`를 처음 실행하면 Stage 0에 앞서 1회만 확인합니다.

1. **`[1] 내 하네스에 맞춰 최적화`**: 현재 실행 중인 사용자 본인의 모델이 작업 환경(에이전트 플랫폼, 셸, 기존 지침 문서, 네이티브 서브에이전트 또는 이종 모델 심판 수단, 테스트/벤치마크 도구, 선호 언어)을 읽기 전용으로 점검하고, 사용자 확인 후 스킬 폴더 내 **`harness-profile.md`**(gitignored)를 생성합니다.
2. **`[2] 범용 독립 모드로 사용`**: 최적화 없이 `mode: standalone`만 기록해 이후 재질문 없이 바로 실행합니다.

- 원본 `SKILL.md`·`references/`·`scripts/`는 수정하지 않으므로 `git pull` 충돌이 없고 `verify_manifest.py --verify` 무결성 검증도 그대로 통과합니다.
- 환경이 바뀌면 `/theory-forge --setup`으로 언제든 다시 최적화할 수 있습니다.

## 6단계 반증 우선 파이프라인

```mermaid
flowchart LR
    S0["Stage 0: 정준 환원·한계 간극"] -->|"여력 <20% / 단순수정"| DR["DROP (KS-U1)"]
    S0 -->|"여력 >=20%"| S1["Stage 1: 문헌 검증·locked_spec 고정"]
    S1 --> S2["Stage 2: 샌드박스 프로브 (probe_gate + check_invariants)"]
    S2 -->|"REJECT"| R1{"Max-1 Refinement"}
    S2 -->|"PASS"| S3["Stage 3: 3단 독립 적대적 심판 (KS-U1..U5 · ROI)"]
    S3 -->|"Blocker"| R1
    R1 -->|"재실패"| KL["Permanent KILL → docs/research 아카이브"]
    S3 -->|"PASS"| S4["Stage 4: 사용자 승인 결정 카드 → 포팅·check_equivalence"]
    S4 --> S5["Stage 5: 성공·기각 지식 기록"]
```

## 번들 Python 반증 엔진 4종

| 스크립트 | 검증 범위 | 강제 Kill-Switch ID |
|---|---|---|
| [`scripts/forge_workspace.py`](scripts/forge_workspace.py) | 격리 실험실(`experiments/tf_<YYYYMMDD>_<slug>/`), `locked_spec.md`, `probe_template.py`, `decision_card.md`, 하네스 중립 2-Wave 역할 프롬프트 생성 | 프로덕션 무오염 · 스펙 사전 잠금 · 3단 독립성 표기 |
| [`scripts/probe_gate.py`](scripts/probe_gate.py) | 다중 시드(`>=10`) Paired Student-$t$/Bootstrap 95% CI, Wilcoxon signed-rank(`p < 0.05`), 2-pass `p50`/`p95`/`p99` 지연·`tracemalloc` 피크 RAM, `float32`/`Q(m.n)` 양자화, 섭동 스트레스 스윕 | `KS-SEEDS`, `KS-NUMERICS`, `KS-BASELINE-CI`, `KS-WILCOXON`, `KS-BUDGET-LATENCY`, `KS-BUDGET-P99`, `KS-BUDGET-MEM`, `KS-QUANT`, `KS-STRESS` |
| [`scripts/check_invariants.py`](scripts/check_invariants.py) | 중심 유한차분 그래디언트·야코비안, 경계·무작위 퍼징, 단조성/Lyapunov 감소, 보존 법칙, SI 차원 스케일링 | `KS-INV-GRAD`, `KS-INV-JAC`, `KS-INV-FUZZ`, `KS-INV-BOUNDS`, `KS-INV-MONO`, `KS-INV-CONSERVE`, `KS-INV-SCALE` |
| [`scripts/check_equivalence.py`](scripts/check_equivalence.py) | 참조 구현(`golden.jsonl`) 대 타겟 언어(`C`/`Rust`/`C++`/`Go`/`TS`/`ROS 2` 등) 최대 절대·상대 오차, RMSE, `Q`-format LSB 오차, 지연 배율 검증 | `KS-EQ-NAN`, `KS-EQ-MISSING`, `KS-EQ-ABS`, `KS-EQ-REL`, `KS-EQ-LSB`, `KS-EQ-LATENCY` |

## 설치

어느 AI 코딩 에이전트에서나 아래처럼 클론하면 환경변수나 외부 도구 설정 없이 바로 동작합니다.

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

### 기타 에이전트 (Cursor · Gemini CLI 등)

저장소를 프로젝트 또는 전역 스킬 폴더에 클론한 뒤 [`SKILL.md`](SKILL.md)를 스킬/규칙으로 등록합니다.

## 요구 사항

| 항목 | 필요 조건 |
|---|---|
| 스킬 및 반증 엔진 4종 | Python 3.11 이상 (표준 라이브러리만 사용, 외부 패키지 `0`개) |
| Stage 3 적대적 심판 (`Tier 1~3`) | 단독 세션에서도 동작; 사용 중인 하네스의 격리 서브에이전트·이종 모델이 있으면 `Tier 1/2` 권장 |

## 빠른 시작

### 1. 번들 반증 엔진 4종 자체 검증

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
/theory-forge --setup   # 로컬 하네스 최적화 프로필(harness-profile.md) 재설정
```

## 저장소 구조

| 경로 | 역할 |
|---|---|
| [`assets/icon.svg`](assets/icon.svg) | 저장소 벡터 아이콘 (`128×128`) |
| [`SKILL.md`](SKILL.md) | 최초 실행 하네스 최적화 온보딩, 6단계 파이프라인, `apply`/`invent` 규약, 3단 독립성 계층 |
| [`scripts/`](scripts/) | Python 3 stdlib 반증 엔진 4종 (`forge_workspace`, `probe_gate`, `check_invariants`, `check_equivalence`) |
| [`references/canonical-reduction.md`](references/canonical-reduction.md) | 정준 형식 $(x, u, y, w, \mathcal{C}, J)$ 추출법 및 7대 도메인 이론 한계표 |
| [`references/falsification-protocol.md`](references/falsification-protocol.md) | `KS-U1`..`KS-U5` + 22종 스크립트 Kill-Switch 매핑, 복잡도 대비 ROI 매트릭스, 도메인 애드온 |
| [`references/kill-switches.md`](references/kill-switches.md) | Kill-Switch 빠른 색인 |
| [`references/wave-prompts.md`](references/wave-prompts.md) | 하네스 중립 3단 독립성 계층 및 4종 역할(`bottleneck-profiler`, `theory-inventor`, `prior-art-killer`, `theory-judge`) 프롬프트 |
| [`references/target-porting.md`](references/target-porting.md) | MCU C `Q`-format, Rust `no_std`/SIMD, ROS 2 RT, JVM/Go/Node/Python 포팅 및 Safe Baseline Fallback 가이드 |
| [`README.md`](README.md) | 한국어 문서 |
| [`README.en.md`](README.en.md) | 영문 문서 (English documentation) |
| [`verify_manifest.py`](verify_manifest.py) | `MANIFEST.sha256` 생성(`--write`) 및 무결성 검증(`--verify`) 도구 (`harness-profile.md` 자동 제외) |
| [`MANIFEST.sha256`](MANIFEST.sha256) | 전 파일 SHA-256 코드 지문 매니페스트 |
| [`LICENSE`](LICENSE) | GNU Affero General Public License v3.0 (`AGPL-3.0-or-later`) |

## 코드 지문 및 무결성 검증

모든 배포 파일은 `SPDX-License-Identifier: AGPL-3.0-or-later` 헤더와 `MANIFEST.sha256` SHA-256 해시로 무결성을 보장하며, `.gitattributes`(`* text=auto eol=lf`)로 OS 간 줄바꿈 해시 변조를 방지합니다. 사용자별 `harness-profile.md`는 로컬 전용 오버레이로 자동 제외됩니다.

```bash
python verify_manifest.py --verify
```

정상 검증 시 `MANIFEST_OK repo=BlackBuddle/theory-forge files=...`와 함께 종료 코드 `0`을 반환합니다.

## 관련 독립 스킬 (선택)

- **[ethos-forge](https://github.com/BlackBuddle/ethos-forge)**: 프로젝트 모듈 분해 철학, 반사실 A/B 비교, 하드 `Slop Gate` 기반 아키텍처 계약 수립을 독립적으로 수행할 때 활용할 수 있습니다.

## 후원 및 라이선스

- **후원**: 이 스킬이 워크플로우에 도움이 된다면 [GitHub Sponsors](https://github.com/sponsors/BlackBuddle)로 후원을 남길 수 있습니다.
- **라이선스**: Copyright (c) 2026 BlackBuddle. 본 저장소는 **GNU AGPL-3.0-or-later** ([LICENSE](LICENSE))를 따릅니다. 수정본을 배포하거나 네트워크 서비스로 제공할 때는 전체 소스 코드를 동일 라이선스로 공개해야 하며, 원저작자 표시와 SPDX 헤더를 유지해야 합니다.

<!-- SPDX-License-Identifier: AGPL-3.0-or-later | Copyright (c) 2026 BlackBuddle -->

# `/theory-forge` v2.0 — 목적 기반 제1원리 이론 탐색·반증 및 검증 포팅 엔진

임의의 소프트웨어, 분산 시스템, 최적화, 신호·통신, 제어, 물리·전자기·반도체 소자, 통계·AI/ML 코드베이스의 구조적 병목을 **정준 문제 형식(Canonical Problem Form)**과 **이론적 한계 간극(Fundamental Limit Gap)**으로 환원한 뒤, 실행 가능한 Python 반증 엔진(`E2`)과 이종 모델 적대적 심판(`Opus 5.5 High`)을 통과한 승자만 프로덕션 코드로 포팅하는 온디맨드(`disable-model-invocation: true`, 상시 컨텍스트 `0 B`) 스킬 및 검증 도구 모음입니다.

## 핵심 설계 원칙

1. **목적·이론적 한계 우선 (`KS-U1`, Theory-Slop 금지)**: 단순히 고급 수식을 끼워 넣지 않습니다. Little's Law/Kingman `p99`, Belady MIN, Shannon-Hartley, CRLB, Bode/Nyquist, $\Omega(n\log n)$, Johnson-Nyquist 열잡음 바닥 등 이론적 한계 대비 개선 여력이 `20%` 미만이거나 단순 버그 수정·인덱스·튜닝으로 해결 가능하면 Stage 0에서 즉시 **`DROP (KS-U1)`** 합니다.
2. **도메인 중립 7대 학문 렌즈**: `(A)` 소프트웨어·분산·네트워킹, `(B)` 최적화·알고리즘·OR, `(C)` 신호·정보이론·통신, `(D)` 제어·동역학, `(E)` 물리·전자기·반도체 소자, `(F)` 통계·수치해석·확률추론, `(G)` AI/ML/RL/LLM 시스템을 동등하게 다룹니다.
3. **모드 분리 (`apply` vs `invent`)**:
   - `apply` *(기본)*: 검증된 현대 SOTA 이론을 도입해 실무 병목을 돌파합니다(다중 시드 CI + Wilcoxon `p < 0.05` + 불변식 + **복잡도 대비 ROI** 검증).
   - `invent`: 신규 수식·교차 도메인 동형 사상을 탐색하며, `KS-U5`(선행연구·DOI·특허 감사 및 위장 변수치환 $v=f(u)$·랭크/자유도 상한 심판)를 추가 강제합니다.
4. **기계적 반증 게이트 (`scripts/*.py`, 외부 의존성 0개)**: Python 3 표준 라이브러리만으로 통계 게이트(`KS-SEEDS`, `KS-BASELINE-CI`, `KS-WILCOXON`, `KS-BUDGET-*`, `KS-QUANT`, `KS-STRESS`), 수치·물리 불변식(`KS-INV-*`), 타겟 언어 등가성(`KS-EQ-*`)을 결정론적으로 판정합니다.

## 6단계 반증 우선 파이프라인

```mermaid
flowchart LR
    S0["Stage 0: 정준 환원·한계 간극"] -->|"여력 <20% / 단순수정"| DR["DROP (KS-U1)"]
    S0 -->|"여력 >=20%"| S1["Stage 1: 문헌 검증·locked_spec 고정"]
    S1 --> S2["Stage 2: 샌드박스 프로브 (probe_gate + check_invariants)"]
    S2 -->|"REJECT"| R1{"Max-1 Refinement"}
    S2 -->|"PASS"| S3["Stage 3: 이종 적대적 심판 (KS-U1..U5 · ROI)"]
    S3 -->|"Blocker"| R1
    R1 -->|"재실패"| KL["Permanent KILL → 실패 기록"]
    S3 -->|"PASS"| S4["Stage 4: NEEDS_USER 결정 카드 → 포팅·check_equivalence (E2/E3)"]
    S4 --> S5["Stage 5: 성공·기각 지식 아카이브"]
```

## 저장소 구조

| 경로 | 역할 |
|---|---|
| `SKILL.md` | `/theory-forge` 6단계 파이프라인, `apply`/`invent` 계약, 선택적 읽기 토큰 규칙 |
| `scripts/forge_workspace.py` | 격리 실험실(`experiments/tf_<YYYYMMDD>_<slug>/`) 및 2-Wave 멀티에이전트 프롬프트 스캐폴더 |
| `scripts/probe_gate.py` | 다중 시드 Paired Student-$t$/Bootstrap 95% CI, Wilcoxon signed-rank, `p50`/`p95`/`p99` 지연·`tracemalloc` 피크 RAM, `float32`/고정소수점 `Q(m.n)` 양자화, 스트레스 스윕 게이트 |
| `scripts/check_invariants.py` | 유한차분 그래디언트·야코비안, 경계·퍼징, 단조성, 보존 법칙, SI 차원 스케일링 불변식 검증기 |
| `scripts/check_equivalence.py` | 참조 구현(`golden.jsonl`) 대 타겟 언어(`C`/`Rust`/`C++`/`TS`/`ROS 2` 등) 수치·`Q`-format LSB·지연 등가성 검증기 |
| `references/canonical-reduction.md` | 정준 형식 $(x, u, y, w, \mathcal{C}, J)$ 추출법 및 7대 도메인 이론 한계표 |
| `references/falsification-protocol.md` | `KS-U1`..`KS-U5` + 22종 스크립트 Kill-Switch 매핑, 복잡도 대비 ROI 매트릭스, 도메인별 애드온 |
| `references/kill-switches.md` | Kill-Switch 빠른 색인 |
| `references/wave-prompts.md` | 2-Wave `spawn_task.py` 오케스트레이션 및 4종 역할(`bottleneck-profiler`, `theory-inventor`, `prior-art-killer`, `theory-judge`) 프롬프트 템플릿 |
| `references/target-porting.md` | MCU C `Q`-format, Rust `no_std`/SIMD, ROS 2 RT, JVM/Node/Python 포팅 및 Safe Baseline Fallback 서킷브레이커 가이드 |
| `verify_manifest.py` | `MANIFEST.sha256` 생성(`--write`) 및 무결성 검증(`--verify`) 스크립트 |
| `MANIFEST.sha256` | 전 파일 SHA-256 코드 지문 매니페스트 |
| `LICENSE` | GNU Affero General Public License v3.0 (`AGPL-3.0-or-later`) |

## 설치 및 빠른 실행

- **요구 사항**: Python 3.11+ (표준 라이브러리만 사용, 외부 패키지 0개)
- **설치**: 사용 중인 에이전트의 스킬 폴더(예: `<AGENT_SKILLS_DIR>/theory-forge/`)에 클론한 뒤 `SKILL.md`의 `<SKILL_DIR>`를 지정합니다.
- **2-Wave 멀티에이전트 연동(선택)**: `AGY_SPAWN_TASK` 환경변수에 `spawn_task.py` 경로를 설정하면 `forge_workspace.py`가 실행 명령을 자동 채워 줍니다.

### CLI 자체 검증 및 실행 예시

```bash
# 1. 번들 Python 반증 엔진 4종 자체 테스트
python scripts/forge_workspace.py --self-test
python scripts/probe_gate.py --self-test
python scripts/check_invariants.py --self-test
python scripts/check_equivalence.py --self-test

# 2. 새 실험 워크스페이스 초기화
python scripts/forge_workspace.py init --project-dir /path/to/project --slug queue-p99 --mode apply --goal "Reduce tail p99 under bursty load"
```

### 에이전트 호출 예시

```text
/theory-forge apply 경로 계획 루프의 p99 지연 및 수렴 속도 한계 분석
/theory-forge invent 저전력 2선식 패킷 통신의 잡음 내성 극대화 변조 구조 탐색
```

## 코드 지문 및 무결성 검증

모든 소스·문서 파일에 `SPDX-License-Identifier: AGPL-3.0-or-later` 헤더와 `MANIFEST.sha256` 해시 지문이 포함되어 있습니다.

```bash
python verify_manifest.py --verify
```

정상 시 `MANIFEST_OK repo=BlackBuddle/theory-forge files=...`를 출력하며 종료 코드 `0`을 반환합니다.

## 라이선스

Copyright (c) 2026 BlackBuddle.  
본 저장소는 **`AGPL-3.0-or-later`** ([LICENSE](LICENSE)) 라이선스를 따릅니다. 수정본 배포 또는 네트워크 서비스 제공 시 전체 소스 코드를 동일 `AGPL-3.0-or-later` 라이선스로 공개해야 하며, 원저작자 표시와 SPDX 헤더를 유지해야 합니다.

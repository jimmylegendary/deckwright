<div align="center">

<img src="./assets/hero-banner.svg" alt="deckwright — 인터랙티브 무오버플로 1920x1080 기술 프레젠테이션 컴파일러 및 에이전트 스킬" width="100%"/>

<br/>

<!-- 언어 선택 배너 (Language Switcher Banner) -->
<p align="center">
  <a href="./README.md"><img src="https://img.shields.io/badge/Language-English_(Default)-1E293B?style=for-the-badge" alt="English (Default)"/></a>
  <a href="./README.ko.md"><img src="https://img.shields.io/badge/%EC%96%B8%EC%96%B4-%ED%95%9C%EA%B5%AD%EC%96%B4_(Korean)-0284C7?style=for-the-badge" alt="한국어 (Korean)"/></a>
</p>

<!-- 검증 및 런타임 상태 배지 -->
<p align="center">
  <a href="https://github.com/jimmylegendary/deckwright/actions/workflows/ci.yml"><img src="https://github.com/jimmylegendary/deckwright/actions/workflows/ci.yml/badge.svg" alt="3-Gate QA & Public Hygiene"/></a>
  <a href="./skills/deckwright/SKILL.md"><img src="https://img.shields.io/badge/Agent_Skill-SKILL.md-38BDF8" alt="Agent Skill SKILL.md"/></a>
  <a href="./skills/deckwright/deckwright_lib/browser_qa.js"><img src="https://img.shields.io/badge/Browser_QA-0px_SVG_Overflow-10B981" alt="Browser QA 0px SVG Overflow"/></a>
  <a href="./tests/test_public_hygiene.py"><img src="https://img.shields.io/badge/Offline_Bundle-0_External_CDN-6366F1" alt="Offline Bundle 0 External CDN"/></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+"/>
  <img src="https://img.shields.io/badge/Node.js-20%2B-339933?logo=nodedotjs&logoColor=white" alt="Node.js 20+"/>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-F59E0B" alt="MIT License"/></a>
</p>

<p align="center">
  <a href="#-실제-빌드-예제--스크린샷-갤러리">예제 갤러리</a> &bull;
  <a href="#-왜-deckwright인가">왜 deckwright인가?</a> &bull;
  <a href="#-시스템-아키텍처">아키텍처</a> &bull;
  <a href="#-6종-인터랙티브-위젯--양방향-발표자-모드">위젯 &amp; 발표자 모드</a> &bull;
  <a href="#-결정론적-3단-qa-게이트">3단 QA 게이트</a> &bull;
  <a href="#-빠른-시작--에이전트-스킬-설치">빠른 시작</a> &bull;
  <a href="#-cli-레퍼런스">CLI 레퍼런스</a>
</p>

</div>

---

**`deckwright`** 는 **기술 세미나, 시스템 아키텍처 심층 리뷰, 프로토콜 분석, 논문 디펜스 및 엔지니어링 브리핑**을 위해 설계된 **AI 에이전트 스킬이자 결정론적 오프라인 HTML 슬라이드 컴파일러**입니다.

글자만 가득한 단조로운 불릿 슬라이드나 상자 밖으로 텍스트가 삐져나가고 외부 CDN이 끊기는 일회성 HTML 생성 방식 대신, `deckwright`는 모듈형 챕터 소스(`src/slides/ch*.html`), 단일 소스 테마 반응형 벡터 다이어그램(`src/diagrams/*.svg`), 선언형 벤치마크 데이터(`data/*.js`)를 **외부 의존성 0건의 완전 오프라인 단일 번들**로 컴파일하고, 헤드리스 Chrome DOM 및 SVG `<text>` 바운딩 박스 실측을 포함한 **3단 자동 품질 게이트**로 검증합니다.

> [!TIP]
> **Claude Code, Codex, Gemini CLI, Cursor 등 AI 코딩 에이전트에서 바로 쓰려면?** 에이전트에 [`skills/deckwright/SKILL.md`](./skills/deckwright/SKILL.md)를 읽히거나 `npx skills add jimmylegendary/deckwright`로 설치하세요. 생성된 모든 슬라이드 폴더에는 독립 실행 가능한 `tools/` 검증 스크립트와 오프라인 `assets/` 런타임이 함께 내장됩니다.

---

## 🖼 실제 빌드 예제 & 스크린샷 갤러리

[`examples/`](./examples) 아래의 공개 예제 3종은 모두 `deckwright`로 컴파일되었으며, 3단 자동 QA 게이트에서 **DOM 및 SVG 오버플로 `0 px`** 를 통과했고 `T` 키 하나로 5종 WCAG-AA 고대비 테마를 즉시 순환할 수 있습니다.

### 1. PostgreSQL 17 MVCC, Heap Tuples & ARIES WAL 복구 심층 분석 (`engineering-whiteprint` 테마)
소스: [`examples/postgres-mvcc-storage/`](./examples/postgres-mvcc-storage) — PostgreSQL 17 Heap+HOT+TidStore, MySQL 8.4 InnoDB Undo 로그, RocksDB LSM-Tree, SQLite WAL을 스냅숏 동시성, 쓰기 증폭(Write Amplification), 크래시 복구 관점에서 비교합니다.

<p align="center">
  <img src="./assets/examples/postgres-whiteprint-grid.png" alt="PostgreSQL 17 MVCC & ARIES WAL 2x2 컨택트 시트 (engineering-whiteprint 테마)" width="100%"/>
</p>
<p align="center">
  <img src="./assets/examples/postgres-archmap-s04.png" alt="클릭형 SVG 아키텍처 맵 — PostgreSQL 17 스토리지 서브시스템" width="100%"/>
</p>

---

### 2. HTTP/3 & QUIC 전송 프로토콜 아키텍처 (`tokyo-night` 테마)
소스: [`examples/http3-quic-transport/`](./examples/http3-quic-transport) — IETF RFC 9000 / RFC 9114 / RFC 9204 기반 스트림 독립 손실 격리, 1-RTT/0-RTT TLS 1.3 핸드셰이크, Connection ID 모바일 로밍, QPACK 헤더 압축 및 Linux `UDP_SEGMENT`(GSO) + eBPF CPU 최적화를 다룹니다.

<p align="center">
  <img src="./assets/examples/http3-quic-tokyonight-grid.png" alt="HTTP/3 & QUIC 2x2 컨택트 시트 (tokyo-night 테마)" width="100%"/>
</p>
<p align="center">
  <img src="./assets/examples/http3-quic-matrix-s03.png" alt="3-Lens 전송 스택 비교 매트릭스 및 실시간 SVG 막대 인스펙터" width="100%"/>
</p>

---

### 3. WebAssembly 컴포넌트 모델 & WASI 0.2 샌드박싱 (`blueprint` 테마)
소스: [`examples/webassembly-sandbox-runtime/`](./examples/webassembly-sandbox-runtime) — Wasmtime Cranelift AOT, 6 GiB 가상 `PROT_NONE` 가드 페이지, 18.4 마이크로초 풀링(Pooling) CoW 초기화, Shared-Nothing WIT Canonical ABI, WASI 권한 핸들을 Firecracker MicroVM 및 V8 Isolate와 정량 비교합니다.

<p align="center">
  <img src="./assets/examples/wasm-wasi-blueprint-grid.png" alt="WebAssembly & WASI 0.2 샌드박싱 2x2 컨택트 시트 (blueprint 테마)" width="100%"/>
</p>
<p align="center">
  <img src="./assets/examples/wasm-wasi-pareto-s07.png" alt="선언형 KPI 및 3-View Log-Log 파레토 프런티어 탐색기 (blueprint 테마)" width="100%"/>
</p>

---

### 4. 양방향 원격 동기화 4-카드 발표자 모드 (`S` 키)
슬라이드 화면에서 `S` 키를 누르면 드래그·크기 조절이 가능한 4-카드 발표자 창(`CURRENT`, `NEXT`, `SPEAKER SCRIPT`, `TIMER`)이 열립니다. 발표 대본 속 초록색 **`.act-cue`** 액션 칩을 클릭하면 **청중 프로젝터 화면(`BroadcastChannel`)과 발표자 미리보기(`postMessage`)의 인터랙티브 위젯이 동시에 실시간 전환**됩니다.

<p align="center">
  <img src="./assets/examples/presenter-mode-2way.png" alt="초록색 원격 액션 칩과 Q&A 방어 메모가 내장된 deckwright 4-카드 발표자 창" width="100%"/>
</p>

---

## ✨ 왜 `deckwright`인가?

| 기존 AI 슬라이드 생성기의 고질적 한계 | `deckwright`의 결정론적 해결 방식 |
|---|---|
| **SVG 글자 잘림 및 카드 오버플로** — 상자 밖으로 라벨이 삐져나가거나 1440p 노트북에서 스크롤바 발생 | **`1920x1080` 고정 캔버스 + Gate 3 SVG-BBox 실측 QA** — 균일 스케일링과 헤드리스 Chrome `getBoundingClientRect()` 전수 검사로 `0 px` 오버플로 보장 |
| **하드코딩 색상으로 다크 모드 붕괴** — 고정 hex 색상으로 그린 다이어그램은 테마 전환 시 가독성 상실 | **이중 타깃 `.dg` SVG 컴파일러** — 시맨틱 CSS 클래스(`.bx`, `.bx-acc`, `.ln-acc`) 단일 소스로 테마 반응형 인라인 SVG와 독립 `.svg` 파일을 동시 생성 |
| **심층 질의응답에 취약한 정적 불릿 나열** — `"모듈 X를 끄면?"`, `"다른 기준에서는 순위가 어떻게 바뀌나?"`에 즉답 불가 | **6종 실시간 인터랙티브 위젯** — 3-Lens 매트릭스+인스펙터, 클릭형 아키텍처 맵, 반사실 스위치, 시퀀스 스텝퍼, 3-View 파레토, 시각 FAQ 내장 |
| **벤치마크 갱신 때마다 HTML 재작성** — 실험 수치가 바뀔 때마다 슬라이드 마크업을 수동 수정하다 레이아웃 파손 | **핫스왑 가능한 `data/experiment-results.js`** — 단일 데이터 파일만 교체하면 KPI, 파레토 곡선, 순위표, 상태 배지가 자동 갱신 |
| **기계적인 AI 발표문과 동선 단절** — 번역투·과장투 대본과 탭 클릭을 위해 화면을 오가는 번거로움 | **양방향 `.act-cue` 원격 조작 + 구어 Anti-Slop 게이트** — 영어(`en`) 및 한국어(`ko`) 구어 호흡·클리셰 차단 감사와 Q&A 방어 메모(`.qa`) 100% 강제 |

---

## 🏗 시스템 아키텍처

<div align="center">
  <img src="./assets/architecture.svg" alt="deckwright 컴파일 파이프라인, 양방향 런타임 및 3단 QA 아키텍처" width="100%"/>
</div>

1. **모듈형 저작 워크스페이스 (`src/`, `data/`, `deck.config.json`)**:
   - 슬라이드를 챕터 파일(`src/slides/ch0.html` .. `chN.html`)로 분리해 여러 병렬 에이전트 워커가 충돌 없이 30~50장 이상의 대형 기술 세미나를 동시 집필할 수 있습니다.
   - 모든 다이어그램은 `src/diagrams/*.svg`에 하드코딩 색상 없이 시맨틱 `.dg` 클래스로 한 번만 작성합니다.
2. **이중 타깃 컴파일러 (`deckwright build`)**:
   - `<!--#svg name-->` 지시어를 풀어 `index.html` 내부 인라인 `<svg class="dg">`로 삽입함과 동시에 논문·문서에 바로 재사용할 수 있는 독립 `assets/diagrams/<name>.svg` 파일을 생성합니다.
   - 모든 슬라이드의 구어 대본(`.script-step`), 원격 위젯 큐(`.act-cue`), 시선 큐(`.stage-cue`), 예상 질문 방어 메모(`.qa`)를 `SPEAKER_SCRIPT.md`로 자동 추출합니다.
3. **완전 오프라인 듀얼 윈도우 런타임 (`assets/*.js`, `assets/themes/*.css`)**:
   - 외부 CDN `0`건, 웹폰트 `@import` `0`건으로 네트워크가 차단된 학회·사내 발표장에서도 동일하게 동작합니다.
   - `T` 키로 WCAG AA(`--text-3 >= 4.5:1`) 명암비를 통과한 5종 테마(`engineering-whiteprint`, `tokyo-night`, `swiss-grid`, `blueprint`, `corporate-clean`)를 실시간 전환합니다.

---

## 🎛 6종 인터랙티브 위젯 & 양방향 발표자 모드

| 위젯 종류 | 셀렉터 / 데이터 소스 | 발표자 원격 조작 `data-act` 토큰 |
|---|---|---|
| **1. 다중 렌즈 비교 매트릭스** | `[data-widget="matrix"]` + `data/matrix-data.js` | `lens:t1..t3`, `view:core\|full`, `tool:<id>` |
| **2. 클릭형 SVG 아키텍처 맵** | `.am-wrap[data-widget="select"]` + `g.am-node[data-key]` | `select:<node_key>` |
| **3. 반사실(Counterfactual) 토글** | `[data-widget="cf"]` + `button.sw[data-cf]` | `cf:<switch_id>`, `cf:all` |
| **4. 단계별 시퀀스 스텝퍼** | `.stp[data-widget="stepper"]` + SVG `<g data-steps="1 2">` | `step:1` .. `step:N` |
| **5. 선언형 차트 & 3-View 파레토** | `[data-results="<slot>"]` + `data/experiment-results.js` | `pview:<view_key>` |
| **6. 장별 시각 FAQ** | `.faq-grid[data-widget="select"]` + `button.faq-q` | `select:q1` .. `select:q4` |

### 컴파일된 덱 공통 단축키

| 키 | 동작 |
|---|---|
| `←` / `→` (`Space`, `PageDown`, `Enter`) | 이전 / 다음 슬라이드 이동 (`#/N` URL 해시 딥링크 지원) |
| `S` | **4-카드 발표자 창** 열기 (`CURRENT`, `NEXT`, 초록색 원격 `.act-cue` 칩이 포함된 `SPEAKER SCRIPT`, `TIMER`) |
| `N` | 하단 고대비(`>= 4.5:1`) 발표 노트 및 원격 큐 드로어 열기/닫기 |
| `O` | 전체 슬라이드 `16:9` 축소 썸네일 그리드 보기 (`Esc` 닫기) |
| `T` | 5종 WCAG-AA 테마 실시간 순환 (인라인 `.dg` SVG 및 파레토 차트 즉시 재채색) |
| `F` | 전체 화면 전환 |

---

## 🛡 결정론적 3단 QA 게이트

`deckwright check-all --deck <dir>` 명령은 다음 3개 자동 검증 게이트를 모두 통과해야만 성공(`exit 0`)을 반환합니다:

1. **Gate 1 — 오프라인 번들 무결성, 방어 메모 및 시각 밀도 검증 (`deckwright verify`)**:
   - 외부 URL `0`건, CDN 스크립트/스타일시트 `0`건, CSS `@import` `0`건, 상위 경로(`../`) 참조 `0`건 확인.
   - 전 슬라이드 `<aside class="notes">` 내 `.script`, 핵심어 `<strong>`, 예상 질문 방어 메모(`.qa`) `100%` 존재 확인.
   - 청중 화면 내 발표자용 메타 단어 유출 `0`건, 산문형 부제(`.s-lede`)/인용문(`.quote`) 금지, 슬라이드당 시각 매체 `1`개 이상, 활성 본문 글자 수 상한 검증.
2. **Gate 2 — 인터랙티브 액션 큐 커버리지 & 구어 Anti-Slop 감사 (`deckwright audit-script`)**:
   - 슬라이드 내 모든 인터랙티브 위젯 상태가 발표 대본의 `.act-cue` 원격 버튼으로 `100%` 연결되었는지(정적 슬라이드는 `.stage-cue` `2`개 이상) 검증.
   - 영어(`--lang en`) 및 한국어(`--lang ko` 6대 판별 신호: 대구 남용 제한, 연결어미 뒤 쉼표 금지, `~입니다/합니다` 연속 종결 제한, 장·단문 호흡 리듬, 번역투·AI 과장 어휘 차단) 구어 품질을 결정론적으로 검사.
3. **Gate 3 — 헤드리스 Chromium 멀티 해상도 & SVG 바운딩 박스 QA (`deckwright qa`)**:
   - 임시 로컬 포트에 서버를 띄우고 헤드리스 Chrome으로 **`1440x900`** 및 **`1920x1080`** 두 해상도에서 모든 슬라이드 이동, **모든 매트릭스 렌즈·아키텍처 노드·반사실 스위치·스텝퍼·FAQ 탭·파레토 뷰 클릭**, **5종 테마 순환**, `N` 노트 드로어 명암비(`>= 4.5:1`), `O` 오버뷰 썸네일, **`S` 발표자 팝업 원격 `.act-cue` 동기화**를 실제 구동하며 콘솔/네트워크 에러 `0`건 및 DOM/SVG 텍스트 오버플로 `0 px`를 실측합니다.

---

## 🚀 빠른 시작 & 에이전트 스킬 설치

### 요구 환경
- **Python `3.10+`** (표준 라이브러리만 사용 — 별도 pip 패키지 불필요)
- **Node.js `20+`** + Chromium이 설치된 **`playwright-core` / `playwright`** (Gate 3 `qa` 및 `contact-sheet` 렌더링에 사용)

### AI 코딩 에이전트 스킬로 설치

```bash
# skills CLI로 설치 (Claude Code, Codex, Gemini CLI, Cursor 등 지원)
npx skills add jimmylegendary/deckwright

# 또는 저장소 직접 클론
git clone https://github.com/jimmylegendary/deckwright.git
cd deckwright
```

### 30초 만에 새 발표 덱 생성, 컴파일 및 3단 검증 실행

```bash
# 1. 8장 구성의 오프라인 인터랙티브 스타터 덱 스캐폴딩
./skills/deckwright/scripts/deckwright init /tmp/my-arch-talk \
  --title "Zero-Copy Storage Engine Deep-Dive" \
  --subtitle "Separating Control-Plane Metadata from NVMe DMA Ring Buffers" \
  --kicker "SYSTEMS ARCHITECTURE SEMINAR" \
  --theme engineering-whiteprint

# 2. 빌드 + SPEAKER_SCRIPT.md 추출 + Gate 1, 2, 3 (헤드리스 Chrome QA) 일괄 실행
./skills/deckwright/scripts/deckwright check-all --deck /tmp/my-arch-talk --screenshots

# 3. 라이트 / 다크 테마 2x2 시각 컨택트 시트 PNG 렌더링
./skills/deckwright/scripts/deckwright contact-sheet --deck /tmp/my-arch-talk
./skills/deckwright/scripts/deckwright contact-sheet --deck /tmp/my-arch-talk --theme tokyo-night

# 4. 로컬 서버 구동 후 http://127.0.0.1:8731 접속 (S: 발표자 창, T: 테마 변경)
python3 -B -m http.server 8731 --bind 127.0.0.1 --directory /tmp/my-arch-talk
```

---

## 🛠 CLI 레퍼런스

실행 진입점: [`skills/deckwright/scripts/deckwright`](./skills/deckwright/scripts/deckwright)

| 하위 명령 | 주요 플래그 | 설명 |
|---|---|---|
| `init <dir>` | `--title` `--subtitle` `--kicker` `--theme` `--force` | 오프라인 `assets/`와 `tools/`가 내장된 8장 인터랙티브 스타터 덱 생성 |
| `build` | `--deck` `--chapters` `--base-slide` `--out` | `src/slides/ch*.html` + `src/diagrams/*.svg`를 `index.html`, `assets/diagrams/*.svg`, `SPEAKER_SCRIPT.md`로 컴파일 |
| `export-script` | `--deck` `--html` `--out` | 슬라이드 내 `.script-step`, `.act-cue`, `.qa` 방어 메모를 `SPEAKER_SCRIPT.md`로 추출 |
| `verify` | `--deck` `--slides` `--skip-global` `--json-out` | **Gate 1** 실행 (오프라인 번들, 대본+방어 메모 완전성, 금지 패턴, 본문 글자 수 상한 검증) |
| `audit-script` | `--deck` `--lang {en,ko}` `--slides` `--json-out` | **Gate 2** 실행 (`100%` `.act-cue` 위젯 연동 및 영어/한국어 구어 Anti-Slop 감사) |
| `qa` | `--deck` `--out` `--expect` `--screenshots` | **Gate 3** 실행 (`1440x900` & `1920x1080` 헤드리스 Chrome DOM/SVG-bbox, 전 위젯, 5종 테마, `S` 발표자 동기화 검증) |
| `contact-sheet` | `--deck` `--out` `--theme` `--slides 1,3,4,7` | `?preview=N` 모드를 이용해 `2x2`(1920x1080 PNG당 4장) 컨택트 시트 생성 |
| `check-all` | `--deck` `--out` `--skip-browser` `--screenshots` | `build` + `export-script` + Gate 1 + Gate 2 + Gate 3 엔드투엔드 통합 실행 |

---

## 📁 저장소 구조

```text
deckwright/
├── assets/
│   ├── hero-banner.svg                     # 상단 히어로 배너 SVG
│   ├── logo.svg                            # deckwright 엠블럼 아이콘 SVG
│   ├── architecture.svg                    # 4단계 컴파일러 및 3단 QA 아키텍처 도식
│   └── examples/                           # README 내장용 1920x1080 및 2x2 렌더링 스크린샷
├── skills/
│   └── deckwright/                         # 배포 가능한 AI 에이전트 스킬 패키지
│       ├── SKILL.md                        # 에이전트 표준 워크플로 지침서
│       ├── scripts/deckwright              # 통합 CLI 진입점
│       ├── deckwright_lib/                 # 빌더, 대본 추출기, Gate 1/2/3 검증기, 스캐폴드
│       ├── assets_bundle/                  # 오프라인 CSS, 5종 WCAG-AA 테마, 6종 위젯, 파레토, 런타임
│       └── references/                     # 레이아웃, .dg SVG 문법, 위젯 스키마, QA 레퍼런스
├── examples/
│   ├── postgres-mvcc-storage/              # 예제 1: PostgreSQL 17 MVCC & ARIES WAL (whiteprint)
│   ├── http3-quic-transport/               # 예제 2: HTTP/3 & QUIC RFC 9000 (tokyo-night)
│   └── webassembly-sandbox-runtime/        # 예제 3: WebAssembly & WASI 0.2 (blueprint)
├── tests/
│   ├── test_public_hygiene.py              # 개인 경로·내부 IP 유출 제로 및 영문 전용 배포 게이트
│   └── test_deckwright_e2e.py              # CLI, 스캐폴드 및 3대 공개 예제 브라우저 QA 테스트
├── README.md                               # 영문 기본 문서 (Default)
├── README.ko.md                            # 한국어 문서
├── LICENSE                                 # MIT 라이선스
└── NOTICE                                  # 서드파티 MIT 런타임 출처 고지
```

---

## 📄 라이선스 (License)

[MIT License](./LICENSE)에 따라 배포됩니다. 서드파티 MIT 런타임 출처 고지는 [NOTICE](./NOTICE)를 참고하세요.

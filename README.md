# ecom-slide

ECOM 경제 스터디 발표를 **HTML 파일 하나**로 만드는 스킬의 공개 재료 창고(13판, 2026-12-01). 13판부터 규칙은 만드는 단계 순서 6권(`rules/1_story.md` … `6_check.md`), 장마다 메시지 → 관계 → 도식(관계 → 도식 사전과 견본 `library/dict13/`), 점검 세 문(`ecs.py board`, `lint`, `check` + 검수 에이전트).
사용자 Kick-off, CW44 발표 자료의 짜임 — **꼬리표 → 헤드메시지 2줄 → 꽉 찬 주석 차트, 도식 → 왼쪽 아래 각주, 오른쪽 아래 로고** — 를 기본 틀로, 장에 들어오면 저절로 쌓이고 장 넘김 8종으로 이어진다. 7판부터 화면 장치 4종(좌우 반원 넘김, 위쪽 묶음 탭 `meta.rail`, 장 안 보기 전환 단추 `views`, 사이드 장 목록)과 각주 번호 표시(`foot.notes {t, at}`)가 들어간다.

| 폴더 | 내용 |
|---|---|
| `style/` | 엔진 3판(`deck.js`, `deck.css`) + 화면 종류 부품(`parts/*.js`), 형식 `SCHEMA3.md`(+ `SCHEMA3_charts.md`, `SCHEMA3_diagrams.md`), 로고 자리 `brand/`(ECOM CI 그림은 공개 저장소에 두지 않고 스킬 zip, 작업 저장소에만), 글꼴(Pretendard, OFL), 시험 덱 `demo3*.json`, 7판 새 칸 시험 `demo7_review.json`(만들기 `tools/make_demo7.py`), 2판 엔진은 `v2/`(옛 회차 빌드용) |
| `rules/` | 13판 규칙 = 만드는 단계 순서 6권 규칙 카드: `1_story.md`(스토리라인, 물음 사슬), `2_head.md`(헤드 문형, 받는 말), `3_design.md`(장 설계 카드, 관계 → 도식 사전, 쓰지 않는 도식), `4_body.md`(되물음, 칸 글, AI 말투 11유형), `5_screen.md`(화면 문법), `6_check.md`(점검 세 문, 검수 점검표), 개정 기록 `changelog.md`, 12판 → 13판 대조표 `map13.md`(`tools/rules_map13.py`), AI 말투 사전(`tone.json`, lint 가 읽음), 목업 고르기 참고 `mockup_map.md`, 12판까지 문서 `v12/`(대조표 도구가 읽음), 2판 `_보관/v2/`, 지적 근거 `지적기록.md` |
| `library/mockups/` | 목업 533종(영상 문법과 그림 틀 포함, 계열 20개, 3판에서 남긴 80 포함, `v4/`, 만들기 `tools/make_mockups4*.py`) — `mockups.json`, `index.md`, 3판 목록 `v3/`, 판 2 원본 `v2/` |
| `library/` | HCG 레퍼런스 골격 3,920장(`catalog.json`, `skeletons/`) |
| `index.html` | 사이트 첫 화면. 목업 열두 장을 넘겨 본다. 장은 `python -X utf8 tools/build_home.py` 가 `gallery/home.html` 로 굽는다(목업이나 엔진을 고치면 다시 굽기) |
| `gallery/` | 목업 모음(우리가 그린 틀, `mockups.html`, O 키), 레퍼런스 모음(남의 장표, `index.html`) |
| `terms/`, `data/` | 용어 사전, 계열 번호 사전, 목업용 숫자 묶음(`snap/`, 받은 시각 표시) |
| `skill/ecom-slide/` | 스킬 원본(SKILL.md, scripts/ecs.py). zip 은 `tools/sync_skill.py --zip` 이 lib/(엔진, 규칙, 목업)를 함께 넣어 만듦 |
| `tools/` | 목업 만들기(`make_mockups3.py`, `mock3_*.py`), 갤러리(`build_mockups.py`), 미리 보기(`preview3.py`), 화면 점검(`shot3.js`), 공개 검사(`check_public.py`, 훅 설치 `install_hooks.py`), 레퍼런스 정리 |

## 쓰는 법
1. 비공개 작업 저장소(ecom-study)를 Claude 앱 또는 웹의 **Code 탭**으로 연다.
2. 「CW47 고용지표 발표 만들어 줘」 — 스킬이 이 저장소를 `.ecom-slide/` 로 받아 쓴다.
3. 결과 : `sessions/<회차>/ECOM_<회차>.html` (→, Enter 다음, ← 이전, 숫자 + Enter 이동, O 모아 보기, P 발표자 창, F 전체 화면).

## Mac 에서 쓸 때
- 명령의 `python` 은 `python3` 로 바꿔 씁니다.
- Chrome 또는 Edge 가 필요합니다. 발표에 쓰는 추가 꾸러미는 `setup` 이 알아서 깝니다.
- `tools/shot3.js`, `tools/nav3.js` 를 쓸 때만 `~/economic-site` 폴더에서 `npm install` 과 `npx playwright install chromium` 을 실행합니다. 다른 곳에 깔았으면 환경 변수 `PLAYWRIGHT` 에 그곳의 `node_modules/playwright` 경로를 적습니다.

## 공개 원칙
- 이 저장소엔 회차 자료, 완성 발표 파일, 멤버 이름, 고객명 원문, 열쇠를 올리지 않는다(작업 저장소에만).
- push 마다 `public-check` 가 고객명 해시(파일 이름, 내용, 이번에 올라온 커밋의 메시지와 더한 줄), 정해지지 않은 칸, 그림/PPTX 파일(글꼴, 그리고 같은 판 `models.json` 의 sha256 과 같은 구운 입체 모형 `library/models` 는 뺌), 글 파일(svg, css, js, json …) 안에 넣은 그림과 로고 묶음을 검사하고, 걸리면 실패한다. 열쇠가 없으면 공개 저장소에서는 실패, 비공개 저장소에서는 「건너뜀」 경고(통과로 세지 않음).
- 올리기 전에 막기 : 클론한 뒤 한 번 `python tools/install_hooks.py`. 커밋 전(넣은 파일), 커밋 메시지, 올리기 전(올릴 커밋 전부)에 같은 검사가 돈다. GitHub 검사는 올린 뒤에 돌아서 걸려도 이미 공개 이력에 남는다. 고객명 열쇠(`ECOM_HASH_KEY`)가 없는 PC 에서는 훅이 고객명 대조를 건너뛰었다고 알리고 진행하므로, 공개 main 에는 열쇠가 있는 PC 에서 올린다.
- 숫자는 공개 통계만(한국은행 ECOS 공개 시험 열쇠, 미국 정부 기관 FRED 계열). 열쇠, 비밀값을 쓰지 않는다.

## 관리자
- 비밀값 : `ECOM_HASH_KEY` 하나(공개 검사의 고객명 대조 열쇠, 넣어 둠). 수치 열쇠는 쓰지 않음.
- 레퍼런스 다시 만들기 : `python -X utf8 tools/ref_build.py --meta <HCG meta.json> --src <장 pptx 폴더> --build <작업 폴더> --lib library --hash rules/client_hash.json` (환경 변수 `ECOM_HASH_KEY` 필요 — 고객명 열쇠 해시)
- 정리한 PPTX 묶음을 배포 파일로 올리기 전 : `python -X utf8 tools/check_zip.py <묶음.zip>` 이 「통과」일 때만 올린다.
- 글꼴 : Pretendard — SIL Open Font License 1.1 (`style/fonts/Pretendard-LICENSE.txt`).

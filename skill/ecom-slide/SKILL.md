---
name: ecom-slide
description: ECOM 경제 스터디 발표를 HTML 파일 하나로 만든다(13판, 형식 schema 3). 주제, 회차, 자료를 받아 작성하는 날의 최신 숫자(열쇠 없이) → 질문 카드 → 원글 지도와 물음 사슬 → 헤드만 읽는 스토리보드(확인 1번) → 장마다 메시지 → 관계 → 도식(검토 거친 장 사전) → 자동 쌓기, 장 넘김 → 계획, 설계, 화면 세 문 점검과 검수 에이전트 → 파일 하나. 「ECOM 발표 만들어」 「CW49 고용지표 발표 자료」 「경제 스터디 장표」처럼 말하면 쓴다. Claude 앱 「Code」 탭(권고), 웹 Code 탭에서 돈다.
---

# ECOM 발표 만들기 (13판)

사람이 할 일은 ① 주제, 회차(+ 자료) 말하기 ② 질문 카드 답 ③ 스토리보드 확인 한 번 ④ 받은 파일 보기 뿐이다. 나머지는 아래 순서대로 **멈추지 않고** 한다.
- 사용자에게 하는 말: 우리말 해요체, 짧게. 단계마다 한 줄만 알린다.
- 스토리보드 확인(4단계) 전에는 발표 파일을 만들지 않는다.

## 고정 값
- `<스킬>` = 「Base directory for this skill」 경로. 명령: `python "<스킬>/scripts/ecs.py" <단계> ...`(Windows 에서 `python` 이 없으면 `py -3`, Mac 에서는 이 문서의 `python` 을 모두 `python3` 로). **작업 저장소(ecom-study) 안에서** 돌린다.
- 결과는 마지막 줄 JSON. `error` 면 그 문장을 그대로 전하고 멈춘다. `setup`, `fetch`, `build`, `check` 는 도구 timeout 600000.
- 규칙(`setup` 이 받는 `.ecom-slide/`, 스킬 묶음에 `lib/` 가 있으면 그것)은 **만드는 단계 순서 6권**: `rules/1_story.md`(스토리라인) → `2_head.md`(헤드) → `3_design.md`(장 설계, 관계 → 도식 사전) → `4_body.md`(본문 글, 되물음, AI 말투) → `5_screen.md`(화면 문법) → `6_check.md`(점검 세 문, 검수 점검표). 단계마다 그 권만 펴 본다. 형식 `style/SCHEMA3.md`(+ `_charts`, `_diagrams`), 조립 블록 `style/SCHEMA6_blocks.md`, 용어 `terms/glossary.json`. 목업 533종(`rules/mockup_map.md`)은 사전 아래 참고.

## 0. 준비
- 공통 문서 규칙: `~/PC-mem/문서규칙/공통.md` 와 `카드/4_ECOM장표.md` 가 있으면 글을 쓰기 전에 읽는다(6권의 일반 문체 규칙은 거기를 따름). 파일이 없으면(다른 사람 PC) 이 단계는 건너뛴다.
- 「준비하는 중이에요」 → `ecs.py setup` → `browser` 없으면 「화면 재기는 건너뛰어요」.

## 1. 받기
- 회차, 주제, 발표일을 찾고 `ecs.py new <회차> --title "<주제>" --date <YYYY.MM.DD>`.
- 자료: PC 폴더 경로를 주면 `sessions/<회차>/자료/` 로 복사. 웹 Code 탭이면 작업 저장소에 미리 올려 둔 것만.

## 2. 질문 카드(AskUserQuestion 한 번, 4문항, 매 회차 반드시)
- ECOM 회차: 본문 장 수(20~24, 25~30, 31~36) / 표지 6종(`preview` 로 A 주제 그래픽, B 초록 타일, C 짙은 초록 전면, D 큰 숫자, E 흰 바탕 아래 띠, F 겹친 판) / 깊이(입문, 실무) / 토의 질문 수(2, 3). 답은 `meta.length`, `meta.cover`, `meta.depth`, `meta.questions`.
- 새 주제(ECOM 회차 아님): 목적과 독자(보고, 설명, 제안, 결정, 교육 + 읽는 사람) / 틀(ECOM, 벤토 = `meta.frame`) / 주제 팩(`ecs.py packs <팩>`) / 본문 장 수. 답은 `meta.purpose`, `meta.reader`, `meta.frame`, `meta.pack`, `meta.length`.

## 2-1. 소재 찾기 (1권 S19, 사용자가 글을 넘기지 않았을 때)
- `ecs.py source <회차>`(최근 2주, `--days 30`, 경제가 아닌 글은 `--cat 건강,주절`, 글을 정했으면 `--ids 번호,번호`) → `work/source/` 글을 읽고 `work/source.json` 의 `ask`, `st`, `data`, `pics` 를 채움 → 다시 부르면 `work/source.html` 후보표 → AskUserQuestion 으로 고르기.

## 3. 사실표: 작성하는 날의 최신 숫자, 열쇠 없이
- `ecs.py read <회차>` → `work/자료.txt`. `ecs.py series --q <지표>` → `ecs.py fetch <회차> <id> --since 2021.01`(ECOS 공개 시험 열쇠, FRED). 못 받으면 그 문장을 전하고 자료, 웹 검색 숫자로.
- `sessions/<회차>/facts.json`: `{"키": {"series", "period", "value", "unit", "source", "got", "st"}}`. `st` = 확인, 보도, 계산(`note` 에 식), 블로그(6권 C08). 없는 숫자는 만들지 않는다.

## 4. 스토리라인과 헤드 → 스토리보드 확인 1번 (1권, 2권)
- `work/outline.json` 을 네 층으로 쓴다: `meta.srcmap`(원글 지도: 글마다 단계와 연결고리) → `meta.chain`(물음 사슬: 묶음마다 ask, answer) → 장 차례(주제 이어짐 먼저, 날짜가 거꾸로 가면 헤드에 날짜) → 장마다 `role`, `ask`, `head`, `leave`, `why`, `date`, `place`.
- 헤드 = 「받는 말 + 원인 → 결과 사실 + 뜻」 두 줄(2권 문형, 받는 말 6종, 헤드 점검 12).
- 본문 장마다 `pics` 에 그림 후보 둘: `[{"mock":"V433","why":"추천 이유","unit":"서버 1단 = 0.1배"}, ...]`(3권 D28, `library/mockups/index.md`). 쓴 숫자의 등급은 `st`.
- `ecs.py board <회차>` → `work/board.html`(헤드와 그림 후보를 함께 보는 판) + 계획 문 점검. 고칠 것 0 이 되면 board.html 을 보이고 AskUserQuestion 「이 흐름대로 만들까요?」(이대로 / 고칠 곳 말하기).

## 5. 장 만들기 (3권, 4권, 5권)
- `sessions/<회차>/deck.json`, `"schema": 3`. 모든 본문 장에 `eyebrow{group,topic,basis}`, `head`, `foot{notes,source,asof}`, 그리고 **장 설계 카드 `brief`**(role, ask, msg, rel, dia, areas, colors, explain, asks, leave).
- 장마다 메시지 → 관계 → 도식: 3권 관계 → 도식 사전에서 관계(R01~)를 고르고 검토 거친 장, 견본(`library/dict13/`)의 블록 명세를 빌려 내용에 맞춰 고친다. 크기, 구조, 관계, 촘촘한 자료를 보일 장은 3권 D28 표(입체 모형 `library/models/`, 관계도, 자료 차트)를 먼저 본다. 사전에 없으면 조립 블록(`style/SCHEMA6_blocks.md`), 그다음 목업, 파생 부품(덱당 1종). 쓰지 않는 도식 표를 지킨다. 같은 관계가 이어지면 배치만 바꾼다.
- 칸 글은 4권 되물음 다섯 가지(뭐의, 누구 어디까지, 언제, 이게 뭐야, 그래서)에 칸 안에서 답하고, AI 말투 11유형으로 본다.
- 화면 값(팝업 끔, 표지 뒤 겹쳐 사라짐, 흰 바탕, 화살 그라데이션)은 엔진 기본값이라 쓰지 않는다(5권 V20).
- 장이 30장 넘으면 묶음마다 Agent(general-purpose, model sonnet)에게 나눠 맡기고 합친다.
- `ecs.py lint <회차>`(설계 문) → 「고칠 것」을 모두 고치고 「확인할 것」은 열어 본다. 가운뎃점은 `ecs.py fixdots <회차> --write`.
- 글을 쓰기 전에 0단계의 공통 규칙(`공통.md`, 카드 4)을 한 번 읽었는지 확인한다(없으면 건너뜀).
- 사용자가 덱 글을 직접 고친 판을 주면 4권 B20 절차(`ecs.py textdiff` → 이유 묻기 → 규칙 카드).

## 6. 묶기, 점검 (6권)
- `ecs.py build <회차>` → `ecs.py check <회차> --shots all`(화면 문) → 고칠 것 0 까지(최대 3번). 2번 고쳐도 남는 장은 사전 견본의 기본 배치로 되돌리고 「되돌린 장」.
- 용어 검수(회차마다 한 번, 6권 C10): `ecs.py terms <회차>` → `work/terms.json` 줄마다 `do` 적기 → `ecs.py terms <회차> --apply` → lint, build, check 다시. 몇 건을 받고 뺐는지 사용자에게 알린다.
- 공통 문서 규칙 점검: build 뒤 `python ~/PC-mem/문서규칙/check.py sessions/<회차>/ECOM_<회차>.html --kind ECOM` 을 돌려 「고침」 줄을 고친다(가운뎃점, 줄표, 쓰지 않는 말). `ecs.py check` 도 `check.py` 가 있으면 같은 점검을 함께 돌려 결과 파일(`work/check.md`) 맨 아래에 붙인다. 파일이 없으면(다른 사람 PC) 조용히 건너뛴다.
- **검수 에이전트**: 캡처를 30장씩 Agent(general-purpose, model sonnet)에게 맡겨 6권 검수 점검표 20가지로 보게 하고, 실제 문제만 고친 뒤 build, check 를 다시.
- 사용자가 한 장을 지적하면 같은 문제가 있는 다른 장(부록 포함)도 같이 고친다(6권 C06). 새 지적은 6권 C07 고리대로 규칙 카드, 점검, 사전에.

## 7. 저장, 알림
- 작업 저장소에 커밋, push(`sessions/_history.json`, `sessions/_candidates/` 함께). 덱 HTML 파일(`sessions/<회차>/ECOM_*.html`, 인터넷 없이 열림)을 사용자 자료 폴더에도 둔다.
- 마지막 말: 장 수, 파일 위치, 확인할 것 3개까지, 파생 부품(후보함), 되돌린 장. 「파일을 두 번 눌러 열어요. → , Enter, 좌우 가장자리 반원 = 다음(쌓기는 저절로, 바뀜 단계가 있는 장만 한 번 더, 보기 단추가 있는 장은 단추로) / ← 이전 / 숫자 + Enter 이동 / 위쪽 탭 = 묶음 첫 장 / O(또는 오른쪽 아래 장 번호) 장 목록 / P 발표자 창 / F 전체 화면. 장 안을 눌러도 넘어가지 않아요. 부록은 오른쪽 위 고리로, 다녀오면 다음 넘김이 떠난 장으로 돌아와요.」

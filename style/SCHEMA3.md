# 발표 데이터 형식 3판 (deck.json · `"schema": 3`)

엔진 3판(`style/deck.js` + `style/parts/*.js`)이 읽는 형식. 2판 덱(schema 없음)은 `style/v2/` 엔진으로 그대로 빌드된다.
기준 자료 : 사용자 Kick-off · CW44 발표(Discussion Material) — **꼬리표 → 헤드메시지 2줄 → 꽉 찬 본문(차트 · 도식) → 왼쪽 아래 각주 · 오른쪽 아래 로고**.

## 1. 덱
```json
{"schema": 3,
 "meta": {"session": "CW48", "title": "한·미 금리차", "date": "2026.11.24", "series": "경제지표101", "cover": "A", "combo": "A"},
 "facts": {"키": {"series": "...", "period": "2026.10", "value": 1.0, "unit": "%p", "source": "...", "got": "..."}},
 "slides": [ ... ]}
```
- `meta.rail` 위쪽 묶음 탭 : 기본은 꼬리표 묶음(`eyebrow.group`)을 나온 차례대로 한 칸씩 + 부록. 묶음 이름 합치기 `{"정리": "정리와 토의", "토의": "정리와 토의"}` · 끄기 `false`. 표지엔 안 보임(마지막 장엔 보여 부록으로 갈 수 있음). 누르면 그 묶음 첫 장(돌아가기 없음).
- 화면 장치(6판 추가, 엔진이 저절로) : 좌우 가장자리 반원 넘김(마우스를 대면 나타남, 부록 고리로 왔으면 「돌아가기, Slide N」) · 장 안을 눌러도 넘기지 않음 · O 또는 오른쪽 아래 장 번호 = 왼쪽 사이드 장 목록(묶음 머리 + 장 미리보기).
- `meta.cover` 표지 모양 A~F(회차마다 사용자에게 물음) · `meta.combo` 장 넘김 기본 조합 A(본문 → 본문 = M1 밀기) · B(= M7 초록 선 닦기).
- 부록 장은 `"appendix": "A1"` — 본문 뒤로 모이고 쪽 번호 대신 A1. 본문 장 `links:[{"to":"A1","text":"실질금리"}]` → 오른쪽 위 고리, 부록엔 「← 본문으로」가 저절로.

## 2. 장 공통 칸
| 칸 | 뜻 |
|---|---|
| `kind` | 화면 종류(아래 3절) |
| `eyebrow` | 꼬리표 `{"group":"기준금리 차","topic":"최근 6년 한·미 기준금리 추이","basis":"월말, 단위: %"}` — **어깨끈(본문 위 가운데 제목 줄)은 없음**, 무엇을 · 기준 · 단위는 여기에 |
| `head` | 헤드메시지 2줄 50~90자(띄어쓰기 뺀 글자). 사실(숫자) + 의미, 보고서체 「~함 · ~임 · ~됨」. 헤드는 한 색 한 굵기(2권 H15): `**` 를 쓰지 않으며, 써도 엔진이 굵게 그리지 않음 |
| `foot` | `{"notes":["…","…"],"source":"한국은행 ECOS(722Y001), …","asof":"2026.11.10"}` → 「주: 1) … 2) …」 + 「출처: … (기준일 기준)」 2줄 안 |
| `transition` | 장 넘김을 직접 정할 때만(`push` `wipe` `sheet` `carry` `fade` `num` `line` `open` `none`). 없으면 엔진이 고름 |
| `chart` | 같은 자료를 이어 보는 장끼리 같은 이름 → M4 같은 차트 이어 넘기기 |
| `beats` | 바뀜 단계(→ · Enter 로 넘김) — 화면 종류마다 뜻이 다름(아래). 장당 2개까지 |
| `foot.notes` | 각주. 항목이 글이면 번호 없이, `{"t": "글", "at": "헤드나 본문 낱말"}` 이면 그 낱말 뒤에 작은 번호(1), 2))를 달고 각주도 같은 번호(7판). at 이 본문에 없으면 lint 고칠 것. 본문에 ¹⁾ 를 손으로 쓴 옛 덱(6판까지)은 예전처럼 모든 각주에 차례 번호 |
| `views` | 보기 전환 단추(오른쪽 위 알약). `views[0]` = 처음 모습 이름, `views[k]` = `beats[k-1]` 이름(칸 수 = beats + 1). 누르면 그 바뀜 단계로 바로 감, → 로 넘겨도 켜짐이 따라옴. 있으면 beats 4개까지. 예: tree `beats[{spot:0},{spot:1},{spot:2}]` + `views['모두','합의','부분 통항','재충돌']` · axis `{spot:'left'|'right'}` · bar `{hi:[…],dim:['brackets','notes'],keep:{brackets:[0]}}` |
| `note` | 발표자 메모(P 발표자 창) |
| `links` · `appendix` | 위 1절 |

본문 영역 = 가로 1168 × 세로 512(장 위 144px부터). **오른쪽에 시사점 · 요점 칸을 따로 두지 않는다** — 시사점은 차트 안 상자나 헤드메시지로.

## 3. 장 넘김 8종(엔진이 고르는 규칙)
| 이름 | 움직임 | 엔진이 고르는 때 |
|---|---|---|
| `push` M1 | 꼬리표 · 각주 · 로고 제자리, 헤드메시지 · 본문만 밀림 | 같은 묶음(꼬리표 group) 안 본문 → 본문(조합 A) |
| `wipe` M2 | 짙은 초록 면이 덮었다 걷힘 | 표지 · 간지 → 다음, 간지로 들어갈 때 |
| `sheet` M3 | 아래에서 올라옴 / 내려감 | 본문 ↔ 부록 |
| `carry` M4 | 헤드메시지만 밀리고 그림은 그 자리에서 바뀜 | 앞뒤 장 `chart` 이름이 같을 때 |
| `fade` M5 | 투명도 교차 | 뒤로 갈 때 일부 |
| `num` M6 | 앞 장 숫자가 다음 장 같은 숫자 자리로 날아감 | 두 장에 같은 `data-carry` 이름이 있을 때(`carry` 칸) |
| `line` M7 | 가는 초록 세로선이 지나가며 바뀜 | 묶음이 바뀔 때(조합 A) · 같은 묶음 안(조합 B) |
| `open` M8 | 가운데 틈이 양옆으로 열림 | 다음 장이 `quadrant` · `discuss` 일 때 |
움직임 줄이기 설정 · `?still` · `?check` · 뒤 탭이면 넘김 · 쌓기 없이 바로 끝 상태.

## 4. 화면 종류
### 표지 `cover` (`style` A~F)
- 공통 `title`(`**굵게**` 가능) · `sub` · `kicker` · `date` · `session` · `copy`.
- **A 주제 그래픽형** `graphic:{labels, series:[{data,color,step,end}], band:{a,b,from}, big:{value,dec,unit,label,carry}}` — 대표 계열이 그려지고 큰 숫자가 굴러 올라옴.
- **B 초록 타일형**(CW44식) `tiles:["%","₩",...]` · **C 짙은 초록 전면** · **D 큰 숫자형** `big:{value,dec,unit}` · **E 흰 바탕 · 아래 띠**(Kick-off식). **F 겹친 판**(13판, `style/parts/r_xcover.js`, 칸은 「13판 그림 틀」 표, 목업 V414).
- **A · D · E 뒤 층**(5판) : Kick-off 1쪽 타일 12개가 처음부터 뒤에 투명도 11% · 흐림으로 깔려 앞 그래프보다 느리게 떠다님(움직임 줄이기 · `?still` 이면 멈춤). 끄려면 `backdrop:false`. 타일 그림은 비공개 `style/brand/kick/`(없으면 층 없이 그림).

### 마지막 장 `end`(5판) — 칸 없음 `{"kind":"end"}`
- Kick-off 21쪽을 부품 11개로 : 가운데 판 테두리가 그려짐 → 판 안 아이콘 4 → 타일 6이 작게 밀려 들어옴 → 「Economic Connection Opportunity Momentum」 → 로고 · 쪽 번호. 흔들림 · 흐림 · 회전 없음, 지구본 타일은 테두리 없이.
- 본문 맨 끝(토의 · 추후 분석 뒤) 한 장. 이 장에서 → 는 멈춤(부록은 위쪽 부록 탭 · O 장 목록). PDF 로 뽑으면 부록 뒤 맨 끝. 그림이 없으면 문구만(`text`).

### 간지 `part` — `no` · `name` · `desc` · `parts:[이름]` · `idx`
- 13판 기본 = 장면 지도(`map`, 흰 바탕): `layout` 을 비워도 대표 그림(`fig` 또는 `meta.chapfig`)과 구간(`segs`)이 있으면 장면 지도로 그림. 둘 다 없으면 글 간지(`default`). 장 전체 짙은 바탕 6종은 `layout` 으로 고를 때만.

### `line` 주석 선 · 계단 차트(Kick-off 12쪽 · CW48 6장)
`labels` · `series[{name,data,color('main'|'cmp'|…),step(기본 true),width,dash,end('미국 4.00%')}]` · `y{min,max,step,dec,unit,suf}` · `ticks[idx]`
`band{a,b,from,legend,labels:[{at|[i0,i1],text,size,carry}]}`(두 계열 사이 면) · `phases[{from,to,name,now}]`(국면 띠 + 번호) · `avg[{s,from,to,x0,x1,label:'미국 평균 {v}%³⁾'}]`
`values[{s,at,text,pos:'above|below',dx,dy,anchor}]`(꺾임점 값) · `events[{at,v,text,sub,anchor,dx,dy,leader:[v0,v1]}]`(글이 가리키는 점과 40px 넘게 떨어지면 `leader` 필수 — 점검 「이름표 거리」) · `arrows[{at,a,b,text,sub,side,dx}]`(차이 화살)
`box{title:'시사점',items:[…],x0,x1,top,fixed}`(차트 안 시사점 상자 — x 는 칸 번호, top 은 값. 정한 자리가 선 · 이름표를 덮으면 엔진이 그림 칸 안 가까운 빈자리로 옮김, `fixed:true` 면 그대로) · `lanes[{name,sub,color,marks:[{at,kind:'up|down|hold|next',date,res,vote}]}]`(결정 일지)
`future{n,xlabels,title,branches:[{s,at,to}],labels:[{v,text,color}],range:{v,sub,text}}`(다음 결정 구역)
쌓기 : 축 · 국면 → 선 → 면 · 평균 → 값 · 사건 · 화살 → 결정 점 → 다음 구역 → 시사점 상자.

### `bar` 시간 막대(CW48 7장)
`labels` · `data` · `unit` · `y` · `phases` · `playback:true`(재생 막대가 지나가며 막대가 자라고 그 달 값을 읽어 줌)
`hi[{max|last|eq|idx:[…]|from,to,color}]` · `dim0:['notes','last']` · `beats[{hi:[…],dim:['brackets']}]`(강조 이동)
`brackets[{from,to,text,sub}]` · `notes[{at,text,sub,pos:'above|below',anchor}]` · `last{text}` · `negNote{at,v,text}`
`lanes[{name,sub,color,values:[n+1 개 — 첫 값은 앞 달]}]`(값이 바뀐 달마다 ▲▼, 크기 = 폭) · `laneSum[{text}]` · `laneSumTitle` · `laneNote` · `dist{title,from,to,avgText}`(오른쪽 분포)

### `hub` 경로 방사도(CW48 4장) — `center{label,value,dec,unit,sub1,sub2,carry}` · `nodes[4]{title,value,dec,unit,s1,s2,color,mini}`
`mini` = `{type:'bars',data,labels,lo}` | `{type:'negbars',data,labels}` | `{type:'line',data,lo,hi,marks:[{i,text,pos,anchor}],first,last}` | `{type:'lines',series:[{data,color,name,dy}],lo,hi,first,last}`

### `timeline` 국면 타임라인(CW48 8장) — `labels` · `data` · `unit` · `rangeTitle` · `ref[{v,label}]` · `phases[{from,to,name,rows:[[이름,값]],bg,now}]`

### `quadrant` 2×2 시나리오(CW48 11장)
`x{title,a,b}` · `y{title,a:{t,s},b:{t,s}}` · `pivot{label,value}` · `cells[4]{v,dec,unit,chip,tone:'wide|min',rate,text,tag}` · `gauge{lo,hi,cur,unit,curLabel}` · `callout{text,sub,cell}`(떠 있는 말풍선) · `beats[{spot:칸}]`

### `formula` 정의 · 계산(CW48 부록 A4)
`eq[{t,k:'r|g'}|{op:'='}]` · `cols[{name,sub,a:{label,value},b:{label,value},r:{label,value}}]` · `dec` · `unit`
`chart{labels,range,y,series:[{name,data,color,end}],markers:[{s,at,n,v,color}],box:{title,items:[{n,text,color}]}}`

### `kpi` 큰 숫자 띠 + 큰 차트 — `cards[{label,sub,value,dec,unit,chip:{text,dir},asof,hero}]` · `chart{type:'line|bar',labels,series,unit,marks:'auto',avg,avgText,dec,suf,title}`

### `table` 표 — `cols[{t,w,align,hc,tx,k}]` · `rows[{c:[…],hi}]`(칸 `{ph:1,t:'…'}` = 번호) · `chips{"행,열":{text,dir}}` · `range{col,lo,hi,unit,data:[[min,max,last]]}` · `bars{col,max,dec,unit}` · `after`

### 차트 부품(`j_*.js`) · 도식 부품(`k_*.js`)
각 파일 머리 주석과 `style/SCHEMA3_charts.md` · `style/SCHEMA3_diagrams.md` 참고. 목업 4판에서 더한 부품(l_* · n_*, 168 kind)은 `style/SCHEMA4.md` 색인.

## 5. 부품 만들기 규칙(parts/*.js)
- 등록 : `ECOM.parts[kind] = function (bd, s, ctx) {…}` — `bd` 본문 칸(1168×512), `ctx.svg(h)` 로 본문 SVG, `ctx.root` 장 요소, `ctx.deck` 덱.
- 쌓기 : 요소에 `data-b="단계"`(1부터, 단계 사이 `data-gap` ms) 또는 `data-at="ms"`(시간표). 효과 `data-fx` = `rise`(기본) · `fade` · `pop` · `draw`(선 그리기) · `grow`(막대, `data-o` 기준점) · `growx` · `drop`(위에서 내려앉음, `data-dy`) · `left` · `right` · `count`(숫자 굴림 `data-count` `data-from` `data-dec` `data-pre` `data-suf`).
- 장 요소 고리 : `root._prep(root)`(쌓기 전 처음 모습) · `root._hook(root)`(직접 움직임, 끝 ms 반환) · `root._reset` · `root._done`(쌓기 끝) · `root._beat(k)`(바뀜 단계 k, 0 = 처음) · `root._nb`(바뀜 수, `s.beats` 없을 때).
- 도움 : `ECOM.h`(E · T · H · nf · textW · wrap · niceTicks · lin · lv · at · tri · arrow2 · bracket · legend · stepD · lineD · col · A(el,kf,ms,ease,delay,fill) · later · RM) · `ECOM.u`(yScale · yAxis · xTicks · xLabels · phaseBands · laneMarks · avoid · label · legendHTML) · `ECOM.C` 색.
- 색은 `ECOM.C` 만(초록 main · dark · g65 · g40 · g18 · g08, 진회색 cmp, 회색 gray · light, 나쁜 뜻 warn). 장마다 강조 역할 3가지까지.
- 글 : 본문 13~16px, 작은 라벨 11.5px 이상, 숫자 라벨엔 반드시 단위(장 안 같은 양은 한 단위). 글끼리 · 글과 막대가 겹치면 안 됨(`?check` 의 textOverlap 0).

## 5판 손잡이 · 재료 (목업 V001~V058)

### 배치 `layout` — 같은 자료, 다른 그림
장 칸에 `"layout":"<이름>"` 만 더하면 같은 칸 값으로 다른 짜임을 그린다. 없거나 `"default"` 면 지금 그림. 이름이 틀리면 `ecs.py lint` 가 「배치 이름 · 고칠 것」.
**같은 회차 안 같은 kind 두 번째부터는 앞과 다른 배치**를 쓴다. 각 배치의 더 받는 칸은 부품 파일 머리 주석(`style/parts/*.js`)과 해당 V 목업에 있음.

| kind | 배치(목업) | 짙은 바탕 되는 배치 |
|---|---|---|
| `axis` | `scale` 좌우 저울(V008) · `bars` 겹친 막대(V009) · `overlay` 두 시기 겹친 선(V010) · `cards` 카드 두 장(V011) | — |
| `columns` | `venn` 겹친 원(V018) · `rows` 가로 띠(V019) · `iconcards` 아이콘 카드(V020) | iconcards, venn |
| `discuss` | `qcards` 질문 카드 3(V028) · `map` 지도형 토의(V051) | — |
| `formula` | `invoice` 계산서형(V021) · `blocks` 블록 더하기(V022) | — |
| `further` | `tree` 나무형(V029) · `grid` 2×2(V030) | — |
| `hub` | `grid` 2×2 칸 + 가운데 원형(V042) · `branch` 위→아래 갈래형(V043) · `map` 지도 위 경로(V050) | — |
| `kpi` | `hero` 큰 하나 + 작은 셋(V005) · `spark` 숫자 + 긴 미니 선(V006) · `band` 짙은 띠(V007) · `map` 지도 위 숫자(V049) · `map` 강조 focus(V057) | — |
| `line` | `phasefull` 국면 띠 전면형(V001) · `small` 작은 여러 개(V002) · `endbig` 끝 이름표 큰 숫자형(V003) · `deep` 짙은 초록 바탕형(V004) | deep |
| `map` | `region` 범위 확대(V046) · `bubbles` 점 크기 + 오른쪽 순위(V047) · `lanes` 항로(V048) | — |
| `pyramid` | `stairs` 계단형(V034) · `rings` 동심원형(V035) · `bars` 층 막대형(V036) · `blocks` 블록 쌓기형(V037) · `funnel` 깔때기형(V038) | bars, blocks, funnel, rings, stairs |
| `sankey` | `twoline` 굵은 띠 흐름형(V044) · `pipe` 배관형(V045) | pipe, twoline |
| `stairs` | `domino` 가로 도미노(V012) · `vtimeline` 세로 연표(V013) · `causetree` 원인 나무(V014) | causetree, domino, vtimeline |
| `statement` | `steps` 숫자 셋 계단(V025) · `onepic` 한 그림 요약(V026) · `deep` 짙은 바탕(V027) | deep |
| `structure` | `hier` 위아래 계층형(V039) · `trade` 좌우 거래 흐름형(V040) · `matrix` 주체 × 역할 행렬형(V041) | hier, matrix, trade |
| `table` | `bars` 막대 든 표(V023) · `heat` 색 칸 표(V024) | — |
| `term` | `dict` 사전형(V031) · `picture` 그림 풀이(V032) · `calc` 계산 예(V033) | — |
| `tree` | `topdown` 위→아래 나무(V015) · `sunburst` 선버스트(V016) · `table` 표형(V017) | sunburst, table, topdown |

- `map` 의 `region` · `bubbles` · `lanes` 와 `kpi` · `hub` · `discuss` 의 `map` 은 칸에 `at`(나라 이름 · ISO3 · [경도, 위도])이 있어야 함. 범위는 빌드가 자료에서 정함(`view.bbox` 가 있으면 그것, `geo:{"region":"gulf"}` 로 지정 가능). `at` 이 없으면 기본 그림.

### 바탕 `bg` — 본문의 15~25%
`"bg":"mint"`(연초록, 모든 부품) · `"deep"`(짙은 초록 — 위 표의 「짙은 바탕 되는 배치」만, 아니면 lint 「바탕 · 고칠 것」이고 엔진은 흰 바탕으로 그림) · `"map"`(전면 지도 = `fullmap` 이 저절로).

### 강조 `emph`
- `{"mode":"focus","keys":["한국"]}` — 쌓기가 끝나면 `data-key` 가 keys 에 없는 항목을 흐리게(새 배치 · 지도 배치는 항목마다 data-key 있음).
- `{"mode":"lens","at":[x,y],"r":95,"zoom":1.8,"text":"바닥에서 반등"}` — 본문 좌표(1168×512) 한 곳을 동그란 돋보기로 확대(쌓기 끝). 돋보기가 덮는 자리의 글은 가려지니 숫자 · 선이 있는 곳에.

### 전면 지도 `fullmap`(다큐형 4형식 · 장 전체가 지도)
`form`: `zoom`(지역 확대 — 해협 · 도시) · `globe`(지구본 회전 — 먼 길) · `flow`(세계 흐름 — 여러 나라 → 한 곳) · `choro`(나라 칠하기 — 나라별 값). 칸: `region` · `paint[{c,tone,label}]` · `tags` · `routes[{path,style:'lane|pipe|ship',label}]` · `rings` · `points` · `card`(`rows[{t, goal, real[[값, 이름, 색]], rl, gap}]` + `max` `unit` `legend` = 목표와 실제 견줌, 10.2판) · `globe{from,to}` · `flows[{from,to,value,group}]` + `groups` · `values{나라:값}` + `scale` · `key`. 자세한 것 = `style/parts/l_fullmap.js` 머리 주석 · 목업 V052~V055.
- 지도 자료 = Natural Earth(10m · 50m · 110m, `style/geo/`) — 빌드(`geo_pack.py`)가 그 범위 나라 윤곽만 잘라 덱에 넣고 d3-geo 를 내장(인터넷 없이 열림). 나라 이름은 한글 짧은 이름 · 별칭(사우디아라비아 → 사우디) · ISO3 모두 됨.
- 바다 #3E9DAA 계열 · 땅 #0B2427 + 해안 빛, 이름표 = 흰 상자. 흐르는 점선은 움직임 줄이기 · `?still` · 발표자 창에서 멈춤.

### 몸 그림 `body`(건강 · 제약)
`organs[{o:'brain|eye|lung|heart|liver|stomach|pancreas|kidney|intestine|fat|blood|bone|joint|skin', label, value, unit, sub, tone}]` · `title` · `side`. 실루엣 위 장기를 칠하고 양옆 설명 칸으로 끌어냄(목업 V056). 다른 부품에서 `ECOM.bodyFig(svg,x,y,k,organs)`.

### 회사 로고 칸 `ECOM.coLogo(p,x,y,w,h,이름)`
비공개 `style/brand/logos/<이름>.png` 가 있으면 그림, 없으면 글자 칸(첫 글자 동그라미 + 이름). 로고 그림은 공개 저장소에 넣지 않음(보도 자료 · IR · 저작권 없는 공용 그림만 비공개 보관).

## 5판 영상 문법 부품 · 배치 (목업 V101~V249)
영상 레퍼런스 120편 장면 문법(형광펜 · 헤드라인 · 숫자판 · 지도 배지 · 순위표 · 그림 풀이 …)을 ECOM 색으로 다시 그린 것. 칸 자세한 설명은 각 부품 파일 머리 주석. 움직임은 600~800ms(형광 · 선 긋기 700~900, 숫자 굴림 900~1200), 기본 DOM = 끝 모습이라 `?still` · 모아 보기 · 인쇄에서 그대로 보임. 장 위 짧은 설명 한 줄은 `cap`(`note` 는 발표자 메모, `links` 는 부록 고리라 부품 자료로 쓰지 않음).

| kind | 배치 | 쓸 때 | 목업 |
|---|---|---|---|
| `clip` 문서 발췌 | doc · focus · pair · marks | 결정문 · 보고서 · 조문 한 줄을 형광으로 짚음(문장 안 `==구절==`) | V101~V108 |
| `headline` 헤드라인 | card · stack · type | 기사 제목 카드(`title[2줄]`, `**핵심어**`) · 시간 순 쌓기 · 단어 타이핑 | V109~V116 |
| `odo` 숫자판 | single · twin · tag · years | 큰 숫자 하나 · 두 값 · 그때와 지금 가격표 · 연도별 값 | V117~V122 |
| `pile` 단위 쌓기 | bricks · grid · two | 양을 벽돌 · 100칸 · 덩어리 넓이로 | V123~V127 |
| `pills` 알약 칩 | row · flip | 달마다 상태(기준 넘음/못 넘음) · 바뀜 하나 크게 | V128~V131 |
| `part` 간지 | map(기본, 흰 바탕 장면 지도), 선택: chip, num, giant, strike, ruler, dots(장 전체 짙은 바탕) | 장 넘김 간지(`ECOM.chapter`, `p_chapter.js`) | V406, V132~V141 |
| `label` 노랑 라벨 | term · facts | 용어 풀이 · 연혁 · 사실 3~4개 | V142~V145 |
| `mapbadge` 지도 배지 | link · ring · cut · elbow | 나라 사이 관계 · 공급처 · 끊김(X) · 품목(`nodes` · `edges`) | V151~V159 |
| `mapval` 지도 값 | badge · callout · radiate | 나라별 숫자 · 큰 값 말풍선 · 한 나라에서 뻗는 가지 | V160~V166 |
| `mapspread` 번지는 지도 | years · rings · fan | 연도별 확대 · 사건 지점 · 수출처(`steps[{year,iso}]`) | V167~V174 |
| `tilemap` 칸 지도 | us · kr · bars | 미국 주 · 한국 시도 값(지도 자료 없음) | V175~V181 |
| `relay` 이어달리기 | pan · steps | 단계가 이어져 결과에 닿음 | V182~V185 |
| `chainfire` 연쇄 점화 | line · net | 충격이 시간 차로 번짐 | V186~V189 |
| `cycle` · `hub` · `flow` | vicious · burst · tags · twoway · choke | 악순환 · 중심에서 터지는 몫 · 질문 태그 · 두 갈래 · 병목 | V190~V199 |
| `rankroll` 순위표 | bars · scroll · two | 한 줄씩 채움 · 길게 올라가다 짚은 행 · 두 열 | V201~V208 |
| `table` | grow · marker · years | 행 덧붙임 · 한 행 형광 · 세 해 표 | V209~V215 |
| `line` | fan · estimate · drop · solid | 전망 범위 부채 · 추정 음영 · 하락 화살 · 단색 바탕 | V216~V223 |
| `bar` · `donut` | single · hstack · pick · fill | 막대 하나 · 가로 누적 · 한 막대 짚기 · 도넛 채우기 | V224~V232 |
| `anatomy` 그림 풀이 | callout · layers · explode | 칩 · 배 · 건물 그림 지시선 · 층 단면 · 조각 몫 | V233~V239 |
| `pyramid` · `timeline` · `axis` · `columns` | glass · cards · gap · dots · shrink | 잔 쌓기 · 위아래 날짜 카드 · 두 값 격차 · 점무리 비교 | V240~V249 |

### 13판 그림 틀(`style/parts/r_*.js`, 목업 V401~) — 칸과 한도는 부품 머리 주석, 한도는 `lint` 「칸 한도」가 셈
| kind | 그림 | 채울 칸 | 한도 | 목업 |
|---|---|---|---|---|
| `xsect` 잘라 본 단면 | 단면 블록 + 확대 원(접선 두 줄) | `layers[{t,h}]`, `chips[{t,sub,x,w,n}]`, `group{t,s,tag}`, `zoom{x,left,right,layer,wires,labels[{at,t,s,v}]}`, `impl` | 층 6, 확대 이름표 3 | V401 |
| `plansite` 위에서 본 배치 | 부지 격자 10칸, 전력선과 물관, 부지 나눔 막대 | `items[{cell,type,t}]`, `note{t,s}`, `values[{at,t,v,s}]`, `split{t,items[{t,v,s}]}` | 건물 8, 값 이름표 3 | V402 |
| `plantline` 옆에서 본 설비 | 설비 실루엣 + 관, 막힌 구간 | `units[{type,x,t,s,nx,label,share{t,v}}]`, `blocked{from,to,tag,t,s}`, `impl[2]` | 설비 7, 막힌 구간 1 | V403 |
| `isogrow` 등각 선과 면 | 있던 것 = 선, 새것 = 면, 옆 값 막대 | `blds[{kind,x,y,w,d,h,add,n,t}]`, `old{t,s}`, `added{t,s}`, `bars{t,unit,max,rows[{t,v,add}],note}`, `legend[2]`, `impl[2]` | 건물(hall) 6 | V404 |
| `nestsq` 겹친 정사각 | 넓이 = 값, 병목 겹, 옆 막대 | `levels[{name,val,v}]`, `neckAt`, `neck`, `neck2`, `trackTitle`, `track[{name,c,v}]`(없으면 옆 막대 끔), `impl[2]` | 겹 3~5 | V405 |
| `part` 배치 `map` 장면 지도 간지 | 흰 바탕, 덱 대표 그림을 줄여 이번 장 구간만 초록 | `fig{kind:'plantline',units}`(또는 `meta.chapfig`), `segs[{t,units}]`, `seg` | 구간 5 | V406 |
| `xsband` S 자 띠 흐름 | 위 줄 왼→오, 반원, 아래 줄 오→왼, 단계 원은 주체 색 | `steps[{who,tone,title,text,value}]`, `endText`, `impl[2]` | 단계 4~6 | V407 |
| `xzones` 3구역 조건 | 점선 상자 3칸을 흐름선이 거쳐 목표로, 못 갖춘 칸만 칠함, 아이콘은 꾸밈 면 | `zones[{tag,title,icon,lines,ok,okText}]`, `inputs[{zone,t,s,blocked}]`, `goal{tag,t,s}`, `impl` | 구역 3 | V408 |
| `xunfold` 띠에서 풀어내림 | 100% 한 줄 띠의 작은 칸 묶음을 장 폭 띠로 키움, 견줄 두 칸 차이 | `items[{n,v,c,sub}]`, `open`, `openLabel`, `topTitle`, `unit`, `dec`, `pair`, `pairText`, `legend` | 항목 8 | V409 |
| `xscale` 크기 비교 줌 | 둥근 판 격자, 칸 하나, 가장 작은 자리를 사다리꼴로 이음, 격자 칸은 꾸밈 면 | `objs[{name,dim,sub}]`, `ratios[2]`, `count`, `impl` | 대상 3 | V410 |
| `xexplode` 반투명 분해도 | 판을 띄운 층마다 꺾인 지시선, 옆에 두 방식 비교, 판은 꾸밈 면 | `labels[{t,s,ref,xy,y,hi}]`, `stackNote`, `compare[{who,how,kind,s,note}]`, `dies` | 이름표 4, 비교 2 | V411 |
| `xfan` 병목 리본 부채 | 한 길목에서 굵기 = 값인 리본이 퍼짐, 받는 나라 옅게, 지도 면은 꾸밈 | `view{lon,lat}`, `at`, `atText[2]`, `total`, `maxW`, `tint`, `ribbons[{v,t,s,tone,path,lab}]`, `chips[{c,t,dx,dy}]`, `impl[2]` | 리본 2~4, 칩 4 | V412 |
| `xstepmap` 지도 위 단계 경로 | 지난 구간 초록, 지금 구간, 막힌 곳 카드 | `geo{region,margin}`, `legs[{t,at,path}]`, `now`, `blocked`, `paint`, `tags`, `card{tag,title,sub,at,w,items}` | 단계 3~5, 칩 2~4(카드 있을 때) | V413 |
| `cover` `style` F 겹친 판 표지 | 왼쪽 제목 2줄, 오른쪽 흰 판 두 장(대표 숫자 선 그래프, 덱 차례) | `title[2]`, `sub`, `kicker`, `session`, `date`, `chartTitle`, `series[{v}]`, `ticks`, `big`, `partsTitle`, `parts` | 묶음 3~5 | V414 |
| `xopen` 열기 판 | 날짜 도장, 발표 주체, 사건 한 줄, 원문 한 구절, 겨눈 대상 점선 상자, 아래 다음 물음 띠 | `date`, `who`, `event`, `quote{t,label}`, `parent{t,s}`, `group{t,tag,items[{n,s}],foot}`, `next`, `nextTag` | 겨눈 항목 5 | V415 |
| `xloop` 되짚기 고리 연표 | 지금 점에서 과거 첫 점으로 거슬러 갔다 축 따라 돌아옴, 옆 숫자 판으로 이음 | `stops[3]{d,t,s,now}`, `gaps[2]`, `band{from,to,t}`, `loopText[3]`, `side{title,sub,link,a{lab,v},b{lab,v},unit,calc[{t,v}]}` | 정거장 3, 기간 글 2, 계산 줄 3 | V416 |
| `xask` 예상 반론 문답 | 위 물음 한 줄, 두 후보를 같은 잣대로 견줌(빈 후보는 점선 칸), 아래 답 띠 | `q`, `qTag`, `a`, `aTag`, `sides[2]{t,s,tone,rows[{n,s,none}],res}` | 후보 2, 후보 줄 3 | V417 |
| `xclose` 닫기 판 | 사실(작은 원 → 큰 원), 점선 경계, 판단 한 문장과 추정 꼬리표, 만약과 그러면 | `facts{t,rows[{n,s,v}]}`, `judge{t,why,tag}`, `ifs{t,rows[{c,r}]}` | 사실 2~3, 조건 전망 2 | V418 |
| `xafter` 지난 판단과 그 뒤 실제 | 왼쪽 지난 문장 번호, 오른쪽 실제와 비교쌍과 판정, 아래 이번 판단 띠 | `then{d,t}`, `now{d,t}`, `rows[{no,was,is,pair,st}]`, `impl`, `implTag`, `implLabel` | 판단 줄 3 | V419 |
| `xhist` 두 줄 내력 사슬 | 줄마다 마디(연도, 비교쌍 칩), 두 줄 사이 번짐 화살, 아래 줄 끝 = 지금 사건 | `lanes[2]{n,s,nodes[{y,t,pair,s,now}]}`, `jump{from,to,t}` | 내력 줄 2, 마디 5 | V420 |
| `xtub` 그릇과 흐름(욕조) | 탱크 수위 두 시점, 수도꼭지, 물높이와 탈이 나는 선, 배수구, 오른쪽 읽는 법 세 줄 | `tank{t,a,b,al,bl,s}`, `tap{t,s}`, `level{t,line}`, `drain{t,s}`, `rows[{n,s}]`, `readTitle`, `impl` | 읽는 법 줄 3 | V421 |
| `xbook` 한 사람의 가계부 | 수입과 지출 막대, 넘친 칸, 대출 잔액 덩어리, 통장에서 대출로 가는 화살, 그 뒤 | `scale`, `unit`, `inc{v,t,real,l}`, `out{v,t,real,l,int,intT}`, `debt{t,v,vs,add,r0,r1,real,rateLabel}`, `bank{t,v,real,card}`, `move{t,then[]}`, `gapT`, `thenLabel` | 그 뒤 줄 3 | V422 |
| `xloan` 집 대출로 본 기한의 이익 | 위 줄 만기 띠와 끊는 사유, 아래 줄 눈금과 한도선, 연쇄 조항 사슬 | `home{t,s,right,years,unit,cuts[{at,t,s,s2}]}`, `link`, `firm{t,s,max,step,unit,limit,limitT,over,pts[{v,l,t}]}`, `chain[]`, `chainLabel`, `fix`, `fixLabel` | 끊는 사유 2, 시점 2, 사슬 3 | V423 |
| `xshop` 식당 장부 폭포 | 왼쪽 폭포(매상 → 빠지는 돈 → 남는 돈), 오른쪽 남는 돈을 펼친 폭포 | `L[{shop,firm,v,kind,s}]`, `R[{shop,firm,v,kind,s}]`, `zoomT`, `formula`, `sideA`, `sideB` | 막대 3 + 3 | V424 |
| `xpedal` 양발운전 | 페달 둘과 이름표, 오른쪽 브레이크에서 발을 못 떼는 까닭 막대와 칩 | `acc{t,s,s2,d,d2}`, `brk{t,s,s2,d,d2}`, `both`, `why`, `unit`, `bars[{y,v,l,r}]`, `own`, `becauseLabel` | 막대 3 | V425 |
| `xspice` 매운맛 단계 | 위 띠 제도 셋의 맵기, 가운데 단계 계단, 오른쪽 한 사람 예시 막대 | `taste[{n,t,lv}]`, `steps[{d,rate,cut,s}]`, `rateLabel`, `cutLabel`, `ex{t,s,unit,a{l,v},b{l,v}}` | 제도 3, 단계 3 | V426 |
| `xmodel` 입체 모형 | 배경 없는 모형 그림에 이름표, 번호, 기준선, 읽는 칸 | `img`(`"model:이름"`, 목록 `library/models/models.json`), `box[x,y,w,h]`, `labels[{p,x,y,val,t,s,a,bare,via}]`, `nums[{p,n}]`, `list[{n,t,s}]`, `lines[{p,q,t}]`, `side[{val,t}]`, `rows[{c,t,v}]`, `sx`, `impl` | 읽는 칸 3, 번호 6 | V427~V433, V436, V437, V444 |
| `xflow` 실물 관계도 | 대상마다 모형 하나, 이름 붙은 화살표로 이음, 막힌 곳은 갈색 점선과 X | `nodes[{img,x,y,w,h,t,s,ty}]`, `cards[{x,y,w,h,t,s,c}]`, `flows[{p,n,t,s,lx,ly,a,c,dash,cut}]`, `mid`, `impl` | 대상 3~4, 화살표 6 | V434, V435 |
| `xlanes` 비율 흐름도 | 한 줄기가 한 시점에서 갈라짐, 굵기 = 비율 | `stem[]`, `at`, `end`, `lanes[{v,big,t,s,c,gap}]`(합 100), `foot3[{val,t}]` | 나뉜 흐름 2~4 | V446 |
| `xpolar` 원형 달 차트 | 열두 달을 시계처럼, 두 해 견주기 | `a[12]`, `b[]`, `names[2]`, `max`, `rings[]`, `hi[]`, `side[{val,t}]` | 풀이 3 | V438 |
| `xrings` 나이테 | 고리 = 한 해, 칸 = 한 달, 색 = 값 | `years[{y,v[12]}]`, `cuts[5]`, `unit`, `side` | 해 3~7 | V439 |
| `xmonths` 월별 점 차트 | 달마다 칸, 하루 점 하나, 굵은 선 = 월평균 | `days[[날짜,값]]`, `lo`, `hi`, `ticks`, `picks[{d,val,dx,dy}]`, `side` | 짚은 날 3 | V440 |
| `xridge` 월별 분포 | 달마다 분포 한 줄 | `months[{m,v[]}]`, `lo`, `hi`, `ticks`, `hi_m`, `side` | 달 6~12 | V441 |
| `xdays` 일별 달력 | 달마다 한 줄, 하루 한 칸, 오름 초록 내림 갈색 | `days[[날짜,값]]`, `cut[2]`, `picks[{d,val,t,up}]`, `legend[4]` | 짚은 날 3 | V442 |
| `xbars` 일별 위아래 막대 | 0 위 갈색, 아래 초록, 위쪽 기간 띠 | `days[[날짜,값]]`, `lo`, `hi`, `ticks`, `bands[{from,to,t,c}]`, `picks`, `side` | 띠 5 | V443 |
| `xgrid` 연도별 월간 격자 | 가로 = 해, 세로 = 달, 20년 넘는 자료 | `from`, `v[]`, `cuts[6]`, `leg[7]`, `unit`, `marks[{y,m,val,t}]`, `side` | 짚은 칸 5 | V445 |

### 장 넘김 `transition`(장 칸) — panel · circle · blocks · tear
그 장으로 넘어올 때 색 판 두 장 밀기 · 원이 덮었다 줄기 · 계단 블록 · 종이 찢긴 가장자리로 덮기(목업 V146~V149). 장(章)이 바뀌는 곳에만, 덱 하나에 3~4번까지. 움직임 줄이기 · `?still` 에서는 바로 넘어감.

## 5판 마우스 올림 · 회차 기록 · 파생 부품(P7 · P8)
- **마우스 올림** : 발표 화면에서 차트 점 · 막대 · 지도 나라 · 도식 마디 · 숫자 칸에 마우스를 올리거나 Tab 으로 옮기면 작은 카드(흰 바탕 · 초록 테 · 최대 260px · 장 밖으로 안 나감, Esc 닫기). `?still` · `?check` · 인쇄 · 모아 보기에서는 안 뜸. 엔진이 장 자료로 만듦 — ① `labels` + `series[{name,data}]`(또는 `data`) 차트 = x 칸마다 값 · 전기 대비 · 전년 대비(월 자료) · `events` 사건 · 기준일 · 출처 ② `data-key` 항목 = 같은 이름 항목의 `text` · `desc` · `sub` · `value` ③ 숫자(`data-count`) = 값 · 최근 6개 값 ④ `data:[[이름, 값]]`(rank) = 값 · 순위 · 평균 대비. 직접 쓸 땐 장 칸 `tips{"이름": "제목|줄|줄"}`(이름 = data-key). 부품 안에서 `data-tip="제목|줄"` 을 직접 달아도 됨. 점검 「마우스 올림 없음」(확인할 것) = 차트 · 지도 · 숫자 장인데 카드가 하나도 없음.
- **회차 기록** `sessions/_history.json` : `ecs.py build` 가 회차마다 본문 장의 `[kind, layout, bg]` 를 적음(`ecs.py history` = 모든 회차 다시 적기). `ecs.py lint` 가 앞 2회차(발표일 순)에서 쓴 kind · 배치를 「앞 회차 그림」으로, 같은 덱 안 같은 kind · 배치 두 번째를 「같은 그림」으로, 바탕 있는 장이 10% 밑이면 「바탕 섞기」로 알림.
- **파생 부품** `sessions/<회차>/parts/*.js` : 손잡이 · 재료로 못 그리는 그림만, 덱당 3개까지(넘으면 「고칠 것」). 빌드가 엔진 뒤에 붙이고(같은 kind 이름이면 덮어씀) 후보함 `sessions/_candidates/<회차>/` 에 모아 `index.md` 를 다시 씀 — 사람이 보고 고른 것만 ecom-slide 정식 부품으로 옮김.

## 5판 건강 · 제약 계열 F20 (목업 V301~V318)
신약 · 임상 / 몸 · 노화 / 약값 · 제도 / 비만 · 당뇨약 / 바이오 기업 / 감염병 · 백신 6갈래 × 3종. 대부분 기존 부품(line · stairs · body · rankroll · bar · table · timeline · waffle · pills · mapspread)으로 그리고, 건강 전용 kind 4개만 새로 둠 — `hxpills`(후보 100개 알약 · 멈춘 단계 색 + 단계 사다리 범례) · `hxcal`(한 해 12칸 달력에 심사 기한 · 허가 · 보완 요구 표시) · `hxflow`(위 줄 약 · 아래 줄 돈 · 되돌려 주는 돈 점선) · `hxpipe`(후보물질 × 단계 막대 표). 칸은 `style/parts/p_healtha.js` · `p_healthb.js` 머리 주석. 회사는 공개 저장소에서 「가 회사 · 나 회사」, 약은 성분명, 로고 칸은 `ECOM.coLogo`(비공개 로고가 있으면 그림).

## 7판 새 칸 (CW49 검토 반영, 2026-11-27)
- `zoom` : `views:["전체","○○ 확대"]` + `beats:[{}]` — 처음 모습 전체, 바뀜 1 확대, 단추로 전체로 돌아감.
- `fullmap` : `areas:[{id:"SA-04", tone|color, label(범례), text(이름표), dx, dy}]` 1단계 행정구역 색칠(지금 SA-04 사우디 동부주, `geo/admin1-SA-04.json`). 이름표는 흰 네모 없이 글자 + 흰 테두리, 범례 14.5px. 지도는 준비된 뒤 한 번에 나타남.
- `structure` hier : 위 칸과 위 선부터 차례로 나타남. `chainfire` : 카드가 처음엔 숨고 차례로 나타남.
- `tree` : 잎 앞 점 하나, 갈래 `tone`(main|dark|g65|cmp|warn|#hex). topdown 갈래 `icon:"tf:코드"`.
- `hub` branch : tone 없으면 한 색, 상자 위 장식 선 없음, 노드 `icon:"tf:코드"`.
- `line` box : 제목 칩이 연한 상자 안 머리, 상자 크기를 글에 맞춤(넘침 없음).
- `discuss` qcards : `topics[{title, q, options:["찬성","반대"]}]` 고를 답 알약(2~4개, 누르면 +1, Shift −1). 없으면 손들기.
- `headline` stack : `items[{date, title, src, text}]` — 매체 이름은 글 끝 작은 회색 괄호(번호, 매체 머리줄 없음).
- `axis` cards : `left.icon`, `right.icon` 에 `tf:` 국기.
- `scseat` : `rounds[{label, parties[{name, seats, tone}], sub}]` + `majorityText` — 의석 반원 두 회차 나란히.
- 공통 : `foot.notes` 항목 `{t, at}` = 본문 번호 표시. 말풍선이 본문과 같은 말이면 띄우지 않음. 마지막 장 움직임 약 ⅓ 짧게. 점검 「상자 글 넘침」「칸 겹침(둥근 카드끼리 붙음 포함, 한 판을 둘로 나눈 칸과 틈이 1px 넘는 타일 줄은 뺌)」「각주 표시 자리」 = 고칠 것. `line` 시사점 상자가 줄바꿈으로 그림 칸 아래를 넘으면 그림 칸 안에서 넓히고 그래도 넘으면 위로 올림.

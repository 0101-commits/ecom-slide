# 13판 회귀 시험 — 지적받은 덱에서 새 점검이 지적 장을 잡는 몫, 고친 덱에서 괜한 걸림을 센다(6권 C07 ⑤).
# 덱과 지적 목록은 작업 저장소(비공개)에 있으므로 경로를 인자로 받는다. 공개 저장소에는 이 스크립트만 둔다.
# 실행: python -X utf8 tools/regress13.py --lib <ecom-slide 저장소> --deck <지적받은 deck.json> [--outline <outline.json>]
#        --fb <지적 jsonl> --round <지적 회차 이름> [--fixed <고친 deck.json>] [--out <보고 md>]
# 지적 jsonl 한 줄 = {"round", "no", "slide": "22장", "type": 지적 유형, "stage": ①~④, "quote"}
import argparse, collections, json, re, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--lib", required=True)
ap.add_argument("--deck", required=True)
ap.add_argument("--outline", default="")
ap.add_argument("--fb", required=True)
ap.add_argument("--round", required=True)
ap.add_argument("--fixed", default="")
ap.add_argument("--out", default="")
a = ap.parse_args()
LIB = Path(a.lib)
sys.path.insert(0, str(LIB / "skill" / "ecom-slide" / "scripts"))
import ecs13  # noqa: E402

# 지적 유형 → 그 유형을 잡는 점검 이름(글 점검 = deck.json 만 보고 하는 것. 화면 점검은 판마다 엔진이 달라 따로)
TYPE_CHECKS = {
    "헤드 뜻·인과·보고서체 다시 쓰기": {"헤드 절 쉼표", "헤드 입말", "헤드 단서", "헤드 숫자 많음", "AI 말투"},
    "헤드·장 앞뒤 이음": {"받는 말 없음", "남긴 물음과 받는 물음 어긋남", "주제 끊김"},
    "처음 보는 개념 풀이 없음": {"되물음 이게 뭐야", "개념 장 없는 큰 용어"},
    "숫자 기준·정체 없음": {"되물음 뭐의", "되물음 누구", "되물음 언제"},
    "값의 시점": {"되물음 언제"},
    "뜻·사실 맞는지 확인 질문": {"되물음 뭐의", "되물음 누구", "되물음 이게 뭐야"},
    "구조화·도식 다시(사유 없음)": {"장 설계 카드 없음", "관계와 도식 안 맞음", "영역 판 없음", "좌우 다른 차트", "빈 값 차트", "쓰지 않는 도식"},
    "그림 종류 제안(vs, 도넛, 계보 등)": {"결론 없는 비교", "관계와 도식 안 맞음"},
    "지도·주제 그림 필요": {"관계와 도식 안 맞음", "국기 섞임"},
    "영역 구분·좌우 다른 차트": {"영역 판 없음", "좌우 다른 차트"},
    "Implication 상자(이름·개수·모양)": {"결론 없는 비교", "Implication 항목 1개"},
    "같은 내용 중복·불필요 요소": {"같은 핵심어 두 장"},
    "장 순서·부록·삭제·새 장": {"주제 끊김", "개념 장 없는 큰 용어", "같은 핵심어 두 장", "날짜 역순, 헤드에 날짜 없음"},
    "각주·출처·단위·범례·영역 이름": {"꼬리표 단위", "원글 말"},
    "용어·표현 정확성": {"AI 말투", "되물음 누구"},
    "로고 표시": {"국기 섞임"},   # 지적 유형 「로고 …」 (공개 검사: 원래 유형 이름을 이어 쓰면 고객명 해시와 겹쳐 이름을 바꿔 둠)
    "색·모양이 편·뜻과 안 맞음": {"노란 강조", "빗금 막대"},
    "차트 크기·견줌 구성·값 추가": {"빈 값 차트", "결론 없는 비교"},
}


def norm_type(t):
    return "로고 표시" if t.startswith("로고") else t


def run_checks(deck, outline=None):
    iss = []
    def add(i, item, sev, msg):
        iss.append({"slide": i, "item": item, "sev": sev, "msg": msg})
    gl = (json.loads((LIB / "terms" / "glossary.json").read_text(encoding="utf-8")) or {}).get("words", {})
    ecs13.head_checks(deck, add, gl)
    ecs13.design_checks(deck, LIB, add, gl)
    ecs13.text_rules(deck, add)
    # 4권 AI 말투, 출처는 ecs.py lint 몫 — 여기서는 tone.json 낱말만 셈
    tone = json.loads((LIB / "rules" / "tone.json").read_text(encoding="utf-8"))
    words = [(re.compile(w["re"] if "re" in w else re.escape(w["w"])), w.get("sev", "확인할 것")) for w in tone.get("words", []) if isinstance(w, dict) and (w.get("w") or w.get("re"))]
    for i, s in enumerate(deck.get("slides", []), 1):
        txt = ecs13.body_text(s)
        for rx, sev in words:
            if rx.search(txt):
                add(i, "AI 말투", sev, rx.pattern)
                break
    if outline:
        pl = []
        def addp(i, item, sev, msg):
            pl.append({"slide": i, "item": item, "sev": sev, "msg": msg})
        ecs13.plan_checks(outline, addp, gl)
        iss += [x for x in pl if x["item"] not in {y["item"] for y in iss if y["slide"] == x["slide"]}]
    return iss


deck = json.loads(Path(a.deck).read_text(encoding="utf-8"))
outline = json.loads(Path(a.outline).read_text(encoding="utf-8")) if a.outline else None
iss = run_checks(deck, outline)
fb = [json.loads(l) for l in Path(a.fb).read_text(encoding="utf-8").splitlines() if l.strip()]
fb = [r for r in fb if r.get("round") == a.round]
by_slide = collections.defaultdict(set)
for x in iss:
    by_slide[x["slide"]].add(x["item"])

rows, caught, anyflag, scope = [], 0, 0, 0
per_type = collections.defaultdict(lambda: [0, 0])
for r in fb:
    m = re.match(r"\D*(\d+)", str(r.get("slide", "")))
    if not m:
        continue
    n = int(m.group(1))
    t = norm_type(r.get("type", ""))
    want = TYPE_CHECKS.get(t)
    got = by_slide.get(n, set())
    hit = bool(want and (want & got))
    if want:
        scope += 1
        per_type[t][0] += 1
        per_type[t][1] += hit
        caught += hit
    anyflag += bool(got)
    rows.append((r.get("no"), n, t, bool(want), hit, ", ".join(sorted(got))[:80]))

L = [f"# 13판 회귀 시험: {a.round}", "",
     f"- 덱 {Path(a.deck).name}, 지적 {len(fb)}행(장 번호가 있는 행 {len(rows)}).",
     f"- 글 점검(deck.json 만 보고 하는 점검)이 맡는 유형의 지적 {scope}행 중 그 장에서 맞는 유형 점검이 걸린 행 {caught}행({round(100 * caught / max(1, scope))}%).",
     f"- 지적 장에 아무 새 점검이라도 걸린 행 {anyflag}/{len(rows)}.",
     f"- 새 점검 전체 걸림: 고칠 것 {sum(1 for x in iss if x['sev'] == '고칠 것')}, 확인할 것 {sum(1 for x in iss if x['sev'] != '고칠 것')}.", "",
     "| 유형 | 맡는 지적 | 걸림 |", "|---|---|---|"]
for t, (n, h) in sorted(per_type.items(), key=lambda x: -x[1][0]):
    L.append(f"| {t} | {n} | {h} |")
L += ["", "| 번호 | 장 | 유형 | 글 점검 몫 | 걸림 | 그 장에 걸린 점검 |", "|---|---|---|---|---|---|"]
for no, n, t, w, h, g in rows:
    L.append(f"| {no} | {n} | {t} | {'예' if w else '아니오'} | {'예' if h else ''} | {g} |")
if a.fixed:
    fx = json.loads(Path(a.fixed).read_text(encoding="utf-8"))
    fi = run_checks(fx)
    c = collections.Counter((x["sev"], x["item"]) for x in fi)
    L += ["", f"## 고친 덱의 걸림({Path(a.fixed).name}, 장 {len(fx.get('slides', []))})", "",
          f"고칠 것 {sum(v for (s, _), v in c.items() if s == '고칠 것')}, 확인할 것 {sum(v for (s, _), v in c.items() if s != '고칠 것')}.", "",
          "| 수준 | 점검 | 건수 |", "|---|---|---|"] + [f"| {s} | {i} | {v} |" for (s, i), v in sorted(c.items())]
    for x in fi:
        if x["sev"] == "고칠 것":
            L.append(f"- 고칠 것: {x['slide']}장 {x['item']} — {x['msg'][:80]}")
out = "\n".join(L) + "\n"
if a.out:
    Path(a.out).write_text(out, encoding="utf-8")
print(out[:1800])

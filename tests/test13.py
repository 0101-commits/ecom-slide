# 13판 점검 시험(합성 계획표와 덱, 공개 주제) — python -X utf8 tests/test13.py
# 계획 문(날짜 역순, 주제 끊김, 이어지는 장, 남긴 물음), 헤드 점검, 설계 문(같은 관계 같은 배치, 이어지는 장 같은 도식)이
# 걸려야 할 곳에서 걸리고 고친 꼴에서는 안 걸리는지 본다.
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skill" / "ecom-slide" / "scripts"))
import ecs13  # noqa: E402
import ecs  # noqa: E402


def run(fn, first, *rest):
    """plan_checks(outline, add, gl, src), head_checks(deck, add, gl), design_checks(deck, lib, add, gl) 꼴에 맞춰 add 를 끼움"""
    out = []
    add = lambda i, item, sev, msg: out.append((i, item, sev))
    if fn is ecs13.design_checks:
        fn(first, rest[0], add, *rest[1:])
    else:
        fn(first, add, *rest)
    return out


def has(out, item, slide=None):
    return any(x[1] == item and (slide is None or x[0] == slide) for x in out)


def sl(group, topic, head, role, date="", ask="", leave="", why="이 장이 하는 일"):
    return {"kind": "blocks", "eyebrow": {"group": group, "topic": topic}, "head": head, "role": role, "date": date, "ask": ask, "leave": leave, "why": why}


G = "물가 충격"
chain = [{"group": "들어가며", "ask": "무엇이 일어났나", "answer": "환율 급등"}, {"group": G, "ask": "환율 급등은 어디서 왔나", "answer": "수입 물가와 금리 경로"}, {"group": "다음", "ask": "한국은", "answer": "두 경로"}]
open_ = sl("들어가며", "환율 급등", "원/달러 환율이 한 달 동안 1,450원까지 오르며 수입 물가와 금리 전망이 함께 바뀌었음", "열기", "2026.10.01")
def board_slides(order, drop_date_head=False):
    a = sl(G, "수입 물가 상승 경로", "환율 급등에 이어 원유와 원자재 수입 물가가 오르자 생산자 물가가 먼저 움직이는 구조가 드러남", "구조", "2026.10.05", ask="왜 물가가 오르나", leave="정부는 어떻게 대응했나")
    b = sl(G, "수입 물가 대응 정책", "같은 수입 물가 경로를 막기 위해 정부는 유류세 인하와 비축유 방출로 대응해 물가 상승 폭을 줄임", "파급", "2026.10.20", ask="정부는 어떻게 대응했나", leave="중앙은행은 어땠나")
    h = "중앙은행은 금리를 동결하며 환율 흐름을 지켜보는 쪽을 택했고 시장은 인하 기대를 늦춤" if drop_date_head else "앞서 10월 12일 중앙은행은 금리를 동결하며 환율 흐름을 지켜보는 쪽을 택했고 시장은 인하 기대를 늦춤"
    c = sl(G, "중앙은행 금리 동결", h, "구조", "2026.10.12", ask="중앙은행은 어땠나", leave="결과는")
    d = sl(G, "물가 결과", "대응이 겹치자 소비자 물가 상승률은 3%대 초반에서 멈췄고 다음 물음은 한국 수출에 미칠 영향임", "이어짐", "2026.10.31", ask="결과는", leave="한국 수출은")
    e = sl("다음", "한국 수출 경로", "물가가 멈춘 뒤에도 환율이 높게 남아 한국 수출 기업의 원화 환산 매출이 늘어나는 경로가 남음", "개념", "2026.11.02", ask="한국 수출은")
    order_map = {"주제순": [a, b, c, d], "날짜순": [a, c, b, d]}
    return [open_] + order_map[order] + [e]


ok = True
def check(cond, label):
    global ok
    print(("  통과 " if cond else "  실패 ") + label)
    ok &= bool(cond)

print("계획 문")
o = run(ecs13.plan_checks, {"meta": {"chain": chain}, "slides": board_slides("주제순")}, {}, False)
check(not has(o, "날짜 역순, 헤드에 날짜 없음"), "주제순 + 헤드에 「앞서 10월 12일」 → 날짜 역순 안 걸림")
o2 = run(ecs13.plan_checks, {"meta": {"chain": chain}, "slides": board_slides("주제순", drop_date_head=True)}, {}, False)
check(has(o2, "날짜 역순, 헤드에 날짜 없음", 4), "헤드 날짜를 빼면 4장 날짜 역순 걸림(고칠 것)")
o3 = run(ecs13.plan_checks, {"meta": {"chain": chain}, "slides": board_slides("날짜순")}, {}, False)
check(has(o3, "주제 끊김"), "날짜순(수입 물가 → 동결 → 수입 물가 대응) → 주제 끊김 걸림")
check(not has(o, "주제 끊김"), "주제순 → 주제 끊김 안 걸림")
check(not has(o, "물음 사슬 빈칸"), "chain 이 차면 물음 사슬 빈칸 안 걸림")
o4 = run(ecs13.plan_checks, {"meta": {}, "slides": board_slides("주제순")}, {}, False)
check(has(o4, "물음 사슬 빈칸", 0), "chain 이 없으면 물음 사슬 빈칸")
s_noreason = board_slides("주제순"); s_noreason[2]["why"] = ""
check(has(run(ecs13.plan_checks, {"meta": {"chain": chain}, "slides": s_noreason}, {}, False), "있는 이유 빈칸", 3), "why 빈 장 → 있는 이유 빈칸")
s_noc = board_slides("주제순"); s_noc[4]["role"] = "따지기"
check(has(run(ecs13.plan_checks, {"meta": {"chain": chain}, "slides": s_noc}, {}, False), "이어지는 장 없음", 5), "묶음 끝이 이어짐이 아니면 이어지는 장 없음")
s_q = board_slides("주제순"); s_q[2]["ask"] = "배당 성향은"
check(has(run(ecs13.plan_checks, {"meta": {"chain": chain}, "slides": s_q}, {}, False), "남긴 물음과 받는 물음 어긋남", 3), "앞 장 leave 와 다음 장 ask 가 안 겹치면 어긋남")

s_op = board_slides("주제순")
o5 = run(ecs13.plan_checks, {"meta": {"chain": chain}, "slides": s_op}, {}, False)
check(has(o5, "열기 장 없음", 2) and has(o5, "닫기 장 없음"), "묶음에 열기 장이 없고 덱 끝이 닫기 장이 아니면 열기 장 없음, 닫기 장 없음(확인할 것)")
s_ok = board_slides("주제순"); s_ok[1]["role"] = "열기"; s_ok[-1]["role"] = "닫기"; s_ok[-1]["eyebrow"] = {"group": G, "topic": "닫기"}
o6 = run(ecs13.plan_checks, {"meta": {"chain": chain}, "slides": s_ok}, {}, False)
check(not has(o6, "열기 장 없음", 2) and not has(o6, "닫기 장 없음"), "묶음 첫 장을 열기로, 마지막 장을 닫기로 두면 안 걸림")
s_dc = board_slides("주제순") + [{"kind": "discuss", "eyebrow": {"group": G, "topic": "토의"}, "head": "x", "role": "토의"}]
check(not has(run(ecs13.plan_checks, {"meta": {"chain": chain}, "slides": s_dc}, {}, False), "닫기 장 없음"), "덱 끝이 토의 장이면 닫기 장 없음 안 걸림")

print("그림 틀 칸 한도와 비유 이름표")
def lint_of(sl_):
    return ecs.lint3({"meta": {"cover": "A"}, "slides": [sl_]}, ROOT)
over = {"kind": "xask", "eyebrow": {"group": G, "topic": "t"}, "head": "x", "q": "q", "a": "a", "sides": [{"t": "A", "s": "s", "rows": [{"n": "1", "s": "1"}] * 4, "res": "r"}, {"t": "B", "s": "s", "rows": [{"n": "1", "s": "1"}], "res": "r"}]}
check(any(x["item"] == "칸 한도" and "후보 줄 4" in x["msg"] for x in lint_of(over)), "xask 후보 줄 4개 → 칸 한도(안쪽 목록 한도)")
over2 = {"kind": "xhist", "eyebrow": {"group": G, "topic": "t"}, "head": "x", "lanes": [{"n": "a", "nodes": [{"y": "1", "t": "t"}] * 6}, {"n": "b", "nodes": [{"y": "1", "t": "t"}]}]}
check(any(x["item"] == "칸 한도" and "마디 6" in x["msg"] for x in lint_of(over2)), "xhist 마디 6개 → 칸 한도")
mt = {"kind": "xpedal", "eyebrow": {"group": G, "topic": "t"}, "head": "x", "acc": {"t": "액셀"}, "brk": {"t": "브레이크 = 국채 매입"}, "bars": [{"y": "a", "v": 1, "l": "1", "r": "1"}]}
r = lint_of(mt)
check(any(x["item"] == "비유 이름표" and "acc.t" in x["msg"] for x in r) and not any(x["item"] == "비유 이름표" and "brk.t" in x["msg"] for x in r), "비유 이름표에 「=」 없으면 확인할 것, 있으면 안 걸림")

print("헤드 점검")
deck = {"slides": [sl(G, "가", "환율이 1,450원까지 올랐고, 수입 물가는 3% 늘었음", "구조"), sl(G, "나", "환율이 1,450원까지 오르자 수입 물가가 3% 늘어남", "구조")]}
h = run(ecs13.head_checks, deck, {})
check(has(h, "헤드 절 쉼표", 1) and not has(h, "헤드 절 쉼표", 2), "「올랐고,」 걸림, 「오르자」 안 걸림")
check(not run(ecs13.head_checks, {"slides": [sl(G, "가", "재고, 보고, 투자, 적자를 한 표로 견주면 손실 구조가 보임", "구조")]}, {}), "명사 나열 쉼표(재고, 보고, 투자, 적자)는 안 걸림")

print("설계 문")
def bs(rel, lay, role="구조"):
    return {"kind": "blocks", "layout": lay, "eyebrow": {"group": G, "topic": rel}, "head": "가나다", "blocks": [{"type": "nodes"}, {"type": "impl", "items": ["a", "b"]}], "brief": {"rel": rel, "msg": "m", "role": role}}
lib = ROOT
v = ecs.lint_var({"slides": [bs("R07 원인", "T80B20"), bs("R07 원인", "T80B20")]}, lib)
check(any(x["item"] == "같은 관계 같은 배치" for x in v), "같은 관계가 같은 배치로 이어지면 걸림")
v2 = ecs.lint_var({"slides": [bs("R07 원인", "T80B20"), bs("R07 원인", "T70B30")]}, lib)
check(not any(x["item"] == "같은 관계 같은 배치" for x in v2), "배치를 바꾸면 안 걸림")
d = run(ecs13.design_checks, {"slides": [bs("R07 원인", "T80B20", "이어짐"), bs("R18 두 경로", "full"), bs("R07 원인", "T70B30", "이어짐")]}, lib, {})
check(has(d, "이어지는 장 같은 도식", 3), "이어지는 장 둘이 같은 관계면 걸림")
d2 = run(ecs13.design_checks, {"slides": [{"kind": "blocks", "eyebrow": {"group": G}, "head": "x", "blocks": [{"type": "versus"}], "brief": {"rel": "R11 통제와 대응", "msg": "m"}}]}, lib, {})
check(has(d2, "관계와 도식 안 맞음", 1), "R11(두 줄 시간 축)을 versus 로 그리면 관계와 도식 안 맞음")
print("용어 풀이, 입체 모형")
g = ecs.lint13({"slides": [{"kind": "blocks", "eyebrow": {"group": G, "topic": "금리", "basis": "2026.12"}, "head": "단기금리 상승", "blocks": [{"type": "nodes", "items": [{"t": "SOFR 상승"}]}]}]}, ROOT)
check(any("SOFR" in x["msg"] and "사전 풀이" in x["msg"] for x in g), "사전의 새 낱말은 통과시키지 않고 풀이를 붙여 알림")
fm = ecs.fill_models({"img": "model:bank", "t": "model 값"}, lib)
check(fm["img"].startswith("data:image/webp;base64,") and fm["t"] == "model 값", "model:이름 은 그림으로, 다른 글은 그대로")
check(ecs.fill_models("model:bank", lib, "../library/models") == "../library/models/bank.webp", "공개 갤러리는 파일로 이음")
print("사실 등급, 그림 점검, 그림 후보, 소재")
import ecs_plan
def pl(fn, deck, x):
    out = []
    add = lambda i, item, sev, msg: out.append((i, item, sev, msg))
    fn(deck, x, add, ecs13.head_of, ecs13.body_text) if fn is ecs_plan.fact_checks else fn(deck, x, add)
    return out
F0 = {"a": {"value": 12.5, "unit": "%", "source": "메르 블로그"}, "b": {"value": 30, "unit": "조 원", "source": "한국은행", "st": "확인"}}
def bl(head, item, **k):
    return {"slides": [{"kind": "blocks", "head": head, "blocks": [{"type": "nodes", "items": [{"t": item}]}], **k}]}
check(has(pl(ecs_plan.fact_checks, bl("점유율은 12.5%임", "x"), F0), "블로그 숫자", 1), "헤드의 블로그 숫자가 걸림")
check(any(x[2] == "고칠 것" for x in pl(ecs_plan.fact_checks, bl("x", "점유율 12.5%", brief={"facts": ["a"]}), F0)), "본문의 블로그 숫자에 추정이 없으면 고칠 것")
check(not has(pl(ecs_plan.fact_checks, bl("30조 원", "점유율 12.5%(추정)"), F0), "블로그 숫자"), "추정을 붙인 본문과 확인 등급 헤드는 통과")
check(not has(pl(ecs_plan.fact_checks, bl("2012.5%와 112.5%", "x"), F0), "블로그 숫자"), "다른 숫자의 일부는 걸리지 않음")
bad = {"slides": [{"kind": "xmodel", "img": "model:racks", "compare": True, "scale": {"n": 10, "per": 20, "total": 300}}, {"kind": "xflow", "flows": [{"t": ""}]}, {"kind": "xlanes", "lanes": [{"v": 50}, {"v": 30}]},
                  {"kind": "xflow", "flows": [{"t": "", "with": 2}, {"t": "배분"}]}, {"kind": "xmodel", "img": "model:columns", "compare": True, "lines": [1], "scale": {"n": 23, "per": .1, "total": 2.3}}]}
pc = pl(ecs_plan.pic_checks, bad, lib)
check(all(has(pc, n, i) for n, i in (("모형 개수", 1), ("비교 모형", 1), ("관계도 화살표", 2), ("비율 합", 3))), "일부러 틀린 그림 넷이 모두 걸림")
check(not has(pc, "관계도 화살표", 4) and not [x for x in pc if x[0] == 5], "이름을 같이 쓰는 화살표와 맞는 모형은 통과")
MK = {"V1": {"kind": "xmodel"}, "V2": {"kind": "xflow"}}
def pplan(o):
    out = []
    ecs_plan.pic_plan(o, MK, lambda i, item, sev, msg: out.append((i, item, sev, msg)), ecs13.is_body)
    return out
pp = pplan({"slides": [{"kind": "blocks", "pics": [{"mock": "V1", "why": "크기"}]}, {"kind": "blocks", "pics": [{"mock": "V1", "why": "크기"}, {"mock": "V2", "why": "관계"}]}]})
check(has(pp, "그림 후보", 1) and not has(pp, "그림 후보", 2), "그림 후보가 하나면 걸리고 둘이면 통과")
rs = ecs_plan.rss_items("<item><category><![CDATA[경제]]></category><title><![CDATA[제목]]></title><guid>https://blog.naver.com/x/224527449434</guid><pubDate>Wed, 23 Dec 2026 08:22:38 +0900</pubDate></item>")
check(rs and rs[0]["id"] == "224527449434" and rs[0]["date"] == "2026.12.23", "새 글 목록에서 번호와 날짜를 읽음")
tr = ecs_plan.parse_rows("| 장 | 구분 | 원문 | 바꿀 말 | 이유 |\n|---|---|---|---|---|\n| 3 | 용어 | 총차입 | 총차입금 | 표준 |", "총차입 규모")
check(len(tr) == 1 and tr[0]["slide"] == 3 and tr[0]["found"], "제미나이 표에서 고칠 줄을 읽음")
FC = lambda d, f=F0: pl(ecs_plan.fact_checks, d, f)
fixes = lambda out: [x for x in out if x[1] == "블로그 숫자" and x[2] == "고칠 것"]
check(fixes(FC({"slides": [{"kind": "xmodel", "head": "x", "scale": {"fact": "a"}}]})), "블로그 값으로 그림 크기를 정하면 글에 없어도 걸림")
check(fixes(FC({"slides": [{"kind": "xbars", "head": "x", "data": [{"v": 12.5}], "brief": {"facts": ["a"]}}]})), "그림 자료의 블로그 값이 걸림")
check(fixes(FC(bl("금리 5%임", "x", brief={"facts": ["c"]}), {"c": {"value": 5, "unit": "%", "st": "블로그"}})), "적어 둔 한 자리 값도 찾음")
check(has(FC(bl("3.5% 하락", "x"), {"c": {"value": -3.5, "unit": "%", "st": "블로그"}}), "블로그 숫자", 1), "음수 값은 부호 없는 글에서도 찾음")
check(has(FC(bl("x", "점유율 12.5% " + "가" * 60 + " 다른 값은 추정"), F0), "블로그 숫자", 1), "먼 곳의 추정은 인정하지 않음")
odd = FC(bl("x", "y"), {"c": {"value": 55, "st": "원글"}})
check(has(odd, "모르는 사실 등급") and not has(odd, "사실 등급 없음"), "모르는 등급은 등급 없음과 나눠 알림")
check(has(pl(ecs_plan.pic_checks, {"slides": [{"kind": "xlanes", "lanes": [{"v": "60%"}]}]}, lib), "비율 합", 1) and has(pplan({"slides": [{"kind": "blocks", "pics": ["V1", "V2"]}]}), "그림 후보", 1), "모양이 틀린 값도 멈추지 않고 알림")
sw = ecs_plan.swap
check(sw("총차입 규모, 총차입금", "총차입", "총차입금") == "총차입금 규모, 총차입금" and sw("금리와 기준금리", "금리", "기준금리") == "기준금리와 기준금리", "이미 바뀐 자리는 두 번 바꾸지 않음")
import tempfile
with tempfile.TemporaryDirectory() as td:
    tp = Path(td); (tp / "work").mkdir(); tf = tp / "work" / "terms.json"; ans = tp / "a.md"
    dk = {"slides": [{"head": "총차입 규모"}]}
    vt = lambda s: [("head", s["head"])]
    check("error" in ecs_plan.terms_apply(tp, dk), "검수 파일이 없으면 오류 문구")
    ans.write_text("| 1 | 용어 | 총차입 | 총차입금 | 표준 |", encoding="utf-8"); ecs_plan.terms(tp, dk, vt, answer=ans)
    q = json.loads(tf.read_text(encoding="utf-8")); q[0]["do"] = "채택"; tf.write_text(json.dumps(q), encoding="utf-8")
    ans.write_text("표 없음", encoding="utf-8")
    check("error" in ecs_plan.terms(tp, dk, vt, answer=ans) and json.loads(tf.read_text(encoding="utf-8"))[0]["do"] == "채택", "못 읽은 답이 적어 둔 판단을 지우지 않음")
    ecs_plan.terms_apply(tp, dk); ecs_plan.terms_apply(tp, dk)
    check(dk["slides"][0]["head"] == "총차입금 규모", "두 번 반영해도 글이 그대로")
with tempfile.TemporaryDirectory() as td:
    (Path(td) / "용어사전.md").write_text("| ID | 뜻 | 회사 | ECOM | 화면 | 대외 | 쓰지 않는 말 | 등급 | 근거 |\n|---|---|---|---|---|---|---|---|---|\n| 경제.x | 뜻 | 가 | 총차입금 | 가 | 가 | 총차입, 빚 | 고침 | - |\n", encoding="utf-8")
    check(len(ecs_plan.dict_clash({"words": {"총차입": "뜻", "총차입금": "뜻"}}, td)) == 1 and not ecs_plan.dict_clash({"words": {"총차입": ""}}, td + "/없음"), "두 사전의 이름이 다르면 알리고, 폴더가 없으면 건너뜀")
print("모두 통과" if ok else "실패 있음")
sys.exit(0 if ok else 1)

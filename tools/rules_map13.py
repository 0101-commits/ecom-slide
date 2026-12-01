# 13판 규칙 대조표 — 12판까지의 규칙 문서(rules/v12/)에서 규칙마다 옛 번호를 붙이고,
# 새 6권(rules/1_story.md … 6_check.md)의 규칙 카드 「옛 자리:」 줄에 모두 들어 있는지 센다.
# 실행: python -X utf8 tools/rules_map13.py [--write]   (--write 면 rules/map13.md 를 새로 씀)
# 옛 번호: P = plan.md, W = write.md(번호 규칙), Q = 판별 질문, T = AI 말투 유형, G = design_grammar.md, K = 옛 SKILL.md
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT / "rules" / "v12"
NEW = [ROOT / "rules" / f for f in ("1_story.md", "2_head.md", "3_design.md", "4_body.md", "5_screen.md", "6_check.md")]


def short(s, n=46):
    s = re.sub(r"\*\*|`", "", s).strip(" -|")
    return s[:n] + ("…" if len(s) > n else "")


def sect_key(h):
    h = re.sub(r"^#+\s*", "", h)
    h = re.sub(r"\(.*?\)", "", h)
    return re.sub(r"\s+", "", h)[:6]


def old_ids():
    out = []
    # plan.md
    sec = ""
    for ln in (OLD / "plan.md").read_text(encoding="utf-8").splitlines():
        if ln.startswith("#"):
            sec = ln
            if "메르식 이야기 흐름" in ln:
                out.append(("P:메르표", "메르 글 자리별 집계 표와 차례 경향"))
            continue
        m = re.match(r"^(\d+)\. (.*)", ln)
        if m and "덱 짜기" in sec:
            out.append((f"P{m.group(1)}", short(m.group(2))))
        elif m and "큰 흐름" in sec:
            out.append((f"P:큰.{m.group(1)}", short(m.group(2))))
        elif m and "질문 카드" in sec and m.group(1) == "1":
            out.append(("P:질문", "질문 카드 4문항"))
        elif ln.startswith("| 열기 | `kpi`"):
            out.append(("P:자리표", "자리별 화면 종류 후보 표"))
        elif ln.startswith("- ") and sec.startswith("## "):
            k = {"## 큰 흐름": "큰", "## 장마다": "장", "## 숫자": "숫자", "## 분량 · 시간": "분량"}.get(sec.strip())
            if k:
                n = sum(1 for i, _ in out if i.startswith(f"P:{k}.b")) + 1
                out.append((f"P:{k}.b{n}", short(ln[2:])))
    # write.md
    sec = ""
    for ln in (OLD / "write.md").read_text(encoding="utf-8").splitlines():
        if ln.startswith("#"):
            sec = ln
            if ln.startswith("## 한 겹"):
                out.append(("W:한겹", "자리별 문체와 길이 표"))
            if ln.startswith("## 구조화 점검"):
                out.append(("W:구조화점검", "구조화 점검 5항목 표"))
            continue
        m = re.match(r"^(\d+)\. (.*)", ln)
        if m and "판별 질문" in sec:
            out.append((f"Q{m.group(1)}", short(m.group(2))))
        elif m and ("고친 방식" in sec):
            out.append((f"W{m.group(1)}", short(m.group(2))))
        elif m and "고친 글 반영" in sec:
            if m.group(1) == "1":
                out.append(("W:고친글절차", "고친 글 반영 절차 3단계"))
        elif re.match(r"^\| T\d+", ln):
            t = re.match(r"^\| (T\d+)", ln).group(1)
            out.append((t, short(ln.split("|")[1])))
        elif ln.startswith("- ") and not sec.startswith("## 개정"):
            k = sect_key(sec)
            n = sum(1 for i, _ in out if i.startswith(f"W:{k}.")) + 1
            out.append((f"W:{k}.{n}", short(ln[2:])))
    # design_grammar.md
    sec = 0
    for ln in (OLD / "design_grammar.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^## (\d+)\. (.*)", ln)
        if m:
            sec = int(m.group(1))
            if sec <= 7:
                out.append((f"G{sec}", short(m.group(2))))
            continue
        if sec >= 8 and ln.startswith("- "):
            n = sum(1 for i, _ in out if i.startswith(f"G{sec}.")) + 1
            out.append((f"G{sec}.{n}", short(ln[2:])))
    # 옛 SKILL.md 4~6절
    sec = ""
    for ln in (OLD / "SKILL_12.md").read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            sec = ln[3:5].strip(". ")
            continue
        if sec in ("4", "5", "6") and ln.startswith("- "):
            n = sum(1 for i, _ in out if i.startswith(f"K{sec}.")) + 1
            out.append((f"K{sec}.{n}", short(ln[2:])))
    return out


def new_refs():
    refs = {}
    for f in NEW:
        if not f.exists():
            continue
        card = ""
        for ln in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^### (\S+)", ln)
            if m:
                card = m.group(1)
            m = re.search(r"옛 자리:\s*(.+)", ln)
            if m and card:
                for x in re.split(r"[,\s]+", m.group(1).strip()):
                    x = x.strip("`.;")
                    if x:
                        refs.setdefault(x, []).append(card)
    return refs


ids = old_ids()
refs = new_refs()
known = {i for i, _ in ids}
miss = [(i, s) for i, s in ids if i not in refs]
stray = sorted(x for x in refs if x not in known and not x.startswith("새") and x != "없음")
print(f"옛 규칙 {len(ids)}개, 새 카드에 있음 {len(ids) - len(miss)}개, 빠짐 {len(miss)}개, 모르는 옛 번호 {len(stray)}개")
for i, s in miss:
    print("  빠짐", i, s)
for x in stray:
    print("  모르는 번호", x, refs[x])
if "--list" in sys.argv:
    for i, s in ids:
        print(i, "|", s)
if "--write" in sys.argv:
    L = ["# 12판 → 13판 규칙 대조표", "", "`tools/rules_map13.py --write` 가 만듦. 옛 번호 = 12판까지 규칙 문서(`rules/v12/`)의 자리, 새 카드 = 13판 6권의 규칙 카드 번호.", "",
         f"옛 규칙 {len(ids)}개 중 새 카드에 있음 {len(ids) - len(miss)}개, 빠짐 {len(miss)}개.", "",
         "| 옛 번호 | 옛 규칙(앞부분) | 13판 카드 |", "|---|---|---|"]
    for i, s in ids:
        L.append(f"| {i} | {s.replace('|', '/')} | {', '.join(refs.get(i, ['(빠짐)']))} |")
    (ROOT / "rules" / "map13.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("썼음 rules/map13.md")
sys.exit(1 if miss else 0)

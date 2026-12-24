# 6판 새 주제 시험 점검 — tests/topics6/T*.json 을 화면 점검(check5) + 글 점검(lint3)으로 돌려 덱마다 「새 코드 필요」 장과 「고칠 것」을 셈
# 실행: python -X utf8 tools/topics6.py [--shots] [--out <폴더>] [--only T1,T5]
# 화면 점검이 돌지 않은 덱(브라우저 실패 · 엔진 오류)은 지난 결과를 읽지 않고 실패로 적고, 하나라도 있으면 끝 코드 1
import argparse, json, subprocess, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skill" / "ecom-slide" / "scripts"))
import ecs  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--shots", action="store_true")
ap.add_argument("--out", default=str(ROOT / "style" / "_topics6"))
ap.add_argument("--only", default="", help="T1,T5 — 그 덱만")
a = ap.parse_args()
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
only = {x.strip() for x in a.only.split(",") if x.strip()}
rows, failed = [], []
for f in sorted((ROOT / "tests" / "topics6").glob("T*.json")):
    if only and f.stem not in only:
        continue
    d = json.loads(f.read_text(encoding="utf-8"))
    n = len(d["slides"])
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools" / "check5.py"), str(f), "--out", str(out)]
    if a.shots:
        cmd += ["--shots", ",".join(str(i + 1) for i in range(n))]
    res = out / f"topics6_{f.stem}.json"
    res.unlink(missing_ok=True)  # 지난 결과를 이번 결과로 읽지 않게 먼저 지움
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or not res.exists():
        last = ((r.stderr or "").strip() or (r.stdout or "").strip() or "출력 없음").splitlines()[-1][:200]
        failed.append(f.stem)
        rows.append({"deck": f.stem, "title": d["meta"]["title"], "slides": n, "error": f"화면 점검 실패(끝 코드 {r.returncode}) : {last}"})
        continue
    sc = json.loads(res.read_text(encoding="utf-8"))
    scr = [x for x in sc["issues"]]
    lint = ecs.lint3(d, ROOT, 0)
    new_code = sorted({x["slide"] for x in scr if x["item"] == "새 코드 필요"})
    fix = Counter(x["item"] for x in scr + lint if x.get("sev") == "고칠 것" and x["item"] != "기준일")
    rows.append({"deck": f.stem, "title": d["meta"]["title"], "slides": n, "new_code": len(new_code), "fix": dict(fix),
                 "check": dict(Counter(x["item"] for x in scr if x.get("sev") != "고칠 것"))})
for r in rows:
    if r.get("error"):
        print(r["deck"], r["title"], f'{r["slides"]}장', "실패 —", r["error"])
        continue
    print(r["deck"], r["title"], f'{r["slides"]}장', "새 코드 필요", r["new_code"], "고칠 것", r["fix"], "확인할 것", r["check"])
(out / "summary.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
if failed:
    sys.exit(f"새 주제 시험 실패 : 화면 점검이 돌지 않은 덱 {len(failed)}개({', '.join(failed)})")

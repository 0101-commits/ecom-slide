# 새 주제 시험(tools/topics6.py)이 화면 점검 실패를 실패로 내는지 — python -X utf8 tests/test_topics6_fail.py
# 브라우저 자리에 브라우저가 아닌 실행 파일(파이썬)을 넣어 화면 점검을 일부러 실패시키고,
# 결과 폴더에 남은 지난 결과를 지금 결과처럼 찍지 않는지(끝 코드 1, 지난 결과 파일 지움) 본다. 브라우저가 없어도 돈다.
import json, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ok = True


def check(cond, label):
    global ok
    print(("  통과 " if cond else "  실패 ") + label)
    ok &= bool(cond)


with tempfile.TemporaryDirectory() as td:
    out = Path(td)
    stale = out / "topics6_T1.json"
    stale.write_text(json.dumps({"screen": {"slides": []}, "issues": [{"slide": 1, "item": "지난결과표시", "sev": "고칠 것", "msg": ""}]},
                                ensure_ascii=False), encoding="utf-8")
    env = dict(os.environ, CHROME_PATH=sys.executable, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / "topics6.py"), "--out", str(out), "--only", "T1"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=600)
    text = r.stdout + r.stderr
    print("  끝 코드", r.returncode, "·", text.strip().splitlines()[-1:] if text.strip() else "")
    check(r.returncode == 1, "화면 점검이 실패하면 끝 코드 1")
    check("지난결과표시" not in text, "지난 결과 파일의 지적을 지금 결과로 찍지 않음")
    check(not stale.exists(), "돌리기 전에 지난 결과 파일을 지움")
    check("실패" in text, "덱마다 실패라고 알림")
    summ = out / "summary.json"
    rows = json.loads(summ.read_text(encoding="utf-8")) if summ.exists() else []
    check(any(x.get("deck") == "T1" and x.get("error") for x in rows), "요약 파일에도 그 덱을 실패(error)로 적음")
print("시험 :", "모두 통과" if ok else "실패 있음")
sys.exit(0 if ok else 1)

# 공개 검사 작업 파일 시험 — python3 -X utf8 tests/test_check_workflow.py  (PyYAML 필요, 통신 없음)
import os
import subprocess
import sys
from pathlib import Path

import yaml

wf = yaml.safe_load((Path(__file__).resolve().parent.parent / ".github" / "workflows" / "public-check.yml").read_text(encoding="utf-8"))
fails = []


def ok(name, cond):
    print("  통과" if cond else "  실패", name)
    if not cond:
        fails.append(name)


ok("권한은 읽기만", wf.get("permissions") == {"contents": "read"})
steps = [s for s in wf["jobs"]["check"]["steps"] if s.get("name") == "고객명 열쇠 확인"]
ok("열쇠 확인 단계가 있음", len(steps) == 1)
if steps:
    def rc(key):
        return subprocess.run(["bash", "-e", "-c", steps[0]["run"]], capture_output=True, env={**os.environ, "ECOM_HASH_KEY": key}).returncode
    ok("push 에서만(포크 PR 은 그대로)", steps[0]["if"] == "github.event_name == 'push'")
    ok("열쇠가 없으면 실패, 있으면 통과", rc("") == 1 and rc("x") == 0)
print("모두 통과" if not fails else f"실패 {len(fails)}건")
sys.exit(1 if fails else 0)

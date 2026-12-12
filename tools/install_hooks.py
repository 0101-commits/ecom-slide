# 공개 검사를 git 훅으로 설치 — 클론한 뒤 한 번 : python tools/install_hooks.py
# GitHub 작업(public-check)은 올린 뒤에 돌아서, 걸려도 이미 공개 저장소 이력에 남는다(맨 끝만 고쳐서는 안 지워짐). 훅은 그 전에 막는다.
#  · pre-commit : 이번 커밋에 넣은 파일(이름 · 내용 · 그림 · 종류)        → check_public.py --staged
#  · commit-msg : 커밋 메시지                                              → check_public.py --message
#  · pre-push   : 올릴 커밋 전부(메시지 · 더한 줄 · 더한 파일, 훅을 건너뛰고 만든 커밋도) → check_public.py --pre-push
# 고객명 열쇠(ECOM_HASH_KEY)가 없는 PC 에서는 고객명 대조를 건너뛰었다고 크게 알리고 진행한다(칸 · 파일 · 그림 검사에 걸리면 막음).
# 공개 main 에 올리는 일은 열쇠가 있는 PC 에서. 여러 번 돌려도 같은 결과, 다른 훅이 이미 있으면 그 뒤에 덧붙인다.
import os, stat, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = "# ecom-slide 공개 검사 (tools/install_hooks.py 가 넣음)"
ARGS = {"pre-commit": "--staged", "commit-msg": '--message "$1"', "pre-push": '--pre-push "$1"'}   # pre-push 의 $1 = 올릴 원격 이름


def block(args):
    exe = Path(sys.executable).as_posix()  # 설치한 파이썬(lxml 이 있는 쪽)을 먼저, 없어지면 PATH 의 파이썬
    return f"""{MARK}
if [ -f tools/check_public.py ]; then
  PY='{exe}'
  if [ ! -x "$PY" ]; then if command -v python3 >/dev/null 2>&1; then PY=python3; else PY=python; fi; fi
  "$PY" -X utf8 tools/check_public.py {args}
  rc=$?
  if [ $rc -eq 2 ]; then
    echo "[공개 검사] 고객명 대조를 건너뛰고 진행해요(열쇠 ECOM_HASH_KEY 없음). 공개 main 에는 열쇠가 있는 PC 에서 검사한 뒤 올리세요." >&2
  elif [ $rc -ne 0 ]; then
    echo "[공개 검사] 걸려서 멈췄어요(끝 코드 $rc). 위 ✗ 줄을 고친 뒤 다시 하세요." >&2
    exit 1
  fi
fi
"""


def main():
    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--git-path", "hooks"], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("git 저장소가 아니에요 : " + str(ROOT))
    hooks = Path(r.stdout.strip())
    hooks = hooks if hooks.is_absolute() else ROOT / hooks
    hooks.mkdir(parents=True, exist_ok=True)
    for name, args in ARGS.items():
        p = hooks / name
        old = p.read_text(encoding="utf-8") if p.exists() else ""
        if MARK in old:
            print("이미 설치됨 :", p)
            continue
        new = (old.rstrip("\n") + "\n\n" + block(args)) if old.strip() else "#!/bin/sh\n" + block(args)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(new)
        p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        print("설치함 :", p, "(다른 훅 뒤에 덧붙임)" if old.strip() else "")
    if not os.environ.get("ECOM_HASH_KEY", "").strip():
        print("! 이 PC 에는 고객명 열쇠(ECOM_HASH_KEY)가 없어 훅이 고객명 대조를 건너뛰고 알리기만 해요(칸 · 파일 · 그림 검사는 막음)")


if __name__ == "__main__":
    main()

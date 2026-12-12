# 사본 맞추기(tools/sync_skill.py)가 작업 저장소의 로고 · Kick-off 그림(lib/style/brand)을 지우지 않는지 — python -X utf8 tests/test_sync_skill.py
# style/brand 는 공개 저장소에 두지 않으므로(.gitignore) 새로 받은 원본에는 없다. 그 원본으로 사본을 맞추면
# 사본 쪽 brand 를 그대로 남겨야 한다. 원본에 brand 가 있으면(관리자 PC) 원본 것으로 바꾼다.
# 실제 저장소를 건드리지 않게 임시 폴더에 작은 원본(스크립트 사본 + 최소 파일)을 만들어 돌린다.
import shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ok = True


def check(cond, label):
    global ok
    print(("  통과 " if cond else "  실패 ") + label)
    ok &= bool(cond)


def make_src(base, with_brand):
    src = base / "src"
    (src / "tools").mkdir(parents=True)
    shutil.copy2(ROOT / "tools" / "sync_skill.py", src / "tools" / "sync_skill.py")
    (src / "skill" / "ecom-slide" / "scripts").mkdir(parents=True)
    (src / "skill" / "ecom-slide" / "SKILL.md").write_text("시험 스킬\n", encoding="utf-8")
    (src / "style" / "parts").mkdir(parents=True)
    (src / "style" / "deck.js").write_text("// 시험 엔진\n", encoding="utf-8")
    (src / "style" / "parts" / "a.js").write_text("// 시험 부품\n", encoding="utf-8")
    if with_brand:
        (src / "style" / "brand").mkdir()
        (src / "style" / "brand" / "logo.png").write_bytes(b"new-logo")
    return src


def make_study(base):
    study = base / "study"
    lib = study / ".claude" / "skills" / "ecom-slide" / "lib"
    (lib / "style" / "brand" / "kick").mkdir(parents=True)
    (lib / "style" / "brand" / "logo.png").write_bytes(b"old-logo")
    (lib / "style" / "brand" / "kick" / "t00.png").write_bytes(b"kick")
    (lib / "style" / "old_part.js").write_text("// 원본에서 지운 파일\n", encoding="utf-8")
    return study


def run(src, study):
    return subprocess.run([sys.executable, "-X", "utf8", str(src / "tools" / "sync_skill.py"), str(study)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)


print("원본에 style/brand 가 없을 때(공개 저장소를 새로 받은 경우)")
with tempfile.TemporaryDirectory() as td:
    base = Path(td)
    src, study = make_src(base, False), make_study(base)
    r = run(src, study)
    lib = study / ".claude" / "skills" / "ecom-slide" / "lib"
    check(r.returncode == 0, f"끝 코드 0 ({(r.stderr or '').strip()[-120:]})")
    check((lib / "style" / "brand" / "logo.png").read_bytes() == b"old-logo" if (lib / "style" / "brand" / "logo.png").exists() else False,
          "사본의 lib/style/brand/logo.png 를 남김")
    check((lib / "style" / "brand" / "kick" / "t00.png").exists(), "사본의 Kick-off 그림(brand/kick)을 남김")
    check(not (lib / "style" / "old_part.js").exists(), "원본에서 지운 파일은 사본에서도 지움")
    check((lib / "style" / "deck.js").exists() and (study / ".claude" / "skills" / "ecom-slide" / "SKILL.md").exists(), "엔진과 스킬은 새로 복사함")
    check("brand" in r.stdout, "brand 를 남겼다고 알림")

print("원본에 style/brand 가 있을 때(관리자 PC)")
with tempfile.TemporaryDirectory() as td:
    base = Path(td)
    src, study = make_src(base, True), make_study(base)
    r = run(src, study)
    lib = study / ".claude" / "skills" / "ecom-slide" / "lib"
    check(r.returncode == 0, "끝 코드 0")
    check((lib / "style" / "brand" / "logo.png").read_bytes() == b"new-logo", "원본 brand 로 바꿈")
    check(not (lib / "style" / "brand" / "kick" / "t00.png").exists(), "원본에 없는 옛 brand 파일은 지움")
print("시험 :", "모두 통과" if ok else "실패 있음")
sys.exit(0 if ok else 1)

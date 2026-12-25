# Mac 대응 시험 — python3 -X utf8 tests/test_mac.py  (sys.platform 을 바꿔 가며 확인, 실제 설치 · 통신 없음)
import argparse
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skill" / "ecom-slide" / "scripts"))
import ecs  # noqa: E402

fails = []


def ok(name, cond):
    print("  통과" if cond else "  실패", name)
    if not cond:
        fails.append(name)


def output(fn, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.suppress(SystemExit):
        fn(*a)
    return json.loads(buf.getvalue().strip().splitlines()[-1])


def setup_calls(platform, tmp):
    """꾸러미가 없고 pip 이 PEP 668 로 거절하는 PC 에서 setup 이 부르는 명령"""
    calls = []

    def fake_run(cmd, **kw):
        calls.append([str(c) for c in cmd])
        managed = cmd[0] == sys.executable and "pip" in cmd
        return SimpleNamespace(returncode=1 if managed else 0, stdout="", stderr="error: externally-managed-environment" if managed else "")

    real_import = __import__

    def no_deps(name, *a, **k):
        if name in ("pypdf", "fontTools", "brotli"):
            raise ImportError(name)
        return real_import(name, *a, **k)

    (tmp / "style").mkdir(parents=True, exist_ok=True)
    with mock.patch.object(sys, "platform", platform), mock.patch.object(subprocess, "run", fake_run), \
            mock.patch("builtins.__import__", no_deps), mock.patch.object(ecs, "lib_dir", lambda: tmp), \
            mock.patch.object(ecs, "root", lambda: tmp / "repo"), mock.patch.object(ecs, "browser", lambda: None), \
            mock.patch.object(ecs, "VENV", tmp / "venv", create=True):
        res = output(ecs.cmd_setup, argparse.Namespace())
    return calls, res


with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    calls, res = setup_calls("darwin", t)
    ok("Mac: pip 이 막히면 전용 가상환경을 만듦", [sys.executable, "-m", "venv", "--clear", str(t / "venv")] in calls)
    ok("Mac: 가상환경 파이썬으로 설치", [str(t / "venv" / "bin" / "python"), "-m", "pip", "install", "-q", f"fonttools=={ecs.PINS['fonttools']}"] in calls)
    ok("Mac: 설치 성공으로 보고", res["deps"] == {"pypdf": True, "fonttools": True, "brotli": True})

    calls, res = setup_calls("win32", t)
    want = [[sys.executable, "-m", "pip", "install", "-q", *u, f"{p}=={ecs.PINS[p]}"] for p in ("pypdf", "fonttools", "brotli") for u in (["--user"], [])]
    ok("Windows: 정해 둔 판만 설치", calls == want)

    # 만들다 끊긴 가상환경(폴더는 있는데 pip 이 없음)은 다시 만들고, 멀쩡하면 그대로 씀
    make = [sys.executable, "-m", "venv", "--clear", str(t / "venv")]
    site = t / "venv" / "lib" / f"python{sys.version_info[0]}.{sys.version_info[1]}" / "site-packages"
    site.mkdir(parents=True)
    ok("Mac: 만들다 끊긴 가상환경은 다시 만듦", make in setup_calls("darwin", t)[0])
    (site / "pip").mkdir()
    (t / "venv" / "bin").mkdir()
    (t / "venv" / "bin" / "python").touch()
    ok("Mac: 멀쩡한 가상환경은 그대로 씀", make not in setup_calls("darwin", t)[0])

    ses = t / "repo" / "sessions" / "CW1"
    (ses / "자료").mkdir(parents=True)
    (ses / "자료" / ".DS_Store").write_bytes(b"\0\1")
    (ses / "자료" / ".메모.txt").write_text("숨은 글", encoding="utf-8")
    (ses / "자료" / "a.txt").write_text("글", encoding="utf-8")

    def read_files(platform):
        with mock.patch.object(ecs, "root", lambda: t / "repo"), mock.patch.object(sys, "platform", platform):
            res = output(ecs.cmd_read, argparse.Namespace(name="CW1"))
        return sorted(r["file"] for r in res["files"]), res["hint"]

    ok("Mac: read 가 .DS_Store 만 건너뜀", read_files("darwin") == ([".메모.txt", "a.txt"], ""))
    ok("Windows: read 가 전과 같이 모두 읽음", read_files("win32")[0] == [".DS_Store", ".메모.txt", "a.txt"])

    # Finder 에서 지은 한글 이름은 풀어쓴 꼴(NFD) : 덱에 적은 이름으로 회사 로고를 찾아야 함
    nfd = unicodedata.normalize("NFD", "가나전자")
    (t / "style" / "brand" / "logos").mkdir(parents=True)
    (t / "style" / "brand" / "logos" / f"{nfd}.svg").write_text("<svg/>", encoding="utf-8")
    for n in ("deck.css", "deck.js"):
        (t / "style" / n).write_text("", encoding="utf-8")

    def logo_names(platform):
        with mock.patch.object(sys, "platform", platform):
            return ecs.engine(t)[2]["co"]

    ok("Mac: Finder 에서 지은 한글 로고 이름도 덱 이름과 맞음", "가나전자" in logo_names("darwin"))
    ok("Windows: 로고 이름을 전과 같이 그대로 씀", nfd in logo_names("win32"))

    # 파이썬 3.9 의 Path.write_text 에는 newline 이 없음
    deck = {"schema": 3, "meta": {"date": "2026.12.24"}, "slides": [{"kind": "statement", "head": "가 · 나"}]}
    (ses / "deck.json").write_text(json.dumps(deck, ensure_ascii=False), encoding="utf-8")
    (ses / "p.js").write_text("ECOM.parts.foo = 1", encoding="utf-8")

    def write_text39(self, data, encoding=None, errors=None):
        return self.write_bytes(data.encode(encoding))

    try:
        with mock.patch.object(ecs, "root", lambda: t / "repo"), mock.patch.object(Path, "write_text", write_text39):
            fixed = output(ecs.cmd_fixdots, argparse.Namespace(deck="CW1", write=True))["written"]
            ecs.hist_put("CW1", deck)
            ecs.put_candidates("CW1", [ses / "p.js"])
        ok("Mac 기본 파이썬 3.9 에서 덱 고치기, 회차 기록, 후보함 쓰기", fixed)
    except TypeError as e:
        ok(f"Mac 기본 파이썬 3.9 에서 덱 고치기, 회차 기록, 후보함 쓰기 : {e}", False)

with mock.patch.dict(ecs.os.environ, {"CHROME_PATH": ""}), mock.patch.object(ecs.shutil, "which", lambda n: None):
    for app in ("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                "/Applications/Chromium.app/Contents/MacOS/Chromium",
                str(Path.home() / "Applications/Google Chrome.app/Contents/MacOS/Google Chrome")):
        with mock.patch.object(Path, "exists", lambda self, app=app: self == Path(app)):
            ok("Mac 브라우저 찾기 : " + Path(app).name, Path(ecs.browser() or ".") == Path(app))


def tmp_kwargs(version):
    seen = {}

    class Fake:
        def __init__(self, **kw):
            seen.update(kw)

        def __enter__(self):
            return "p"

        def __exit__(self, *a):
            return False

    with mock.patch.object(sys, "version_info", version), mock.patch.object(tempfile, "TemporaryDirectory", Fake), \
            mock.patch.object(subprocess, "run", lambda *a, **k: None):
        ecs.run_browser("br", "u", [])
    return seen


ok("Mac 기본 파이썬 3.9 에서 화면 점검", "ignore_cleanup_errors" not in tmp_kwargs((3, 9, 6)))
ok("3.10 이상은 전과 같음", tmp_kwargs((3, 12, 0)).get("ignore_cleanup_errors") is True)

# 3.9 : 브라우저가 늦게까지 쥔 파일이 있어 프로필을 못 지워도 점검 결과는 돌려줌
prof = []


def busy(args, **kw):
    prof.append(next(a for a in args if a.startswith("--user-data-dir=")).split("=", 1)[1])
    return "결과"


try:
    with mock.patch.object(sys, "version_info", (3, 9, 6)), mock.patch.object(subprocess, "run", busy), \
            mock.patch.object(ecs.os, "rmdir", side_effect=OSError("Directory not empty")):
        ok("3.9 에서 프로필을 못 지워도 멈추지 않음", ecs.run_browser("br", "u", []) == "결과")
except OSError as e:
    ok(f"3.9 에서 프로필을 못 지워도 멈추지 않음 : {e}", False)
for p in prof:
    ecs.shutil.rmtree(p, ignore_errors=True)

# 홈 폴더를 알 수 없는 PC(Windows 에 USERPROFILE 이 없을 때)에서도 불러와짐
r = subprocess.run([sys.executable, "-X", "utf8", "-c", "import os; os.path.expanduser = lambda p: p; import ecs"],
                   cwd=str(ROOT / "skill" / "ecom-slide" / "scripts"), capture_output=True, text=True, encoding="utf-8")
ok("홈 폴더를 몰라도 불러와짐", r.returncode == 0)

print("모두 통과" if not fails else f"실패 {len(fails)}건")
sys.exit(1 if fails else 0)

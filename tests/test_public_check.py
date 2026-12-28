# 공개 검사(tools/check_public.py) · 훅(tools/install_hooks.py) 시험 — python -X utf8 tests/test_public_check.py
# 임시 git 저장소에 시험 열쇠와 가짜 이름 2개(실제 고객이 아님)의 해시를 넣고 걸려야 할 곳에서 걸리는지 본다.
#  · 열쇠가 없으면 통과로 세지 않음(로컬 · 비공개 = 건너뜀 끝 코드 2, 공개 저장소 GitHub 작업 = 실패), 목록을 만든 열쇠와 다르면 실패
#  · 파일 이름, svg · css · js · json 안 그림(base64)과 로고 묶음, 지난 커밋의 메시지와 더한 줄, 중간 커밋에만 있던 그림 파일
#  · 구운 입체 모형(library/models/*.webp)은 같은 판 models.json 의 sha256 과 같을 때만 허용(맨 끝 트리 · 넣은 파일 · 지난 커밋)
#  · 커밋 전(--staged) · 커밋 메시지(--message) · 올리기 전(--pre-push) 훅이 실제 git 커밋과 push 를 막는지
# 그림 글자와 로고 묶음 글자는 이 파일이 공개 검사에 걸리지 않게 돌릴 때 이어 붙여 만든다.
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from ref_build import CHECK as KEY_WORD, _h, norm  # noqa: E402

KEY = "test-only-key-not-a-secret"
KO, EN = "뷁뚥퀣", "zqxvorb"   # 시험용 가짜 이름
KO2, EN2 = "뷃쀍", "qx"        # 시험용 가짜 두 글자 이름(그 시험 저장소에만 넣음)
CHECK = ROOT / "tools" / "check_public.py"
IMG = "data:image/" + "png;base64," + "iVBORw0KGgo" + "QUJD" * 20
LOGO = "window.ECOM_" + "LOGO = {" + '"green": "x"};'
LOGO2 = "window.ECOM_" + "LOGO={co: {}};"
ok = True


def check(cond, label):
    global ok
    print(("  통과 " if cond else "  실패 ") + label)
    ok &= bool(cond)


def env(key=True, **kw):
    e = {k: v for k, v in os.environ.items() if k not in ("ECOM_HASH_KEY", "GITHUB_ACTIONS", "ECOM_REPO_PRIVATE", "GITHUB_STEP_SUMMARY")}
    e.update(GIT_AUTHOR_NAME="test", GIT_AUTHOR_EMAIL="test@example.invalid", GIT_COMMITTER_NAME="test",
             GIT_COMMITTER_EMAIL="test@example.invalid", PYTHONIOENCODING="utf-8")
    if key:
        e["ECOM_HASH_KEY"] = KEY
    e.update(kw)
    return e


def git(repo, *args, key=True, **kw):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace",
                          env=env(key, **kw), timeout=120)


def put(repo, rel, text):
    p = Path(repo) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))


def new_repo(td, name="r", extra=()):
    repo = Path(td) / name
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    put(repo, "rules/client_hash.json", json.dumps({"h": sorted({_h(norm(x), KEY) for x in (KO, EN, *extra)})}))
    put(repo, "README.md", "시험 저장소\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "first")
    return repo


def run(repo, *args, key=True, stdin=None, **kw):
    r = subprocess.run([sys.executable, "-X", "utf8", str(CHECK), str(repo), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env(key, **kw), input=stdin, timeout=300)
    return r.returncode, r.stdout + r.stderr


def last(out):
    return (out.strip().splitlines() or [""])[-1]


with tempfile.TemporaryDirectory() as td:
    print("열쇠 없음")
    repo = new_repo(td)
    rc, out = run(repo, key=False)
    check(rc == 2 and "건너뜀" in last(out) and "통과" not in last(out).replace("통과 아님", ""), f"로컬 → 건너뜀(끝 코드 2), 통과라고 하지 않음 [{rc}: {last(out)}]")
    rc, out = run(repo, key=False, GITHUB_ACTIONS="true")
    check(rc == 1, f"GitHub 작업 · 저장소 공개 여부 모름 → 실패 [{rc}]")
    rc, out = run(repo, key=False, GITHUB_ACTIONS="true", ECOM_REPO_PRIVATE="false")
    check(rc == 1 and "열쇠" in out, f"GitHub 작업 · 공개 저장소 → 실패 [{rc}]")
    rc, out = run(repo, key=False, GITHUB_ACTIONS="true", ECOM_REPO_PRIVATE="true")
    check(rc == 2 and "::warning" in out, f"GitHub 작업 · 비공개 저장소 → 건너뜀 + 경고 표시 [{rc}]")
    rc, out = run(repo, key=False, PYTHONIOENCODING="cp949")   # 한국어 윈도 · 파이프(깃 배시 · 도구 안 git)의 출력 인코딩
    check(rc == 2 and "Traceback" not in out, f"출력이 cp949 여도 건너뜀(끝 코드 2) — 글자 때문에 죽어 커밋을 막지 않음 [{rc}: {last(out)[:80]}]")
    rc, out = run(repo)
    check(rc == 0 and "통과" in last(out), f"열쇠 있고 깨끗한 저장소 → 통과 [{rc}: {last(out)}]")
    put(repo, "rules/client_hash.json", json.dumps({"check": _h(KEY_WORD, KEY), "h": [_h(norm(KO), KEY)]}))
    rc, out = run(repo)
    check(rc == 0, f"목록을 만든 열쇠 → 통과 [{rc}: {last(out)}]")
    put(repo, "data/k.md", f"{KO} 보고\n")
    rc, out = run(repo, ECOM_HASH_KEY="other-test-key-not-a-secret")
    check(rc == 1 and "만든 열쇠와 달라" in out, f"목록을 만든 열쇠와 다름(이름이 있어도 하나도 안 걸림) → 실패 [{rc}: {last(out)}]")

    print("파일 이름")
    for rel in (f"library/보고_{KO}.json", f"data/{EN}-deck.json", f"data/{EN}_deck.md"):
        repo = new_repo(td, "n" + str(abs(hash(rel)) % 10 ** 6))
        put(repo, rel, '{"a": "보통 글"}' if rel.endswith(".json") else "보통 글\n")
        rc, out = run(repo)
        check(rc == 1 and "이름" in out, f"이름이 파일 이름에만 있음 {rel.split('/')[0]}/… → 걸림 [{rc}]")
    for rel in (f"data/{KO2}_보고.md", f"data/{EN2}-deck.json"):   # 두 글자 이름도 내용과 같은 기준(걸림)
        repo = new_repo(td, "two" + str(abs(hash(rel)) % 10 ** 6), extra=(KO2, EN2))
        put(repo, rel, '{"a": "보통 글"}' if rel.endswith(".json") else "보통 글\n")
        rc, out = run(repo)
        check(rc == 1 and "이름" in out, f"두 글자 이름이 파일 이름에만 있음 → 걸림(경고로 넘기지 않음) [{rc}]")
    repo = new_repo(td, "content")
    put(repo, "library/a.json", json.dumps({"t": f"{KO} 보고"}, ensure_ascii=True))
    rc, out = run(repo)
    check(rc == 1, f"JSON 안 이름(\\u 로 적은 것도) → 걸림 [{rc}]")
    rc, out = run(repo, PYTHONIOENCODING="cp949")
    check(rc == 1 and "Traceback" not in out, f"출력이 cp949 여도 걸린 줄을 다 찍고 끝 코드 1(글자 때문에 죽지 않음) [{rc}]")

    print("글 파일 안 그림 · 로고")
    cases = {"style/e.svg": f'<svg><image href="{IMG}"/></svg>\n', "style/e.css": f".a {{ background: url({IMG}) }}\n",
             "style/e.js": LOGO + "\n", "style/f.js": LOGO2 + "\n", "style/e.html": f'<img src="{IMG}">\n',
             "style/e.json": json.dumps({"img": IMG}), "style/e.md": f"![x]({IMG})\n"}
    for rel, text in cases.items():
        repo = new_repo(td, "i" + rel.replace("/", "_").replace(".", "_"))
        put(repo, rel, text)
        rc, out = run(repo)
        check(rc == 1, f"{rel} → 걸림 [{rc}]")
    repo = new_repo(td, "okcode")
    put(repo, "tools/x.py", 'src = "data:image/png;base64," + b64(data)\nhead = f"window.ECOM_LOGO={json.dumps(logo)};"\n')
    put(repo, "style/t.svg", '<svg><image href="data:image/svg+xml;base64,PHN2Zz48L3N2Zz4="/></svg>\n')
    rc, out = run(repo)
    check(rc == 0, f"그림을 만드는 코드 글자, svg 그림 문자 → 안 걸림 [{rc}: {last(out)}]")
    repo = new_repo(td, "allow")
    put(repo, "style/demo6_broadcast.json", (ROOT / "style" / "demo6_broadcast.json").read_bytes())
    rc, out = run(repo)
    check(rc == 0, f"사람이 보고 넣은 견본 그림(허용 목록, 그림 해시 일치) → 안 걸림 [{rc}: {last(out)}]")
    put(repo, "style/demo6_broadcast.json", (ROOT / "style" / "demo6_broadcast.json").read_text(encoding="utf-8").replace("/9j/4AAQ", "/9j/4AAR", 1))
    rc, out = run(repo)
    check(rc == 1, f"같은 파일이라도 그림이 바뀌면 → 걸림 [{rc}]")

    print("지난 커밋(--range)")
    repo = new_repo(td, "hist")
    base = git(repo, "rev-parse", "HEAD").stdout.strip()
    put(repo, "data/a.md", f"{KO} 자료\n")
    put(repo, "style/x.png", b"\x89PNG fake")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "자료 더함")
    git(repo, "rm", "-q", "data/a.md", "style/x.png")
    git(repo, "commit", "-q", "-m", "자료 뺌")
    rc, out = run(repo)
    check(rc == 0, f"맨 끝 트리만 보면 → 통과(이전 동작) [{rc}]")
    rc, out = run(repo, "--range", f"{base}..HEAD")
    check(rc == 1 and "커밋" in out, f"중간 커밋에서 더한 줄의 이름 → 걸림 [{rc}]")
    check("style/x.png" in out, "중간 커밋에만 있던 그림 파일 → 걸림")
    repo = new_repo(td, "histsp")   # 띄어 쓴 파일 이름 : git 이 「+++ b/이름」 끝에 탭을 붙임 — 그 파일의 더한 줄도 봐야 함
    base = git(repo, "rev-parse", "HEAD").stdout.strip()
    put(repo, "data/보고 자료.md", f"{KO} 자료\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "자료 더함")
    git(repo, "rm", "-q", "data/보고 자료.md")
    git(repo, "commit", "-q", "-m", "자료 뺌")
    rc, out = run(repo, "--range", f"{base}..HEAD")
    check(rc == 1 and "더한 줄" in out, f"띄어 쓴 파일 이름의 중간 커밋 더한 줄 → 걸림 [{rc}: {last(out)}]")
    repo = new_repo(td, "msg")
    base = git(repo, "rev-parse", "HEAD").stdout.strip()
    put(repo, "data/b.md", "보통 글\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", f"{EN} 자료 정리")
    rc, out = run(repo, "--range", f"{base}..HEAD")
    check(rc == 1 and "메시지" in out, f"커밋 메시지의 이름 → 걸림 [{rc}]")
    rc, out = run(repo, "--range", "0000000000000000000000000000000000000000..HEAD")
    check(rc == 1, f"기준 커밋이 없으면(새 가지) 맨 끝 커밋이라도 봄 → 걸림 [{rc}]")

    print("구운 입체 모형(library/models — 같은 판 models.json 의 sha256 과 같은 그림만)")
    def bake(repo, name, data, listed=None):   # 그림과 목록을 함께 씀. listed = 목록에 적을 그림(다르면 sha256 이 어긋남)
        import hashlib
        put(repo, f"library/models/{name}.webp", data)
        mj = Path(repo) / "library" / "models" / "models.json"
        o = json.loads(mj.read_text(encoding="utf-8")) if mj.exists() else {}
        o[name] = {"desc": "시험 모형", "sha256": hashlib.sha256(listed if listed is not None else data).hexdigest()}
        put(repo, "library/models/models.json", json.dumps(o, ensure_ascii=False))
    repo = new_repo(td, "model")
    base = git(repo, "rev-parse", "HEAD").stdout.strip()
    bake(repo, "bank", b"RIFF\x00fake-webp-1")
    rc, out = run(repo)
    check(rc == 0, f"목록에 이름 · sha256 이 같은 모형 그림 → 안 걸림 [{rc}: {last(out)}]")
    put(repo, "library/models/coins.webp", b"RIFF\x00not-listed")
    rc, out = run(repo)
    check(rc == 1 and "coins.webp" in out, f"목록에 없는 모형 그림 → 걸림 [{rc}]")
    (repo / "library" / "models" / "coins.webp").unlink()
    put(repo, "library/models/bank.webp", b"RIFF\x00fake-webp-2")
    rc, out = run(repo)
    check(rc == 1 and "bank.webp" in out, f"그림이 바뀌었는데 목록 sha256 은 그대로 → 걸림 [{rc}]")
    put(repo, "library/models/bank.webp", b"RIFF\x00fake-webp-1")
    git(repo, "add", "-A")
    rc, out = run(repo, "--staged")
    check(rc == 0, f"커밋 전 : 같이 넣은 목록과 맞는 모형 그림 → 안 걸림 [{rc}: {last(out)}]")
    git(repo, "commit", "-q", "-m", "모형 하나")
    bake(repo, "bank", b"RIFF\x00fake-webp-3")   # 다시 구움 — 그림 · 목록이 함께 바뀜
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "모형 다시 구움")
    rc, out = run(repo, "--range", f"{base}..HEAD")
    check(rc == 0, f"--range : 커밋마다 그 커밋의 목록과 대조(옛 커밋의 옛 그림도 맞음) → 안 걸림 [{rc}: {last(out)}]")
    mid = git(repo, "rev-parse", "HEAD").stdout.strip()
    bake(repo, "chip", b"RIFF\x00fake-chip", listed=b"RIFF\x00other")   # 목록과 어긋난 채 커밋했다가
    git(repo, "add", "-A")
    rc, out = run(repo, "--staged")
    check(rc == 1 and "chip.webp" in out, f"커밋 전 : 목록과 어긋난 모형 그림 → 걸림 [{rc}]")
    git(repo, "commit", "-q", "--no-verify", "-m", "모형 어긋남")
    bake(repo, "chip", b"RIFF\x00fake-chip")   # 다음 커밋에서 목록만 맞춤
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "목록 맞춤")
    rc, out = run(repo)
    check(rc == 0, f"맨 끝 트리만 보면 → 통과 [{rc}: {last(out)}]")
    rc, out = run(repo, "--range", f"{mid}..HEAD")
    check(rc == 1 and "chip.webp" in out and "커밋" in out, f"--range : 중간 커밋에서 목록과 어긋났던 모형 그림 → 걸림 [{rc}]")

    print("커밋 전(--staged) · 커밋 메시지(--message)")
    repo = new_repo(td, "staged")
    put(repo, "data/c.json", json.dumps({"t": KO}, ensure_ascii=False))
    git(repo, "add", "data/c.json")
    rc, out = run(repo, "--staged")
    check(rc == 1, f"넣은 파일 안 이름 → 걸림 [{rc}]")
    git(repo, "reset", "-q")
    put(repo, f"data/{KO}.md", "보통 글\n")
    git(repo, "add", f"data/{KO}.md")
    rc, out = run(repo, "--staged")
    check(rc == 1, f"넣은 파일 이름(한글) → 걸림 [{rc}]")
    git(repo, "reset", "-q")
    put(repo, "data/d.md", "보통 글\n")
    git(repo, "add", "data/d.md")
    rc, out = run(repo, "--staged")
    check(rc == 0, f"깨끗한 파일 → 통과 [{rc}: {last(out)}]")
    mf = Path(td) / "COMMIT_MSG.txt"   # 「msg」 시험 저장소와 다른 이름 — 윈도는 대소문자를 가리지 않아 폴더와 부딪혔음
    mf.write_text(f"자료 정리\n\n# {EN} 는 주석 줄\n", encoding="utf-8")
    rc, out = run(repo, "--message", str(mf))
    check(rc == 0, f"주석 줄(#)의 이름은 안 봄 [{rc}]")
    mf.write_text(f"{KO} 자료 정리\n", encoding="utf-8")
    rc, out = run(repo, "--message", str(mf))
    check(rc == 1, f"메시지 안 이름 → 걸림 [{rc}]")

    print("훅 설치(install_hooks.py) 뒤 실제 커밋 · push")
    repo = new_repo(td, "hooks")
    (repo / "tools").mkdir()
    for f in ("check_public.py", "ref_build.py", "install_hooks.py"):
        shutil.copy2(ROOT / "tools" / f, repo / "tools" / f)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "도구")
    r = subprocess.run([sys.executable, str(repo / "tools" / "install_hooks.py")], cwd=repo, capture_output=True, text=True, encoding="utf-8", env=env())
    check(r.returncode == 0 and (repo / ".git" / "hooks" / "pre-commit").exists(), f"설치 [{r.returncode}: {(r.stdout + r.stderr).strip()[-120:]}]")
    r2 = subprocess.run([sys.executable, str(repo / "tools" / "install_hooks.py")], cwd=repo, capture_output=True, text=True, encoding="utf-8", env=env())
    hook = (repo / ".git" / "hooks" / "pre-commit").read_text(encoding="utf-8")
    check(r2.returncode == 0 and hook.count("install_hooks.py 가 넣음") == 1 and hook.count("check_public.py --staged") == 1, "두 번 설치해도 한 번만 들어감")
    check("-X utf8" in hook, "훅은 파이썬을 UTF-8 로 돌림(한국어 윈도 파이프에서 글자 때문에 죽지 않게)")
    put(repo, "data/e.json", json.dumps({"t": KO}, ensure_ascii=False))
    git(repo, "add", "-A")
    r = git(repo, "commit", "-q", "-m", "자료")
    check(r.returncode != 0, "커밋 전 훅 : 이름 든 파일 → 커밋 막음")
    git(repo, "reset", "-q")
    (repo / "data" / "e.json").unlink()
    put(repo, "data/f.md", "보통 글\n")
    git(repo, "add", "-A")
    r = git(repo, "commit", "-q", "-m", f"{EN} 자료")
    check(r.returncode != 0, "커밋 메시지 훅 : 메시지 안 이름 → 커밋 막음")
    r = git(repo, "commit", "-q", "-m", "자료 더함")
    check(r.returncode == 0, f"깨끗한 커밋 → 됨 [{r.stderr.strip()[-120:]}]")
    put(repo, "data/g.md", "보통 글 둘\n")
    git(repo, "add", "-A")
    r = git(repo, "commit", "-q", "-m", "자료 하나 더", key=False)
    check(r.returncode == 0 and "건너" in r.stderr, "열쇠 없는 PC : 경고하고 커밋은 됨")
    remote = Path(td) / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    git(repo, "remote", "add", "origin", str(remote))
    r = git(repo, "push", "-q", "origin", "main")
    check(r.returncode == 0, f"깨끗한 커밋 push → 됨 [{r.stderr.strip()[-160:]}]")
    put(repo, "data/h.md", "보통 글 셋\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--no-verify", "-m", f"{KO} 정리")
    r = git(repo, "push", "-q", "origin", "main")
    check(r.returncode != 0, "올리기 전 훅 : 훅을 건너뛰고 만든 커밋의 메시지 이름 → push 막음")
    git(repo, "checkout", "-q", "-b", "side", "HEAD~1")
    put(repo, "style/y.png", b"\x89PNG fake")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--no-verify", "-m", "그림 더함")
    git(repo, "rm", "-q", "style/y.png")
    git(repo, "commit", "-q", "--no-verify", "-m", "그림 뺌")
    r = git(repo, "push", "-q", "origin", "side")
    check(r.returncode != 0, "올리기 전 훅 : 새 가지의 중간 커밋에만 있던 그림 → push 막음")
    # 비공개 저장소(다른 원격)에 먼저 올린 커밋을 공개 원격의 새 가지로 올릴 때 — 「어느 원격엔가 있음」으로 빼면 안 됨(그 원격 것만 뺌)
    study = Path(td) / "study.git"
    subprocess.run(["git", "init", "-q", "--bare", str(study)], check=True)
    git(repo, "remote", "add", "study", str(study))
    r = git(repo, "push", "-q", "--no-verify", "study", "main")
    check(r.returncode == 0, f"(준비) 비공개 원격에 훅 없이 올림 [{r.stderr.strip()[-120:]}]")
    r = git(repo, "push", "-q", "origin", "main:refs/heads/mer")
    check(r.returncode != 0, "올리기 전 훅 : 비공개 원격에만 있는 커밋을 공개 원격 새 가지로 → push 막음")
print("시험 :", "모두 통과" if ok else "실패 있음")
sys.exit(0 if ok else 1)

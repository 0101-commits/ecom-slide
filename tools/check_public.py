# 공개 검사 — 저장소에 고객 흔적이 들어오지 않았는지. push · PR 마다 GitHub 작업이 돌리고, 걸리면 실패.
#  · 파일 이름(경로 조각마다)과 글 파일 내용을 고객명 열쇠 해시와 대조. JSON 은 모든 글 값(열쇠 이름 포함)을 하나씩, 그 밖의 글 파일은 줄마다 끝까지
#  · 골격 · 목록에 정해진 칸 말고 다른 칸이 있으면 실패
#  · 그림 · PPTX · 엑셀 같은 파일이 들어오면 실패(글꼴, 그리고 우리가 구운 입체 모형 = library/models/models.json 의 sha256 과 똑같은 파일 빼고 —
#    지난 커밋 · 넣은 파일은 같은 판의 models.json 으로 잼). 글 파일(html · svg · css · js · json · md …) 안에 넣은 그림(base64)과
#    로고 · Kick-off 그림 묶음(ECOM_LOGO)도 실패
#  · --range A..B : 그 사이 커밋마다 메시지, 더한 줄, 더한 파일(이름 · 종류)까지 — 중간 커밋에만 있다 지운 것도 공개 이력에 남기 때문.
#    GitHub 작업은 이번에 올라온 범위를 넘긴다(맨 끝 트리 검사도 함께)
#  · --staged(커밋 전) · --message <파일>(커밋 메시지) · --pre-push(올리기 전, 올릴 커밋 전부) — git 훅용, 설치는 python tools/install_hooks.py
# 고객명 열쇠 = 환경 변수 ECOM_HASH_KEY. 없으면 고객명 대조를 못 하므로 통과로 세지 않는다 :
#   공개 저장소의 GitHub 작업이면 실패, 그 밖(로컬 · 비공개 저장소)이면 「건너뜀」(칸 · 파일 · 그림 검사는 함)
# 끝 코드 : 0 통과 · 1 걸림 · 2 고객명 대조 건너뜀(그 밖에 걸린 것 없음)
# 실행: python tools/check_public.py [저장소 경로] [--range A..B | --staged | --message <파일> | --pre-push [원격]]
import argparse, codecs, hashlib, json, os, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
try:
    from ref_build import client_hashes, hash_key, hit  # noqa: E402
except ImportError as e:  # ref_build 는 lxml 을 씀
    sys.exit(f"공개 검사를 못 돌림 : {e} (pip install lxml)")

TEXT = {".json", ".md", ".py", ".js", ".mjs", ".css", ".html", ".yml", ".yaml", ".txt", ".ps1", ".cmd", ".svg"}
TEXT_NAMES = {".gitignore", ".gitattributes"}
ALLOW_BIN = re.compile(r"^style/fonts/.+\.woff2$")
SKEL_KEYS = {"w", "h", "body", "boxes", "lines"}
BOX_KEYS = {"k", "x", "y", "w", "h", "fill", "line", "rot", "chars", "paras", "sz", "slot", "pic", "rows", "cols", "chart", "ser", "cat"}
LINE_KEYS = {"x1", "y1", "x2", "y2", "arrow"}
ITEM_KEYS = {"id", "s", "t", "tn", "ch", "kind", "layout", "nb", "ns", "cols", "rows", "steps", "tbl", "cht", "pic"}
SKIP = {"rules/client_hash.json"}
# 글 파일 안에 넣은 그림 = 래스터 그림 base64(40자 넘게). svg 그림(data:image/svg+xml)은 토스페이스 원본이 갤러리에 그대로 들어가 보지 않음
IMG = re.compile(r"data:image/(?:png|jpe?g|webp|gif|bmp|avif);base64,([A-Za-z0-9+/=]{40,})")
# 로고 · Kick-off 그림 묶음 = ecs.engine() 이 만드는 window.ECOM_LOGO 값(green, white, art, co). 그것을 만드는 코드 글자는 안 걸림
LOGO = re.compile(r"ECOM_LOGO\s*=\s*\{\s*[\"']?(?:green|white|art|co)\b")
# 사람이 보고 넣은 견본 그림 — (경로, 그림 base64 의 sha256 앞 16자) → 까닭. 그림이 바뀌거나 다른 파일로 옮기면 다시 걸림
ALLOW_IMG = {("style/demo6_broadcast.json", "400dad974e5d051c"): "엔진 등각 장면(iso)을 찍은 견본 그림 — 6판 방송 구성 견본 5장 photo 블록"}
ZERO = re.compile(r"^0*$")
# 우리가 구운 입체 모형 그림(tools/model3d) — 이름과 sha256 이 같은 판의 목록에 있어야 허용
MODEL = re.compile(r"library/models/([a-z0-9_]+)\.webp")
MODELS_JSON = "library/models/models.json"


class Report:
    def __init__(self):
        self.bad, self.strings, self.names = {}, {}, {}

    def fail(self, msg):
        self.bad.setdefault(msg, None)

    def text(self, s, where):
        s = s.strip() if isinstance(s, str) else ""
        if s:
            self.strings.setdefault(s, where)

    def name(self, rel, where):
        """경로 조각마다(폴더 · 파일 이름). 「library/dict13」 처럼 조각끼리 이어 붙지 않게 따로 봄"""
        for part in rel.split("/"):
            if part:
                self.names.setdefault(part, where)


def skipped(rel):
    return rel.startswith((".git/", ".omc/")) or "__pycache__/" in rel or rel in SKIP or rel == "style/preview.html"


def is_text(rel):
    p = Path(rel)
    return p.suffix.lower() in TEXT or p.name in TEXT_NAMES


def load_models(data):
    """library/models/models.json 내용(bytes) → {이름: {sha256 …}}. 없거나 못 읽으면 빈 목록(= 모형 그림도 걸림)"""
    try:
        o = json.loads(data.decode("utf-8")) if data else {}
    except ValueError:
        return {}
    return o if isinstance(o, dict) else {}


def own_model(rel, data, models):
    """tools/model3d 로 구운 모형 그림만 허용 : 목록(models = 같은 판의 models.json)에 이름과 sha256 이 있어야 함"""
    m = MODEL.fullmatch(rel)
    if not m:
        return False
    o = models.get(m[1]) if isinstance(models, dict) else None
    return isinstance(o, dict) and o.get("sha256") == hashlib.sha256(data).hexdigest()


def json_strings(o, path=""):
    """(칸 경로, 글) — 걸렸을 때 어느 칸인지만 알려 주려고 경로를 같이 넘김(글 자체는 찍지 않음)"""
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield path + "{key}", k
            yield from json_strings(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from json_strings(v, f"{path}[{i}]")


def embeds(rep, rel, txt, where):
    for m in IMG.finditer(txt):
        h = hashlib.sha256(m.group(1).encode()).hexdigest()[:16]
        if (rel, h) not in ALLOW_IMG:
            rep.fail(f"그림(base64)이 글 파일에 들어감 : {where} (그림 {h} — 사람이 보고 넣은 견본이면 check_public.py ALLOW_IMG 에 까닭과 함께)")
    if LOGO.search(txt):
        rep.fail(f"로고 · Kick-off 그림 묶음(ECOM_LOGO)이 공개 파일에 들어감 : {where} (page_html(..., brand=False) 로 다시 만들기)")


def scan_file(rep, rel, data, where=None, models=None):
    """파일 하나(이름 · 종류 · 내용). where = 걸렸을 때 앞에 붙일 말(커밋 전 검사는 「넣은 파일」), models = 같은 판의 모형 목록"""
    if skipped(rel):
        return
    at = f"{where} {rel}" if where else rel
    rep.name(rel, f"파일 이름 {at}")
    if not is_text(rel):
        if not ALLOW_BIN.match(rel) and not own_model(rel, data, models):
            rep.fail(f"올리면 안 되는 파일 : {at}")
        return
    txt = data.decode("utf-8", errors="ignore")
    if rel.lower().endswith(".json"):
        try:
            doc = json.loads(txt)
        except ValueError:
            rep.fail(f"JSON 을 못 읽음 : {at}")
            embeds(rep, rel, txt, at)
            return
        if rel.startswith("library/skeletons/") and isinstance(doc, dict):
            for rid, sk in doc.items():
                if not re.fullmatch(r"r\d{5}", rid) or set(sk) - SKEL_KEYS:
                    rep.fail(f"골격 칸 이상 : {at} {rid}")
                if any(set(b) - BOX_KEYS for b in sk.get("boxes", [])):
                    rep.fail(f"골격 칸 이상 : {at} {rid}")
                if any(set(ln) - LINE_KEYS for ln in sk.get("lines", [])):
                    rep.fail(f"골격 선 칸 이상 : {at} {rid}")
        if rel == "library/catalog.json" and isinstance(doc, dict):
            for it in doc.get("items", []):
                if set(it) - ITEM_KEYS:
                    rep.fail(f"목록 칸 이상 : {it.get('id')} {sorted(set(it) - ITEM_KEYS)}")
        for path, s in json_strings(doc):  # 한 줄로 된 JSON 도 글 값마다 따로(\u 로 적은 글도 풀어서)
            rep.text(s, f"{at} {path}")
            embeds(rep, rel, s, f"{at} {path}")
        return
    embeds(rep, rel, txt, at)
    for n, line in enumerate(txt.splitlines(), 1):
        rep.text(line, f"{at} 줄 {n}")


def git(root, *args, inp=None):
    try:
        r = subprocess.run(["git", "-c", "core.quotepath=off", "-C", str(root), *args], capture_output=True, input=inp, timeout=600)
    except (OSError, subprocess.TimeoutExpired):
        return 1, b""
    return r.returncode, r.stdout


def zsplit(b):
    return [x for x in b.decode("utf-8", errors="surrogateescape").split("\0") if x]


def scan_tree(rep, root):
    rc, out = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")  # 올라갈 파일만(.gitignore 로 빠진 로고 · 미리 보기는 제외)
    rels = zsplit(out) if rc == 0 else [p.relative_to(root).as_posix() for p in root.rglob("*")]
    mj = root / MODELS_JSON
    models = load_models(mj.read_bytes() if mj.is_file() else None)
    for rel in sorted(rels):
        f = root / rel
        if f.is_file():
            scan_file(rep, rel, f.read_bytes(), models=models)


def scan_staged(rep, root):
    rc, out = git(root, "diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR")
    if rc != 0:
        rep.fail("넣은 파일 목록을 못 읽음(git diff --cached)")
        return 0
    rels = zsplit(out)
    rc, mj = git(root, "cat-file", "blob", ":" + MODELS_JSON)  # 모형 그림은 같이 넣은 판의 목록과 대조
    models = load_models(mj if rc == 0 else None)
    for rel in rels:
        rc, data = git(root, "cat-file", "blob", ":" + rel)
        if rc != 0:
            rep.fail(f"넣은 파일을 못 읽음 : {rel}")
            continue
        scan_file(rep, rel, data, "넣은 파일", models)
    return len(rels)


def scan_message(rep, path):
    txt = Path(path).read_text(encoding="utf-8", errors="ignore")
    for n, line in enumerate(txt.splitlines(), 1):
        if line.startswith("# ------------------------ >8"):
            break
        if not line.startswith("#"):
            rep.text(line, f"커밋 메시지 줄 {n}")


def unquote(p):
    if p.startswith('"') and p.endswith('"'):
        return codecs.escape_decode(p[1:-1].encode("utf-8"))[0].decode("utf-8", errors="replace")
    return p


def added_line(rep, rel, line, where):
    if rel.lower().endswith(".json"):  # JSON 줄은 글 값을 풀어서(\u 로 적은 글도)
        for m in re.finditer(r'"(?:[^"\\]|\\.)*"', line):
            try:
                v = json.loads(m.group(0))
            except ValueError:
                continue
            rep.text(v, where)
            embeds(rep, rel, v, where)
    else:
        rep.text(line, where)
    embeds(rep, rel, line, where)


def scan_commit(rep, root, c):
    sc = c[:9]
    _, msg = git(root, "log", "-1", "--format=%B", c)
    for n, line in enumerate(msg.decode("utf-8", errors="ignore").splitlines(), 1):
        rep.text(line, f"커밋 {sc} 메시지 줄 {n}")
    _, out = git(root, "diff-tree", "-r", "--root", "--no-commit-id", "--name-only", "-z", "--diff-filter=ACMR", c)
    models = None
    for rel in zsplit(out):
        if skipped(rel):
            continue
        rep.name(rel, f"커밋 {sc} 파일 이름 {rel}")
        if not is_text(rel) and not ALLOW_BIN.match(rel):
            ok = False
            if MODEL.fullmatch(rel):  # 구운 입체 모형은 그 커밋의 그림 · 목록끼리 대조(지금 목록과 대면 나중에 다시 구운 모형이 옛 커밋에서 걸림)
                if models is None:
                    rc, mj = git(root, "cat-file", "blob", f"{c}:{MODELS_JSON}")
                    models = load_models(mj if rc == 0 else None)
                rc, data = git(root, "cat-file", "blob", f"{c}:{rel}")
                ok = rc == 0 and own_model(rel, data, models)
            if not ok:
                rep.fail(f"올리면 안 되는 파일(커밋 {sc}) : {rel}")
    # 더한 줄(합치기 커밋은 앞 커밋들이 범위에 들어 있어 메시지만 봄)
    _, patch = git(root, "diff-tree", "-r", "--root", "--no-commit-id", "-p", "--unified=0", "--no-color", "--no-ext-diff",
                   "--diff-filter=ACMR", "--src-prefix=a/", "--dst-prefix=b/", c)
    cur, head = None, False
    for line in patch.decode("utf-8", errors="ignore").split("\n"):
        if line.startswith("diff --git "):
            cur, head = None, True
        elif head:
            if line.startswith("+++ "):  # 띄어 쓴 이름이면 git 이 끝에 탭을 붙임(「+++ b/보고 자료.md\t」) — 떼지 않으면 그 파일 더한 줄을 통째로 못 봄
                p = unquote(line[4:].rstrip("\r").rstrip("\t"))
                cur = p[2:] if p.startswith("b/") else None
            elif line.startswith("@@"):
                head = False
        elif line.startswith("+") and cur and not skipped(cur) and is_text(cur):
            added_line(rep, cur, line[1:], f"커밋 {sc} {cur} 더한 줄")


def commits(root, revs):
    rc, out = git(root, "rev-list", "--reverse", *revs)
    return out.decode().split() if rc == 0 else None


def resolve_range(root, spec):
    """A..B → rev-list 인자. A 가 없거나(새 가지 · 강제 push) 이 저장소에 없으면 기본 가지 뒤 커밋, 그것도 없으면 맨 끝 커밋만"""
    base, _, head = spec.partition("..")
    head = head or "HEAD"
    if base and not ZERO.match(base) and git(root, "cat-file", "-e", base + "^{commit}")[0] == 0:
        return [f"{base}..{head}"], ""
    default = os.environ.get("ECOM_DEFAULT_BRANCH") or "main"
    for ref in (f"origin/{default}", default):
        if git(root, "rev-parse", "--verify", "-q", ref + "^{commit}")[0] == 0 and commits(root, [f"{ref}..{head}"]):
            return [f"{ref}..{head}"], f"기준 커밋({base[:12] or '없음'})을 못 찾아 {ref} 뒤 커밋을 봄"
    return ["-1", head], f"기준 커밋({base[:12] or '없음'})을 못 찾아 맨 끝 커밋만 봄"


def scan_revs(rep, root, revs):
    cs = commits(root, revs)
    if cs is None:
        rep.fail(f"커밋 목록을 못 읽음 : {' '.join(revs)}")
        return 0
    for c in cs:
        scan_commit(rep, root, c)
    return len(cs)


def pre_push_revs(root, stdin, remote=""):
    """git pre-push 훅 표준 입력(<로컬 ref> <로컬 sha> <원격 ref> <원격 sha>) → 올릴 커밋의 rev-list 인자들.
    remote = 훅의 첫 인자(올릴 원격 이름). 새 가지는 그 원격에 이미 있는 커밋만 뺀다 — 「어느 원격엔가 있음」으로 빼면
    비공개 저장소(다른 원격)에서 받아 온 커밋을 공개 원격에 올릴 때 하나도 안 봄. 이름 없는 주소로 올리면 모든 원격 것을 뺌"""
    rc, names = git(root, "remote")
    named = remote and rc == 0 and remote in names.decode("utf-8", errors="ignore").split()
    excl = f"--remotes={remote}" if named else "--remotes"
    out = []
    for line in stdin.splitlines():
        p = line.split()
        if len(p) != 4 or ZERO.match(p[1]):  # 가지 지우기
            continue
        lsha, rsha = p[1], p[3]
        if not ZERO.match(rsha) and git(root, "cat-file", "-e", rsha + "^{commit}")[0] == 0:
            out.append([f"{rsha}..{lsha}"])
        else:  # 새 가지 : 올릴 원격에 아직 없는 커밋
            out.append([lsha, "--not", excl])
    return out


def must_fail_without_key():
    """공개 저장소의 GitHub 작업이면 열쇠 없음 = 실패. 공개 여부를 모르면(워크플로가 안 넘김) 공개로 봄"""
    return os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("ECOM_REPO_PRIVATE", "").strip().lower() != "true"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=str(Path(__file__).resolve().parent.parent))
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--range", default="", help="A..B — 맨 끝 트리 + 그 사이 커밋(메시지 · 더한 줄 · 더한 파일)")
    g.add_argument("--staged", action="store_true", help="커밋 전 훅 : 이번 커밋에 넣은 파일만")
    g.add_argument("--message", default="", help="커밋 메시지 훅 : 메시지 파일")
    g.add_argument("--pre-push", nargs="?", const="", default=None, metavar="원격", help="올리기 전 훅 : 표준 입력의 ref 로 올릴 커밋 전부(원격 = 훅 첫 인자)")
    a = ap.parse_args()
    for st in (sys.stdout, sys.stderr):  # 한국어 윈도에서 파이프로 돌면(깃 배시 · 훅) 출력이 cp949 — 못 찍는 글자(✗ · —)로 죽어 훅이 커밋을 막지 않게
        try:
            st.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    root = Path(a.root).resolve()
    rep, notes = Report(), []
    if a.staged:
        scan_staged(rep, root)
    elif a.message:
        scan_message(rep, a.message)
    elif a.pre_push is not None:
        n = 0
        for revs in pre_push_revs(root, sys.stdin.read(), a.pre_push):
            n += scan_revs(rep, root, revs)
        notes.append(f"올릴 커밋 {n}개")
    else:
        scan_tree(rep, root)
        if a.range:
            revs, note = resolve_range(root, a.range)
            n = scan_revs(rep, root, revs)
            notes.append(f"커밋 {n}개" + (f" — {note}" if note else ""))
    key = hash_key()
    hashes = client_hashes(root / "rules" / "client_hash.json") if key else None
    if key and hashes is None:  # 다른 열쇠로 대조하면 아무 이름도 안 걸려 통과로 보임
        rep.fail("열쇠(ECOM_HASH_KEY)가 고객명 목록을 만든 열쇠와 달라 고객명 대조를 못 함")
    elif key:
        for s, where in rep.strings.items():
            h = hit(s, hashes)
            if h:
                rep.fail(f"고객명 해시 일치 : {where[:160]} (글자 수 {len(h)})")
        # 파일 이름은 낱말 이음표(- _ .)로도 나눠 봄(zorbex-deck.json 꼴). 두 글자 이름도 내용과 같은 기준으로 걸림 —
        # 두 글자 회사명(영문 약칭 · 한글)이 많고, 지금 경로 조각의 두 글자 낱말(js · md · t1 …)은 모두 내용에도 낱말로 있어 이미 대조되고 있음
        for part, where in rep.names.items():
            h = hit(part, hashes) or hit(re.sub(r"[-_.]+", " ", part), hashes)
            if h:
                rep.fail(f"고객명 해시 일치(이름) : {where[:160]} (글자 수 {len(h)})")
    elif must_fail_without_key():
        rep.fail("열쇠(ECOM_HASH_KEY)가 없어 고객명 대조를 못 함 — 공개 저장소에서는 실패(비밀값 확인, 포크 PR 이면 비밀값이 안 넘어감)")
    for b in rep.bad:
        print("✗", b)
    tail = f" — {', '.join(notes)}" if notes else ""
    if rep.bad:
        print(f"공개 검사 : 걸림 {len(rep.bad)}" + ("" if key else " (고객명 대조는 못 함 — 열쇠 없음)") + tail)
        sys.exit(1)
    if not key:
        msg = "고객명 대조 건너뜀 — 통과 아님(열쇠 ECOM_HASH_KEY 없음, 칸 · 파일 · 그림 검사는 걸린 것 없음)"
        if os.environ.get("GITHUB_ACTIONS") == "true":
            print(f"::warning title=공개 검사 고객명 대조 건너뜀::{msg}")
            sm = os.environ.get("GITHUB_STEP_SUMMARY")
            if sm:
                with open(sm, "a", encoding="utf-8") as f:
                    f.write(f"공개 검사 : {msg}\n")
        print(f"공개 검사 : {msg}{tail}", file=sys.stderr if (a.staged or a.message or a.pre_push is not None) else sys.stdout)
        sys.exit(2)
    print(f"공개 검사 : 통과 (글 {len(rep.strings)}개 · 이름 {len(rep.names)}개 대조){tail}")
    sys.exit(0)


if __name__ == "__main__":
    main()

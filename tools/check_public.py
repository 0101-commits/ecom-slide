# 공개 검사 — 저장소에 고객 흔적이 들어오지 않았는지. push 마다 GitHub 작업이 돌리고, 걸리면 실패.
#  · JSON 은 모든 글 값(열쇠 이름 포함)을 하나씩, 그 밖의 글 파일은 줄마다 끝까지 고객명 열쇠 해시와 대조
#    (열쇠 = 환경 변수 ECOM_HASH_KEY. 없으면 이름 대조만 건너뛰고 알림)
#  · 골격 · 목록에 정해진 칸 말고 다른 칸이 있으면 실패
#  · 그림 · PPTX · 엑셀 같은 파일이 들어오면 실패(글꼴, 그리고 우리가 구운 입체 모형 = library/models/models.json 의 sha256 과 똑같은 파일 빼고)
# 실행: python tools/check_public.py [저장소 경로]
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from ref_build import client_hashes, hash_key, hit  # noqa: E402

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
TEXT = {".json", ".md", ".py", ".js", ".mjs", ".css", ".html", ".yml", ".yaml", ".txt", ".ps1", ".cmd", ".svg"}
TEXT_NAMES = {".gitignore", ".gitattributes"}
ALLOW_BIN = re.compile(r"^style/fonts/.+\.woff2$")
SKEL_KEYS = {"w", "h", "body", "boxes", "lines"}
BOX_KEYS = {"k", "x", "y", "w", "h", "fill", "line", "rot", "chars", "paras", "sz", "slot", "pic", "rows", "cols", "chart", "ser", "cat"}
LINE_KEYS = {"x1", "y1", "x2", "y2", "arrow"}
ITEM_KEYS = {"id", "s", "t", "tn", "ch", "kind", "layout", "nb", "ns", "cols", "rows", "steps", "tbl", "cht", "pic"}
SKIP = {"rules/client_hash.json"}


def own_model(f, rel):
    """tools/model3d 로 구운 모형 그림만 허용 : 목록에 이름과 sha256 이 있어야 함"""
    m = re.fullmatch(r"library/models/([a-z0-9_]+)\.webp", rel)
    if not m:
        return False
    import hashlib
    o = json.loads((ROOT / "library" / "models" / "models.json").read_text(encoding="utf-8")).get(m[1], {})
    return o.get("sha256") == hashlib.sha256(f.read_bytes()).hexdigest()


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


def main():
    key = hash_key()
    hashes = client_hashes(ROOT / "rules" / "client_hash.json")
    bad, strings = [], {}
    if key and hashes is None:
        bad.append("ECOM_HASH_KEY 가 고객명 목록을 만든 열쇠와 다름")
        key = ""
    try:  # 올라갈 파일만(.gitignore 로 빠진 로고 · 미리 보기는 제외)
        import subprocess
        ls = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True, encoding="utf-8", timeout=60)
        files = [ROOT / x for x in ls.stdout.splitlines() if x.strip()] if ls.returncode == 0 else list(ROOT.rglob("*"))
    except Exception:
        files = list(ROOT.rglob("*"))
    for f in sorted(files):
        if not f.is_file():
            continue
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith((".git/", ".omc/")) or "__pycache__/" in rel or rel in SKIP or rel == "style/preview.html":
            continue
        if f.suffix.lower() not in TEXT and f.name not in TEXT_NAMES:
            if not ALLOW_BIN.match(rel) and not own_model(f, rel):
                bad.append(f"올리면 안 되는 파일 : {rel}")
            continue
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if f.suffix.lower() == ".html" and re.search(r"window\.ECOM_LOGO\s*=\s*\{\s*\"", txt):
            bad.append(f"로고 · Kick-off 그림이 공개 파일에 들어감 : {rel} (page_html(..., brand=False) 로 다시 만들기)")
        if f.suffix.lower() == ".html" and re.search(r"data:image/(png|jpe?g|webp);base64,", txt):
            bad.append(f"그림(base64)이 공개 HTML 에 들어감 : {rel}")
        if f.suffix.lower() == ".json":
            try:
                data = json.loads(txt)
            except ValueError:
                bad.append(f"JSON 을 못 읽음 : {rel}")
                continue
            if rel.startswith("library/skeletons/"):
                for rid, sk in data.items():
                    if not re.fullmatch(r"r\d{5}", rid) or set(sk) - SKEL_KEYS:
                        bad.append(f"골격 칸 이상 : {rel} {rid}")
                    if any(set(b) - BOX_KEYS for b in sk.get("boxes", [])):
                        bad.append(f"골격 칸 이상 : {rel} {rid}")
                    if any(set(l) - LINE_KEYS for l in sk.get("lines", [])):
                        bad.append(f"골격 선 칸 이상 : {rel} {rid}")
            if rel == "library/catalog.json":
                for it in data["items"]:
                    if set(it) - ITEM_KEYS:
                        bad.append(f"목록 칸 이상 : {it['id']} {sorted(set(it) - ITEM_KEYS)}")
            for path, s in json_strings(data):  # 한 줄로 된 JSON 도 글 값마다 따로
                if s.strip():
                    strings.setdefault(s.strip(), (rel, path))
            continue
        for n, line in enumerate(txt.splitlines(), 1):
            s = line.strip()
            if s:
                strings.setdefault(s, (rel, f"줄 {n}"))
    if key:
        for s, (rel, where) in strings.items():
            h = hit(s, hashes)
            if h:
                bad.append(f"고객명 해시 일치 : {rel} {where[:120]} (글자 수 {len(h)})")
    else:
        print("! ECOM_HASH_KEY 가 없어 고객명 대조는 건너뜀(칸 · 파일 검사는 함)")
    for b in bad:
        print("✗", b)
    print("공개 검사 :", "통과" if not bad else f"걸림 {len(bad)}", f"(글 {len(strings)}개 대조)" if key else "")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

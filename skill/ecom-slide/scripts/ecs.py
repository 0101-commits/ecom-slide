#!/usr/bin/env python3
# ECOM 발표 만들기 — 단계 명령 하나로 묶음. Windows(앱 Code 탭) · Ubuntu(웹 Code 탭) 모두 파이썬 3.9+ 만 있으면 됨.
#   setup                       레퍼런스 저장소(ecom-slide) 받기 · 갱신, 필요한 꾸러미 · 브라우저 확인
#   new <회차> --title --date   sessions/<회차>/ 만들기
#   read <회차>                 자료 폴더 글 뽑기 → work/자료.txt
#   series [--q 말] [--id ID]   공개 수치 파일 찾기 · 값 보기
#   find [--layout --cols ...]  HCG 골격 찾기
#   table <회차>                outline.json · deck.json 을 계획 표로
#   lint <회차>                 deck.json 규칙 점검(브라우저 없이)
#   build <회차>                발표 파일 하나로 묶기 → sessions/<회차>/ECOM_<회차>.html
#   check <회차> [--shots]      화면 재기 + 규칙 점검 → work/check.md
# 결과는 늘 JSON 한 줄(마지막 줄). 오류면 {"error": "..."}.
import tempfile
import argparse, base64, html, json, os, re, shutil, subprocess, sys, unicodedata, zipfile
from pathlib import Path

LIB_URL = "https://github.com/0101-commits/ecom-slide"
KINDS = {"cover", "part", "end", "statement", "number", "chart", "diagram", "compare", "question", "table", "kpi", "headline", "drivers", "term"}
CHARTS = {"bar", "line", "cumline", "hbar", "race", "zoom", "wipe", "slope", "rank", "morph", "split", "bridge", "waffle", "combo", "minis", "donut"}
LAYOUTS = {"columns", "flow", "cycle", "hub", "tree", "pyramid", "matrix", "timeline", "venn", "skeleton"}


def say(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False))
    sys.exit(code)


def root():
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, timeout=10)
        if r.returncode == 0 and r.stdout.strip():
            return Path(r.stdout.strip())
    except Exception:
        pass
    return Path.cwd()


BUNDLED = Path(__file__).resolve().parent.parent / "lib"   # 스킬 묶음(zip)에 든 엔진 · 규칙 · 목업


def lib_dir():
    env = os.environ.get("ECOM_SLIDE_LIB")
    if env:
        return Path(env)
    if (BUNDLED / "style" / "deck.js").exists():
        return BUNDLED
    return root() / ".ecom-slide"


# Mac(Homebrew 파이썬)은 pip 설치를 막음(PEP 668) → 전용 가상환경에 깔고 여기서 불러 씀. Windows 는 해당 없음
VENV = Path(os.path.expanduser("~")) / ".ecom-slide-venv"   # Path.home() 은 홈 폴더를 모르면 오류로 멈춤


def venv_site():
    return VENV / "lib" / f"python{sys.version_info[0]}.{sys.version_info[1]}" / "site-packages"


def use_venv():
    if sys.platform != "win32" and venv_site().is_dir() and str(venv_site()) not in sys.path:
        sys.path.append(str(venv_site()))


def venv_install(pkg):
    if not (venv_site() / "pip").is_dir() or not (VENV / "bin" / "python").exists():   # 처음, 파이썬 판이 바뀜, 만들다 끊김
        r = subprocess.run([sys.executable, "-m", "venv", "--clear", str(VENV)], capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            return r
    r = subprocess.run([str(VENV / "bin" / "python"), "-m", "pip", "install", "-q", pkg], capture_output=True, text=True, timeout=300)
    use_venv()
    return r


use_venv()


def sess(name):
    p = root() / "sessions" / name
    if not p.exists():
        say({"error": f"회차 폴더가 없어요 : sessions/{name} — 먼저 new"}, 1)
    (p / "work").mkdir(exist_ok=True)
    return p


def load(p, default=None):
    if not Path(p).exists():
        return default
    return json.load(open(p, encoding="utf-8"))


def browser():
    cands = [os.environ.get("CHROME_PATH", ""),
             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
             r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
             r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             os.path.expanduser("~/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
             "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
             "/Applications/Chromium.app/Contents/MacOS/Chromium"]
    for c in cands:
        if c and Path(c).exists():
            return c
    for n in ("google-chrome", "chromium", "chromium-browser", "msedge"):
        w = shutil.which(n)
        if w:
            return w
    return None


# ───────── setup ─────────
# 까는 판을 정해 둠. pypdf 7 은 파이썬 3.10 부터라 맥 기본 파이썬 3.9 에는 6판의 끝 판
PINS = {"pypdf": "7.3.1" if sys.version_info >= (3, 10) else "6.21.4", "fonttools": "4.60.2", "brotli": "1.2.1"}


def cmd_setup(a):
    lib = lib_dir()
    msg = []
    if lib == BUNDLED:
        msg.append("스킬 묶음 판")
    elif (lib / ".git").exists():
        r = subprocess.run(["git", "-C", str(lib), "pull", "--ff-only", "-q"], capture_output=True, text=True, timeout=300)
        msg.append("갱신" if r.returncode == 0 else "갱신 실패(지난 판으로 진행)")
    elif lib.exists() and (lib / "style").exists():
        msg.append("로컬 판")
    else:
        r = subprocess.run(["git", "clone", "--depth", "1", "-q", LIB_URL, str(lib)], capture_output=True, text=True, timeout=600)
        if r.returncode != 0:
            say({"error": "레퍼런스 저장소를 못 받았어요 : " + (r.stderr or "")[-200:]}, 1)
        msg.append("받음")
    gi = root() / ".gitignore"
    if lib.parent == root() and (not gi.exists() or ".ecom-slide" not in gi.read_text(encoding="utf-8")):
        with open(gi, "a", encoding="utf-8") as f:
            f.write("\n.ecom-slide/\nsessions/*/work/shots/\n")
    deps = {}
    for mod, pkg in (("pypdf", "pypdf"), ("fontTools", "fonttools"), ("brotli", "brotli")):
        try:
            __import__(mod)
            deps[pkg] = True
        except ImportError:
            pin = f"{pkg}=={PINS[pkg]}"
            r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--user", pin], capture_output=True, text=True, timeout=300)
            if r.returncode != 0:
                r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", pin], capture_output=True, text=True, timeout=300)
            if r.returncode != 0 and sys.platform != "win32" and "externally-managed" in (r.stderr or ""):
                r = venv_install(pin)
            deps[pkg] = r.returncode == 0
    cat = load(lib / "library" / "catalog.json", {"count": 0})
    ser = load(lib / "data" / "series.json", {"series": {}})
    say({"ready": True, "lib": str(lib), "lib_state": msg, "refs": cat.get("count", 0), "series": len(ser.get("series", {})),
         "series_updated": ser.get("updated", ""), "browser": browser(), "deps": deps})


# ───────── new ─────────
def cmd_new(a):
    p = root() / "sessions" / a.name
    (p / "자료").mkdir(parents=True, exist_ok=True)
    (p / "work").mkdir(exist_ok=True)
    meta = load(p / "session.json", {}) or {}
    meta.update({"session": a.name, "title": a.title or meta.get("title", ""), "date": a.date or meta.get("date", ""),
                 "series": a.series if a.series is not None else meta.get("series", "경제지표101")})
    json.dump(meta, open(p / "session.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    say({"ok": True, "dir": str(p), "자료": str(p / "자료"), "meta": meta})


# ───────── read ─────────
def text_of(f):
    ext = f.suffix.lower()
    if ext in (".txt", ".md", ".csv", ".json"):
        return f.read_text(encoding="utf-8", errors="ignore")
    if ext in (".html", ".htm"):
        t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", f.read_text(encoding="utf-8", errors="ignore"), flags=re.S | re.I)
        return html.unescape(re.sub(r"<[^>]+>", " ", t))
    if ext == ".pdf":
        from pypdf import PdfReader
        return "\n".join((pg.extract_text() or "") for pg in PdfReader(str(f)).pages)
    if ext in (".docx", ".pptx", ".xlsx"):
        z = zipfile.ZipFile(f)
        parts = [n for n in z.namelist() if re.match(r"(word/document|ppt/slides/slide\d+|xl/sharedStrings)\.xml$", n)]
        parts.sort(key=lambda n: int(re.sub(r"\D", "", n) or 0))
        out = []
        for n in parts:
            x = z.read(n).decode("utf-8", "ignore")
            x = re.sub(r"</(w:p|a:p|si)>", "\n", x)
            out.append(html.unescape(re.sub(r"<[^>]+>", "", x)))
        return "\n".join(out)
    return ""


def mac_junk(f):
    """Finder 가 만드는 파일(.DS_Store, ._이름). Windows 는 전과 같이 모두 읽음"""
    return sys.platform != "win32" and (f.name == ".DS_Store" or f.name.startswith("._"))


def stem_nfc(f):
    """Finder 에서 지은 한글 이름은 풀어쓴 꼴(NFD)이라 덱에 적은 이름과 달라짐 → 합친 꼴로. Windows 는 전과 같이 그대로"""
    return f.stem if sys.platform == "win32" else unicodedata.normalize("NFC", f.stem)


def cmd_read(a):
    p = sess(a.name)
    files = [f for f in sorted((p / "자료").rglob("*")) if f.is_file() and not mac_junk(f)]
    out, rows = [], []
    for f in files:
        try:
            t = re.sub(r"[ \t]+", " ", text_of(f)).strip()
        except Exception as e:
            t, err = "", str(e)[:80]
            rows.append({"file": f.name, "chars": 0, "error": err})
            continue
        rows.append({"file": f.name, "chars": len(t)})
        if t:
            out.append(f"===== {f.name} =====\n{t}\n")
    (p / "work" / "자료.txt").write_text("\n".join(out), encoding="utf-8")
    say({"ok": True, "files": rows, "out": str(p / "work" / "자료.txt"),
         "hint": "스캔 PDF(글자 0)는 그림으로 읽어 주세요" if any(r.get("chars") == 0 for r in rows) else ""})


# ───────── series · fetch (열쇠 없이 작성하는 날 최신 값) ─────────
def cmd_series(a):
    """계열 번호 사전(data/series_ids.json)에서 찾기 — 값은 fetch 로 받음"""
    cfg = load(lib_dir() / "data" / "series_ids.json", {"series": []})
    q = (a.q or "").lower()
    hits = [s for s in cfg.get("series", []) if not q or q in s["name"].lower() or q in s["id"].lower()]
    say({"count": len(hits), "series": hits, "hint": "값 받기 : ecs.py fetch <회차> <id> --since 2021.01"})


def http_get(url, tries=3):
    # FRED 는 파이썬 기본 이름표를 막음 → curl 과 같은 이름표 · 잠깐 끊김은 다시
    import time, urllib.request
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "curl/8.4.0", "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "ignore")
        except Exception as e:
            last = e
            time.sleep(2 * (k + 1))
    raise last


def periods(cyc, since, until):
    out = []
    if cyc == "M":
        y, m = int(since[:4]), int(since[5:7] or 1)
        while (y, m) <= until:
            out.append(f"{y}{m:02d}"); m += 1
            if m > 12: y, m = y + 1, 1
    elif cyc == "Q":
        y, q = int(since[:4]), (int(since[5:7] or 1) - 1) // 3 + 1
        while (y, q * 3) <= until:
            out.append(f"{y}Q{q}"); q += 1
            if q > 4: y, q = y + 1, 1
    else:
        out = [str(y) for y in range(int(since[:4]), until[0] + 1)]
    return out


def fetch_ecos(sid, since):
    from datetime import date
    _, stat, item, cyc = sid.split(":")
    t = date.today()
    ps = periods(cyc, since, (t.year, t.month))
    asked, ps = len(ps), ps[-300:]  # 30번까지만 물으므로 넘치면 오래된 쪽을 뺌. 앞에서부터 받으면 최근 몇 해가 조용히 빠졌음
    rows, unit, name, calls = [], "", "", 0
    for i in range(0, len(ps), 10):  # 공개 시험 열쇠 sample 은 한 번에 10건까지
        w = ps[i:i + 10]
        calls += 1
        j = json.loads(http_get(f"https://ecos.bok.or.kr/api/StatisticSearch/sample/json/kr/1/10/{stat}/{cyc}/{w[0]}/{w[-1]}/{item}"))
        for r in (j.get("StatisticSearch") or {}).get("row") or []:
            unit, name = r.get("UNIT_NAME", unit), r.get("ITEM_NAME1", name)
            tm = r["TIME"]
            p = f"{tm[:4]}.{tm[4:6]}" if cyc == "M" else (f"{tm[:4]}.Q{tm[-1]}" if cyc == "Q" else tm[:4])
            try:
                rows.append([p, float(r["DATA_VALUE"])])
            except (TypeError, ValueError):
                pass
    return {"name": name, "unit": unit, "source": f"한국은행 ECOS {stat}({item}) · 공개 시험 열쇠", "data": rows, "calls": calls,
            **({"cut": f"한 번에 300개까지라 {rows[0][0]} 부터 받음"} if asked > 300 and rows else {})}


def fetch_fred(sid, since):
    code = sid.split(":")[1]
    text = http_get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={code}&cosd={since[:4]}-{(since[5:7] or '01')}-01")
    acc = {}
    for line in text.splitlines()[1:]:
        d, _, v = line.partition(",")
        if not v or v.strip() in (".", ""):
            continue
        acc.setdefault(f"{d[:4]}.{d[5:7]}", []).append(float(v))
    data = [[k, round(sum(v) / len(v), 4)] for k, v in sorted(acc.items())]  # 날마다 나오는 계열은 월평균
    return {"name": code, "unit": "", "source": f"FRED {code}(세인트루이스 연준) · 열쇠 없는 내려받기", "data": data, "calls": 1}


def cmd_fetch(a):
    from datetime import datetime
    p = sess(a.name)
    try:
        r = fetch_ecos(a.id, a.since) if a.id.startswith("ecos:") else fetch_fred(a.id, a.since)
    except Exception as e:
        say({"error": f"숫자를 못 받았어요({type(e).__name__}). 웹 Code 탭이면 환경 네트워크에 ecos.bok.or.kr · fred.stlouisfed.org 를 허용하거나, 자료 폴더 · 웹 검색으로 받아 주세요."}, 1)
    cfg = {s["id"]: s for s in load(lib_dir() / "data" / "series_ids.json", {"series": []}).get("series", [])}
    if a.id in cfg:
        r["name"] = cfg[a.id]["name"]; r["unit"] = r["unit"] or cfg[a.id].get("unit", "")
    r.update({"id": a.id, "got": datetime.now().strftime("%Y.%m.%d %H:%M")})
    d = p / "work" / "series"; d.mkdir(parents=True, exist_ok=True)
    f = d / (re.sub(r"[^A-Za-z0-9_.-]+", "_", a.id) + ".json")
    json.dump(r, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    if not r["data"]:
        say({"error": f"받은 값이 없어요 : {a.id} — 번호를 확인해 주세요"}, 1)
    say({"ok": True, "id": a.id, "name": r["name"], "unit": r["unit"], "n": len(r["data"]), "first": r["data"][0], "last": r["data"][-3:],
         "got": r["got"], "calls": r["calls"], "file": str(f), **({"cut": r["cut"]} if r.get("cut") else {})})


# ───────── mockup (목업 300) ─────────
def cmd_mockup(a):
    m = load(lib_dir() / "library" / "mockups" / "mockups.json")
    if not m:
        say({"error": "목업 목록이 없어요 — setup 먼저"}, 1)
    items = m if isinstance(m, list) else (m.get("items") or m.get("mockups") or [])
    if a.id:
        hit = next((x for x in items if x["id"] == a.id), None)
        if not hit:
            say({"error": f"목업 없음 : {a.id}"}, 1)
        say({"id": hit["id"], "kind": hit.get("kind"), "family": hit.get("family"), "slide": hit["slide"]})
    q = (a.q or "").lower()
    xt = load(lib_dir() / "library" / "mockups" / "xtypes.json") or {"types": [], "kinds": {}}
    tk = xt["kinds"]
    want = None
    if getattr(a, "type", None):  # 설명 유형 : 코드(trend) 또는 이름 일부(추이)
        want = [y["code"] for y in xt["types"] if a.type in (y["code"],) or a.type in y["name"]]
        if not want:
            say({"error": f"설명 유형 없음 : {a.type}", "types": [y["name"] for y in xt["types"]]}, 1)
    hits = [x for x in items if (not a.family or a.family in (x.get("kind"), x.get("family")))
            and (not want or any(c in want for c in tk.get(x.get("kind"), [])))
            and (not q or q in json.dumps([x.get("title"), x.get("tags"), x.get("variant")], ensure_ascii=False).lower())]
    if want:  # 주 유형이 맞는 것 먼저
        hits.sort(key=lambda x: 0 if tk.get(x.get("kind"), [""])[:1] and tk[x["kind"]][0] in want else 1)
    fams = {}
    for x in items:
        fams[x.get("kind") or x.get("family")] = fams.get(x.get("kind") or x.get("family"), 0) + 1
    tn = {y["code"]: y["name"] for y in xt["types"]}
    say({"count": len(hits), "items": [{"id": x["id"], "kind": x.get("kind"), "types": [tn.get(c, c) for c in tk.get(x.get("kind"), [])], "layout": x.get("layout"), "variant": x.get("variant"), "title": x.get("title")} for x in hits[:a.n]],
         "families": fams if not (a.family or q or want) else None})


DOT = re.compile(r"\s*·\s*")


def undot(o, key="", cnt=None):
    """화면 글의 가운뎃점 → 쉼표. NO_VIS 칸(note · kind · id 등)은 그대로"""
    cnt = cnt if cnt is not None else [0]
    if isinstance(o, str):
        if key in NO_VIS or "·" not in o:
            return o
        cnt[0] += o.count("·")
        return DOT.sub(", ", o).strip(", ").replace(", ,", ",")
    if isinstance(o, list):
        return [undot(v, key, cnt) for v in o]
    if isinstance(o, dict):
        return {k: undot(v, k, cnt) for k, v in o.items()}
    return o


def cmd_fixdots(a):
    """덱(또는 목업 목록) 글의 가운뎃점을 쉼표로 — 6판 글 규칙. --write 없으면 몇 곳인지만"""
    f = Path(a.deck) if Path(a.deck).exists() else sess(a.deck) / "deck.json"
    d = load(f)
    if not d:
        say({"error": f"덱을 읽지 못함 : {f}"}, 1)
    cnt = [0]
    if "slides" in d:
        d["slides"] = [undot(s, "", cnt) for s in d["slides"]]
    if "mockups" in d:
        d["mockups"] = [dict(m, slide=undot(m.get("slide"), "", cnt), title=undot(m.get("title"), "title", cnt)) for m in d["mockups"]]
    if a.write and cnt[0]:
        raw = f.read_text(encoding="utf-8")  # 원래 형식(들여쓰기 여부) 그대로
        f.write_bytes(json.dumps(d, ensure_ascii=False, indent=1 if "\n " in raw[:4000] else None).encode("utf-8"))   # 줄바꿈 LF 고정. write_text(newline=) 는 3.10 부터
    say({"file": str(f), "dots": cnt[0], "written": bool(a.write and cnt[0])})


def cmd_textdiff(a):
    """초안 덱과 사용자가 고친 덱의 글 차이(장 차례 기준). 이유는 추정하지 말고 이 목록으로 묶어 물은 뒤 rules/write.md 「고친 방식」에 답만 더함"""
    A, B = load(Path(a.before)), load(Path(a.after))
    if not A or not B:
        say({"error": "두 덱 파일을 읽지 못함"}, 1)
    sa, sb = A.get("slides", []), B.get("slides", [])
    out = []
    for i in range(max(len(sa), len(sb))):
        x = dict(strings_of(sa[i])) if i < len(sa) else {}
        y = dict(strings_of(sb[i])) if i < len(sb) else {}
        tx = [t for k, t in strings_of(sa[i])] if i < len(sa) else []
        ty = [t for k, t in strings_of(sb[i])] if i < len(sb) else []
        gone = [t for t in tx if t not in ty]
        new = [t for t in ty if t not in tx]
        for g, n in zip(gone, new):
            out.append({"slide": i + 1, "before": g, "after": n})
        for g in gone[len(new):]:
            out.append({"slide": i + 1, "before": g, "after": None})
        for n in new[len(gone):]:
            out.append({"slide": i + 1, "before": None, "after": n})
    say({"slides": [len(sa), len(sb)], "changes": len(out), "items": out[:a.n]})


def cmd_packs(a):
    """주제 팩 3종(경제 · 업무 보고 · 일반)과 목적별 이야기 흐름 5종. name 을 주면 그 팩의 흐름을 장 차례로 풀어 보여 줌"""
    pk = load(lib_dir() / "library" / "packs" / "packs.json")
    if not pk:
        say({"error": "주제 팩 표가 없어요 — setup 먼저"}, 1)
    if not a.name:
        say({"packs": [{"code": k, "name": v["name"], "frame": v["frame"], "skin": v["skin"], "flows": [pk["flows"][f]["name"] for f in v["flows"]]} for k, v in pk["packs"].items()],
             "flows": [{"code": k, "name": v["name"], "use": v["use"], "steps": [s["role"] for s in v["steps"]]} for k, v in pk["flows"].items()]})
    v = pk["packs"].get(a.name) or next((x for x in pk["packs"].values() if x["name"] == a.name), None)
    if not v:
        say({"error": f"주제 팩 없음 : {a.name}", "packs": list(pk["packs"])}, 1)
    say(dict(v, flows={f: pk["flows"][f] for f in v["flows"]}))


def cmd_types(a):
    """설명 유형 26종 — 장이 전달하려는 내용의 형식. 주제와 무관하게 이 유형으로 목업을 고름(mockup --type)"""
    xt = load(lib_dir() / "library" / "mockups" / "xtypes.json")
    if not xt:
        say({"error": "설명 유형 표가 없어요 — setup 먼저"}, 1)
    say({"types": [{"code": y["code"], "name": y["name"], "question": y["q"], "draw": y["draw"], "blocks": y.get("blocks", []), "mockups": y["mockups_any"]} for y in xt["types"]]})


# ───────── find ─────────
def cmd_find(a):
    lib = lib_dir()
    cat = load(lib / "library" / "catalog.json")
    if not cat:
        say({"error": "레퍼런스 목록이 없어요 — setup 먼저"}, 1)
    sn = {s["code"]: s["name"] for s in cat["structs"]}
    it = [x for x in cat["items"] if x["nb"] > 0]  # 빈 골격(6장) 빼고
    if a.layout:
        it = [x for x in it if x["layout"] == a.layout]
    if a.kind:
        it = [x for x in it if x["kind"] == a.kind]
    if a.struct:
        it = [x for x in it if a.struct in sn.get(x["s"], "")]
    if a.cols:
        it = [x for x in it if x["cols"] == a.cols]
    if a.steps:
        it = [x for x in it if x["steps"] == a.steps]
    if a.slots:
        it = [x for x in it if abs(x["ns"] - a.slots) <= 1]
    it.sort(key=lambda x: (x["nb"], x["id"]))  # 단순한 것부터(무대용)
    say({"count": len(it), "items": [{"id": x["id"], "struct": sn.get(x["s"]), "layout": x["layout"], "cols": x["cols"],
                                       "rows": x["rows"], "slots": x["ns"], "steps": x["steps"], "boxes": x["nb"]} for x in it[:a.n]],
         "structs": None if (a.layout or a.kind or a.struct) else [(s["name"], s["n"], s["kind"], s["layout"]) for s in cat["structs"]]})


# ───────── 글 도우미 ─────────
MARK = re.compile(r"\*\*|\^\^|\[\[|\]\]")


def plain(s):
    return MARK.sub("", str(s or "")).replace("\\n", " ").replace("\n", " ")


def screen_texts(sl):
    """화면 겹 글(차트 라벨 · 숫자 · 출처 빼고)"""
    k = sl.get("kind")
    t = [sl.get("title", "")]
    if k in ("statement", "cover", "end", "part"):
        t += [sl.get("sub", ""), sl.get("desc", ""), sl.get("name", "") if k == "part" else ""] + list(sl.get("words", [])) + list(sl.get("captions", []))
    if k == "number":
        t += [sl.get("label", ""), sl.get("sub", "")]
    if k == "diagram":
        for i in sl.get("items", []):
            t += [i.get("head", ""), i.get("body", "")]
        t.append(sl.get("center", ""))
    if k == "compare":
        for side in ("left", "right"):
            s = sl.get(side, {}) or {}
            t += [s.get("head", ""), s.get("tag", "")] + list(s.get("points", []))
        t.append(sl.get("vs", ""))
    if k == "question":
        t += list(sl.get("options", []))
    return [plain(x) for x in t if x]


def nchars(texts):
    return sum(len(re.sub(r"[\s\d.,%·\-+=→()]", "", x)) for x in texts)


# ───────── table ─────────
def cmd_table(a):
    p = sess(a.name)
    d = load(p / "work" / "outline.json") or load(p / "deck.json")
    if not d:
        say({"error": "outline.json · deck.json 이 없어요"}, 1)
    if d.get("schema") == 3 or any(isinstance(x.get("eyebrow"), dict) for x in d.get("slides", [])):
        rows = ["| # | 자리 | 종류 | 묶음 | 주제 | 헤드메시지 | 넘김 · 바뀜 |", "|---|---|---|---|---|---|---|"]
        for i, x in enumerate(d["slides"], 1):
            e = x.get("eyebrow") or {}
            e = e if isinstance(e, dict) else {"group": e}
            pg = x.get("appendix") or i
            rows.append(f"| {pg} | {x.get('role', '')} | {x.get('kind')} | {e.get('group', '')} | {e.get('topic', '') or plain(x.get('title', ''))} | {plain(x.get('head', ''))[:60]} | {x.get('transition', '') or ''}{' · 바뀜 ' + str(len(x['beats'])) if x.get('beats') else ''} |")
        (p / "work" / "plan_table.md").write_text("\n".join(rows), encoding="utf-8")
        print("\n".join(rows))
        say({"ok": True, "slides": len(d["slides"]), "file": str(p / "work" / "plan_table.md")})
    rows = ["| # | 종류 | PART | 제목 | 골격 · 배치 |", "|---|---|---|---|---|"]
    for i, s in enumerate(d["slides"], 1):
        g = " · ".join(x for x in (s.get("layout", ""), s.get("skeleton", ""), (s.get("chart") or {}).get("type", "") if isinstance(s.get("chart"), dict) else s.get("chart", "")) if x)
        rows.append(f"| {i} | {s.get('kind')} | {s.get('part', '') or ''} | {plain(s.get('title') or s.get('name') or s.get('label', ''))} | {g} |")
    (p / "work" / "plan_table.md").write_text("\n".join(rows), encoding="utf-8")
    print("\n".join(rows))
    say({"ok": True, "slides": len(d["slides"]), "file": str(p / "work" / "plan_table.md")})


# ───────── lint (규칙 점검) ─────────
INVEST = re.compile(r"(사야|팔아야|매수\s*추천|매도\s*추천|오를\s*것|내릴\s*것|수익\s*보장|무조건)")
HOLDER = re.compile(r"(TODO|TBD|XX+|○○|\?\?\?|lorem|\[확인\]|\(확인\s*필요\)|작업\s*메모)", re.I)
def ends_nominal(t):
    """읽기 겹 결론 문장이 명사형(받침 ㅁ : ~임 · ~함 · ~름 · ~림 …)으로 끝나는지"""
    t = re.sub(r"[\s.)」』\]]+$", "", t)
    return bool(t) and "가" <= t[-1] <= "힣" and (ord(t[-1]) - 0xAC00) % 28 == 16
TOPIC_ONLY = re.compile(r"(의\s*정의|의\s*구성|개요|현황|소개)$")


ACCENTS = ("green", "blue", "violet", "coral", "amber", "mono")
CENTER_OK = {"term", "statement", "question", "headline"}


def grammar_lint(s, i, add):
    """rules/design_grammar.md 점검 — 제목 강조 낱말 · 결론 띠 · 카드 글 길이 · 알약 줄."""
    kind = s.get("kind")
    if kind in ("cover", "part", "end"):
        return
    title = re.sub(r"\*\*|\^\^", "", s.get("title") or s.get("text") or "")
    keys = s.get("key")
    if keys and kind != "headline":
        keys = [keys] if isinstance(keys, str) else list(keys)
        if len(keys) > 2:
            add(i, "제목 강조", f"강조 낱말 {len(keys)}개 — 2개까지")
        for k in keys:
            if k not in title:
                add(i, "제목 강조", f"key 「{k}」 가 제목에 없음")
    if s.get("align") == "center" and kind not in CENTER_OK:
        add(i, "가운데 정렬", f"{kind} 장은 왼쪽 정렬 — 가운데는 정의 · 문장 · 질문 · 결론 문장 장만", "확인할 것")
    if s.get("dark") or (s.get("bg") or "").startswith("#1"):
        add(i, "본문 바탕", "본문 장은 진한 바탕 금지(표지 · 간지 · 끝만)")
    if len(s.get("eyebrow") or "") > 16:
        add(i, "머리말", f"eyebrow {len(s['eyebrow'])}자 — 16자 안")
    if len(s.get("sub") or "") > 40:
        add(i, "부제", f"sub {len(s['sub'])}자 — 40자 안")
    c = s.get("concl")
    if c:
        t = c.get("text", "") if isinstance(c, dict) else str(c)
        if len(t) > 40:
            add(i, "결론 띠", f"{len(t)}자 — 40자 안")
        if t and title and re.sub(r"\s", "", t) == re.sub(r"\s", "", title):
            add(i, "결론 띠", "제목과 같은 문장 — 「그래서」를 쓸 것")
        if isinstance(c, dict) and c.get("tone", "dark") not in ("dark", "acc"):
            add(i, "결론 띠", f"tone {c.get('tone')} — dark · acc")
        if isinstance(c, dict) and c.get("style", "pill") not in ("pill", "band", "top"):
            add(i, "결론 띠", f"style {c.get('style')} — pill · band · top")
    if kind == "diagram" and (s.get("style") == "card" or s.get("layout") == "modules"):
        for it in s.get("items") or []:
            if len(it.get("head", "")) > 14:
                add(i, "카드 글", f"머리 「{it['head'][:10]}…」 {len(it['head'])}자 — 14자 안")
            if len(it.get("body", "")) > 40:
                add(i, "카드 글", f"설명 {len(it['body'])}자 — 40자 안")
    if kind == "compare" and s.get("style") == "rows":
        rows = s.get("rows") or []
        if not 3 <= len(rows) <= 6:
            add(i, "알약 줄 비교", f"줄 {len(rows)}개 — 3~6줄")
        if len(s.get("heads") or []) != 2:
            add(i, "알약 줄 비교", "heads 는 둘")
        for r in rows:
            for cell in r[:2]:
                if len(str(cell)) > 18:
                    add(i, "알약 줄 비교", f"「{str(cell)[:10]}…」 {len(str(cell))}자 — 18자 안")
        if s.get("notes") and len(s["notes"]) != len(rows):
            add(i, "알약 줄 비교", "notes 줄 수 = rows 줄 수")


def lint(deck, lib):
    iss = []
    gl = load(lib / "terms" / "glossary.json", {"same": [], "words": {}})
    slides = deck.get("slides", [])
    parts = {p["no"]: p for p in deck.get("meta", {}).get("parts", [])}
    facts = deck.get("facts", {})
    run, last = 0, None
    def add(i, kind, msg, sev="고칠 것"):
        iss.append({"slide": i, "item": kind, "sev": sev, "msg": msg})
    for i, s in enumerate(slides, 1):
        k = s.get("kind")
        if k not in KINDS:
            add(i, "화면 종류", f"모르는 종류 {k}")
            continue
        run = run + 1 if k == last else 1
        last = k
        if run == 5:
            add(i, "같은 종류 이어짐", f"{k} 가 4장 넘게 이어짐", "확인할 것")
        title = plain(s.get("title", ""))
        if k not in ("cover", "part", "end", "question") and len(title) > 25:
            add(i, "제목 길이", f"제목 {len(title)}자(25자 안)")
        if k not in ("cover", "part", "end", "question") and TOPIC_ONLY.search(title):
            add(i, "결론형 제목", f"주제만 있는 제목 : {title}")
        n = nchars(screen_texts(s))
        if n > 40:
            add(i, "화면 글 40자", f"화면 글 약 {n}자")
        if s.get("part") and s["part"] not in parts:
            add(i, "PART 지도", f"meta.parts 에 없는 PART {s['part']}")
        if k == "part" and s.get("part") in parts and plain(s.get("name")) != plain(parts[s["part"]]["name"]):
            add(i, "PART 지도", "간지 이름과 meta.parts 이름이 다름")
        if k not in ("cover", "part", "end"):
            r = s.get("read") or {}
            if not r.get("head"):
                add(i, "읽기 겹", "read.head 없음")
            elif not ends_nominal(plain(r["head"])):
                add(i, "종결 어미", "읽기 겹 결론 문장이 「~임 / ~함」으로 끝나지 않음", "확인할 것")
        if k == "diagram":
            if s.get("layout") not in LAYOUTS:
                add(i, "화면 종류", f"모르는 배치 {s.get('layout')}")
            if s.get("layout") == "skeleton" and not s.get("skeleton"):
                add(i, "화면 종류", "layout=skeleton 인데 skeleton id 없음")
            for it in s.get("items", []):
                if len(plain(it.get("head"))) > 8:
                    add(i, "도식 글", f"칸 머리 「{plain(it.get('head'))}」 8자 넘음", "확인할 것")
        if k in ("number", "chart"):
            if not s.get("source"):
                add(i, "출처 · 기준월", "숫자 장인데 source 없음")
            fk = s.get("fact") if k == "number" else None
            if k == "chart":
                fk = next((x.get("fact") for x in (s.get("chart") or {}).get("series", []) if x.get("fact")), None)
            if fk and fk not in facts:
                add(i, "사실표 대조", f"facts 에 없는 키 {fk}")
            if not fk:
                add(i, "사실표 대조", "facts 연결 없음(최신 값 비교 · 출처 추적 안 됨)", "확인할 것")
        if k == "table" and len(s.get("rows", [])) > 5:
            add(i, "작은 표", f"표 {len(s['rows'])}행(5행 안)")
        if k == "question" and not (2 <= len(s.get("options", [])) <= 4):
            add(i, "화면 종류", "보기 2~4개")
        blob = json.dumps(s, ensure_ascii=False)
        if HOLDER.search(blob):
            add(i, "자리표시자", "자리표시 · 작업 메모가 남음")
        if INVEST.search(blob):
            add(i, "투자 권유 문구", "투자 권유처럼 읽히는 말")
        for grp in gl.get("same", []):
            for w in grp[1:]:
                if re.search(r"(?<![가-힣A-Za-z])" + re.escape(w) + r"(?![가-힣A-Za-z])", blob):
                    add(i, "용어 사전", f"「{w}」 → 「{grp[0]}」", "확인할 것")
        for q in re.findall(r"[「\"“]([^」\"”]{120,})[」\"”]", blob):
            add(i, "긴 인용", f"인용 {len(q)}자", "확인할 것")
    apx = {s.get("appendix") for s in slides if s.get("appendix")}
    for i, s in enumerate(slides, 1):
        for l in s.get("links", []) or []:
            if l.get("to") not in apx:
                add(i, "부록 고리", f"없는 부록 {l.get('to')}")
        if s.get("kind") == "chart" and (s.get("chart") or {}).get("type") not in CHARTS:
            add(i, "화면 종류", f"모르는 차트 {(s.get('chart') or {}).get('type')}")
        if s.get("kind") == "kpi":
            cs = s.get("cards") or []
            if not 1 <= len(cs) <= 4:
                add(i, "지표 카드", "카드는 1~4장")
            for c in cs:
                if not (c.get("asof") and c.get("source")):
                    add(i, "지표 카드 4칸", f"「{c.get('label')}」 기준 · 출처 빠짐")
        if s.get("kind") == "headline" and not 2 <= len(s.get("evidence") or []) <= 4:
            add(i, "결론 문장 장", "근거 카드는 2~4장")
        if s.get("carry"):
            nb = [slides[j].get("carry") for j in (i - 2, i) if 0 <= j < len(slides)]
            if s["carry"] not in nb:
                add(i, "이어 넘기기", f"carry 「{s['carry']}」 짝이 앞뒤 장에 없음", "확인할 것")
        grammar_lint(s, i, add)
    body = [s for s in slides if s.get("kind") not in ("cover", "part", "end") and not s.get("appendix")]
    if len(body) >= 8:
        r = sum(1 for s in body if s.get("concl")) / len(body)
        if r > 0.4 or r < 0.15:
            add(0, "결론 띠 비율", f"본문 {len(body)}장 중 {r:.0%} — 핵심 장에만 20~30%", "확인할 것")
    run, prev = 0, None
    for i, s in enumerate(slides, 1):
        sig = (s.get("kind"), s.get("layout") or (s.get("chart") or {}).get("type"), s.get("style"))
        run = run + 1 if sig == prev else 1
        prev = sig
        if run == 3:
            add(i, "같은 짜임 잇기", f"{sig[0]}/{sig[1] or ''} 짜임이 3장 이어짐 — 번갈아 쓸 것", "확인할 것")
    th = (deck.get("theme") or {}).get("accent")
    if th and th not in ACCENTS:
        add(0, "강조색", f"모르는 강조색 {th} — {'/'.join(ACCENTS)} 중 하나")
    for key, f in facts.items():
        if not f.get("period") or not f.get("source"):
            add(0, "출처 · 기준월", f"facts.{key} 에 period · source 없음")
    used = set(re.findall(r"\[\[([^\]]+)\]\]", json.dumps(slides, ensure_ascii=False)))
    words = dict(gl.get("words", {}), **deck.get("glossary", {}))
    for w in sorted(used - set(words)):
        add(0, "용어 사전", f"용어 풀이 없는 낱말 [[{w}]]", "확인할 것")
    want = deck.get("meta", {}).get("length")
    if want and not (0.8 * want <= len(slides) <= 1.2 * want):
        add(0, "분량", f"장 수 {len(slides)} (고른 분량 {want})", "확인할 것")
    for no in parts:
        kinds = {s.get("kind") for s in slides if s.get("part") == no}
        if not kinds & {"diagram", "chart", "compare"}:
            add(0, "도식 없음", f"PART {no} 에 도식 · 차트 · 비교 장이 없음")
    return iss


# ───────── lint 3판(schema 3) ─────────
AI_TONE = [("꼭대기", "고점"), ("고원", "지속 구간"), ("방아쇠", "요인"), ("체력", "성장 여력"), ("웃돈", "프리미엄"), ("쉽게 말해", "(지움)"),
           ("한 줄로", "(지움)"), ("핵심은", "(지움)"), ("결국", "(지움)"), ("주목할 점은", "(지움)"), ("사실상", "(지움)"), ("좁힘", "축소"),
           ("함께 인하", "동반 인하"), ("한국 먼저", "한국 선제 인상"), ("넉 달째", "4개월 연속"), ("内", "")]
# 8판 AI 말투 사전 — rules/tone.json(11유형, write.md 「AI 말투 정제」). 파일이 없으면 위 AI_TONE 으로
_TONE = {}


def tone_rules(lib):
    key = str(lib)
    if key in _TONE:
        return _TONE[key]
    t = load(Path(lib) / "rules" / "tone.json") if lib else None
    if t and t.get("words"):
        words = []
        for w in t["words"]:
            try:
                words.append((re.compile(w["re"]), w["fix"], w.get("type", ""), w.get("sev", "확인할 것")))
            except re.error:
                continue
        head = {}
        for k, v in (t.get("head_checks") or {}).items():
            try:
                head[k] = re.compile(v)
            except re.error:
                continue
        _TONE[key] = {"words": words, "labels": set(t.get("labels") or []), "head": head}
    else:
        _TONE[key] = {"words": [(re.compile(re.escape(w)), rep, "", "고칠 것") for w, rep in AI_TONE], "labels": set(), "head": {}}
    return _TONE[key]


def tone8(s, add, i, lib):
    """AI 말투 11유형 — 보이는 글(foot, note 빼고)에 사전 대조 + 헤드 꼴(분열문, 이유 도치, 변환 공식, 따옴표 말, 값 나열) + 접속어 제목"""
    T = tone_rules(lib)
    vis = [(k2, plain(x)) for k2, x in strings_of({k: v for k, v in s.items() if k not in ("foot", "note")}) if k2 not in NO_VIS]
    alltxt = " ".join(x for _, x in vis)
    seen = set()
    for rx, fix, ty, sev in T["words"]:
        for m in rx.finditer(alltxt):
            w = m.group(0).strip()
            if (ty, w) in seen:
                continue
            seen.add((ty, w))
            add(i, "AI 말투", sev, f"{ty} 「{w}」 → {fix}".strip())
            break
    for _, x in vis:
        if x.strip() in T["labels"]:
            add(i, "AI 말투", "고칠 것", f"T11 접속어 제목 「{x.strip()}」 → 내용 이름(시사점, 쟁점, 원인)")
            break
    h = s.get("head")
    h = plain(" ".join(map(str, h)) if isinstance(h, list) else h or "")
    hc = T["head"]
    if not h or not hc:
        return
    for key, ty, why in (("cleft", "T4", "분열문(「핵심은, 문제는 ~임」) — 주어와 서술을 바로 이음"),
                         ("reason_end", "T5", "「~하는 이유임」 도치 — 「그래서 ~임」 순방향으로"),
                         ("slogan_to", "T5", "「A에서 B로」로 끝남 — 이동, 전환 같은 동사로 문장을 맺음"),
                         ("quote", "T9", "따옴표로 묶은 말 — 인용이면 출처 각주, 지은 말이면 표준 용어로")):
        m = hc.get(key) and hc[key].search(h)
        if m:
            add(i, "AI 말투", "확인할 것", f"{ty} 헤드 「{m.group(0).strip()[:20]}」 {why}")
    if hc.get("num") and len([x for x in hc["num"].findall(re.sub(r"\d{4}\.\d{2}(\.\d{2})?", "", h))]) >= 4:
        add(i, "AI 말투", "확인할 것", "T10 헤드에 단위 붙은 값이 4개 이상 — 뜻 한 문장으로, 값은 차트와 본문에")


# 6판 글 규칙(문체 사전) — rules/write.md 「6판 고친 방식」
BEFORE_AFTER = re.compile(r"(변경|개선|도입|적용|교체|전환)\s*(전|후)(?![가-힣])")
FRAC = re.compile(r"\d+\s*분의\s*\d+")
PLAN_WORDS = re.compile(r"(할|될|진행할|추진할|도입할|적용할|검토할|반영할)\s*예정|예정(임|이다|입니다)|추진\s*예정|검토\s*예정")
PATHS = re.compile(r"[A-Za-z]:\\|\\Users\\|/Users/|/home/|\.(json|py|js|csv|xlsx)\b")
EYE_NUM = re.compile(r"^\s*(\d{1,2}\s*[\.\)]|\d{2}\s|[①-⑳]|PART\s*\d|Part\s*\d)")
LIST_KEYS = ("points", "bullets", "lines", "items_text", "words")
NO_VIS = ("note", "kind", "layout", "skin", "frame", "type", "icon", "img", "id", "bg", "emph", "fx")
BRANCH_K = ("ladder", "tree", "stdecide", "scfork", "scicicle", "scissue", "quadrant")
FLOW_K = ("flow", "stairs", "hub", "relay", "czchain", "chainfire", "czvstep", "stproc", "tlbill", "cycle", "timeline")
TEXT_K = ("statement", "term", "further", "discuss", "label", "headline", "qtcard", "qtdiff", "st3q")


def style6(s, k, txt, add, i):
    """6판 고친 방식 — 가운뎃점 · 前/現 · 분수 기호 · 확정 안 된 계획 · 경로 · 꼬리표 번호와 경로"""
    vis = [(k2, x) for k2, x in txt if k2 not in NO_VIS]
    alltxt = " ".join(x for _, x in vis)
    dots = [x for _, x in vis if "·" in x]
    if dots:
        add(i, "가운뎃점", "고칠 것", f"{len(dots)}곳 : 「{dots[0][:28]}」 — 나열은 쉼표나 조사(와, 과), 칸 구분은 빗금")
    for rx, item, sev, why in ((BEFORE_AFTER, "前/現", "확인할 것", "前 / 現 표기 가능"), (FRAC, "분수 기호", "확인할 것", "⅓ 같은 기호로"),
                               (PLAN_WORDS, "확정 안 된 계획", "확인할 것", "확정된 일정만 쓰고 아니면 지금 상태(검토 중 등)로"), (PATHS, "경로", "고칠 것", "파일 경로와 파일 이름은 쓰지 않음")):
        m = rx.search(alltxt)
        if m:
            add(i, item, sev, f"「{m.group(0)}」 — {why}")
    e = s.get("eyebrow")
    if isinstance(e, dict):
        for key in ("group", "topic"):
            v = str(e.get(key) or "")
            if EYE_NUM.search(v):
                add(i, "꼬리표 번호", "고칠 것", f"「{v[:20]}」 — 대분류 번호 없이 주제만")
            if v.count("|") or v.count(">"):
                add(i, "꼬리표 경로", "고칠 것", f"「{v[:24]}」 — 여러 단계 경로 없이 장의 주제만")


def structure6(s, k, txt, add, i):
    """구조화 점검 5항목(6판) — 표와 글 나열을 도식 후보로 알림(모두 확인할 것)"""
    bl = [b for b in (s.get("blocks") or []) if isinstance(b, dict)]
    bt = {b.get("type") for b in bl}
    vis = [(k2, x) for k2, x in txt if k2 not in NO_VIS and k2 != "head"]
    rows = s.get("rows") if k == "table" else next((b.get("rows") for b in bl if b.get("type") == "table"), None)
    if isinstance(rows, list) and 0 < len(rows) <= 3 and all(isinstance(r, (list, dict)) for r in rows):
        nc = max(len(r) if isinstance(r, list) else len(r.get("cells", r)) for r in rows)
        if nc <= 3:
            add(i, "도식 후보 : 작은 표", "확인할 것", f"{len(rows)}줄 × {nc}칸 표 — 카드 열이나 가운데 축 비교로")
    arrows = sum(x.count("→") for _, x in vis if len(x) <= 80)
    if arrows >= 4 and k not in FLOW_K and not bt & {"steps", "nodes", "timeline"}:
        add(i, "도식 후보 : 글 속 화살표", "확인할 것", f"화살표 {arrows}개 — 차례 띠나 상자 + 연결선으로")
    for key in LIST_KEYS:
        v = s.get(key)
        if isinstance(v, list) and len(v) >= 5 and all(isinstance(x, str) and len(x) <= 40 for x in v):
            add(i, "도식 후보 : 글 나열", "확인할 것", f"`{key}` {len(v)}개 — 카드 열이나 타일로")
            break
    cond = sum(len(re.findall(r"(이면|하면|일 때|일 경우|인 경우)", x)) for _, x in vis)
    if cond >= 3 and k not in BRANCH_K and "nodes" not in bt:
        add(i, "도식 후보 : 조건 문장", "확인할 것", f"조건 {cond}곳 — 갈림 도식(상자 + 이름표 연결선)으로")
    if k in TEXT_K:
        nums = sum(len(re.findall(r"\d[\d,.]*\s*(%p|%|배|원|달러|명|건|분|년|개월|억|조)", x)) for _, x in vis)
        if nums >= 3:
            add(i, "도식 후보 : 숫자 많은 글", "확인할 것", f"글 속 숫자 {nums}개 — 숫자 칸(stat)이나 막대로")


OLD_FIELDS = {"concl": "결론 띠(헤드메시지로 옮김)", "aside": "오른쪽 요점 칸(본문 안으로)", "heading": "어깨끈(꼬리표로)", "read": "읽기 겹(화면으로)", "title": "짧은 제목(head 2줄로)", "theme": "강조색(초록 고정)"}
BARE_NUM = re.compile(r"(?<![\d.])(\d+\.\d{2})(?![\d.%~]|\s*~|%p|bp|비트|원|배|달러|억|조|만|명|건|개월|년|월|일|장|회|분기|p|포인트|백만|천|십억|엔|위안|유로|\s*(%|원|배|달러|억|조|명|bp|개월|엔))")
DATE = re.compile(r"\d{4}\.\d{2}")
MEET2 = re.compile(r"(오늘|발표|회의|결정|기준)\s*\d{1,2}\.\d{1,2}")
MEET = re.compile(r"\d{1,2}\.\d{1,2}(?=\s*(금통위|FOMC|회의|결정|발표|일|선거))")
# 숫자에 단위가 없어도 되는 꼴 — 상관계수 · 배수(×) · 「a→b%」 범위의 앞 값 · 괄호 안 날짜(03.08) · 「11.12 기준」 날짜
FREE = re.compile(r"상관[^\d]{0,14}[+−-]?\d+\.\d{2}(?:[^\d]{0,10}[+−-]?\d+\.\d{2})?|×\s*\d+\.\d{2}|\d+\.\d{2}\s*→|\(\d{1,2}\.\d{2}\)|\d{1,2}\.\d{2}(?=\s*(기준|은|는|일|\)))|(발표일|다음 날)\s*\d{1,2}\.\d{2}")


def strings_of(o, out=None, key=""):
    out = [] if out is None else out
    if isinstance(o, str):
        if not o.startswith("data:") and key not in ("img", "href", "src"):  # 그림 자료 안 글자는 글이 아님
            out.append((key, o))
    elif isinstance(o, dict):
        for k, v in o.items():
            if k == "brief":  # 13판 장 설계 카드(brief)는 화면에 안 보임
                continue
            strings_of(v, out, k)
    elif isinstance(o, list):
        for v in o:
            strings_of(v, out, key)
    return out


def known_kinds(lib):
    ks = set()
    for f in (lib / "style" / "parts").glob("*.js"):
        ks |= set(re.findall(r"ECOM\.parts\.([a-z][a-z0-9]*)\s*=", f.read_text(encoding="utf-8")))
        ks |= set(re.findall(r"ECOM\.parts\[['\"]([a-z][a-z0-9]*)['\"]\]\s*=", f.read_text(encoding="utf-8")))
        for grp in re.findall(r"\[((?:\s*['\"][a-z][a-z0-9]*['\"]\s*,?)+)\]\.forEach\(\s*function\s*\(\s*\w+\s*\)\s*\{\s*ECOM\.parts\[", f.read_text(encoding="utf-8")):
            ks |= set(re.findall(r"['\"]([a-z][a-z0-9]*)['\"]", grp))  # ['a','b'].forEach(function (k) { ECOM.parts[k] = … })
    return ks


def part_handles(lib):
    """부품 파일 끝의 ECOM.parts.<kind>.layouts / .dark 목록 → {kind: (배치 set, 짙은 바탕 set)}"""
    out = {}
    for f in (lib / "style" / "parts").glob("*.js"):
        t = f.read_text(encoding="utf-8")
        for kind, what, body in re.findall(r"ECOM\.parts\.([a-z][a-z0-9]*)\.(layouts|dark)\s*=\s*\[([^\]]*)\]", t):
            lay, dk = out.setdefault(kind, (set(), set()))
            (lay if what == "layouts" else dk).update(re.findall(r"['\"]([a-z0-9]+)['\"]", body))
    return out



_STRUCT_KEYS = {"foot", "eyebrow", "note", "layout", "kind", "chart", "id", "icon", "tone", "style", "form", "transition", "a", "b", "pa", "pb", "bg", "frame", "concept", "views", "beats"}
def _has_fact_digits(o, key=None):
    """보이는 글이나 자료 값에 숫자가 있나(칸 번호 c, r, 폭 같은 구조 숫자는 정수라 셈하지 않고, 실수 자료 값과 글 속 숫자만)"""
    if key in _STRUCT_KEYS:
        return False
    if isinstance(o, dict):
        return any(_has_fact_digits(v, k) for k, v in o.items())
    if isinstance(o, list):
        return any(_has_fact_digits(v, key) for v in o)
    if isinstance(o, str):
        return bool(re.search(r"\d", o))
    if isinstance(o, float):
        return True
    if isinstance(o, int) and not isinstance(o, bool):
        return key in ("data", "v", "value", "values", "seats")
    return False

# 13판 정식 그림 틀의 칸 한도 — (칸 경로, 최소, 최대, 이름). 경로 「a.b」 = 안쪽 칸, 「a|k=v」 = k 가 v 인 것만 셈
LIMITS13 = {
    "xsect": [("layers", 1, 6, "층"), ("zoom.labels", 0, 3, "확대 이름표")],
    "plansite": [("items|type=bldg", 0, 8, "건물"), ("values", 0, 3, "값 이름표")],
    "plantline": [("units", 1, 7, "설비")],
    "isogrow": [("blds|kind=hall", 0, 6, "건물")],
    "nestsq": [("levels", 3, 5, "겹")],
    "part": [("segs", 0, 5, "장면 지도 구간")],
    "xstepmap": [("legs", 3, 5, "단계"), ("card.items", 2, 4, "칩")],
    "xfan": [("ribbons", 2, 4, "리본"), ("chips", 0, 4, "칩")],
    "cover:F": [("parts", 3, 5, "표지 묶음")],
    "xzones": [("zones", 3, 3, "구역")],
    "xexplode": [("labels", 0, 4, "이름표"), ("compare", 2, 2, "비교")],
    "xunfold": [("items", 1, 8, "항목")],
    "xsband": [("steps", 4, 6, "단계")],
    "xscale": [("objs", 3, 3, "대상")],
    "xopen": [("group.items", 2, 5, "겨눈 항목")],
    "xloop": [("stops", 3, 3, "정거장"), ("gaps", 0, 2, "기간 글"), ("side.calc", 0, 3, "계산 줄")],
    "xask": [("sides", 2, 2, "후보"), ("sides[].rows", 2, 3, "후보 줄")],
    "xclose": [("facts.rows", 2, 3, "사실"), ("ifs.rows", 1, 2, "조건 전망")],
    "xafter": [("rows", 2, 3, "판단 줄")],
    "xhist": [("lanes", 2, 2, "내력 줄"), ("lanes[].nodes", 2, 5, "마디")],
    "xtub": [("rows", 3, 3, "읽는 법 줄")],
    "xbook": [("move.then", 2, 3, "그 뒤 줄")],
    "xloan": [("home.cuts", 1, 2, "끊는 사유"), ("firm.pts", 2, 2, "시점"), ("chain", 2, 3, "사슬 칸")],
    "xshop": [("L", 3, 3, "왼쪽 폭포 막대"), ("R", 3, 3, "오른쪽 폭포 막대")],
    "xpedal": [("bars", 2, 3, "막대")],
    "xspice": [("taste", 3, 3, "제도"), ("steps", 3, 3, "단계")],
    "xmodel": [("labels", 0, 11, "이름표"), ("nums", 0, 6, "번호"), ("list", 0, 6, "번호 풀이"), ("side", 0, 3, "읽는 칸"), ("rows", 0, 7, "값 줄")],
    "xflow": [("nodes", 3, 4, "대상"), ("cards", 0, 2, "글 상자"), ("flows", 2, 6, "화살표")],
    "xlanes": [("lanes", 2, 4, "나뉜 흐름"), ("foot3", 0, 3, "아래 풀이")],
    "xpolar": [("a", 12, 12, "지난해 달"), ("b", 1, 12, "올해 달"), ("side", 0, 3, "풀이")],
    "xrings": [("years", 3, 7, "해"), ("side", 0, 3, "풀이")],
    "xdays": [("picks", 0, 3, "짚은 날"), ("legend", 4, 4, "범례")],
    "xmonths": [("picks", 0, 3, "짚은 날"), ("side", 0, 3, "풀이")],
    "xridge": [("months", 6, 12, "달"), ("side", 0, 3, "풀이")],
    "xgrid": [("marks", 0, 5, "짚은 칸"), ("leg", 7, 7, "범례"), ("side", 0, 3, "풀이")],
    "xbars": [("picks", 0, 3, "짚은 날"), ("bands", 0, 5, "기간 띠"), ("side", 0, 3, "풀이")],
}
# 13판 비유 그림의 이름표 칸 — 「비유 = 표준 용어」 꼴이어야 함(1권 S13). 꼴이 아니면 「확인할 것」
META_TAGS13 = {"xtub": ["tank.t", "level.t", "drain.t"], "xbook": ["debt.t", "bank.t", "move.t"], "xpedal": ["acc.t", "brk.t"], "xloan": ["home.right"]}


def _pick(s, key):
    key, _, cond = key.partition("|")
    if "[]." in key:  # 「a[].b」 = a 목록 안 각 칸의 b 목록 중 가장 긴 것
        a, _, b = key.partition("[].")
        best = []
        for x in (s.get(a) if isinstance(s, dict) else None) or []:
            cur = _pick(x, b) if isinstance(x, dict) else []
            if len(cur) > len(best):
                best = cur
        return best
    for k in key.split("."):
        s = s.get(k) if isinstance(s, dict) else None
    s = s if isinstance(s, list) else []
    if cond:
        ck, _, cv = cond.partition("=")
        s = [x for x in s if isinstance(x, dict) and str(x.get(ck)) == cv]
    return s


def lint3(deck, lib, extra=None):
    iss = []
    def add(i, item, sev, msg):
        iss.append({"slide": i, "item": item, "sev": sev, "msg": msg})
    kinds = known_kinds(lib)
    handles = part_handles(lib)
    for f in extra or []:  # 회차 파생 부품의 kind 도 아는 것으로
        kinds |= set(re.findall(r"ECOM\.parts\.([a-z][a-z0-9]*)\s*=", Path(f).read_text(encoding="utf-8")))
    m = deck.get("meta", {})
    sl = deck.get("slides", [])
    if not m.get("cover"):
        add(0, "표지 모양", "확인할 것", "meta.cover 없음 — 질문 카드에서 고른 표지(A~F)를 적기")
    body = [s for s in sl if not s.get("appendix") and s.get("kind") not in ("cover", "part", "end")]
    main = [s for s in sl if not s.get("appendix")]
    ends = [i for i, s in enumerate(main) if s.get("kind") == "end"]
    if not ends:
        add(0, "마지막 장", "확인할 것", "본문 맨 끝(토의 · 추후 분석 뒤)에 {\"kind\":\"end\"} 한 장 — Kick-off 마지막 장 타일")
    elif ends != [len(main) - 1]:
        add(sl.index(main[ends[0]]) + 1, "마지막 장", "고칠 것", "kind end 는 본문 맨 끝에 한 장만(부록은 그 뒤 고리로)")
    ln = m.get("length")
    if isinstance(ln, list) and len(ln) == 2 and not (ln[0] <= len(body) <= ln[1]):
        add(0, "본문 장 수", "확인할 것", f"본문 {len(body)}장 — 고른 범위 {ln[0]}~{ln[1]}장")
    apx_ids = {s.get("appendix") for s in sl if s.get("appendix")}
    prev, run = None, 0
    for i, s in enumerate(sl, 1):
        k = s.get("kind")
        if k not in kinds:
            add(i, "화면 종류", "고칠 것", f"모르는 kind : {k}")
        hd = handles.get(k)
        lay = s.get("layout")
        if lay and lay != "default" and hd and hd[0] and lay not in hd[0]:
            add(i, "배치 이름", "고칠 것", f"{k} 에 없는 layout : {lay} — 있는 것 {sorted(hd[0])}")
        if s.get("bg") in ("deep", "map") and k != "fullmap" and not (hd and (lay or "default") in hd[1]):
            add(i, "바탕", "고칠 것", f"{k} · {lay or 'default'} 는 짙은 바탕을 못 견딤 — bg 빼거나 짙은 배치({sorted(hd[1]) if hd else []})로")
        if s.get("bg") and s.get("bg") not in ("mint", "deep", "map"):
            add(i, "바탕", "고칠 것", f"모르는 bg : {s.get('bg')} — mint · deep · map")
        prev = k  # 13판 : 「같은 종류 연속」 뺌 — 관계 맞춤 먼저(rules/3_design.md D25)
        bento_s = (s.get("frame") or (deck.get("meta") or {}).get("frame")) == "bento"
        for f, why in OLD_FIELDS.items():
            if f in s and not (bento_s and f in ("title", "sub")) and not (f == "title" and (k in ("cover", "part", "statement", "term", "further", "discuss", "headline", "label", "rankroll", "body") or (k == "table" and s.get("layout") in ("grow", "marker", "years")))):
                add(i, "판 2 칸", "고칠 것", f"`{f}` — {why}")
        txt = strings_of(s)
        alltxt = " ".join(t for _, t in txt)
        tone8(s, add, i, lib)
        style6(s, k, txt, add, i)
        structure6(s, k, txt, add, i)
        if INVEST.search(alltxt):
            add(i, "투자 권유 말", "고칠 것", INVEST.search(alltxt).group(0))
        if HOLDER.search(alltxt):
            add(i, "자리 표시 글", "고칠 것", HOLDER.search(alltxt).group(0))
        if "bp" in alltxt and "%p" in alltxt and k != "term":
            add(i, "단위 섞임", "고칠 것", "한 장에 bp 와 %p — 한 단위로")
        for key, t in txt:
            if key in ("text", "res", "sub", "head", "s1", "s2", "label", "end", "chip") and re.search(r"[가-힣]", t):
                t2 = FREE.sub("", MEET2.sub("", MEET.sub("", DATE.sub("", t))))
                for mm in BARE_NUM.finditer(t2):
                    add(i, "단위 없는 숫자", "고칠 것", f"「{t[:40]}」의 {mm.group(1)}")
                    break
        if k == "part" and not s.get("layout") and not ((s.get("fig") or m.get("chapfig")) and s.get("segs")):
            add(i, "간지 기본", "확인할 것", "13판 기본 간지 = 장면 지도 — 대표 그림(fig 또는 meta.chapfig)과 구간(segs, seg)을 채우면 장면 지도, 없으면 글 간지로 나옴")
        kl = "cover:" + str(s.get("style") or m.get("cover") or "") if k == "cover" else k
        for key, lo, hi, nm in LIMITS13.get(kl, []):
            if "." in key and "[]." not in key and not isinstance(s.get(key.split(".")[0]), dict):
                continue  # 넣지 않은 칸(card 등) 안의 한도는 안 셈
            n = len(_pick(s, key))
            if not lo <= n <= hi:
                add(i, "칸 한도", "고칠 것", f"{k} {nm} {n}개 — {lo}~{hi}개")
        for path in META_TAGS13.get(k, []):
            cur = s
            for kk in path.split("."):
                cur = cur.get(kk) if isinstance(cur, dict) else None
            if isinstance(cur, str) and "=" not in cur:
                add(i, "비유 이름표", "확인할 것", f"{k} {path} 「{cur[:20]}」 — 「비유 = 표준 용어」 꼴로(1권 S13)")
        if k in ("cover", "part", "end"):
            continue
        if (s.get("frame") or (deck.get("meta") or {}).get("frame")) == "bento":  # 벤토 틀 : 제목 2줄 + 부제목
            ttl = s.get("title") or s.get("head")
            if not ttl:
                add(i, "벤토 제목", "고칠 것", "title 없음 — 결론 문장 2줄")
            elif len([x for x in ([ttl] if isinstance(ttl, str) else ttl) if x]) > 2:
                add(i, "벤토 제목", "고칠 것", "제목은 2줄 안")
            continue
        e = s.get("eyebrow")
        if not isinstance(e, dict) or not e.get("group") or not e.get("topic"):
            add(i, "꼬리표", "고칠 것", "eyebrow{group, topic, basis} — 어깨끈 내용(무엇을 · 기준 · 단위)을 꼬리표에")
        h = plain(s.get("head", ""))
        n = len(re.sub(r"\s", "", h))
        if not h:
            add(i, "헤드메시지", "고칠 것", "head 없음 — 사실 + 의미 2줄")
        elif n < 40 or n > 95:
            add(i, "헤드메시지 길이", "고칠 것", f"{n}자 — 50~90자(2줄)")
        elif ends_nominal(h) is False:
            add(i, "헤드메시지 문체", "확인할 것", "보고서체(~함 · ~임 · ~됨)로 끝내기")
        f = s.get("foot") or {}
        if _has_fact_digits(s) and not f.get("source"):  # 7판 : 칸 위치, 배치 이름 같은 구조 숫자는 빼고 보이는 글, 자료 값만 셈
            add(i, "출처", "확인할 것" if (deck.get("meta") or {}).get("srcOptional") else "고칠 것", "숫자가 있는데 foot.source 없음")  # 9판 meta.srcOptional : 정리 자료라 원 출처가 없는 장 허용
        if f.get("source") and not f.get("asof"):
            add(i, "기준일", "확인할 것", "foot.asof(기준일) 없음")
        body_txt = json.dumps({k2: v2 for k2, v2 in s.items() if k2 not in ("foot", "note")}, ensure_ascii=False)
        for nt in (s.get("foot") or {}).get("notes") or []:  # 7판 : 각주 번호는 본문 표시와 함께 — {t, at} 의 at 이 본문에 있어야 함
            if isinstance(nt, dict) and nt.get("at") and nt["at"] not in body_txt:
                add(i, "각주 표시 자리", "고칠 것", f"at 「{nt['at']}」 이 헤드, 본문에 없음")
        b = s.get("beats") or []
        vw = s.get("views") or []
        if vw and len(vw) != len(b) + 1:  # 보기 전환 단추 : views[0] = 처음 모습, views[k] = beats[k-1]
            add(i, "보기 전환 단추", "고칠 것", f"views {len(vw)}칸 = beats {len(b)}개 + 1 이어야 함")
        if len(b) > (4 if vw else 2):
            add(i, "바뀜 단계", "고칠 것", f"{len(b)}개 — {'보기 전환 단추가 있으면 4개' if vw else '2개'}까지")
        for l in s.get("links") or []:
            if l.get("to") not in apx_ids:
                add(i, "부록 고리", "고칠 것", f"없는 부록 {l.get('to')}")
    return iss


def cmd_lint(a):
    p = sess(a.name)
    deck = load(p / "deck.json")
    if not deck:
        say({"error": "deck.json 이 없어요"}, 1)
    iss = lint3(deck, lib_dir(), derived_parts(p)) if deck.get("schema") == 3 else lint(deck, lib_dir())
    if deck.get("schema") == 3:
        iss += lint_var(deck, lib_dir(), a.name, derived_kinds(p))
        iss += lint13(deck, lib_dir())
        import ecs13, ecs_plan
        def add(i, item, sev, msg):
            iss.append({"slide": i, "item": item, "sev": sev, "msg": msg})
        ecs_plan.fact_checks(deck, {**(load(p / "facts.json", {}) or {}), **(deck.get("facts") or {})}, add, ecs13.head_of, ecs13.body_text)
        ecs_plan.pic_checks(deck, lib_dir(), add)
        clash = ecs_plan.dict_clash(load(lib_dir() / "terms" / "glossary.json", {}) or {})
        if clash:
            add(0, "두 용어 사전 다름", "확인할 것", "문서규칙 사전의 이름으로 맞추기: " + ", ".join(clash[:6]))
    say({"ok": True, "fix": sum(1 for x in iss if x["sev"] == "고칠 것"), "confirm": sum(1 for x in iss if x["sev"] != "고칠 것"), "issues": iss})


# ───────── 13판 점검(ecs13.py) : 헤드 점검, 설계 문, 계획 문(board) ─────────
def glossary_words(lib):
    g = load(lib / "terms" / "glossary.json", {}) or {}
    need = set(g.get("explain", [])) if isinstance(g, dict) else set()
    return {k: v for k, v in g.get("words", g).items() if k not in need} if isinstance(g, dict) else {}


def add_meaning(iss, lib):
    """용어 지적에 사전 풀이를 붙임 : 13판 화면에는 사전 풀이가 뜨지 않으므로 장에 옮겨 적게 함"""
    g = load(lib / "terms" / "glossary.json", {}) or {}
    mean = {}
    for k in g.get("explain", []):
        m = re.search(r"\(([^)]+)\)$", k)
        for n in {k, m.group(1) if m else k}:
            mean[n] = g["words"][k]
    for x in iss:
        t = re.search(r"「([^」]+)」", x["msg"]) if x["item"] in ("되물음 이게 뭐야", "개념 장 없는 큰 용어") else None
        if t and t.group(1) in mean:
            x["msg"] += f". 사전 풀이: {mean[t.group(1)]}"


def lint13(deck, lib):
    iss = []
    def add(i, item, sev, msg):
        iss.append({"slide": i, "item": item, "sev": sev, "msg": msg})
    try:
        import ecs13
        gl = glossary_words(lib)
        ecs13.head_checks(deck, add, gl)
        ecs13.design_checks(deck, lib, add, gl)
        ecs13.text_rules(deck, add)
        ecs13.term_rules(deck, add, (load(lib / "terms" / "glossary.json", {}) or {}).get("same", []))
    except Exception as e:  # 점검 코드 오류도 숨기지 않음
        add(0, "13판 점검 오류", "고칠 것", f"{type(e).__name__}: {e}")
    add_meaning(iss, lib)
    return iss


def cmd_source(a):
    """소재 찾기 : 메르 블로그 새 글 → work/source.json, 후보표 work/source.html. 물음(ask), 등급(st), 그림(pics)은 사람이나 Claude 가 json 에 채우고 다시 부름"""
    import ecs_plan
    p = sess(a.name)
    rows = ecs_plan.source(p, root(), a.days, tuple(x for x in a.ids.split(",") if x), tuple(x for x in a.cat.split(",") if x) or ecs_plan.CATS)
    good = [r for r in rows if not r.get("error")]
    say({"ok": True, "n": len(good), "error": [r["title"] for r in rows if r.get("error")], "no_ask": sum(1 for r in good if not r["ask"]), "file": str(p / "work" / "source.html"),
         "rows": [{k: r[k] for k in ("id", "date", "title", "nums", "data", "seen")} for r in good]})


def cmd_terms(a):
    """용어 검수 : 제미나이에 네 조각으로 동시에 → work/terms.json. 줄마다 do(채택, 받지 않음)를 적고 --apply"""
    import ecs13, ecs_plan
    p = sess(a.name)
    deck = load(p / "deck.json")
    if not deck:
        say({"error": "deck.json 이 없어요"}, 1)
    if not a.apply:
        r = ecs_plan.terms(p, deck, ecs13.vis_texts, answer=a.answer)
        say(r, 1 if r.get("error") else 0)
    r = ecs_plan.terms_apply(p, deck)
    if r.get("error"):
        say(r, 1)
    (p / "deck.json").write_text(json.dumps(deck, ensure_ascii=False, indent=1), encoding="utf-8")
    say(r)


def cmd_board(a):
    """계획 문 : outline.json(없으면 deck.json) → work/board.html(헤드만 읽는 판) + 점검(rules/6_check.md C01)"""
    p = sess(a.name)
    src = "outline.json"
    d = load(p / "work" / "outline.json")
    if not d:
        d, src = load(p / "deck.json"), "deck.json"
    if not d:
        say({"error": "work/outline.json · deck.json 이 없어요"}, 1)
    import ecs13
    lib = lib_dir()
    iss = []
    def add(i, item, sev, msg):
        iss.append({"slide": i, "item": item, "sev": sev, "msg": msg})
    has_src = any(x.is_file() and not mac_junk(x) for x in (p / "자료").glob("*")) if (p / "자료").exists() else False
    ecs13.plan_checks(d, add, glossary_words(lib), has_src)
    add_meaning(iss, lib)
    import ecs_plan
    mocks = {m["id"]: m for m in load(lib / "library" / "mockups" / "mockups.json", {"mockups": []})["mockups"]}
    if src == "outline.json":
        ecs_plan.pic_plan(d, mocks, add, ecs13.is_body)
    ids = list(dict.fromkeys(x.get("mock") for s in d.get("slides", []) for x in s.get("pics") or [] if isinstance(x, dict) and x.get("mock") in mocks))
    pic = ecs_plan.thumbs(ids, mocks, lib, p / "work" / "pics", page_html, run_browser, browser()) if ids else {}
    out = p / "work" / "board.html"
    out.write_text(ecs13.board_html(d, iss, (d.get("meta") or {}).get("title", a.name), pic), encoding="utf-8")
    say({"ok": True, "from": src, "file": str(out), "fix": sum(1 for x in iss if x["sev"] == "고칠 것"),
         "confirm": sum(1 for x in iss if x["sev"] != "고칠 것"), "issues": iss})


# ───────── 회차 기록(_history.json) · 파생 부품 후보함 ─────────
CHART_K = {"line", "bar", "combo", "minis", "zoom", "slope", "rank", "race", "split", "bridge", "waffle", "donut", "heatmap", "table", "morph", "wipe"}  # 자료 차트는 같은 배치가 자연스러울 수 있어 「확인할 것」
NO_VAR = {"cover", "part", "end", "term", "discuss", "further", "statement"}  # 변주 점검에서 빼는 장(자리 · 형식이 정해진 장)


def deck_sig(deck):
    """장마다 (kind, layout, bg) — 본문만"""
    return [[s.get("kind"), s.get("layout") or "default", s.get("bg") or ("map" if s.get("kind") == "fullmap" else "")] for s in deck.get("slides", []) if not s.get("appendix")]


def hist_path():
    return root() / "sessions" / "_history.json"


def hist_load():
    h = load(hist_path(), {"version": 1, "sessions": {}})
    h.setdefault("sessions", {})
    return h


def hist_put(name, deck):
    h = hist_load()
    m = deck.get("meta", {})
    h["sessions"][name] = {"date": m.get("date", ""), "title": m.get("title", ""), "slides": deck_sig(deck)}
    hist_path().write_bytes(json.dumps(h, ensure_ascii=False, indent=1).encode("utf-8"))
    return h


def hist_prev(name, deck, n=2):
    """이 회차보다 앞선(발표일 순) 회차 n개의 기록"""
    h = hist_load()["sessions"]
    d0 = (deck.get("meta") or {}).get("date", "9999")
    prev = sorted(((v.get("date", ""), k) for k, v in h.items() if k != name and v.get("date", "") <= d0), reverse=True)[:n]
    return [(k, h[k]) for _, k in prev]


def derived_parts(p):
    d = p / "parts"
    return sorted(d.glob("*.js")) if d.is_dir() else []


def derived_kinds(p):
    """회차 파생 부품이 새로 정한 화면 종류(kind) — 6판 한도는 파일 수가 아니라 이 수로 셈"""
    ks = set()
    for f in derived_parts(p):
        ks |= set(re.findall(r"ECOM\.parts\.([a-z][a-z0-9]*)\s*=", f.read_text(encoding="utf-8")))
    return sorted(ks)


def put_candidates(name, files):
    """파생 부품을 후보함(sessions/_candidates/<회차>/)에 모으고 목록(index.md)을 다시 씀 — 사람이 보고 고른 것만 ecom-slide 정식 부품으로"""
    if not files:
        return []
    box = root() / "sessions" / "_candidates"
    (box / name).mkdir(parents=True, exist_ok=True)
    for f in files:
        shutil.copy(f, box / name / f.name)
    rows = ["# 파생 부품 후보함", "", "회차에서 ①손잡이 · ②재료로 못 그려 새로 쓴 부품. 사람이 갤러리로 보고 고른 것만 ecom-slide `style/parts/` 정식 부품으로 옮김.", "", "| 회차 | 파일 | kind |", "|---|---|---|"]
    for d in sorted(x for x in box.iterdir() if x.is_dir()):
        for f in sorted(d.glob("*.js")):
            ks = sorted(set(re.findall(r"ECOM\.parts\.([a-z][a-z0-9]*)\s*=", f.read_text(encoding="utf-8"))))
            rows.append(f"| {d.name} | {f.name} | {' · '.join(ks)} |")
    (box / "index.md").write_bytes(("\n".join(rows) + "\n").encode("utf-8"))
    return [f.name for f in files]


def lint_var(deck, lib, name=None, derived=0):
    """덱 변주 규칙(13판 D25) : 같은 관계 같은 배치 · 바탕 · 파생 부품 수"""
    iss = []
    def add(i, item, sev, msg):
        iss.append({"slide": i, "item": item, "sev": sev, "msg": msg})
    handles = part_handles(lib)
    sl = deck.get("slides", [])
    seen = {}
    prev = hist_prev(name, deck) if name else []
    used = {}
    for nm, h in prev:
        for k, lay, bg in h.get("slides", []):
            used.setdefault((k, lay), nm)
    body = 0
    tinted = 0
    for i, s in enumerate(sl, 1):
        k = s.get("kind")
        if s.get("appendix") or k in NO_VAR:
            continue
        body += 1
        lay = s.get("layout") or "default"
        if s.get("bg") in ("mint", "deep", "map") or k == "fullmap":
            tinted += 1
        # 13판 덱 변주(rules/3_design.md D25) : 관계 맞춤 먼저, 변주는 같은 관계 안 배치로만.
        # 12판까지의 「같은 그림」(같은 kind 두 번째는 다른 배치), 「앞 회차 그림」은 뺌.
        rel = str(((s.get("brief") or {}).get("rel") or "")).split(" ")[0]
        sig = (rel, k, lay, tuple(sorted(b.get("type", "") for b in (s.get("blocks") or []))))
        if rel and seen.get("_last") and seen["_last"][0] == sig:
            add(i, "같은 관계 같은 배치", "확인할 것", f"{rel} 를 앞 장({seen['_last'][1]}장)과 같은 배치로 그림 — 같은 관계가 이어지면 배치(layout, 영역 나눔)를 바꿀 것")
        seen["_last"] = (sig, i)
    old_bg = [j for j, x in enumerate(deck.get("slides", []), 1) if x.get("bg") in ("mint", "deep")]
    if old_bg:  # 6판 : 모든 장 흰 바탕 — bg mint · deep 은 흰 바탕으로 그려짐(전면 지도 bg map 만 남음)
        add(0, "바탕", "확인할 것", f"bg mint · deep 장 {len(old_bg)}개({', '.join(map(str, old_bg[:8]))}) — 6판은 흰 바탕으로 그림, bg 를 빼도 됨")
    ks = derived if isinstance(derived, list) else []
    nd = len(ks) if isinstance(derived, list) else derived
    if nd > 1:  # 6판 : 파일 수가 아니라 화면 종류(kind) 수로 셈
        add(0, "파생 부품", "고칠 것", f"화면 종류 {nd}개({', '.join(ks[:6])}) — 덱당 1개까지. 목업 → 블록 조립 → 그림형 블록 → 안전 블록(표, 전후 비교, 차례 화살) 순서로 먼저 찾기")
    why = (deck.get("meta") or {}).get("derived") or {}
    nowhy = [k for k in ks if not why.get(k)]
    if nowhy:
        add(0, "파생 부품 사유", "확인할 것", f"meta.derived 에 사유 없음 : {', '.join(nowhy[:6])} — {{\"kind\": \"블록으로 못 그리는 까닭\"}}")
    return iss


def cmd_history(a):
    """sessions/*/deck.json 으로 _history.json 을 다시 씀(처음 한 번 · 기록이 빠졌을 때)"""
    n = 0
    for d in sorted((root() / "sessions").iterdir()):
        dk = load(d / "deck.json") if d.is_dir() and not d.name.startswith("_") else None
        if dk and dk.get("schema") == 3:
            hist_put(d.name, dk)
            n += 1
    say({"ok": True, "sessions": n, "file": str(hist_path())})


# ───────── build ─────────
def font_face(text, lib):
    src = lib / "style" / "fonts" / "PretendardVariable.woff2"
    if not src.exists():
        return ""
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError:
        return ""
    chars = set(text) | set("0123456789.,%+-=→←↑↓·:;!?()[]「」『』'\"/ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz 억조원달러배월년분기")
    opt = subset.Options()
    opt.flavor = "woff2"
    opt.layout_features = ["*"]
    f = TTFont(str(src))
    s = subset.Subsetter(opt)
    s.populate(unicodes=[ord(c) for c in chars])
    s.subset(f)
    import io
    b = io.BytesIO()
    f.flavor = "woff2"
    f.save(b)
    data = base64.b64encode(b.getvalue()).decode()
    return ("@font-face{font-family:'Pretendard';font-weight:100 900;font-display:block;"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}\n")


def skeleton_of(lib, rid):
    for f in (lib / "library" / "skeletons").glob("*.json"):
        d = load(f)
        if rid in d:
            return d[rid]
    return None


def engine(lib, v3=True, brand=True, extra=None):
    """엔진 3판 = style/deck.css · deck.js + style/parts/*.js(이름순) + 로고 · Kick-off 그림(brand=False 면 뺌 — 공개 저장소 파일용). 2판 데크(schema 없음)는 style/v2/ 로."""
    st = lib / "style"
    if not v3:
        return (st / "v2" / "deck.css").read_text(encoding="utf-8"), (st / "v2" / "deck.js").read_text(encoding="utf-8"), None
    js = (st / "deck.js").read_text(encoding="utf-8") + "\n" + "\n".join(f.read_text(encoding="utf-8") for f in sorted((st / "parts").glob("*.js")))
    if extra:  # 회차 파생 부품(6판 : 덱당 화면 종류 1개까지) — 기존 부품 뒤에 붙여 같은 이름이면 덮어씀
        js += "\n" + "\n".join(f"/* 파생 부품 {Path(f).name} */\n" + Path(f).read_text(encoding="utf-8") for f in extra)
    tfd = st / "tossface"
    if tfd.is_dir():  # Tossface 원본 SVG — 바꾸지 않고 덱을 만들 때만 그림(data:)으로 넣음(저장소에는 원본 파일과 라이선스 전문만)
        js += "\nECOM.TF = " + json.dumps({f.stem: "data:image/svg+xml;base64," + base64.b64encode(f.read_bytes()).decode() for f in sorted(tfd.glob("*.svg"))}) + ";"
    logo = {}
    if not brand:
        return (st / "deck.css").read_text(encoding="utf-8"), js, logo
    for k, f in (("green", "logo.png"), ("white", "logo_white.png")):
        q = st / "brand" / f
        if q.exists():
            logo[k] = "data:image/png;base64," + base64.b64encode(q.read_bytes()).decode()
    art = kick_art(st / "brand" / "kick")
    if art:
        logo["art"] = art
    co = {}
    # 회사 로고(비공개): 스킬 안 brand/logos 또는 작업 저장소 _private/logos(스킬 복사로 지워지지 않는 자리). png 또는 svg, 같은 이름이면 png 먼저
    for ld in (st / "brand" / "logos", Path.cwd() / "_private" / "logos"):
        if not ld.is_dir():
            continue
        for f in sorted(ld.glob("*.svg")):
            co[stem_nfc(f)] = "data:image/svg+xml;base64," + base64.b64encode(f.read_bytes()).decode()
        for f in sorted(ld.glob("*.png")):
            co[stem_nfc(f)] = "data:image/png;base64," + base64.b64encode(f.read_bytes()).decode()
    if co:  # 회사 로고(비공개) — 없으면 엔진이 글자 칸으로
        logo["co"] = co
    return (st / "deck.css").read_text(encoding="utf-8"), js, logo


def kick_art(d):
    """Kick-off 타일(비공개 brand/kick) → 표지 뒤 흐린 층 · 마지막 장 부품. 없으면 None(엔진이 타일 없이 그림)."""
    def b64(f):
        return "data:image/png;base64," + base64.b64encode(f.read_bytes()).decode() if f.exists() else None
    out = {}
    cj = load(d / "cover" / "cover.json")
    if cj:
        tiles = [dict(t, src=b64(d / "cover" / t["f"])) for t in cj.get("tiles", [])]
        out["cover"] = {"place": cj.get("place"), "tiles": [t for t in tiles if t["src"]]}
    ej = load(d / "end" / "end.json")
    if ej:
        for key in ("under", "icons", "tiles"):
            ej[key] = [dict(t, src=b64(d / "end" / f"{t['n']}.png")) for t in ej.get(key, [])]
        if ej.get("motto"):
            ej["motto"]["src"] = b64(d / "end" / f"{ej['motto']['n']}.png")
        ej.pop("note", None)
        out["end"] = ej
    return out or None


def fill_models(o, lib, link=None):
    """"model:이름" → library/models/<이름>.webp. 발표 파일은 그림을 안에 넣고, 공개 갤러리는 link 폴더의 파일로 이음."""
    if isinstance(o, dict):
        return {k: fill_models(v, lib, link) for k, v in o.items()}
    if isinstance(o, list):
        return [fill_models(v, lib, link) for v in o]
    if isinstance(o, str) and re.fullmatch(r"model:[a-z0-9_]+", o):
        f = Path(lib) / "library" / "models" / (o[6:] + ".webp")
        if not f.exists():
            say({"error": f"입체 모형 {o[6:]} 이 없어요. library/models/models.json 에서 고르세요"}, 1)
        return f"{link}/{f.name}" if link else "data:image/webp;base64," + base64.b64encode(f.read_bytes()).decode()
    return o


def page_html(deck, lib, nofont=False, extra_head="", title=None, brand=True, extra_parts=None, model_link=None):
    v3 = deck.get("schema") == 3
    deck = fill_models(deck, lib, model_link)
    css, js, logo = engine(lib, v3, brand, extra_parts)
    if v3:  # 지도 장이 있으면 그 범위 나라 윤곽 + d3-geo(내장, 오프라인)를 넣음
        import copy
        import geo_pack
        d2 = copy.deepcopy(deck)
        if geo_pack.add_geo(d2, Path(lib)):
            deck = d2
            vd = Path(lib) / "style" / "vendor"
            js = "\n".join((vd / f).read_text(encoding="utf-8") for f in ("d3-array.min.js", "d3-geo.min.js")) + "\n" + js
    payload = json.dumps(deck, ensure_ascii=False).replace("</", "<\\/")
    face = "" if nofont else font_face(payload + (js if v3 else ""), lib)
    m = deck.get("meta", {})
    title = html.escape(title or ' '.join(x for x in ('ECOM', str(m.get('session', '')), str(m.get('title', ''))) if x))
    head_js = f"window.ECOM_LOGO={json.dumps(logo)};\n" if logo else ""
    return (f'<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{title}</title>\n'
            f"{extra_head}<style>\n{face}{css}\n</style>\n</head>\n<body>\n"
            f'<script type="application/json" id="deck-data">{payload}</script>\n'
            f"<script>\n{head_js}{js}\n</script>\n</body>\n</html>\n")


def cmd_build(a):
    p = sess(a.name)
    lib = lib_dir()
    deck = load(p / "deck.json")
    if not deck:
        say({"error": "deck.json 이 없어요"}, 1)
    if deck.get("schema") != 3:
        gl = load(lib / "terms" / "glossary.json", {"words": {}})
        used = set(re.findall(r"\[\[([^\]]+)\]\]", json.dumps(deck.get("slides", []), ensure_ascii=False)))
        deck.setdefault("glossary", {})
        for w in used:
            if w not in deck["glossary"] and w in gl.get("words", {}):
                deck["glossary"][w] = gl["words"][w]
    miss = []
    for s in deck.get("slides", []):
        if s.get("kind") == "diagram" and s.get("layout") == "skeleton" and s.get("skeleton"):
            sk = skeleton_of(lib, s["skeleton"])
            if sk:
                s["skel"] = sk
            else:
                miss.append(s["skeleton"])
    extra = derived_parts(p) if deck.get("schema") == 3 else []
    page = page_html(deck, lib, a.nofont, extra_parts=extra)
    out = p / f"ECOM_{a.name}.html"
    out.write_text(page, encoding="utf-8")
    if deck.get("schema") == 3:
        hist_put(a.name, deck)
    cand = put_candidates(a.name, extra)
    say({"ok": True, "file": str(out), "kb": round(out.stat().st_size / 1024), "slides": len(deck.get("slides", [])),
         "engine": 3 if deck.get("schema") == 3 else 2, "font": "@font-face" in page, "missing_skeletons": miss, "derived": cand})


# ───────── check ─────────
def run_browser(br, url, extra, timeout=180):
    args = [br, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--disable-extensions",
            "--virtual-time-budget=9000"] + extra + [url]
    if sys.platform.startswith("linux"):
        args.insert(1, "--no-sandbox")

    def go(prof):
        args.insert(1, f"--user-data-dir={prof}")
        return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=timeout)

    # 프로필을 따로 써야 여러 창을 함께 띄워도 서로 기다리다 멈추지 않음
    if sys.version_info >= (3, 10):
        with tempfile.TemporaryDirectory(prefix="ecs_br_", ignore_cleanup_errors=True) as prof:
            return go(prof)
    prof = tempfile.mkdtemp(prefix="ecs_br_")   # Mac 기본 파이썬 3.9 : ignore_cleanup_errors 가 없어 직접 지움
    try:
        return go(prof)
    finally:
        shutil.rmtree(prof, ignore_errors=True)


# 점검 넓히기(5판) — deck.js deepCheck 결과 키 → 항목 이름 · 구분
DEEP = (("textLine", "글-선 겹침", "고칠 것"), ("textShape", "글-도형 걸침", "고칠 것"), ("hidden", "상자-자료 가림", "고칠 것"),
        ("farLabel", "이름표 거리", "고칠 것"), ("gap", "선 끊김(결측)", "고칠 것"), ("outAxis", "축 밖 값", "고칠 것"),
        ("flowRev", "흐름 방향", "고칠 것"), ("flowCross", "흐름 띠 교차", "확인할 것"), ("meaning", "뜻 표시 누락", "고칠 것"),
        ("deco", "장식 도형", "고칠 것"), ("boxOver", "상자 글 넘침", "고칠 것"), ("boxOverlap", "칸 겹침", "고칠 것"), ("noTip", "마우스 올림 없음", "확인할 것"), ("error", "점검 오류", "확인할 것"),
        ("specFs", "글자 단계 밖", "확인할 것"), ("specSw", "선 굵기 밖", "확인할 것"), ("specHero", "대표 숫자 여러 곳", "확인할 것"),
        ("qCards", "칸 수 많음", "확인할 것"), ("qWhite", "흰 테두리 칸", "확인할 것"), ("qPic", "그림 크기", "확인할 것"), ("qBlur", "그림 선명도", "고칠 것"), ("lowC", "밝은 바탕 위 밝은 글", "고칠 것"), ("newCode", "새 코드 필요", "고칠 것"),
        ("toneMix", "색 계열 어긋남", "고칠 것"), ("logoLow", "어두운 바탕 위 로고", "고칠 것"), ("badBreak", "뜻 끊긴 줄바꿈", "확인할 것"), ("emptyBox", "상자 안 빈 공간", "확인할 것"), ("edgeTight", "판 테두리에 붙음", "고칠 것"), ("connDiag", "대각 연결선", "고칠 것"), ("connCross", "연결선이 칸을 지남", "고칠 것"), ("connTip", "화살 꼭지 색", "확인할 것"), ("connText", "연결선이 글을 지남", "고칠 것"), ("connW", "연결선 굵기", "확인할 것"), ("partErr", "그리기 오류", "고칠 것"))


def screen_check(br, page, timeout=600):
    """발표 파일을 ?check 로 열어 deck.js 가 잰 화면 점검 JSON 을 돌려줌(창 1280×720)."""
    r = run_browser(br, Path(page).resolve().as_uri() + "?check", ["--dump-dom", "--window-size=1280,720"], timeout)
    m = re.search(r'<pre id="ecom-check"[^>]*>(.*?)</pre>', r.stdout, re.S)
    return json.loads(html.unescape(m.group(1))) if m else None


def screen_issues3(screen):
    iss = []
    for s in screen.get("slides", []):
        i = s.get("i")
        for key, nm in (("textOverlap", "글끼리 겹침"), ("outside", "장 밖으로 나감"), ("outsideBody", "본문 칸 밖으로")):
            if s.get(key):
                iss.append({"slide": i, "item": nm, "sev": "고칠 것", "msg": f"{len(s[key])}곳 : {str(s[key])[:120]}"})
        if (s.get("fnLines") or 0) > 2:
            iss.append({"slide": i, "item": "각주 줄", "sev": "고칠 것", "msg": f"{s['fnLines']}줄 — 2줄 안"})
        if (s.get("headLines") or 0) > 2:
            iss.append({"slide": i, "item": "헤드메시지 줄", "sev": "고칠 것", "msg": f"{s['headLines']}줄 — 2줄 안"})
        if s.get("minFont") and s["minFont"] < 11.5:
            iss.append({"slide": i, "item": "글자 크기", "sev": "고칠 것", "msg": f"가장 작은 글 {s['minFont']}px — 11.5px 이상"})
        if s.get("occupied") is not None and s["occupied"] < 45 and s.get("kind") not in ("cover", "part", "end", "fullmap"):
            iss.append({"slide": i, "item": "화면 채움", "sev": "확인할 것", "msg": f"본문 칸 차지 {s['occupied']}% — 45% 밑이면 비어 보임"})
        for key, nm, sev in DEEP:
            if s.get(key):
                iss.append({"slide": i, "item": nm, "sev": sev, "msg": f"{len(s[key])}곳 : {' / '.join(map(str, s[key]))[:160]}"})
    return iss


def doc_rules_check(html_path):
    """공통 문서 규칙 check.py(~/PC-mem/문서규칙/)가 있을 때만 발표 파일을 점검한다. 없으면 None(조용히 건너뜀)."""
    cp = Path.home() / "PC-mem" / "문서규칙" / "check.py"
    if not cp.exists():
        return None
    try:
        r = subprocess.run([sys.executable, "-X", "utf8", str(cp), str(html_path), "--kind", "ECOM"], capture_output=True, text=True, encoding="utf-8", timeout=120)
        return (r.stdout or "").strip() or None
    except Exception:
        return None


def cmd_check(a):
    p = sess(a.name)
    lib = lib_dir()
    deck = load(p / "deck.json")
    out = p / f"ECOM_{a.name}.html"
    if not deck or not out.exists():
        say({"error": "deck.json · 발표 파일이 없어요 — build 먼저"}, 1)
    v3 = deck.get("schema") == 3
    iss = lint3(deck, lib, derived_parts(p)) if v3 else lint(deck, lib)
    if v3:
        iss += lint_var(deck, lib, a.name, derived_kinds(p))
    br = browser()
    screen = None
    if br:
        screen = screen_check(br, out)
        if screen:
            kinds = {i + 1: x.get("kind") for i, x in enumerate(deck.get("slides", []))}
            if v3:
                iss += screen_issues3(screen)
            for s in ([] if v3 else screen.get("slides", [])):
                i = s.get("i")
                if s.get("chars", 0) > 40 and kinds.get(i) not in ("table", "cover", "end"):
                    iss.append({"slide": i, "item": "화면 글 40자", "sev": "고칠 것", "msg": f"화면에 보이는 글 {s['chars']}자"})
                if s.get("overflow"):
                    iss.append({"slide": i, "item": "넘침", "sev": "고칠 것", "msg": f"넘침 {len(s['overflow'])}곳 : {str(s['overflow'])[:120]}"})
                if s.get("overlap"):
                    iss.append({"slide": i, "item": "겹침", "sev": "고칠 것", "msg": f"겹침 {len(s['overlap'])}곳"})
                for key, nm in (("textOverlap", "글끼리 겹침"), ("textOnMark", "글이 막대 · 점 위"), ("outside", "밖으로 나감")):
                    if s.get(key):
                        iss.append({"slide": i, "item": nm, "sev": "고칠 것", "msg": f"{len(s[key])}곳 : {str(s[key])[:100]}"})
                if (s.get("accentRoles") or 0) > 3:
                    iss.append({"slide": i, "item": "강조 역할 수", "sev": "고칠 것", "msg": f"강조색 역할 {s['accentRoles']}가지 — 3가지까지"})
                if (s.get("accentCount") or 0) > 8:
                    iss.append({"slide": i, "item": "강조색 요소 수", "sev": "확인할 것", "msg": f"강조색 칠한 요소 {s['accentCount']}개 — 8개까지"})
                if s.get("minFont") and s["minFont"] < 16:
                    iss.append({"slide": i, "item": "글자 크기", "sev": "고칠 것", "msg": f"가장 작은 글 {s['minFont']}px"})
        if a.shots:
            sd = p / "work" / "shots"
            sd.mkdir(parents=True, exist_ok=True)
            want = [int(x) for x in a.shots.split(",")] if a.shots != "all" else range(1, len(deck["slides"]) + 1)
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(4) as ex:  # 넷씩 함께 찍음
                list(ex.map(lambda n: run_browser(br, out.resolve().as_uri() + f"?still#{n}", ["--window-size=1280,720", f"--screenshot={sd / ('%02d.png' % n)}"], 60), want))
    seen = set()
    iss = [x for x in iss if not ((x["slide"], x["item"], x["msg"]) in seen or seen.add((x["slide"], x["item"], x["msg"])))]
    iss.sort(key=lambda x: (x["sev"] != "고칠 것", x["slide"]))
    lines = [f"# 점검 — {a.name}", "", f"- 화면 재기 : {'함' if screen else '못 함(브라우저 없음)'}",
             f"- 고칠 것 {sum(1 for x in iss if x['sev'] == '고칠 것')} · 확인할 것 {sum(1 for x in iss if x['sev'] != '고칠 것')}", "",
             "| 장 | 항목 | 구분 | 내용 |", "|---|---|---|---|"]
    lines += [f"| {x['slide'] or '전체'} | {x['item']} | {x['sev']} | {x['msg']} |" for x in iss]
    doc = doc_rules_check(out)
    if doc:
        lines += ["", "## 공통 문서 규칙 점검(check.py)", "", "```", doc, "```"]
    (p / "work" / "check.md").write_text("\n".join(lines), encoding="utf-8")
    say({"ok": True, "screen_checked": bool(screen), "fix": sum(1 for x in iss if x["sev"] == "고칠 것"),
         "confirm": sum(1 for x in iss if x["sev"] != "고칠 것"), "report": str(p / "work" / "check.md"),
         "issues": iss[:40]})


def main():
    ap = argparse.ArgumentParser(prog="ecs")
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("setup")
    x = sp.add_parser("new"); x.add_argument("name"); x.add_argument("--title", default=""); x.add_argument("--date", default=""); x.add_argument("--series")
    x = sp.add_parser("read"); x.add_argument("name")
    x = sp.add_parser("series"); x.add_argument("--q")
    x = sp.add_parser("fetch"); x.add_argument("name"); x.add_argument("id"); x.add_argument("--since", default="2021.01")
    x = sp.add_parser("mockup"); x.add_argument("id", nargs="?"); x.add_argument("--family", help="화면 종류(kind) 또는 판 2 묶음 이름"); x.add_argument("--q"); x.add_argument("--n", type=int, default=20); x.add_argument("--type", help="설명 유형 코드 또는 이름 일부(예: trend, 추이, 과정)")
    x = sp.add_parser("fixdots"); x.add_argument("deck", help="deck.json 경로 또는 회차"); x.add_argument("--write", action="store_true")
    x = sp.add_parser("textdiff"); x.add_argument("before"); x.add_argument("after"); x.add_argument("--n", type=int, default=200)
    x = sp.add_parser("packs"); x.add_argument("name", nargs="?")
    sp.add_parser("types")
    x = sp.add_parser("find")
    for k in ("layout", "kind", "struct"):
        x.add_argument("--" + k)
    for k in ("cols", "steps", "slots"):
        x.add_argument("--" + k, type=int)
    x.add_argument("--n", type=int, default=12)
    x = sp.add_parser("table"); x.add_argument("name")
    x = sp.add_parser("source"); x.add_argument("name"); x.add_argument("--days", type=int, default=14); x.add_argument("--ids", default="", help="글 번호를 쉼표로"); x.add_argument("--cat", default="", help="블로그 갈피에 든 말. 경제가 아닌 글은 건강,주절")
    x = sp.add_parser("terms"); x.add_argument("name"); x.add_argument("--answer", help="웹에서 받은 답 파일"); x.add_argument("--apply", action="store_true")
    x = sp.add_parser("lint"); x.add_argument("name")
    x = sp.add_parser("board"); x.add_argument("name")
    sp.add_parser("history")
    x = sp.add_parser("build"); x.add_argument("name"); x.add_argument("--nofont", action="store_true")
    x = sp.add_parser("check"); x.add_argument("name"); x.add_argument("--shots", default="")
    a = ap.parse_args()
    try:
        globals()["cmd_" + a.cmd](a)
    except SystemExit:
        raise
    except Exception as e:
        say({"error": f"{type(e).__name__}: {e}"}, 1)


if __name__ == "__main__":
    main()

# 소재 찾기, 사실 등급, 그림 후보, 용어 검수, 그림 점검 (ecs.py 가 부름. 규칙: rules/1_story.md S14, rules/3_design.md D28, rules/6_check.md C08~C10)
import html, json, os, re, shutil, subprocess, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

FIX, CONF = "고칠 것", "확인할 것"
E = html.escape
BLOG = "ranto28"
CATS = ("경제", "피드메이커")   # 이 말이 든 갈피만 후보로 봄(건강, 일상은 뺌)
GRADES = {"확인": "원 출처 확인", "보도": "보도 확인", "계산": "직접 계산", "블로그": "블로그만 확인"}
CSS = """:root{color-scheme:light}*{box-sizing:border-box}body{margin:0;background:#fff;color:#1d2421;font:15px/1.55 Pretendard,'Malgun Gothic',sans-serif;word-break:keep-all}
main{max-width:1180px;margin:0 auto;padding:20px 24px 60px}h1{font-size:22px;margin:0 0 4px}p{margin:0 0 14px;color:#5d6a64}.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:900px;font-size:14px}
th{text-align:left;color:#5d6a64;border-bottom:2px solid #00744F;padding:8px}td{border-bottom:1px solid #e6ece9;padding:9px 8px;vertical-align:top}td b{display:block}a{color:#00744F}
.g{display:inline-block;border-radius:12px;padding:1px 9px;font-size:12px;font-weight:700;white-space:nowrap;background:#d1e8e0;color:#005136}.g.w{background:#f6e3db;color:#B4461E}small{color:#5d6a64}"""


# ───────── 소재 찾기 ─────────
def web(url):
    r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15"})
    return urllib.request.urlopen(r, timeout=25).read().decode("utf-8", "replace")


def rss_items(xml):
    out = []
    for it in re.findall(r"<item>(.*?)</item>", xml, re.S):
        g = lambda t: html.unescape((re.search(rf"<{t}>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{t}>", it, re.S) or [0, ""])[1]).strip()
        m = re.search(r"/(\d{9,})", g("guid") or g("link"))
        if m:
            d = datetime.strptime(g("pubDate")[:25].strip(), "%a, %d %b %Y %H:%M:%S")
            out.append({"id": m[1], "title": re.sub(r"\s+", " ", g("title")), "cat": g("category"), "date": d.strftime("%Y.%m.%d"), "url": f"https://blog.naver.com/{BLOG}/{m[1]}"})
    return out


def post_text(page):
    P = [html.unescape(re.sub(r"<[^>]+>", "", p)).replace("\u200b", "").strip() for p in re.findall(r'<p class="se-text-paragraph.*?>(.*?)</p>', page, re.S)]
    return "\n".join(p for p in P if p)


NUM = re.compile(r"\d[\d,.]*\s*(?:%p|%|bp|조|억|만|달러|원|엔|배|GW|MW|단|나노|년물|대|명|톤)")
SERIES = [("엔화|엔/달러|엔달러", "FRED:EXJPUS"), ("환율|원/달러|원화", "FRED:DEXKOUS"), ("지급준비금|지준", "FRED:WRESBAL"), ("SOFR", "FRED:SOFR"), ("IORB", "FRED:IORB"),
          ("미국채|국채 10년|10년물", "FRED:DGS10"), ("장단기", "FRED:T10Y2Y"), ("PPI|생산자물가", "FRED:PPIACO"), ("CPI|소비자물가", "FRED:CPIAUCSL"), ("기준금리|연준|FOMC", "FRED:DFEDTARU"),
          ("실업|고용", "FRED:UNRATE"), ("유가|WTI", "FRED:DCOILWTICO"), ("브렌트", "FRED:DCOILBRENTEU"), ("천연가스|LNG", "FRED:DHHNGSP")]
SNAME = {"EXJPUS": "엔/달러 환율", "DEXKOUS": "원/달러 환율", "WRESBAL": "미국 지급준비금", "SOFR": "SOFR", "IORB": "IORB", "DGS10": "미국채 10년 금리", "T10Y2Y": "미국 장단기 금리차", "PPIACO": "미국 생산자물가",
         "CPIAUCSL": "미국 소비자물가", "DFEDTARU": "미국 기준금리", "UNRATE": "미국 실업률", "DCOILWTICO": "WTI 유가", "DCOILBRENTEU": "브렌트유", "DHHNGSP": "미국 천연가스 가격"}
PICS = [("xflow", r"(투자|대출|계약|보증|지분|공급|수주)", "실물 관계도"), ("xmodel", r"(배로|두 배|격차|점유율|규모)", "입체 모형 비교"), ("xmonths", r"(환율|유가|금리|주가).{0,20}(일|하루|급등|급락)", "월별 점 차트"),
        ("xgrid", r"(19[789]\d|200\d)년", "연도별 월간 격자"), ("xlanes", r"(비율|비중|%).{0,30}(나머지|반면)", "비율 흐름도")]


def past_topics(root, name):
    """지난 회차의 묶음, 주제, 헤드에서 낱말 모음"""
    out = {}
    for f in sorted((root / "sessions").glob("CW*/deck.json")):
        if f.parent.name != name:
            try:
                sl = json.loads(f.read_text(encoding="utf-8")).get("slides", [])
            except ValueError:
                continue
            out[f.parent.name] = " ".join(str(s.get("head", "")) + str((s.get("eyebrow") or {}).get("topic", "") if isinstance(s.get("eyebrow"), dict) else "") for s in sl)
    return out


COMMON = set("한국 미국 중국 일본 이유 문제 이번 이번주 국장 체크 하나 가지 있다면 생길까 어디 무슨 시장 경제 정부 기업 회사 이야기 feat".split())   # 어느 회차에나 나오는 말


def words(t):
    return {re.sub(r"(에서|으로|까지|이|가|은|는|을|를|의|에|로|과|와|도)$", "", w) if len(w) > 2 else w for w in re.findall(r"[가-힣A-Za-z]{2,}", re.sub(r"\(.*?\)", "", t))}


def source_row(it, text, past):
    sents = [s for s in text.split("\n") if NUM.search(s)]
    hit = [(k, len(re.findall(p, text))) for p, k in SERIES]
    pics = sorted(((len(re.findall(p, text)), k, n) for k, p, n in PICS), reverse=True)
    key = {w for w in words(it["title"]) if len(w) > 1 and w not in COMMON and text.count(w) >= 3}
    seen = [n for n, t in past.items() if key and sum(w in t for w in key) >= max(2, len(key) * .6)]
    return {**it, "chars": len(text), "nums": len(NUM.findall(text)), "sample": sents[:6], "data": [k for k, n in sorted(hit, key=lambda x: -x[1]) if n >= 3][:3],
            "pics": [{"kind": k, "name": n} for c, k, n in pics if c >= 2][:2], "seen": seen, "ask": "", "st": "블로그", "pick": False}


def source(p, root, days=14, ids=(), cats=CATS):
    """새 글 목록 → 본문(비공개 작업 저장소의 work/source/) → work/source.json. 이미 적은 물음, 등급은 지우지 않음"""
    items = rss_items(web(f"https://rss.blog.naver.com/{BLOG}.xml"))
    cut = (datetime.now() - timedelta(days=days)).strftime("%Y.%m.%d")
    items = [i for i in items if (i["id"] in ids if ids else i["date"] >= cut and any(c in i["cat"] for c in cats))]
    d = p / "work" / "source"
    d.mkdir(parents=True, exist_ok=True)
    past, old = past_topics(root, p.name), {}
    f = p / "work" / "source.json"
    if f.exists():
        old = {r["id"]: r for r in json.loads(f.read_text(encoding="utf-8"))}

    def one(it):
        t = d / f"{it['id']}.txt"
        if not t.exists():
            body = post_text(web(f"https://m.blog.naver.com/{BLOG}/{it['id']}"))
            if not body:
                return {**{k: v for k, v in old.get(it["id"], {}).items()}, **it, "error": "본문을 못 읽음"}
            t.write_text(it["title"] + "\n" + body, encoding="utf-8")
        r = source_row(it, t.read_text(encoding="utf-8"), past)
        o = old.get(it["id"], {})
        return {**r, **{k: o[k] for k in ("ask", "st", "pick", "pics", "data", "note") if o.get(k)}}
    with ThreadPoolExecutor(5) as ex:
        rows = list(ex.map(one, items))
    rows += [r for i, r in old.items() if i not in {x["id"] for x in rows}]
    rows.sort(key=lambda r: r["date"], reverse=True)
    f.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (p / "work" / "source.html").write_text(source_html(rows, p.name), encoding="utf-8")
    return rows


def source_html(rows, name):
    tr = "".join(f"<tr><td>{E(r['date'])}</td><td><b><a href='{E(r['url'])}'>{E(r['title'])}</a></b><small>{'지난 회차에서 다룸: ' + E(', '.join(r['seen'])) if r.get('seen') else ''}</small></td><td>{E(r.get('ask') or '')}</td>"
                 f"<td>{E(', '.join(SNAME.get(x.split(':')[-1], x) for x in r.get('data') or []) or '찾을 것')}</td><td>{E(', '.join(x['name'] for x in r.get('pics') or []) or '정할 것')}</td>"
                 f"<td><span class='g{' w' if r.get('st') == '블로그' else ''}'>{E(GRADES.get(r.get('st'), '확인 전'))}</span> <small>{E(r.get('note') or '')}</small></td></tr>" for r in rows if not r.get("error"))
    return (f"<!doctype html><html lang=ko><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>소재 후보표 {E(name)}</title><style>{CSS}</style><body><main>"
            f"<h1>소재 후보 {sum(1 for r in rows if not r.get('error'))}건</h1><p>글마다 답할 물음, 쓸 자료, 맞는 그림, 사실 확인 정도를 비교해 고름</p><div class=tw><table><thead><tr><th>날짜<th>글<th>답할 물음<th>쓸 자료<th>맞는 그림<th>사실 확인</tr></thead><tbody>{tr}</tbody></table></div></main></body></html>")


# ───────── 사실 등급 ─────────
def grade_of(f):
    return f.get("st") if f.get("st") in GRADES else ("블로그" if re.search(r"블로그|메르", str(f.get("source", ""))) else None)


def num_pats(v, one=False):
    """값 → 글에서 찾을 모양. 한 자리 정수처럼 흔한 값은 우연히 겹치므로 one 일 때만 찾음. 음수는 「3.5% 하락」처럼 부호 없이도 찾음"""
    n = 1 if one else 2
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        t = str(v or "").strip()
        return [t] if len(re.sub(r"\D", "", t)) >= n else []
    v = abs(v)
    s = {f"{v:,}", str(v)} | ({f"{int(v):,}", str(int(v))} if float(v).is_integer() else {f"{v:,.1f}", f"{v:.1f}"})
    return [x for x in s if len(re.sub(r"\D", "", x)) >= n]


def num_iter(text, f, one=False):
    u = re.escape(str(f.get("unit") or "").split(" ")[0][:2])
    for x in num_pats(f.get("value"), one):
        yield from re.finditer(rf"(?<![\d.,]){re.escape(x)}(?:\.0)?(?!\d|[.,]\d)\s*{u}", text)


def has_num(text, f, one=False):
    return next(num_iter(text, f, one), None) is not None


def chart_nums(o, out=None):
    """그림 자료의 숫자값(글이 아닌 값)만 모음. 자리와 크기 값은 뺌"""
    out = [] if out is None else out
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("v", "y", "value", "data", "values", "total") and isinstance(v, (int, float)) and not isinstance(v, bool):
                out.append(float(v))
            elif k not in ("brief", "eyebrow", "foot", "x", "w", "h", "p"):
                chart_nums(v, out)
    elif isinstance(o, list):
        for v in o:
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                out.append(float(v))
            else:
                chart_nums(v, out)
    return out


def near_guess(text, f, one):
    """그 숫자 앞뒤 40자 안에 「추정」이 있는가"""
    return all("추정" in text[max(0, m.start() - 40):m.end() + 40] for m in num_iter(text, f, one))


def fact_checks(deck, facts, add, head_of, body_text):
    """블로그만 확인한 숫자는 본문에 「추정」 으로만. 헤드와 그림의 수치에는 쓰지 않음(사용자 결정 12.23)"""
    rows = {k: v for k, v in (facts or {}).items() if isinstance(v, dict)}
    none = [k for k, v in rows.items() if not grade_of(v) and not v.get("st")]
    odd = sorted({str(v["st"]) for v in rows.values() if v.get("st") and v["st"] not in GRADES})
    if none:
        add(0, "사실 등급 없음", CONF, f"facts.json {len(none)}개에 st(확인, 보도, 계산, 블로그)가 없음: {', '.join(none[:4])}")
    if odd:
        add(0, "모르는 사실 등급", CONF, f"st 는 확인, 보도, 계산, 블로그 가운데 하나여야 함. 다른 값: {', '.join(odd[:6])}")
    calc = [k for k, v in rows.items() if grade_of(v) == "계산" and not (v.get("note") or v.get("calc"))]
    if calc:
        add(0, "계산식 없음", CONF, f"계산 값 {len(calc)}개에 식(note)이 없음: {', '.join(calc[:4])}")
    blog = {k: v for k, v in rows.items() if grade_of(v) == "블로그"}
    loose = {}
    for i, s in enumerate(deck.get("slides", []), 1):
        br = s.get("brief") if isinstance(s.get("brief"), dict) else {}
        named = set(br.get("facts") or [])
        sc = s.get("scale") if isinstance(s.get("scale"), dict) else {}
        if sc.get("fact") in blog:
            add(i, "블로그 숫자", FIX, f"그림 크기를 블로그 숫자({sc['fact']})로 정함")
        head, body, nums = head_of(s), body_text(s) + " " + json.dumps(s.get("foot", ""), ensure_ascii=False), None
        for k, v in blog.items():
            one = k in named          # 쓴다고 적은 값은 한 자리 숫자까지 찾음
            say = f"{v.get('value')}{v.get('unit', '')}({k})"
            if has_num(head, v, one):
                msg = f"헤드의 {say}는 블로그에서만 확인함. 원 출처를 찾거나 헤드에서 빼기"
            elif has_num(body, v, one) and not near_guess(body, v, one):
                msg = f"본문의 {say} 가까이에 「추정」 표시가 없음"
            elif one and isinstance(v.get("value"), (int, float)) and float(v["value"]) in (chart_nums(s) if nums is None else nums):
                msg = f"그림 자료에 블로그 숫자 {say}를 씀"
            else:
                continue
            if one:
                add(i, "블로그 숫자", FIX, msg)
            else:
                loose.setdefault(i, []).append(say)
    if len(loose) > 5:
        add(0, "블로그 숫자", CONF, f"블로그에서만 확인한 값과 같은 숫자가 {len(loose)}장에 있음({', '.join(map(str, list(loose)[:8]))}장 등). 장마다 brief.facts 에 쓴 키를 적으면 쓴 값만 골라 알림")
        loose = {}
    for i, L in loose.items():
        add(i, "블로그 숫자", CONF, f"블로그에서만 확인한 값과 같은 숫자 {len(L)}개: {', '.join(L[:3])}. 쓴 값이면 brief.facts 에 키를 적고 원 출처를 찾기")


# ───────── 그림 점검 ─────────
def pic_checks(deck, lib, add):
    f = Path(lib) / "library" / "models" / "models.json"
    models = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for i, s in enumerate(deck.get("slides", []), 1):
        k = s.get("kind")
        note = json.dumps(s.get("foot", ""), ensure_ascii=False) + json.dumps(s.get("impl", ""), ensure_ascii=False)
        if k == "xmodel":
            sc, m = s.get("scale"), str(s.get("img", ""))[6:]
            if sc:
                try:
                    got, tot, per = sc["n"] * sc["per"], sc["total"], sc["per"]
                    if abs(got - tot) > per * .5 + 1e-9:
                        add(i, "모형 개수", FIX, f"모형 {sc['n']}개 x {per} = {got:g} 인데 값은 {tot:g} {sc.get('unit', '')}")
                except (KeyError, TypeError):
                    add(i, "모형 개수", FIX, "scale 은 n(개수), per(하나의 값), total(본문 값)이 모두 있어야 함")
            elif re.search(r"(\d+\s*(대|개|장|단|칸|층)|한 칸|하나)\s*=", note):
                add(i, "모형 개수", CONF, "각주에 단위 환산이 있는데 scale{n, per, total, unit} 이 없어 개수를 대조하지 못함")
            rel = str((s.get("brief") or {}).get("rel", "")) if isinstance(s.get("brief"), dict) else ""
            if s.get("compare") or re.search(r"비교|대비|격차", rel):
                if models.get(m) and models[m].get("view") != "front":
                    add(i, "비교 모형", FIX if s.get("compare") else CONF, f"비교 장인데 모형 {m} 이 정면이 아님. 정면 모형으로 바꾸거나 새로 굽기(D28)")
                if not s.get("lines") and (s.get("compare") or models.get(m, {}).get("view") == "front"):
                    add(i, "비교 모형", CONF, "비교 장에 기준선(lines)이 없음")
        elif k == "xflow":
            for n, w in enumerate(s.get("flows", []), 1):
                F = s["flows"]
                same = w.get("with")
                named = isinstance(same, int) and 0 < same <= len(F) and str(F[same - 1].get("t") or "").strip()   # 한 이름이 두 곳으로 나뉘는 선
                if not str(w.get("t") or "").strip() and not named:
                    add(i, "관계도 화살표", FIX, f"{n}번째 화살표에 이름(t)이 없음. 다른 화살표와 이름을 같이 쓰면 with 에 그 번호")
            if re.search(r"막혀|막힘|중단|지연|불확실", str(s.get("head", ""))) and not any(w.get("cut") for w in s.get("flows", [])):
                add(i, "관계도 화살표", CONF, "헤드는 막힌 곳을 말하는데 막힘 표시(cut)가 없음")
        elif k == "xlanes":
            try:
                tot = sum(float(x.get("v") or 0) for x in s.get("lanes", []))
            except (TypeError, ValueError, AttributeError):
                add(i, "비율 합", FIX, "lanes 의 v 는 % 없이 숫자만 적기")
                continue
            if abs(tot - 100) > .6:
                add(i, "비율 합", FIX, f"나뉜 흐름의 합이 {tot:g} 임(100 이어야 함)")


# ───────── 그림 후보(스토리보드) ─────────
def pic_plan(outline, mocks, add, is_body):
    for i, s in enumerate(outline.get("slides", []), 1):
        if not is_body(s) or s.get("kind") in ("term", "question", "discuss", "further", "statement"):
            continue
        P = s.get("pics") or []
        if not isinstance(P, list) or not all(isinstance(x, dict) for x in P):
            add(i, "그림 후보", FIX, "pics 는 [{mock, why, unit}] 모양이어야 함")
            continue
        if len(P) < 2:
            add(i, "그림 후보", FIX, f"그림 후보가 {len(P)}개임. 목업 번호로 둘을 적기: pics[{{mock, why, unit}}]")
        for x in P:
            if x.get("mock") not in mocks:
                add(i, "그림 후보", FIX, f"목업 {x.get('mock')} 이 없음(library/mockups/index.md)")
            elif not x.get("why"):
                add(i, "그림 후보", FIX, f"{x['mock']} 에 추천 이유(why)가 없음")
        if len(P) > 1 and len({mocks.get(x.get("mock"), {}).get("kind") for x in P}) < 2:
            add(i, "그림 후보", CONF, "두 후보가 같은 그림 형식임. 다른 방식으로 하나 바꾸기")


def thumbs(ids, mocks, lib, out, page_html, run_browser, br):
    """쓴 목업만 작은 그림으로 찍어 둠. 목업 내용이 그대로면 다시 찍지 않음"""
    import hashlib
    out.mkdir(parents=True, exist_ok=True)
    todo, name = [], {}
    for i in ids:
        h = hashlib.sha256(json.dumps(mocks[i]["slide"], ensure_ascii=False).encode()).hexdigest()[:8]
        name[i] = f"{i}_{h}.png"
        if not (out / name[i]).exists():
            todo.append(i)
    if todo and br:
        facts = {}
        for i in todo:
            facts.update(mocks[i].get("facts") or {})
        tmp = out / "_mock.html"
        deck = {"schema": 3, "meta": {"session": "후보", "title": "그림 후보"}, "facts": facts, "slides": [mocks[i]["slide"] for i in todo]}
        tmp.write_text(page_html(deck, lib, title="그림 후보", brand=False), encoding="utf-8")

        def one(n_i):
            n, i = n_i
            prof = out / f"_p{n}"
            try:
                run_browser(br, tmp.resolve().as_uri() + f"?still#{n}", ["--window-size=1280,720", f"--user-data-dir={prof}", f"--screenshot={out / name[i]}"], 60)
            finally:
                shutil.rmtree(prof, ignore_errors=True)
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(one, enumerate(todo, 1)))
        tmp.unlink(missing_ok=True)
    return {i: name[i] for i in ids if (out / name[i]).exists()}


# ───────── 용어 사전 두 곳 대조 ─────────
def dict_clash(glossary, folder=None):
    """용어 이름의 원본 = 문서규칙 사전, 풀이의 원본 = ECOM 사전(사용자 결정 12.23). ECOM 사전의 이름이 문서규칙에서 쓰지 않는 말이면 알림. 폴더가 없는 PC 는 건너뜀"""
    d = Path(folder) if folder else Path.home() / "PC-mem" / "문서규칙"
    files = [f for f in [d / "용어사전.md", *sorted((d / "용어").glob("*.md"))] if f.exists()]
    ours = {re.sub(r"\(.*?\)", "", w).strip() for w in list(glossary.get("words", {})) + [g[0] for g in glossary.get("same", []) if isinstance(g, list) and g]}
    split = lambda c: [re.sub(r"\(.*?\)", "", w).strip(" 「」`*") for w in re.split(r"[,/]", c)]
    out = []
    for f in files:
        for ln in f.read_text(encoding="utf-8").splitlines():
            c = [x.strip() for x in ln.strip().strip("|").split("|")] if ln.startswith("|") else []
            if len(c) < 7 or c[0] in ("ID", "") or set(c[0]) <= set("-: "):
                continue
            good = split(c[3])
            for w in split(c[6]):
                if w and w in ours and w not in good:
                    out.append(f"「{w}」 → 「{c[3]}」({c[0]})")
    return out


# ───────── 용어 검수(제미나이) ─────────
TERM_ASK = """당신은 한국 증권사 리서치센터의 교열 담당이다. 아래는 경제 스터디 발표 장표의 글이다. 청중은 경제 비전공자다.
찾을 것: 1) 한국은행, 금융감독원, 언론의 표준 용어와 다른 말, 지어낸 말, 번역투 2) 뜻이 통하지 않거나 어색한 문장 3) 사실이 의심되는 숫자나 관계.
금지: 가운뎃점 사용, 이미 맞는 문장을 취향으로 바꾸기, 헤드의 문체(~함, ~임) 바꾸기. 확실한 것만.
출력: 표 하나만. | 장 | 구분(용어, 문장, 사실 의심) | 원문(그대로) | 바꿀 말 | 이유 한 줄 |
다른 파일은 만들거나 고치지 말 것.

"""


def agy_path():
    return shutil.which("agy") or next((str(c) for c in [Path.home() / "AppData/Local/agy/bin/agy.exe"] if c.exists()), None)


def parse_rows(md, deck_text):
    out = []
    for ln in md.splitlines():
        c = [x.strip() for x in ln.strip().strip("|").split(" | ")] if ln.strip().startswith("|") else []
        c = [x.strip(" |") for x in c]
        if len(c) >= 5 and re.search(r"\d", c[0]):
            a = c[2].strip("`「」\"")
            out.append({"slide": int(re.search(r"\d+", c[0])[0]), "kind": c[1], "from": a, "to": c[3].strip("`「」\""), "why": c[4], "found": a in deck_text, "do": ""})
    return out


def terms(p, deck, vis_texts, parts=4, timeout=420, answer=None):
    """answer = 웹에서 받은 답 파일(제미나이 명령을 못 쓸 때). 답을 못 받은 조각이 있으면 ok 로 내지 않음"""
    br = agy_path()
    L = []
    for i, s in enumerate(deck.get("slides", []), 1):
        T = [re.sub(r"\*\*|\[\[|\]\]", "", t) for k, t in vis_texts(s) if re.search(r"[가-힣]", t)]
        if T:
            L.append(f"[{i}장]\n" + "\n".join(dict.fromkeys(T)))
    n = max(1, min(parts, len(L)))
    d = p / "work" / "terms"
    d.mkdir(parents=True, exist_ok=True)
    paste = d / "prompt_all.txt"
    paste.write_text(TERM_ASK + "\n\n".join(L), encoding="utf-8")
    why = {}
    way = f"제미나이 웹에 {paste} 내용을 붙여 넣고, 받은 답을 파일로 저장해 terms <회차> --answer <파일>. 그것도 안 되면 용어 검수를 못 했다고 사용자에게 알리기"

    def one(k):
        w = d / f"p{k}"
        w.mkdir(parents=True, exist_ok=True)
        (w / "prompt.txt").write_text(TERM_ASK + "\n\n".join(L[len(L) * k // n:len(L) * (k + 1) // n]), encoding="utf-8")
        try:
            r = subprocess.run([br, "-p", "작업 폴더의 prompt.txt 를 끝까지 읽고 그 지시대로 답하라. 다른 파일은 만들거나 고치지 마라.", "--print-timeout", f"{timeout - 10}s"],
                               cwd=w, capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=timeout)
            t = r.stdout if "|" in r.stdout else ""
            if not t:
                m = r.stdout + r.stderr
                why[k] = "제미나이 크레딧이 떨어짐(429)" if re.search(r"credits|429|EXHAUSTED", m) else (m.strip()[:120] or "빈 답")
        except subprocess.TimeoutExpired:
            t, why[k] = "", "시간 초과"
        (w / "out.md").write_text(t, encoding="utf-8")
        return t
    if answer:
        out = [Path(answer).read_text(encoding="utf-8")]
    elif not br:
        return {"error": "agy(제미나이 명령)가 없어요", "next": way}
    else:
        with ThreadPoolExecutor(n) as ex:
            out = list(ex.map(one, range(n)))
    if len(why) == len(out):
        return {"error": "용어 검수를 못 했어요: " + ", ".join(sorted(set(why.values()))), "next": way}
    full = json.dumps(deck.get("slides", []), ensure_ascii=False)
    rows = [r for t in out for r in parse_rows(t, full)]
    if answer and not rows:
        return {"error": "답 파일에서 표를 읽지 못했어요(| 장 | 구분 | 원문 | 바꿀 말 | 이유 |)"}
    f = p / "work" / "terms.json"
    old = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    seen = {(r["slide"], r["from"]) for r in old}
    rows = old + [r for r in rows if (r["slide"], r["from"]) not in seen]      # 이미 적은 판단은 지우지 않음
    f.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"ok": not why, "parts": len(out), "failed": {str(k + 1): v for k, v in why.items()}, "rows": len(rows), "doubt": sum("사실" in r["kind"] for r in rows), "file": str(p / "work" / "terms.json")}


def swap(o, a, b):
    if isinstance(o, dict):
        return {k: (v if k in ("img", "kind", "mock", "brief") else swap(v, a, b)) for k, v in o.items()}
    if isinstance(o, list):
        return [swap(v, a, b) for v in o]
    if not isinstance(o, str):
        return o
    if a not in b:
        return o.replace(a, b)
    k = b.index(a)          # 바꿀 말이 원문을 품으면(총차입 → 총차입금) 이미 바뀐 자리는 건너뜀
    return re.sub(rf"(?:){re.escape(a)}", lambda m: m[0] if o.startswith(b, m.start() - k) and m.start() >= k else b, o)


def terms_apply(p, deck):
    """terms.json 에서 do 가 채택인 줄만 그 장에 반영. 사실 의심은 자동으로 바꾸지 않음"""
    f = p / "work" / "terms.json"
    if not f.exists():
        return {"error": "work/terms.json 이 없어요. terms <회차> 를 먼저 돌리기"}
    rows = json.loads(f.read_text(encoding="utf-8"))
    wait, done, miss = [], 0, []
    for r in rows:
        if not r.get("do"):
            wait.append(r["from"][:30])
        elif r["do"] == "채택":
            i = r["slide"] - 1
            if not 0 <= i < len(deck["slides"]) or not r["from"]:
                miss.append(r["from"][:30])
                continue
            new = swap(deck["slides"][i], r["from"], r["to"])
            if new == deck["slides"][i]:
                miss.append(r["from"][:30])
            else:
                deck["slides"][i] = new
                r["do"] = "반영함"
                done += 1
    f.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"ok": True, "applied": done, "not_found": miss, "undecided": wait}

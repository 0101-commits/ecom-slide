# 13판 점검 — 계획 문(스토리보드 board), 헤드 점검, 설계 문(장 설계 카드, 관계 → 도식, 되물음)
# 규칙: rules/1_story.md(S), 2_head.md(H), 3_design.md(D), 4_body.md(B), 6_check.md(C01, C02)
# 「고칠 것」은 지적받은 덱에서 걸리고 판 6과 보류 덱에서 오탐이 없는 것만. 어림 점검은 「확인할 것」.
import html, json, re
from pathlib import Path

FIX, CONF = "고칠 것", "확인할 것"
NOVIS = {"note", "kind", "layout", "skin", "frame", "type", "icon", "img", "id", "bg", "emph", "fx", "brief", "href", "src",
         "tone", "style", "transition", "chart", "carry", "links", "appendix", "concept", "beats", "views", "dir", "align"}
MARK = re.compile(r"\*\*|\^\^|\[\[|\]\]")


def plain(s):
    return MARK.sub("", str(s or "")).replace("\\n", " ").replace("\n", " ")


def vis_texts(o, key="", out=None):
    """보이는 글(장 설계 카드, 발표자 메모, 구조 칸 빼고). foot 은 따로."""
    out = [] if out is None else out
    if isinstance(o, str):
        if key not in NOVIS and not o.startswith("data:"):
            out.append((key, plain(o)))
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in ("brief", "note") and key == "":
                continue
            if k == "foot":
                continue
            vis_texts(v, k if not isinstance(v, (dict, list)) or k not in ("blocks", "items", "rows", "nodes", "edges", "cards") else k, out)
    elif isinstance(o, list):
        for v in o:
            vis_texts(v, key, out)
    return out


def body_text(s):
    return " ".join(t for _, t in vis_texts(s))


def head_of(s):
    h = s.get("head", "")
    return plain(" ".join(h) if isinstance(h, list) else h).strip()


def eb(s):
    e = s.get("eyebrow") or {}
    return e if isinstance(e, dict) else {"group": str(e)}


SKIP_KIND = {"cover", "part", "end", "discuss", "further", "term", "statement"}


def is_body(s):
    return not s.get("appendix") and s.get("kind") not in SKIP_KIND


# ───────── 헤드 점검(2권) ─────────
# H05 절을 잇는 쉼표: 연결 어미 + 쉼표. 「재고, 보고, 투자, 적자」 같은 명사 + 쉼표는 안 걸리게 어미 앞 글자를 좁힘
CLAUSE_COMMA = re.compile(r"(?:[었았였했됐겠쳤졌렸왔갔났웠켰셨이하되지]고|(?:으|이|하|되|었으|였으|했으|됐으)며|지만|(?:으|었으|였으|했으|됐으|었|았|였|했)나|는데|은데|면서|(?:해|되어|돼|어|아|여)서|므로|(?:으|하|되|라)면),")
def _ss(ch):
    """받침이 ㅆ 인 글자(었, 랐, 났, 했 …) = 과거 시제"""
    c = ord(ch) - 0xAC00
    return 0 <= c < 11172 and c % 28 == 20


def clause_end(w):
    """쉼표 앞 낱말이 절을 끝내는 연결 어미인가(명사 나열 「재고, 보고, 투자, 적자」는 아님)"""
    w = re.sub(r"[)\]」』'\"]+$", "", w)
    if len(w) < 2:
        return False
    a, b = w[-2], w[-1]
    if b == "고":
        return _ss(a) or a in "이하되지"
    if b == "며":
        return True
    if b == "나":
        return w.endswith("으나") or _ss(a)
    return bool(re.search(r"(지만|는데|은데|던데|면서|해서|어서|아서|여서|되어서|므로|으면|하면|되면|이면|라면)$", w))


H_TALK = re.compile(r"(같아[ 서]|막혀[ 서]?|늘어[ 서]|줄어[ 서]|벌어야|돈을 벌|싸져|비싸서|됐어|했어|거야)")   # H06 입말 활용
H_CAVEAT = re.compile(r"(확인되지 않|확인된 바 없|공식 자료[로가는]|공식 발표[는가]? 없|알려지지 않|공개되지 않|미확인|불확실하지만)")   # H10 단서
NUM = re.compile(r"(?<![\d.])([+−-]?\d[\d,]*(?:\.\d+)?)\s*(%p|%|배|조|억|만|천|달러|원|엔|위안|나노|nm|GB|TB|bp|개|곳|대|명|층|건|년|개월|월|일|분기|세대)?")


def head_numbers(h):
    """헤드의 숫자(연도, 날짜, 분기 뺌) — H04, H11"""
    out = []
    for m in NUM.finditer(h):
        v, u = m.group(1), m.group(2) or ""
        if u in ("년", "월", "일", "분기", "개월", "세대"):
            continue
        if not u and re.fullmatch(r"(19|20)\d\d", v):
            continue
        if not u and len(v.replace(",", "")) <= 1:
            continue
        out.append((v, u))
    return out


RECV = re.compile(r"(시장에서 |에서는 |는지는 |던 |에 이어|와 더불어|과 더불어|에 더해|이런 상황에서|이러한 |이처럼|그 결과|그러자|앞서 |한편|반면|확인되었지만|확인됐지만|에도 불구하고|에서도|중에서|가운데|로 인해|으로 인해|여파로|탓에|덕분에|이후 |뒤 |처럼 |와 달리|과 달리|만큼|를 딛고|을 딛고|에 따라|가 커지자|이 커지자)")
RECV_CAUSE = re.compile(r"^\S+(?:으로|로) .{0,30}?(?:된|한|진|던|난) ")   # 원인 받기: 「통제로 EUV 반입이 차단된 중국이」
NEXT_Q = re.compile(r"다음 물음은|다음 물음")


def receives(h):
    head = h[:max(30, int(len(h) * 0.5))]
    return bool(RECV.search(head) or RECV_CAUSE.search(h) or re.match(r"^\S+(?:은|는|이|가) 확인", h))


def head_checks(deck, add, glossary=None):
    """2권 헤드 점검(빌드 전 deck.json, 스토리보드 둘 다)"""
    sl = deck.get("slides", [])
    prev_group, first_body = None, True
    prev_role = ""
    for i, s in enumerate(sl, 1):
        if not is_body(s):
            prev_role = s.get("role") or (s.get("brief") or {}).get("role", "")
            continue
        h = head_of(s)
        if not h:
            continue
        for m in re.finditer(r"(\S+),", h):
            if clause_end(m.group(1)):
                add(i, "헤드 절 쉼표", FIX, f"「{h[max(0, m.end() - 12):m.end()]}」 — 절 끝 쉼표 없이 「-고, -며, -자」로 이어 말하듯(2권 H05)")
                break
        m = H_TALK.search(h)
        if m:
            add(i, "헤드 입말", CONF, f"「{m.group(0).strip()}」 — 보고서체 표준어로(유사하며, 경색되어, 증가해, 수익을 창출해야, 2권 H06)")
        m = H_CAVEAT.search(h)
        if m:
            add(i, "헤드 단서", FIX, f"「{m.group(0)}」 — 단서는 각주로, 헤드는 그 장의 핵심 구조(2권 H10)")
        nums = head_numbers(h)
        if len(nums) >= 4:
            add(i, "헤드 숫자 많음", CONF, f"숫자 {len(nums)}개({', '.join(v + u for v, u in nums[:5])}) — 핵심 1~2개 + 뜻, 세부는 본문(2권 H04)")
        body = body_text({k: v for k, v in s.items() if k not in ("head", "eyebrow", "draw", "src", "ask", "leave", "why", "role", "place", "basis", "date")}).replace(",", "")
        miss = [v + u for v, u in nums if v.replace(",", "").lstrip("+−-") not in body]
        if miss and body.strip() and s.get("kind") not in ("statement",):   # 계획표(본문 없음)에서는 건너뜀
            add(i, "헤드 숫자 본문에 없음", CONF, f"{', '.join(miss[:4])} — 헤드의 숫자와 주장은 본문 그림에 보여야 함(2권 H11)")
        g = eb(s).get("group", "")
        new_group = prev_group is not None and g and g != prev_group
        if not first_body and (new_group or prev_role == "이어짐") and not receives(h):
            add(i, "받는 말 없음", CONF, "묶음 첫 장(또는 이어지는 장 다음 장) 헤드가 앞 묶음 결론을 받는 말로 시작하지 않음 — 받는 말 6종(2권 H12)")
        first_body = False
        prev_group = g or prev_group
        prev_role = s.get("role") or (s.get("brief") or {}).get("role", "")


# ───────── 계획 문(1권, 6권 C01) ─────────
LIST_SLIDE = re.compile(r"(오늘 볼|볼 순서|발표 순서|목차|순서로 살펴|차례로 살펴|다룰 내용|PART\s*\d)")
DATE_RX = re.compile(r"(?:(20\d\d)[.년]\s*)?(\d{1,2})[.월]\s*(\d{1,2})일?")
STOP = set("과 와 의 및 등 이 가 은 는 을 를 에 에서 으로 로 중 대 vs 비교 추이 구조 변화 이유 차이 관계 흐름 전망 기준 숫자 영향 비중 경로 장 한국 미국 중국".split())
TERM_RX = re.compile(r"(?<![A-Za-z0-9])([A-Z][A-Za-z0-9]*[A-Z0-9][A-Za-z0-9\-]*|\d{3,4}[a-z]{1,2})(?![A-Za-z0-9])")


def toks(t):
    out = set()
    for w in re.findall(r"[가-힣A-Za-z0-9]{2,}", t or ""):
        w = re.sub(r"(에서|으로|의|은|는|이|가|을|를|과|와|로|에)$", "", w) if len(w) > 2 else w
        if len(w) >= 2 and w not in STOP:
            out.add(w)
    return out


def date_of(s):
    d = s.get("date") or ""
    m = re.match(r"(20\d\d)\.(\d{1,2})(?:\.(\d{1,2}))?", d)
    if m:
        return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 1))
    return None


def head_has_date(h):
    return bool(re.search(r"\d{1,2}월\s*\d{1,2}일|\d{1,2}\.\d{1,2}|(19|20)\d\d년|\d{1,2}월", h))


def plan_checks(outline, add, glossary=None, has_sources=False):
    m = outline.get("meta", {}) or {}
    sl = outline.get("slides", [])
    body = [(i, s) for i, s in enumerate(sl, 1) if is_body(s)]
    groups = []
    for i, s in body:
        g = eb(s).get("group", "")
        if g and (not groups or groups[-1] != g):
            groups.append(g)
    chain = m.get("chain") or []
    cg = {c.get("group"): c for c in chain if isinstance(c, dict)}
    empty = [g for g in dict.fromkeys(groups) if not (cg.get(g, {}).get("ask") and cg.get(g, {}).get("answer"))]
    if not chain:
        add(0, "물음 사슬 빈칸", FIX, f"meta.chain 없음 — 묶음 {len(set(groups))}개마다 ask(이 묶음이 답할 물음)와 answer(한 줄 답)를 먼저 씀(1권 S01)")
    elif empty:
        add(0, "물음 사슬 빈칸", FIX, f"ask, answer 빈 묶음: {', '.join(empty[:6])}(1권 S01)")
    if has_sources and not m.get("srcmap"):
        add(0, "원글 지도 없음", CONF, "자료 폴더에 근거 글이 있는데 meta.srcmap 이 비어 있음 — 글마다 단계와 연결고리(1권 S02)")
    # 장마다
    seen_topic, seen_terms = {}, set()
    concept_terms = set()
    gl = set((glossary or {}).keys()) if isinstance(glossary, dict) else set()
    rolled = [s.get("role", "") for _, s in body]
    uses13 = any(r in ("이어짐", "개념") for r in rolled)
    prev = None
    for n, (i, s) in enumerate(body):
        h = head_of(s)
        e = eb(s)
        topic = e.get("topic", "")
        if LIST_SLIDE.search(h + " " + topic):
            add(i, "목록 장", FIX, "「오늘 볼 순서, 목차」 같은 목록 장 — 열기는 사건과 지금 숫자, 물음 사슬은 사건 띠로(1권 S04)")
        if uses13 and not s.get("why"):
            add(i, "있는 이유 빈칸", FIX, "why(덱에서 이 장이 하는 일) 한 줄 — 못 쓰면 합치거나 뺌(1권 S08)")
        d = date_of(s)
        if d and prev is not None and date_of(prev[1]) and d < date_of(prev[1]) and not head_has_date(h):
            add(i, "날짜 역순, 헤드에 날짜 없음", FIX, f"이 장 사건({s.get('date')})이 앞 장({prev[1].get('date')})보다 이름 — 헤드에 날짜를 밝힘(「앞서 11월 12일 …」, 1권 S05)")
        # 같은 핵심어 두 장(꼬리표 주제가 같거나 거의 같음)
        tk = toks(topic)
        for j, (ptk, pg) in seen_topic.items():
            if tk and ptk and len(tk & ptk) / max(1, len(tk | ptk)) >= 0.6:
                add(i, "같은 핵심어 두 장", CONF, f"{j}장과 꼬리표 주제가 거의 같음 — 내용이 겹치면 맡을 층을 나눔(1권 S09)")
                break
        seen_topic[i] = (tk, e.get("group", ""))
        # 개념 장 없는 큰 용어
        if s.get("role") in ("개념", "전제") or s.get("kind") == "term":
            concept_terms |= set(TERM_RX.findall(h + " " + topic))
        for t in TERM_RX.findall(h):
            if t in seen_terms or t in gl or t in concept_terms:
                continue
            seen_terms.add(t)
            if not re.search(re.escape(t) + r"\s*[(:=（]", h) and not re.search(re.escape(t) + r"[은는]\s", h[:h.find(t) + len(t) + 3] if t in h else ""):
                add(i, "개념 장 없는 큰 용어", CONF, f"「{t}」가 헤드에 처음 나오는데 용어 사전에 없고 앞에 개념, 전제 장이 없음 — 개념 장을 먼저 두거나 한 줄 풀이(1권 S07, 4권 B04)")
        # 남긴 물음과 받는 물음
        if prev is not None and prev[1].get("leave") and s.get("ask") and not (toks(prev[1]["leave"]) & toks(s["ask"])):
            add(i, "남긴 물음과 받는 물음 어긋남", CONF, f"앞 장 leave 「{prev[1]['leave'][:30]}」 ↔ 이 장 ask 「{s['ask'][:30]}」(1권 S23)")
        prev = (i, s)
    # 주제 끊김: 같은 묶음 안에서 꼬리표 주제의 핵심어가 다른 주제 둘 이상을 사이에 두고 다시 나옴
    for a in range(len(body)):
        ia, sa = body[a]
        ga = eb(sa).get("group", "")
        ta = toks(eb(sa).get("topic", "")) - toks(ga)   # 묶음 이름에 든 낱말(묶음 전체 주제)은 뺌
        for b in range(a + 2, min(len(body), a + 8)):
            ib, sb = body[b]
            if eb(sb).get("group", "") != ga:
                break
            common = ta & toks(eb(sb).get("topic", ""))
            mid = [toks(eb(x).get("topic", "")) for _, x in body[a + 1:b]]
            if common and all(not (common & t) for t in mid):
                add(ib, "주제 끊김", CONF, f"{ia}장 주제 「{'·'.join(sorted(common))}」가 다른 주제 {b - a - 1}장을 사이에 두고 다시 나옴 — 같은 주제는 붙임(1권 S06)".replace("·", ", "))
                break
    # 이어지는 장
    if uses13:
        last = {}
        for i, s in body:
            last[eb(s).get("group", "")] = (i, s)
        for g in groups[:-1]:
            i, s = last.get(g, (0, {}))
            if s and s.get("role") != "이어짐":
                add(i, "이어지는 장 없음", CONF, f"묶음 「{g}」 끝 장이 이어지는 장(role 이어짐)이 아님 — 확인된 것 → 남은 문제 → 다음 물음(1권 S11)")
    elif body:
        add(0, "역할 이름", CONF, "role 에 13판 역할(개념, 이어짐)이 없음 — 1권 「네 층과 계획 파일」의 역할 이름으로")
    # 열기 장과 닫기 장(1권 S04, S15): 묶음마다 열기 한 장, 덱 끝은 닫기 한 장(xclose 나 토의)
    if uses13:
        for g in dict.fromkeys(groups):
            gs = [(i, s) for i, s in body if eb(s).get("group", "") == g]
            if gs and not any(s.get("role") == "열기" or s.get("kind") == "xopen" for _, s in gs):
                add(gs[0][0], "열기 장 없음", CONF, f"묶음 「{g}」에 열기 장(role 열기, kind xopen)이 없음 — 사건 한 줄과 다음 물음으로 묶음을 염(1권 S04)")
        tail = [(i, s) for i, s in enumerate(sl, 1) if not s.get("appendix") and s.get("kind") != "end"]
        if tail and not (tail[-1][1].get("role") in ("닫기", "토의") or tail[-1][1].get("kind") in ("xclose", "discuss")):
            add(tail[-1][0], "닫기 장 없음", CONF, "덱 끝이 닫기 장(role 닫기, kind xclose)이나 토의 장이 아님 — 판단과 조건 붙은 전망으로 닫음(1권 S15)")
    head_checks(outline, add, glossary)


# ───────── 스토리보드 HTML ─────────
def board_html(outline, issues, title="", pic=None):
    m = outline.get("meta", {}) or {}
    sl = outline.get("slides", [])
    by = {}
    for x in issues:
        by.setdefault(x["slide"], []).append(x)
    chain = {c.get("group"): c for c in (m.get("chain") or []) if isinstance(c, dict)}
    E = html.escape
    css = """:root{color-scheme:light;--g:#00744F;--d:#005136;--w:#B4461E;--t:#1d2421;--m:#5d6a64;--l:#e6ece9;--bg:#fff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--t);font:15px/1.55 Pretendard,'Malgun Gothic',sans-serif}
header{padding:20px 24px 8px}h1{margin:0;font-size:22px}header p{margin:4px 0 0;color:var(--m)}
.sum{display:flex;gap:10px;flex-wrap:wrap;padding:6px 24px 14px}.sum b{background:var(--l);border-radius:20px;padding:4px 12px;font-size:13px}.sum b.f{background:#f6e3db;color:var(--w)}
.chain{display:flex;gap:8px;overflow-x:auto;padding:0 24px 14px}.q{min-width:190px;border:1.5px solid var(--g);border-radius:10px;padding:8px 10px;background:#f2f8f5}.q i{display:block;font-style:normal;font-size:12px;color:var(--g);font-weight:700}.q span{display:block;font-size:13px}.q em{display:block;font-style:normal;font-size:12.5px;color:var(--m);margin-top:3px}
.grp{margin:0 24px 18px;border-top:2px solid var(--g)}.grp h2{font-size:16px;margin:10px 0 6px;color:var(--d)}
.s{display:grid;grid-template-columns:44px 86px 1fr;gap:10px;padding:9px 0;border-bottom:1px solid var(--l)}.n{font-weight:700;color:var(--m)}
.r{font-size:12px;font-weight:700;border-radius:12px;padding:2px 8px;background:var(--l);justify-self:start;height:fit-content}.r.이어짐{background:var(--g);color:#fff}.r.개념,.r.전제{background:#dcefe6;color:var(--d)}
.h{font-size:16px;font-weight:600}.a{font-size:12.5px;color:var(--m);margin-top:3px}.a b{color:var(--g);font-weight:700}
.iss{margin-top:4px;font-size:12.5px}.iss span{display:inline-block;margin:2px 6px 0 0;padding:1px 8px;border-radius:10px;background:#eef1ef}.iss span.f{background:#f6e3db;color:var(--w);font-weight:700}
.dt{font-size:12px;color:var(--m)}.pk{display:flex;gap:12px;flex-wrap:wrap;margin-top:8px}.pk figure{margin:0;width:260px;font-size:12.5px;color:var(--m)}.pk img{width:260px;height:auto;display:block;border:1px solid var(--l);border-radius:6px}.pk .on img{outline:3px solid var(--g)}.pk b{color:var(--t)}@media(max-width:640px){.s{grid-template-columns:34px 1fr}.r{grid-column:2}.s>div:last-child{grid-column:1/3}}"""
    fixn = sum(1 for x in issues if x["sev"] == FIX)
    out = [f"<!doctype html><html lang=ko><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>스토리보드 {E(title)}</title><style>{css}</style><body>",
           f"<header><h1>스토리보드: {E(title or m.get('title', ''))}</h1><p>헤드만 차례로 읽는 판. 장마다 역할, 받는 물음, 남기는 물음, 그림 후보. 이 흐름이 맞으면 장을 만듦.</p></header>",
           f"<div class=sum><b class={'f' if fixn else ''}>고칠 것 {fixn}</b><b>확인할 것 {len(issues) - fixn}</b><b>본문 {sum(1 for s in sl if is_body(s))}장</b></div>"]
    if by.get(0):
        out.append("<div class=sum>" + "".join(f"<b class={'f' if x['sev'] == FIX else ''}>{E(x['item'])}: {E(x['msg'])}</b>" for x in by[0]) + "</div>")
    if chain:
        out.append("<div class=chain>" + "".join(f"<div class=q><i>{E(str(g or ''))}</i><span>{E(str(c.get('ask') or ''))}</span><em>→ {E(str(c.get('answer') or ''))}</em></div>" for g, c in chain.items()) + "</div>")
    cur = None
    for i, s in enumerate(sl, 1):
        if not is_body(s):
            continue
        g = eb(s).get("group", "")
        if g != cur:
            if cur is not None:
                out.append("</section>")
            out.append(f"<section class=grp><h2>{E(g)}</h2>")
            cur = g
        role = s.get("role", "")
        asks = ""
        if s.get("ask"):
            asks += f"<div class=a><b>받음</b> {E(s['ask'])}</div>"
        if s.get("leave"):
            asks += f"<div class=a><b>남김</b> {E(s['leave'])}</div>"
        if s.get("why"):
            asks += f"<div class=a><b>있는 이유</b> {E(s['why'])}</div>"
        shots = "".join(f"<figure class='{'on' if n == 0 else ''}'>" + (f"<img src='pics/{E(pic[x['mock']])}' alt='{E(x['mock'])} 견본' width=1280 height=720 loading=lazy>" if x.get("mock") in (pic or {}) else "")
                        + f"<figcaption><b>{'추천' if n == 0 else '다른 안'} {E(str(x.get('mock', '')))}</b> {E(x.get('why') or '')}{('<br>단위: ' + E(x['unit'])) if x.get('unit') else ''}</figcaption></figure>" for n, x in enumerate(y for y in s.get("pics") or [] if isinstance(y, dict)))
        if s.get("st"):
            asks += f"<div class=a><b>사실</b> {E({'확인': '원 출처 확인', '보도': '보도 확인', '계산': '직접 계산', '블로그': '블로그만 확인'}.get(s['st'], s['st']))}</div>"
        if shots:
            asks += f"<div class=pk>{shots}</div>"
        grp = {}
        for x in by.get(i, []):
            grp.setdefault((x["sev"], x["item"]), []).append(x["msg"])
        iss = "".join(f"<span class={'f' if sv == FIX else ''} title='{E(' / '.join(ms))}'>{E(it)}{(' ' + str(len(ms))) if len(ms) > 1 else ''}</span>" for (sv, it), ms in grp.items())
        out.append(f"<div class=s><div class=n>{i}</div><div class='r {E(role)}'>{E(role or '역할 없음')}</div><div><div class=h>{E(head_of(s))}</div>"
                   f"<div class=dt>{E(eb(s).get('topic', ''))}{(' | ' + E(s['date'])) if s.get('date') else ''}</div>{asks}{('<div class=iss>' + iss + '</div>') if iss else ''}</div></div>")
    if cur is not None:
        out.append("</section>")
    return "\n".join(out) + "</body></html>"


# ───────── 설계 문(3권, 4권) ─────────
def dict_rel(lib):
    """rules/3_design.md 관계 → 도식 사전 표에서 R번호 → 백틱 블록, kind 이름"""
    p = Path(lib) / "rules" / "3_design.md"
    out = {}
    if not p.exists():
        return out
    for ln in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| (R\d\d) \| ([^|]+) \| ([^|]+) \|", ln)
        if m:
            out[m.group(1)] = {"name": m.group(2).strip(), "kinds": set(re.findall(r"`([a-z]+)`", m.group(3)))}
    return out


# 풀이 없이 써도 되는 약어와 회사, 기관 이름(「이게 뭐야」 점검에서 뺌)
KNOWN = set("CEO CFO COO CTO CPU API MOU IPO ETF GDP CPI PPI PER PBR ROE PC TV OS USB IT AI EU UN US UK FOMC ECB BOJ IMF OECD OPEC WTO "
            "AMD AWS IBM TSMC SMIC ASML ARM AMAT BYD CATL SK LG KB NH JP UBS MS GE BMW NVIDIA KOSPI KOSDAQ S&P".split())
CHART_B = {"bars", "line", "dist", "pict", "hexmap", "section"}
BASIS = re.compile(r"(대비|보다|중|기준|=|전년|전 분기|전월|전기|이전|당시|평균|대 |→|만에|과거|1년 전|직전|목표|기존|새 |사이|차이|의 (?:약 )?\d)")
TIMES = re.compile(r"((19|20)\d\d|\d{1,2}\.\d{1,2}|\d{1,2}월|\d분기|\dQ|\d{2}년|기준|전망|현재|최근|지금|작년|올해|전년|당시|이후|이전|분기)")
WHO = re.compile(r"(?<![\d.])(\d|두|세|네|다섯)\s*(사|대 기업|대 은행|곳|개사|개국|개 회사|회사)(?![가-힣])")
MULT = re.compile(r"(\d[\d.,]*)\s*(배|%p)")


def design_checks(deck, lib, add, glossary=None):
    rel_dict = dict_rel(lib)
    gl = set((glossary or {}).keys()) if isinstance(glossary, dict) else set()
    sl = deck.get("slides", [])
    nocard = []
    seen_terms = set()
    appx_text = " ".join(body_text(s) for s in sl if s.get("appendix"))
    deck_text = " ".join(body_text(s) for s in sl)
    explained = {t for t in set(TERM_RX.findall(deck_text)) if re.search(re.escape(t) + r"\s*(\(|:|=|（|은 |는 |란 |이란 )", deck_text) or t in appx_text}
    cont_rel = {}
    for i, s in enumerate(sl, 1):
        k = s.get("kind")
        bl = s.get("blocks") or []
        types = [b.get("type", "") for b in bl]
        card = s.get("brief") or {}
        txt = body_text(s)
        if is_body(s) and k == "blocks" and not (card.get("msg") and card.get("rel")):
            nocard.append(i)
        # 관계와 도식
        rid = (re.match(r"R\d\d", str(card.get("rel", ""))) or [None])[0]
        if rid and rid in rel_dict:
            want = rel_dict[rid]["kinds"]
            have = set(types) | {k}
            if want and not (want & have):
                add(i, "관계와 도식 안 맞음", CONF, f"{rid} {rel_dict[rid]['name']} 은 사전에서 {', '.join(sorted(want))} 로 그림 — 지금 {', '.join(sorted(have))}(3권 사전)")
        elif card.get("rel") and rel_dict and not rid:
            add(i, "관계와 도식 안 맞음", CONF, f"brief.rel 「{card['rel']}」 가 사전 번호(R01~)로 시작하지 않음")
        if (card.get("role") == "이어짐" or s.get("role") == "이어짐") and rid:
            if rid in cont_rel:
                add(i, "이어지는 장 같은 도식", CONF, f"{cont_rel[rid]}장 이어지는 장과 같은 관계 {rid} — 장마다 맞는 도식(1권 S11)")
            cont_rel.setdefault(rid, i)
        # 결론 없는 비교, Implication 항목
        if ("versus" in types or k in ("compare", "axis")) and "impl" not in types and not s.get("appendix"):
            add(i, "결론 없는 비교", CONF, "대결 판, 비교 장에 Implication 이 없음 — 비교의 결론을 씀(「그래서?」, 3권 D13)")
        for b in bl:
            if b.get("type") == "impl" and len(b.get("items") or []) == 1:
                add(i, "Implication 항목 1개", CONF, "시사점은 2~3개, 하나뿐이면 더 찾거나 두지 않음(3권 D13)")
        # 영역 판 없음
        main_b = [b for b in bl if b.get("type") not in ("impl", "note")]
        if k == "blocks" and len(main_b) >= 2 and not any(b.get("area") for b in bl) and is_body(s):
            add(i, "영역 판 없음", CONF, f"블록 {len(main_b)}개인데 영역 판(area)이 없음 — 내용이 다른 덩어리는 판으로 나눔(3권 D08)")
        # 좌우 다른 차트
        lay = str(s.get("layout") or "")
        if lay.startswith("L") and len(main_b) == 2:
            t2 = [b.get("type") for b in main_b]
            if all(t in CHART_B for t in t2) and t2[0] != t2[1]:
                add(i, "좌우 다른 차트", CONF, f"좌우에 {t2[0]} 와 {t2[1]} — 청자는 좌우를 비교로 읽음, 「이유」 「그래서」 화살로 잇거나 한 그림으로(3권 D05)")
        # 빈 값 차트, 빗금 막대
        for b in bl + ([s.get("chart")] if isinstance(s.get("chart"), dict) else []):
            if not isinstance(b, dict):
                continue
            for se in b.get("series") or []:
                v = se.get("v") or se.get("values") or []
                if isinstance(v, list) and len(v) >= 3 and any(x is None for x in v[1:-1]):
                    add(i, "빈 값 차트", CONF, f"계열 「{se.get('name', '')}」 가운데 빈 값 — 값이 듬성하면 막대, 점, 표(3권 D07)")
                    break
            for it in b.get("items") or []:
                if isinstance(it, dict) and str(it.get("style", "")) in ("dash", "hatch", "dashed"):
                    add(i, "빗금 막대", FIX, "빗금, 점선 막대 금지 — 계획, 전망, 미상은 같은 막대 + 글(5권 V08)")
                    break
        if k in ("pyramid", "quadrant") and len(re.findall(r"(19|20)\d\d", txt)) >= 2:
            add(i, "쓰지 않는 도식", CONF, f"{k} 에 날짜 차례 — 시간 축, 두 줄 시간 축으로(3권 쓰지 않는 도식)")
        if not is_body(s) and k != "blocks":
            continue
        # 되물음(4권) — 칸 글마다
        vt = vis_texts(s)
        slide_basis = bool(BASIS.search(txt))
        sj = json.dumps(s, ensure_ascii=False)
        lists = max([len(re.split(r",\s+|(?<!\d),(?!\d)|와 |과 ", t)) for _, t in vt] + [0])
        said_who = set()
        hd = head_of(s)
        for m in WHO.finditer(hd):   # 헤드의 「4사, 5대」는 헤드 안에서 이름을 밝혀야 함(사용자는 헤드를 먼저 읽음: 「4사가 누구냐고」)
            n = {"두": 2, "세": 3, "네": 4, "다섯": 5}.get(m.group(1)) or int(m.group(1))
            if not re.search(re.escape(m.group(0)) + r"\s*[(:（]", hd) and len(re.split(r",\s+|(?<!\d),(?!\d)|와 |과 ", hd)) < n:
                add(i, "되물음 누구", CONF, f"헤드 「{m.group(0)}」 — 헤드 안에서 누구인지 밝힘(괄호나 이름 나열, 4권 B02)")
                said_who.add(m.group(0))
                break
        for key, t in vt:
            t2 = re.sub(r"%\s*\(\s*[+−-]?\d[\d.,]*\s*%p\s*\)", "%", t)   # 「72.5%(+13.5%p)」 = 그 값의 변화
            t2 = re.sub(r"\d[\d.,]*\s*%\s*,?\s*[+−-]\d[\d.,]*\s*%p", "%", t2)
            for m in MULT.finditer(t2):
                if BASIS.search(t2):
                    break
                other = [x for x in re.findall(r"\d[\d.,]*\s*(?:조|억|만|원|달러|%(?!p))", t2)]
                if other or (len(t2) > 12 and not slide_basis) or (len(t2) <= 12 and not slide_basis):
                    add(i, "되물음 뭐의", CONF, f"「{t2.strip()[:40]}」 — 무엇의 몇 배, 무엇 대비 %p 인지 기준을 붙임(4권 B01)")
                    break
            m = WHO.search(t)
            if m and m.group(0) not in said_who:
                n = {"두": 2, "세": 3, "네": 4, "다섯": 5}.get(m.group(1)) or int(m.group(1))
                named = re.search(re.escape(m.group(0)) + r"\s*[(:（]", t) or "logo:" in sj or "flag:" in sj or lists >= n
                said_who.add(m.group(0))
                if not named:
                    add(i, "되물음 누구", CONF, f"「{m.group(0)}」 — 누구인지 이름이나 로고, 국기를 장 안에(4권 B02)")
        alltxt = txt + " " + json.dumps(s.get("eyebrow", ""), ensure_ascii=False) + " " + json.dumps(s.get("foot", ""), ensure_ascii=False)
        if is_body(s) and re.search(r"\d[\d,.]*\s*(%|조|억|달러|원|배)", txt) and not TIMES.search(alltxt):
            add(i, "되물음 언제", CONF, "숫자가 있는데 연도, 달, 분기, 기준일 표지가 장 어디에도 없음(4권 B03)")
        for t in TERM_RX.findall(txt):
            skip = (t in seen_terms or t in gl or len(t) < 3 or re.fullmatch(r"[0-9A-F]{6}", t) or re.fullmatch(r"\d+(nm|GB|TB|mm|kW|MW|GW|bp)", t) or re.fullmatch(r"R\d\d|A\d{1,2}", t)
                    or (re.search(r"[a-z]", t) and not re.search(r"\d", t)))   # 회사, 기관 이름(TrendForce)과 색 값, 단위는 뺌
            seen_terms.add(t)
            if skip or t in explained or re.sub(r"\d+[A-Z]?$", "", t) in explained or t in KNOWN:
                continue
            if re.fullmatch(r"[A-Z]{2,5}", t) and t in ("GDP", "AI", "IT", "CEO", "IPO", "ETF", "USD", "KRW", "ECOM", "OECD", "IMF", "OPEC", "EU", "US"):
                continue
            add(i, "되물음 이게 뭐야", CONF, f"「{t}」 가 처음 나오는데 풀이(괄호, 「:」, 「=」)나 부록 고리가 없음 — 한 줄 풀이(무엇 + 왜 중요) 또는 빼기(4권 B04)")
            break
    # 13판 새 점검(45행 중 글로만 있던 규칙): 꼬리표 단위, 국기 섞임, 노란 강조
    for i, s in enumerate(sl, 1):
        bs = str(eb(s).get("basis", ""))
        if re.search(r"단위\s*[:：]", bs):
            add(i, "꼬리표 단위", FIX, f"꼬리표 basis 「{bs[:30]}」에 단위를 몰아 씀 — 단위는 값 옆, 장 공통 단위만 각주 첫 줄(4권 B07)")
        sj = json.dumps(s, ensure_ascii=False)
        if "flag:" in sj:
            bare = []
            def walk(o):
                if isinstance(o, dict):
                    t = " ".join(str(o.get(k, "")) for k in ("t", "name", "label", "k") if isinstance(o.get(k), str))
                    if t and not any(str(o.get(k, "")).startswith("flag:") for k in ("icon", "fig", "flag")) and re.search(r"(^|[\s(])(美|中|日|韓|獨|英|佛|미국|중국|일본|독일|네덜란드|대만|한국|유럽)(?=[\s,)]|$)", t) and len(t) <= 14:
                        bare.append(t)
                    for v in o.values():
                        walk(v)
                elif isinstance(o, list):
                    for v in o:
                        walk(v)
            walk(s.get("blocks") or [])
            if bare:
                add(i, "국기 섞임", CONF, f"국기를 쓴 장인데 나라를 글자로만 쓴 칸: {', '.join(bare[:3])} — 한 그림 안 나라 표시는 모두 국기(3권 D03)")
        for hx in (set(re.findall(r"#([0-9A-Fa-f]{6})", sj)) if s.get("kind") != "fullmap" else ()):   # 전면 지도의 금색 점 = 외국계 공장 뜻(12판)
            r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
            if r > 200 and g > 170 and b < 130 and r - b > 110:
                add(i, "노란 강조", CONF, f"#{hx} — 노란 강조 금지, 같은 녹색 계열로 한 곳만(5권 V02)")
                break
    if nocard:
        add(0, "장 설계 카드 없음", CONF, f"blocks 본문 장 {len(nocard)}개에 brief.msg, brief.rel 없음({', '.join(map(str, nocard[:12]))}{' …' if len(nocard) > 12 else ''}) — 메시지 → 관계 → 도식을 먼저(3권)")


# ───────── 글 규칙 보탬(4권) ─────────
SRC_WORD = re.compile(r"(원글|메르 블로그|글쓴이|필자|토스페이스)")
SLIDE_NO = re.compile(r"(\(\d{1,3}장\)|근거\s*\d{1,3}(, ?\d{1,3})*장|\d{1,3}장\s*(참고|참조))")   # 「웨이퍼 100장을」 같은 세는 말은 안 걸림


def text_rules(deck, add):
    for i, s in enumerate(deck.get("slides", []), 1):
        txt = body_text(s) + " " + " ".join(plain(x if isinstance(x, str) else (x or {}).get("t", "")) for x in ((s.get("foot") or {}).get("notes") or [])) + " " + plain((s.get("foot") or {}).get("source", ""))
        m = SRC_WORD.search(txt)
        if m:
            add(i, "원글 말", FIX, f"「{m.group(0)}」 — 출처는 원 출처만(보도, 공시, 기관), 「원글 값」은 값의 성격으로(4권 B09)")
        m = SLIDE_NO.search(body_text(s))
        if m:
            add(i, "장 번호 글", FIX, f"「{m.group(0)}」 — 장 번호를 글에 쓰지 않음(4권 B16)")


def term_rules(deck, add, same):
    """같은 말 묶음(terms/glossary.json same): 대표 낱말이 아닌 말이 보이는 글에 있으면 확인할 것(4권 B13)"""
    for i, s in enumerate(deck.get("slides", []), 1):
        txt = body_text(s)
        for grp in same or []:
            for w in grp[1:]:
                if re.search(r"(?<![가-힣A-Za-z])" + re.escape(w) + r"(?![가-힣A-Za-z])", txt):
                    add(i, "같은 말 묶음", CONF, f"「{w}」 → 대표 낱말 「{grp[0]}」(4권 B13, terms/glossary.json)")

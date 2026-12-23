# 가운뎃점(·)을 규칙대로 바꾼다: 나열은 쉼표, 칸 구분은 빗금 (공통 문서 규칙).
# 목업 만들기 도구가 쓰는 공용 모듈. 글 안의 점만 다루고 소수점, 코드, 파일 이름은 건드리지 않는다.
import re

DOT = "·"
_COUNTRY = set("한미일독중영프")
_ID = re.compile(r"^[A-Z][A-Z0-9_]{1,}$")


def _tok(s, left):
    parts = s.split()
    t = (parts[-1] if left else parts[0]) if parts else ""
    pieces = [x for x in re.split(r"[()\[\]「」\"',:;*]", t) if x]
    if not pieces:
        return ""
    return pieces[-1] if left else pieces[0]


def _kind(t):
    if "%" in t:
        return "pct"
    if re.search(r"\d{4}\.\d{2}", t):
        return "date"
    if re.match(r"^\d+년", t) or re.match(r"^\d{4}$", t):
        return "year"
    if _ID.match(t):
        return "id"
    if re.search(r"\d", t) or "{" in t or "\x00" in t:
        return "num"
    return "word"


def _depth(s, pos):
    return s[:pos].count("(") - s[:pos].count(")")


def nodot_text(s, first_slash=False):
    """문자열 안의 가운뎃점을 바꾼다. first_slash=True 면 괄호 밖 첫 점은 빗금(이름 / 설명, 값 / 단위 구분)."""
    if DOT not in s:
        return s
    out, last, used = [], 0, False
    for m in re.finditer(r"\s*" + DOT + r"\s*", s):
        a, b = m.start(), m.end()
        left, right = s[:a], s[b:]
        spaced = (b - a) > 1
        if not spaced:
            lc, rc = left[-1:], right[:1]
            if lc in _COUNTRY and rc in _COUNTRY:
                rep = ""
            else:
                rep = ", "
        elif len(_tok(left, True)) == 1 and _tok(left, True) in _COUNTRY and len(_tok(right, False)) == 1 and _tok(right, False)[:1] in _COUNTRY:
            rep = ""  # 「한 · 미」 같은 나라 한 글자 짝은 「한미」로 붙임
        else:
            if first_slash and not used and _depth(s, a) == 0:
                rep = " / "
                used = True
            else:
                lt, rt = _tok(left, True), _tok(right, False)
                kl, kr = _kind(lt), _kind(rt)
                vals = ("pct", "date", "num", "year")
                # 칸 구분(값 / 날짜, 값 / 단위, 값 / 예시 값)만 빗금, 나머지 나열은 쉼표
                if right.startswith("예시 값") or (kl in vals and kr in vals and kl != kr and len(s) <= 24) or rt in ("%", "%p"):
                    rep = " / "
                else:
                    rep = ", "
        out.append(s[last:a])
        out.append(rep)
        last = b
    out.append(s[last:])
    return "".join(out)


_SLASH_KEYS = {"variant"}


def nodot_obj(o, key=None):
    """JSON 값 전체를 훑어 글 안의 가운뎃점을 바꾼다(variant, basis 는 첫 점을 빗금으로)."""
    if isinstance(o, str):
        if key == "head":  # 헤드는 한 색 한 굵기: `**` 지움
            o = o.replace("**", "")
        return nodot_text(o, first_slash=key in _SLASH_KEYS)
    if isinstance(o, dict):
        return {nodot_text(k): nodot_obj(v, k) for k, v in o.items()}
    if isinstance(o, list):
        return [nodot_obj(v, key) for v in o]
    return o


_STR = re.compile(r'"(?:[^"\\]|\\.)*"')


def nodot_json_text(raw):
    """JSON 파일 글자를 그대로 두고(줄 모양 유지) 글 값 안의 가운뎃점만 바꾼다."""
    import json
    out, last, key = [], 0, None
    for m in _STR.finditer(raw):
        s = m.group(0)
        rest = raw[m.end():m.end() + 3].lstrip()
        iskey = rest.startswith(":")
        if iskey:
            key = json.loads(s)
        if DOT not in s and not (key == "head" and "**" in s and not iskey):
            continue
        v = json.loads(s)
        n = nodot_text(v) if iskey else nodot_obj(v, key)
        if n != v:
            out.append(raw[last:m.start()])
            out.append(json.dumps(n, ensure_ascii=False))
            last = m.end()
    out.append(raw[last:])
    return "".join(out)


def fix_outputs(root, fam):
    """계열 생성기가 만든 파일(library/mockups/v4/<계열>.json, style/demo4_r*_<계열>.json)을 한 번 더 훑어
    되살아난 가운뎃점과 헤드 굵게(`**`)를 바꾼다. 생성기 맨 끝에서 부른다."""
    from pathlib import Path
    root = Path(root)
    files = [root / "library" / "mockups" / "v4" / f"{fam}.json"] + sorted((root / "style").glob(f"demo4_r*_{fam}.json"))
    n = 0
    for f in files:
        if not f.exists():
            continue
        raw = f.read_text(encoding="utf-8")
        new = nodot_json_text(raw)
        if new != raw:
            f.write_text(new, encoding="utf-8")
            n += 1
    return n

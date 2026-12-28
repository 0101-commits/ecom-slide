# 화면 점검 「어두운 바탕 위 로고」 시험 — python -X utf8 tests/test_check_logo.py
# 회사 로고(logo:이름 → ECOM.coLogo)만 재고, 토스페이스 그림 문자(tf:)와 라인 아이콘은 재지 않는지 본다.
# 로고 그림이 svg 든 png 든 같이 잰다(png 로고를 놓치던 것). nodes 의 흰 받침 위 로고는 걸리지 않는다.
# 브라우저(크롬 · 엣지)가 있어야 돈다. 없으면 실패로 끝낸다(건너뛰고 통과로 세지 않음).
import base64, json, struct, sys, tempfile, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skill" / "ecom-slide" / "scripts"))
import ecs  # noqa: E402


def png_dark():
    """2×2 짙은 회색 png(시험용 로고 그림). 저장소 파일에 그림 글자를 넣지 않으려고 돌릴 때 만든다"""
    def chunk(t, b):
        return struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + b"\x22\x22\x22" * 2 for _ in range(2))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


svg = "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10'><rect width='10' height='10' fill='#222'/></svg>"
LOGO = {"co": {"TestLogoSvg": "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode(),
               "TestLogoPng": "data:image/" + "png;base64," + base64.b64encode(png_dark()).decode(),
               "TestLogoLight": "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode(),
               "TestLogoPlate": "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()}}


def sl(head, blocks):
    return {"kind": "blocks", "eyebrow": {"group": "시험", "topic": "로고 점검", "basis": "시험"}, "head": head, "layout": "full",
            "blocks": blocks, "foot": {"source": "시험 덱", "notes": []}}


deck = {"schema": 3, "meta": {"session": "LOGO", "title": "로고 점검 시험", "date": "2026.12.12", "pack": "general"}, "slides": [
    sl("진한 칸 위 그림 문자는 로고가 아니어서 점검에 걸리지 않고 진한 칸 위 회사 로고는 svg 와 png 모두 걸림",
       [{"type": "tiles", "grid": [4, 1], "items": [
           {"c": 0, "r": 0, "icon": "tf:u26A0", "k": "그림 문자", "t": "진한 칸 그림 문자", "tone": "strong"},
           {"c": 1, "r": 0, "icon": "logo:TestLogoSvg", "k": "로고", "t": "진한 칸 svg 로고", "tone": "strong"},
           {"c": 2, "r": 0, "icon": "logo:TestLogoPng", "k": "로고", "t": "진한 칸 png 로고", "tone": "strong"},
           {"c": 3, "r": 0, "icon": "logo:TestLogoLight", "k": "로고", "t": "밝은 칸 로고"}]}]),
    sl("nodes 진한 칸의 회사 로고는 엔진이 흰 받침을 깔아 점검에 걸리지 않고 같은 칸의 그림 문자도 걸리지 않음",
       [{"type": "nodes", "cols": 2, "rows": 1, "nodes": [
           {"id": "a", "c": 0, "r": 0, "t": "받침 있는 로고", "icon": "logo:TestLogoPlate", "tone": "strong"},
           {"id": "b", "c": 1, "r": 0, "t": "그림 문자", "icon": "tf:u1F48A", "tone": "strong"}]}]),
]}

ok = True


def check(cond, label):
    global ok
    print(("  통과 " if cond else "  실패 ") + label)
    ok &= bool(cond)


br = ecs.browser()
if not br:
    sys.exit("  실패 브라우저(크롬 · 엣지)가 없어 화면 점검 시험을 못 돌림 — CHROME_PATH 로 알려 주세요")
with tempfile.TemporaryDirectory() as td:
    page = Path(td) / "logo_check.html"
    head = "<script>window.ECOM_LOGO=" + json.dumps(LOGO) + ";</script>\n"
    page.write_text(ecs.page_html(deck, ROOT, nofont=True, extra_head=head, brand=False), encoding="utf-8")
    sc = ecs.screen_check(br, page)
check(sc is not None, "화면 점검 결과가 나옴")
sc = sc or {"slides": []}
s1 = next((s for s in sc["slides"] if s.get("i") == 1), {})
s2 = next((s for s in sc["slides"] if s.get("i") == 2), {})
lg1, lg2 = s1.get("logoLow") or [], s2.get("logoLow") or []
print("  1장 어두운 바탕 위 로고 :", lg1, "· 2장 :", lg2)
check("TestLogoSvg" in lg1, "진한 칸 위 svg 회사 로고 → 걸림")
check("TestLogoPng" in lg1, "진한 칸 위 png 회사 로고 → 걸림(예전엔 svg 만 봐서 놓침)")
check("TestLogoLight" not in lg1, "밝은 칸 위 회사 로고 → 안 걸림")
check(len(lg1) == 2, "그림 문자(tf:)는 로고로 세지 않음 — 1장은 로고 두 개만")
check(not lg2, "nodes 흰 받침 위 로고와 그림 문자 → 안 걸림")
print("시험 :", "모두 통과" if ok else "실패 있음")
sys.exit(0 if ok else 1)

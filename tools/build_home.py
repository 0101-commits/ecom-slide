# 첫 화면(index.html)에서 넘겨 보는 열두 장 — library/mockups/mockups.json → gallery/home.html
# 실행: python -X utf8 tools/build_home.py   (장을 바꾸려면 PICK 의 번호와 index.html 의 이름을 함께 고친다)
import base64, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skill" / "ecom-slide" / "scripts"))
import ecs  # noqa: E402

PICK = ["C01", "V179", "N162", "N054", "N141", "N079", "V409", "M184", "V310", "N004", "N108", "N037"]
M = json.loads((ROOT / "library" / "mockups" / "mockups.json").read_text(encoding="utf-8"))
by_id = {m["id"]: m for m in M["mockups"]}
slides, facts = [], {}
for key in PICK:
    slide = json.loads(json.dumps(by_id[key]["slide"]))
    slide.pop("appendix", None)
    slide.pop("links", None)
    slides.append(slide)
    facts.update(by_id[key].get("facts", {}))
deck = {"schema": 3, "meta": {"session": "HOME", "title": "ecom-slide 열두 장", "date": M["got"][:10], "cover": "A", "combo": "A"}, "facts": facts, "slides": slides}
html = ecs.page_html(deck, ROOT, title="ecom-slide 열두 장", brand=False, model_link="../library/models")
# 글꼴은 파일로 따로 둔다. 글자로 바꿔 넣으면 24만 자가 되고, 그 안의 우연한 세 글자가 공개 검사의 이름 대조에 걸린다
FONT = re.compile(r"url\(data:font/woff2;base64,([A-Za-z0-9+/=]+)\)")
fonts = FONT.findall(html)
assert len(fonts) == 1, f"글꼴이 {len(fonts)}개"
(ROOT / "style" / "fonts" / "home.woff2").write_bytes(base64.b64decode(fonts[0]))
html = FONT.sub("url(../style/fonts/home.woff2)", html)
out = ROOT / "gallery" / "home.html"
out.write_text(html, encoding="utf-8", newline="\n")
print(out, round(out.stat().st_size / 1024), "KB", len(slides), "장")

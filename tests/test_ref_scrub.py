# 정리본 · 배포 파일 검사 시험 — python3 -X utf8 tests/test_ref_scrub.py  (python-pptx 필요, 이름은 모두 가짜)
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import warnings
import zipfile
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.util import Inches

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import ref_build as rb  # noqa: E402

fails = []
WHO, ENG = "가짜이름", "ZZCLIENT"   # 한글은 어디에 남아도 걸리므로, 칸마다의 규칙은 영문으로도 봄
KEY = "test-" * 5
MS = "http://schemas.microsoft.com/office/"
DOC = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
MATH = "http://schemas.openxmlformats.org/officeDocument/2006/math"
CHART_EX = ("ppt/charts/chartEx1.xml", "ppt/charts/other1.xml")


def ok(name, cond):
    print("  통과" if cond else "  실패", name)
    if not cond:
        fails.append(name)


def pack(pkg):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in pkg.items():
            z.writestr(n, d)
    return b.getvalue()


def add(pkg, owner, part, typ, xml):
    """owner 에 이어진 부품 하나를 넣음"""
    rn = rb.rels_of(owner) if owner else "_rels/.rels"
    rel = etree.fromstring(pkg.get(rn) or b'<Relationships xmlns="%s"/>' % rb.NS["pr"].encode())
    etree.SubElement(rel, "{%s}Relationship" % rb.NS["pr"], Id="rIdX%d" % len(pkg), Type=typ, Target="/" + part)
    pkg[rn] = etree.tostring(rel)
    ct = etree.fromstring(pkg["[Content_Types].xml"])
    etree.SubElement(ct, ct.tag.replace("Types", "Override"), PartName="/" + part, ContentType="application/xml")
    pkg["[Content_Types].xml"] = etree.tostring(ct)
    pkg[part] = xml.encode("utf-8")


def put(pkg, part, old, new):
    """부품 안 마지막 old 자리를 new 로"""
    head, tail = pkg[part].decode("utf-8").rsplit(old, 1)
    pkg[part] = (head + new + tail).encode("utf-8")


def sample(WHO):
    prs = Presentation()
    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.shapes.title.text = "본문 글"
    s.shapes.title.text_frame.paragraphs[0].runs[0].font.name = "가짜회사체"
    data = CategoryChartData()
    data.categories = ["가", "나"]
    data.add_series("계열", (3, 4))
    s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1), Inches(2), Inches(5), Inches(3), data)
    s.shapes.add_table(2, 2, Inches(6), Inches(2), Inches(3), Inches(1))
    b = io.BytesIO()
    prs.save(b)
    with zipfile.ZipFile(b) as z:
        pkg = {n: z.read(n) for n in z.namelist()}
    add(pkg, "ppt/presentation.xml", "ppt/changesInfos/changesInfo1.xml", MS + "2016/11/relationships/changesInfo",
        f'<pc:chgInfo xmlns:pc="x"><pc:chgData name="{WHO}" userId="dummy-user" providerId="AD"/></pc:chgInfo>')
    add(pkg, "ppt/presentation.xml", "ppt/revisionInfo.xml", MS + "2015/10/relationships/revisionInfo", "<r/>")
    add(pkg, "", "docMetadata/LabelInfo.xml", MS + "2020/02/relationships/classificationlabels", '<l siteId="dummy-site"/>')
    add(pkg, "", "ppt/webextensions/taskpanes.xml", MS + "2011/relationships/webextensiontaskpanes", "<t/>")
    add(pkg, "ppt/webextensions/taskpanes.xml", "ppt/webextensions/webextension1.xml",
        MS + "2011/relationships/webextension", "<w/>")
    # 아직 모르는 종류의 부품도 빠져야 함
    add(pkg, "ppt/presentation.xml", "ppt/future/people1.xml", MS + "2099/relationships/newThing", f'<x n="{WHO}"/>')
    # 새 꼴 차트 — 장에는 틀, 부품에는 글 · 숫자 · 시트 이름. 이름이 다른 부품도 연결 종류로 빠져야 함
    slide = "ppt/slides/slide1.xml"
    for part in CHART_EX:
        add(pkg, slide, part, MS + "2014/relationships/chartEx",
            f'<cx:chartSpace xmlns:cx="{MS}drawing/2014/chartex"><cx:f>{WHO}!$A$1</cx:f><cx:pt idx="0">{WHO}</cx:pt></cx:chartSpace>')
    rid = etree.fromstring(pkg[rb.rels_of(slide)])[-1].get("Id")
    put(pkg, slide, "</p:spTree>", f'''<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">
        <mc:Choice xmlns:cx1="{MS}drawing/2015/9/8/chartex" Requires="cx1"><p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="90" name="{WHO}"/>
        <p:cNvGraphicFramePr/><p:nvPr/></p:nvGraphicFramePr><p:xfrm><a:off x="0" y="0"/><a:ext cx="9" cy="9"/></p:xfrm><a:graphic>
        <a:graphicData uri="{MS}drawing/2014/chartex"><cx:chart xmlns:cx="{MS}drawing/2014/chartex" r:id="{rid}"
        xmlns:r="{rb.NS['r']}"/></a:graphicData></a:graphic></p:graphicFrame></mc:Choice></mc:AlternateContent></p:spTree>''')
    # 남기는 부품 안의 안 보이는 글 칸
    put(pkg, "ppt/presentation.xml", "</p:presentation>", f'<p:modifyVerifier hashData="{WHO}"/></p:presentation>')
    put(pkg, "ppt/slideLayouts/slideLayout1.xml", "<p:cNvPr ", f'<p:cNvPr title="{WHO}" descr="{WHO}" ')
    put(pkg, slide, "</p:cSld>", f"</p:cSld><!-- {WHO} -->")
    put(pkg, "ppt/slideLayouts/slideLayout1.xml", "</p:cSld>", f"</p:cSld><?memo {WHO}?>")
    put(pkg, "ppt/slideLayouts/slideLayout2.xml", "</p:spTree>", f'<m:t xmlns:m="{MATH}">{WHO}</m:t></p:spTree>')
    # 글을 그대로 적어 두는 드문 칸 — 연결 · 자동 글의 종류 · 책갈피 · 원래 레이아웃 이름 · 확장 칸, 그림 글머리표와 소리가 든 움직임
    ref = f'r:id="rId9" r:embed="rId9" xmlns:r="{rb.NS["r"]}"'
    put(pkg, slide, "</p:spTree>", f'''<p:sp><p:nvSpPr><p:cNvPr id="91" name="{WHO}"><a:hlinkHover {ref} tooltip="{WHO}"/></p:cNvPr><p:cNvSpPr/>
        <p:nvPr><p:custDataLst><p:tags {ref}/></p:custDataLst></p:nvPr></p:nvSpPr><p:spPr/><p:txBody>
        <a:bodyPr/><a:p><a:pPr><a:buBlip><a:blip {ref}/></a:buBlip></a:pPr>
        <a:fld id="{{0}}" type="datetime'{WHO}'"><a:rPr bmk="{WHO}"/><a:t>{WHO}</a:t></a:fld>
        <a:fld id="{{1}}" type="slidenum"><a:rPr><a:hlinkClick {ref} tooltip="{WHO}"/><a:hlinkMouseOver {ref} tooltip="{WHO}"/></a:rPr>
        <a:t>1</a:t></a:fld></a:p></p:txBody></p:sp></p:spTree>''')
    put(pkg, slide, "</p:sld>", f'''<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"><mc:Fallback>
        <p:transition><p:sndAc><p:stSnd><p:snd {ref} name="{WHO}"/></p:stSnd></p:sndAc></p:transition>
        </mc:Fallback></mc:AlternateContent><p:transition/><p:timing><p:bldLst/></p:timing>
        <p:extLst><p:ext uri="x"><x:designTag xmlns:x="{MS}x" val="{WHO}"/></p:ext></p:extLst></p:sld>''')
    put(pkg, "ppt/slideLayouts/slideLayout3.xml", "<p:sldLayout ", f'<p:sldLayout matchingName="{WHO}" ')
    put(pkg, "ppt/presentation.xml", "</p:presentation>", f'''<p:embeddedFontLst><p:embeddedFont><p:font typeface="Arial"/></p:embeddedFont>
        </p:embeddedFontLst><p:custShowLst><p:custShow name="{WHO}" id="0"/></p:custShowLst><p:kinsoku invalStChars="、" invalEndChars="「"/>
        </p:presentation>''')
    dgm = 'xmlns:d="http://schemas.openxmlformats.org/drawingml/2006/diagram"'
    add(pkg, slide, "ppt/diagrams/data1.xml", DOC + "/diagramData", f'<d:dataModel {dgm}><d:prSet phldrT="{WHO}"/></d:dataModel>')
    add(pkg, slide, "ppt/diagrams/layout1.xml", DOC + "/diagramLayout",
        f'<d:layoutDef {dgm}><d:title val="{WHO}"/><d:desc val="{WHO}"/><d:layoutNode name="Name0"/></d:layoutDef>')
    chart = next(n for n in pkg if n.startswith("ppt/charts/chart") and "Ex" not in n)
    add(pkg, chart, "ppt/theme/themeOverride1.xml", DOC + "/themeOverride",
        f'<a:themeOverride xmlns:a="{rb.NS["a"]}"><a:clrScheme name="{WHO}"/><a:fontScheme name="{WHO}"/></a:themeOverride>')
    put(pkg, chart, "<c:chart>", f'<c:pivotSource><c:name>[{WHO}.xlsx]{WHO}!1</c:name><c:fmtId val="0"/></c:pivotSource><c:chart>')
    put(pkg, chart, "<c:cat>", f'<c:trendline><c:name>{WHO}</c:name><c:trendlineType val="linear"/></c:trendline><c:cat>')
    put(pkg, chart, "<c:formatCode>General</c:formatCode>", f'<c:formatCode>0"{WHO}"</c:formatCode>')
    put(pkg, chart, "<c:majorGridlines/>", f'<c:majorGridlines/><c:numFmt formatCode="0&quot;{WHO}&quot;" sourceLinked="0"/>')
    put(pkg, chart, "</c:chartSpace>", f"<c:printSettings><c:headerFooter><c:oddHeader>{WHO}</c:oddHeader></c:headerFooter>"
        "</c:printSettings></c:chartSpace>")
    # 차트 위에 그린 도형 · 차트 모양 부품의 숫자는 그대로 남아도 됨. 값마다의 숫자 꼴 · 구분 글자 · 축 눈금은 원래 것이 남으면 안 됨
    cdr = 'xmlns:cdr="http://schemas.openxmlformats.org/drawingml/2006/chartDrawing"'
    add(pkg, chart, "ppt/drawings/drawing1.xml", DOC + "/chartUserShapes",
        f'<c:userShapes xmlns:c="{rb.NS["c"]}" {cdr}><cdr:relSizeAnchor><cdr:from><cdr:x>0.125</cdr:x><cdr:y>1.5E-2</cdr:y></cdr:from>'
        f'<cdr:sp macro="{WHO}" textlink="{WHO}"/></cdr:relSizeAnchor></c:userShapes>')
    add(pkg, chart, "ppt/charts/style1.xml", MS + "2011/relationships/chartStyle",
        f'<cs:chartStyle xmlns:cs="{MS}drawing/2012/chartStyle"><cs:lineWidthScale>3</cs:lineWidthScale></cs:chartStyle>')
    put(pkg, chart, '<c:pt idx="1">', f'<c:pt idx="1" formatCode="0 {WHO}">')
    put(pkg, chart, "<c:cat>", f"<c:dLbls><c:separator> {WHO} </c:separator></c:dLbls><c:cat>")
    put(pkg, chart, "<c:scaling>", '<c:scaling><c:max val="98765"/><c:min val="98765"/>')
    put(pkg, chart, "</c:valAx>", '<c:crossesAt val="98765"/><c:majorUnit val="98765"/><c:minorUnit val="98765"/>'
        '<c:dispUnits><c:custUnit val="98765"/></c:dispUnits></c:valAx>')
    put(pkg, chart, "</c:chartSpace>", f'<c:extLst><c:ext uri="x"><c15:sqref xmlns:c15="{MS}drawing/2012/chart">{WHO}!$A$1</c15:sqref>'
        "</c:ext></c:extLst></c:chartSpace>")
    pkg["ppt/tableStyles.xml"] = (f'<a:tblStyleLst xmlns:a="{rb.NS["a"]}" def="{{0}}"><a:tblStyle styleId="{{0}}" styleName="{WHO}"/>'
                                  "</a:tblStyleLst>").encode()
    put(pkg, "ppt/theme/theme1.xml", "</a:theme>", f'<a:custClrLst><a:custClr name="{WHO}"><a:srgbClr val="112233"/></a:custClr></a:custClrLst>'
        f'<a:extLst><a:ext uri="x"><t:themeFamily xmlns:t="{MS}thememl/2012/main" name="{WHO}"/></a:ext></a:extLst></a:theme>')
    # 연결 목록 · 종류 목록 안의 주석
    for n in (rb.rels_of(slide), "[Content_Types].xml"):
        pkg[n] = pkg[n].replace(b"</", f"<!-- {WHO} --></".encode(), 1)
    return pkg


raw = sample(WHO)
out = rb.scrub(raw)
print("정리")
for part in ("ppt/changesInfos/changesInfo1.xml", "ppt/revisionInfo.xml", "docMetadata/LabelInfo.xml",
             "ppt/webextensions/taskpanes.xml", "ppt/webextensions/webextension1.xml", "ppt/future/people1.xml", *CHART_EX):
    ok("빠짐 " + part, part in raw and part not in out)
    ok("종류 목록 · 연결에도 없음 " + part, not any(part.rsplit("/", 1)[1].encode() in d for d in out.values()))
text = b"\n".join(out.values()).decode("utf-8", errors="ignore")
ok("이름 · 계정 · 회사 글꼴이 안 남음", not any(w in text for w in (WHO, "dummy-", "가짜회사체", "본문 글")))
ok("글꼴은 맑은 고딕으로, 테마 글꼴은 그대로", 'typeface="맑은 고딕"' in text and 'typeface="+mn-lt"' in text)
ok("정리본은 검사를 지남", rb.check_pptx(out) == [])
ok("원래 수치에 맞춘 축 눈금이 안 남음", b"98765" in b"".join(raw.values()) and "98765" not in text)
tags = [{etree.QName(x).localname for n, d in pkg.items() if re.fullmatch(r"ppt/.+\.xml", n) for x in etree.fromstring(d).iter("{*}*")}
        for pkg in (raw, out)]
ok("통째로 지우는 칸은 시험 장에 모두 있고, 정리본에는 없음", rb.DROP_TAG <= tags[0] and not rb.DROP_TAG & tags[1])
ok("속이 빈 틀이 안 남음(그림 글머리표 · 소리 · 움직임 · 글꼴)", not tags[1] & {"buBlip", "stSnd", "timing", "transition", "tags", "embeddedFont"}
   and etree.fromstring(out["ppt/slides/slide1.xml"]).find("{*}AlternateContent") is None)
ok("쪽 번호 칸과 구분 글자는 살아 있음", 'type="slidenum"' in text and "<c:separator>, </c:separator>" in text)
prs = Presentation(io.BytesIO(pack(out)))
shapes = list(prs.slides[0].shapes)
ok("다시 열리고 차트 · 표가 그대로", any(s.has_chart for s in shapes) and any(s.has_table for s in shapes))

print("검사")
bad = "\n".join(rb.check_pptx(raw))
ok("정리 전 파일은 걸림", "changesInfo1.xml" in bad and "사람 칸 남음" in bad and "문서 속성 남음" in bad)
for attr in ("userId", "providerId", "siteId", "author"):
    one = dict(out)
    one["ppt/presProps.xml"] = f'<p {attr}="x"/>'.encode()
    ok("허락한 부품 안이라도 걸림 " + attr, any("사람 칸" in b for b in rb.check_pptx(one)))
ok("글꼴 이름도 걸림", "글꼴 이름 남음 ppt/slides/slide1.xml" in bad)
for part in CHART_EX:
    ok("새 꼴 차트는 걸림 " + part, rb.check_pptx({**out, part: raw[part]}) != []
       and "허락하지 않은 부품 " + part in rb.check_pptx({**out, part: raw[part]}))
CHART = next(n for n in out if n.startswith("ppt/charts/chart"))
hidden = {"ppt/slides/slide1.xml": "주석", "ppt/slideLayouts/slideLayout1.xml": "주석", "ppt/slideLayouts/slideLayout2.xml": "글",
          "ppt/diagrams/data1.xml": "숨은 글 칸", "ppt/diagrams/layout1.xml": "숨은 글 칸", "ppt/tableStyles.xml": "숨은 글 칸",
          "ppt/theme/theme1.xml": "숨은 글 칸", "ppt/theme/themeOverride1.xml": "숨은 글 칸", CHART: "숨은 글 칸"}
eng = sample(ENG)
eng_out = rb.scrub(eng)
ok("영문 이름도 안 남고 검사를 지남", ENG not in b"\n".join(eng_out.values()).decode("utf-8", errors="ignore") and rb.check_pptx(eng_out) == [])
for part, why in hidden.items():
    ok(f"안 보이는 글도 걸림 {part}", all(f"{why} 남음 {part}" in rb.check_pptx({**o, part: r[part]}) for o, r in ((out, raw), (eng_out, eng))))
# 차트 안의 드문 칸은 하나씩 되돌려 봐도 걸려야 함
end = b"</c:chartSpace>"
for what, xml, why in (("피벗 원본 이름", "<c:pivotSource/>", "숨은 글 칸"), ("인쇄 머리글", "<c:printSettings/>", "숨은 글 칸"),
                       ("추세선 이름", "<c:name>dummy</c:name>", "글"), ("숫자 꼴", "<c:formatCode>0 dummy</c:formatCode>", "글"),
                       ("축 숫자 꼴", '<c:numFmt formatCode="0 dummy"/>', "숨은 글 칸"), ("모르는 글 칸", "<c:memo>dummy</c:memo>", "글"),
                       ("수식 글", f'<m:t xmlns:m="{MATH}">dummy</m:t>', "글"), ("도형 이름", '<a:cNvPr name="dummy"/>', "숨은 글 칸"),
                       ("도식 제목", '<c:title val="dummy"/>', "숨은 글 칸"), ("쓰기 암호", "<c:modifyVerifier/>", "숨은 글 칸"),
                       ("칸 밖의 글", "<c:memo/>dummy", "글"),
                       ("모르는 칸의 한글", f'<c:memo note="{WHO}"/>', "숨은 글 칸"), ("설명", '<c:memo title="dummy"/>', "숨은 글 칸"),
                       ("자동 글 종류", """<a:fld type="datetime'dummy'"/>""", "숨은 글 칸"), ("책갈피", '<a:rPr bmk="dummy"/>', "숨은 글 칸"),
                       ("원래 레이아웃 이름", '<c:memo matchingName="dummy"/>', "숨은 글 칸"), ("원래 값", "<c:v>98765</c:v>", "글"),
                       ("연결한 칸", '<c:memo textlink="dummy"/>', "숨은 글 칸"), ("매크로", '<c:memo macro="dummy"/>', "숨은 글 칸"),
                       ("축 눈금", '<c:max val="98765"/>', "숨은 글 칸"), ("확장 칸", "<c:extLst/>", "숨은 글 칸"),
                       ("색 이름", '<a:custClr name="dummy"/>', "숨은 글 칸")):
    one = {**out, CHART: out[CHART].replace(end, xml.encode() + end)}
    ok("하나만 남아도 걸림 " + what, one[CHART] != out[CHART] and rb.check_pptx(one) == [f"{why} 남음 {CHART}"])
ok("글자표와 구분 글자는 안 걸림", rb.check_pptx({**out, CHART: out[CHART].replace(end, "<c:separator>, </c:separator>".encode() + end),
   "ppt/slides/slide1.xml": out["ppt/slides/slide1.xml"].replace(b"</p:cSld>", '<a:buChar char="ㆍ"/></p:cSld>'.encode(), 1)}) == [])
ok("모르는 부품은 걸림", rb.check_pptx({**out, "ppt/future/a.xml": b"<x/>"}) == ["허락하지 않은 부품 ppt/future/a.xml"])

# 규칙이 모르는 칸의 영문 이름은 이름 대조가 잡음. 도형 종류처럼 정해진 값만 오는 칸은 우연히 같아도 안 걸림
os.environ["ECOM_HASH_KEY"] = KEY
names = {rb._h(rb.norm(ENG)), rb._h("star5"), rb._h("lg")}
memo, same = ({**out, CHART: out[CHART].replace(end, f"<c:memo {a}/>".encode() + end)} for a in (f'note="{ENG} report"', 'prst="star5" w="lg"'))
ok("모르는 칸의 영문 이름은 이름 대조가 잡음", rb.check_pptx(memo) == [] and rb.check_pptx(memo, names) == [f"고객명 해시 {CHART}"])
ok("정해진 값과 짧은 값은 이름과 같아도 안 걸림", rb.check_pptx(same, names) == [])
ok("이름이 없으면 이름 대조도 지남", rb.check_pptx(out, names) == [] and rb.check_pptx(eng_out, names) == [])

print("배포 묶음")


def run(files, key=KEY, check=True, more=lambda p: None):
    """가짜 고객명 목록을 만들어 두고 배포 파일 검사를 돌림"""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "tools").mkdir(), (t / "rules").mkdir()
        for f in ("ref_build.py", "check_zip.py", "make_hash.py"):
            shutil.copy(ROOT / "tools" / f, t / "tools")
        (t / "names.txt").write_text(ENG, encoding="utf-8")
        (t / "a.zip").write_bytes(pack(files))
        more(t / "a.zip")

        def tool(name, key, *a):
            return subprocess.run([sys.executable, "-X", "utf8", str(t / "tools" / name), *map(str, a)], capture_output=True, text=True,
                                  encoding="utf-8", env={**os.environ, "ECOM_HASH_KEY": key})
        rules = t / "rules" / "client_hash.json"
        assert tool("make_hash.py", "short", t / "names.txt", rules).returncode and not rules.exists()   # 짧은 열쇠로는 만들지 않음
        tool("make_hash.py", KEY, t / "names.txt", rules)
        if not check:   # 예전에 만든 목록
            rules.write_text(json.dumps({"h": json.loads(rules.read_text(encoding="utf-8"))["h"]}))
        r = tool("check_zip.py", key, t / "a.zip")
    return r.returncode, r.stdout


good = pack(out)
ok("정리본만 있으면 통과", run({"pptx/r00001.pptx": good, "r00002.pptx": good})[0] == 0)
ok("열쇠가 없거나 다르면 통과로 세지 않음", run({"r00001.pptx": good}, key="")[0] == 2 and run({"r00001.pptx": good}, key="other")[0] == 2)
ok("예전 목록도 그대로 씀", run({"r00001.pptx": good}, check=False)[0] == 0)
rc, log = run({"r00001.pptx": pack(memo)})
ok("고객명이 남으면 걸림, 이름은 안 찍음", rc == 1 and "고객명 해시" in log and ENG not in log)
rc, log = run({"r00001.pptx": good, "r00002.pptx": pack(raw)})
ok("한 장이라도 정리 전이면 걸림, 이름은 안 찍음", rc == 1 and "r00002" in log and WHO not in log)
rc, log = run({"r00001.pptx": good, WHO + ".pptx": good})
ok("꼴이 다른 파일 이름은 걸림, 이름은 안 찍음", rc == 1 and WHO not in log)
ok("못 여는 파일 · 빈 묶음은 걸림", run({"r00001.pptx": b"x"})[0] == 1 and run({})[0] == 1)
ok("다른 이름의 폴더는 걸림, 빈 pptx 폴더는 괜찮음", run({"r00001.pptx": good, "other/": b""})[0] == 1
   and run({"other/r00001.pptx": good})[0] == 1 and run({"pptx/": b"", "pptx/r00001.pptx": good})[0] == 0)
ok("폴더 이름으로 넣은 내용은 걸림", run({"pptx/": b"dummy", "pptx/r00001.pptx": good})[0] == 1)


def twice(p, name="r00001.pptx", data=good, note=b"", memo=b""):
    """이미 있는 묶음에 파일을 하나 더(같은 이름이면 둘이 됨)"""
    with warnings.catch_warnings(), zipfile.ZipFile(p, "a") as z:
        warnings.simplefilter("ignore")
        i = zipfile.ZipInfo(name)
        i.comment, z.comment = note, memo
        z.writestr(i, data)


ok("같은 이름이 둘이면 걸림", run({"r00001.pptx": pack(raw)}, more=twice)[0] == 1)
ok("설명 글이 남으면 걸림", all(run({"r00001.pptx": good}, more=lambda p: twice(p, "r00002.pptx", **k))[0] == rc
                            for k, rc in (({}, 0), ({"note": b"dummy"}, 1), ({"memo": b"dummy"}, 1))))
with tempfile.TemporaryDirectory() as t:
    p = Path(t) / "r.pptx"
    p.write_bytes(good)
    twice(p, "ppt/slides/slide1.xml", out["ppt/slides/slide1.xml"])
    ok("장 안에서 같은 부품이 둘이어도 걸림", run({"r00001.pptx": p.read_bytes()})[0] == 1)

print("모두 통과" if not fails else f"실패 {len(fails)}건")
sys.exit(1 if fails else 0)

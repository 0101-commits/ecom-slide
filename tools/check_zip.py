# 배포 파일 검사 — 정리한 PPTX 묶음(zip)을 올리기 전에 한 장씩 check_pptx 로 다시 봄. public-check 는 저장소 안 파일만 봄
#  · 부품 · 사람 칸 · 글 · 문서 속성, 그리고 고객명 해시(열쇠 = 환경 변수 ECOM_HASH_KEY)
#  · 묶음 안에는 r00001.pptx 꼴 파일만(pptx 폴더에 넣어도 됨). 걸린 파일 이름은 꼴이 맞을 때만 찍음
# 끝 코드 : 0 통과 · 1 걸림 · 2 고객명 대조를 못 함(열쇠가 없거나 다름, 그 밖에 걸린 것 없음)
# 실행: python -X utf8 tools/check_zip.py <묶음.zip>
import io, re, sys, zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from ref_build import check_pptx, client_hashes  # noqa: E402

NAME = re.compile(r"(?:pptx/)?(r\d{5})\.pptx")


def odd(z):
    """설명 글이 남았거나 같은 이름이 둘(뒤의 것만 읽히므로 앞의 것을 못 봄)"""
    names = z.namelist()
    return bool(z.comment) or any(i.comment for i in z.infolist()) or len(set(names)) < len(names)


def check_zip(path, hashes=None):
    """(본 장 수, 걸린 것)"""
    n, bad = 0, []
    with zipfile.ZipFile(path) as z:
        if odd(z):
            bad.append("묶음에 설명 글이 남았거나 같은 이름이 둘 있음")
        for i, name in enumerate(z.namelist(), 1):
            if name == "pptx/" and not z.getinfo(name).file_size:
                continue
            m = NAME.fullmatch(name)
            if not m:
                bad.append(f"정해지지 않은 파일 : {i}번째")
                continue
            n += 1
            try:
                with zipfile.ZipFile(io.BytesIO(z.read(name))) as p:
                    if odd(p):
                        bad.append(f"{m[1]} : 설명 글이 남았거나 같은 이름이 둘 있음")
                    bad += [f"{m[1]} : {b}" for b in check_pptx({k: p.read(k) for k in p.namelist()}, hashes)]
            except Exception as e:  # 못 여는 파일은 통과로 세지 않음
                bad.append(f"{m[1]} : 못 읽음 {type(e).__name__}")
    if not n:
        bad.append("PPTX 가 없음")
    return n, bad


def main():
    if len(sys.argv) != 2:
        sys.exit("쓰는 법 : python -X utf8 tools/check_zip.py <묶음.zip>")
    hashes = client_hashes()
    n, bad = check_zip(sys.argv[1], hashes)
    for b in bad[:200]:
        print("✗", b)
    if bad:
        print("배포 파일 검사 : 걸림", len(bad), f"(장 {n}개)")
        return 1
    if hashes is None:
        print(f"배포 파일 검사 : 고객명 대조를 못 함(ECOM_HASH_KEY 가 없거나 다름) — 통과 아님(장 {n}개)")
        return 2
    print(f"배포 파일 검사 : 통과(장 {n}개)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

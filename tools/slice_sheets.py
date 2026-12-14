"""캐릭터 시트(6종 x 4포즈 표)를 한 칸씩 잘라 web/art/ 에 넣습니다.

사용법: python3 tools/slice_sheets.py 시트.png 첫번호 [시트2.png 첫번호 ...]
  예)  python3 tools/slice_sheets.py dog1.png D01 dog2.png D07 cat1.png C01
시트는 '멍냥키우기 캐릭터 에셋 시트' 형식(가로 4:3, 왼쪽 이름칸 + 포즈 4칸, 6줄)을 기준으로 합니다.
칸 바깥의 크림색 배경은 투명하게 지우고, 캐릭터만 정사각형으로 잘라 webp로 저장합니다.
"""
import sys, os, re
from PIL import Image, ImageDraw

POSES = ['idle', 'work', 'rest', 'happy']
# 2000x1500 기준 좌표 (실제 크기에 맞춰 늘립니다)
ROWS = [(228, 420), (437, 630), (647, 840), (857, 1050), (1067, 1260), (1277, 1470)]
COLS = [(257, 683), (685, 1100), (1102, 1525), (1527, 1953)]
OUT = os.path.join(os.path.dirname(__file__), '..', 'web', 'art')
SIZE = 256

def cut(cell):
    rgb = cell.convert('RGB')
    w, h = rgb.size
    key = (255, 0, 255)
    pts = [(x, 0) for x in range(0, w, 8)] + [(x, h - 1) for x in range(0, w, 8)] + [(0, y) for y in range(0, h, 8)] + [(w - 1, y) for y in range(0, h, 8)]
    for p in pts:
        if rgb.getpixel(p) != key:
            ImageDraw.floodfill(rgb, p, key, thresh=28)
    rgba = cell.convert('RGBA')
    px, src = rgba.load(), rgb.load()
    for y in range(h):
        for x in range(w):
            if src[x, y] == key:
                px[x, y] = (0, 0, 0, 0)
    box = rgba.getbbox()
    if not box:
        return None
    ch = rgba.crop(box)
    side = int(max(ch.size) * 1.08)
    sq = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    sq.paste(ch, ((side - ch.width) // 2, side - ch.height - (side - ch.height) // 4))
    return sq.resize((SIZE, SIZE), Image.LANCZOS) if side > SIZE else sq

def main(args):
    os.makedirs(OUT, exist_ok=True)
    for i in range(0, len(args), 2):
        im = Image.open(args[i])
        sx, sy = im.width / 2000, im.height / 1500
        m = re.match(r'([A-Z]+)(\d+)', args[i + 1])
        pre, start = m.group(1), int(m.group(2))
        for r, (y0, y1) in enumerate(ROWS):
            code = f'{pre}{start + r:02d}'
            for c, (x0, x1) in enumerate(COLS):
                cell = im.crop((int(x0 * sx) + 12, int(y0 * sy) + 12, int(x1 * sx) - 12, int(y1 * sy) - 12))
                out = cut(cell)
                if out is None:
                    print('빈 칸:', code, POSES[c]); continue
                out.save(os.path.join(OUT, f'{code}_{POSES[c]}.webp'), 'WEBP', quality=88, method=6)
            print('완료', code)

if __name__ == '__main__':
    main(sys.argv[1:])

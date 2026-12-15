"""에셋 시트(흰 칸이 줄지어 있는 그림)를 칸별로 잘라 web/art/ 에 넣습니다. 칸은 자동으로 찾습니다.

사용법: python tools/slice_sheets.py 종류 시트.png 이름들...
  캐릭터(한 줄 = 한 종, 4포즈):  python tools/slice_sheets.py char dog8.png D43 D44 D45 D46 D47 D48
  건물·아이콘(한 칸 = 한 개):    python tools/slice_sheets.py item b1.png B01 B02 B03 B04 B05 B06
  이름 끝에 * 를 붙이면 한 칸 안의 여러 물건을 따로 저장합니다 (B17* → B17a, B17b ...)
필요: pillow, numpy, scipy
"""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

POSES = ['idle', 'work', 'rest', 'happy']
MOTION = ['walk', None, 'run1', 'run2', 'eat', 'poop']   # 걷기2는 걷기1과 같아서 쓰지 않습니다
OUT = os.path.join(os.path.dirname(__file__), '..', 'web', 'art')

def find_cells(im):
    a = np.asarray(im.convert('RGB')).astype(int)
    lab, _ = ndi.label(a.min(axis=2) >= 247)
    H, W = a.shape[:2]
    boxes = [(s[1].start, s[0].start, s[1].stop, s[0].stop) for s in ndi.find_objects(lab)
             if s[1].stop - s[1].start > W * .1 and s[0].stop - s[0].start > H * .08]
    boxes.sort(key=lambda b: b[1])
    rows, cur = [], []
    for b in boxes:
        if cur and b[1] - cur[0][1] > (b[3] - b[1]) * .5: rows.append(sorted(cur)); cur = []
        cur.append(b)
    if cur: rows.append(sorted(cur))
    return rows

def cut(cell, drop_label=False):
    """칸 바깥과 이어진 흰 배경을 투명하게. 흰 털은 테두리 선 안쪽이라 남습니다."""
    a = np.asarray(cell.convert('RGB')).astype(int)
    lab, _ = ndi.label(a.min(axis=2) >= 236)
    edge = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1]); edge.discard(0)
    alpha = ~np.isin(lab, list(edge))
    alpha = ndi.binary_opening(alpha, iterations=1)
    if drop_label:                       # 칸 위쪽의 이름표(번호와 한글 이름) 지우기
        l2, n = ndi.label(ndi.binary_dilation(alpha, iterations=6))
        for i, s in enumerate(ndi.find_objects(l2), 1):
            if s[0].stop < a.shape[0] * .17: alpha[l2 == i] = False
    soft = ndi.gaussian_filter(alpha.astype(float), .7)
    rgba = np.dstack([a, np.clip(soft * 1.6 - .3, 0, 1) * 255]).astype(np.uint8)
    return rgba, alpha

def save(rgba, alpha, name, size, pad=1.06):
    ys, xs = np.where(alpha)
    if not len(ys): print('빈 칸:', name); return
    im = Image.fromarray(rgba, 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    side = int(max(im.size) * pad)
    sq = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    sq.paste(im, ((side - im.width) // 2, side - im.height - (side - im.height) // 4))
    if side > size: sq = sq.resize((size, size), Image.LANCZOS)
    sq.save(os.path.join(OUT, name + '.webp'), 'WEBP', quality=88, method=6)

def main(kind, path, names):
    im = Image.open(path); rows = find_cells(im); m = 10
    crop = lambda b: im.crop((b[0] + m, b[1] + m, b[2] - m, b[3] - m))
    if kind == 'char':
        for row, code in zip(rows, names):
            for b, pose in zip(row[-4:], POSES):       # 이름 칸이 흰색이어도 뒤의 4칸만 씁니다
                save(*cut(crop(b)), f'{code}_{pose}', 256, 1.08)
            print('완료', code)
    elif kind == 'motion':                              # 한 줄 = 한 종, 6칸: 걷기1 걷기2 달리기1 달리기2 먹기 배변
        for row, code in zip(rows, names):
            if code == '-': continue
            if len(row) >= 6: cells = [cut(crop(b)) for b in row[-6:]]
            else:                                       # 칸 구분 없이 한 줄로 이어진 시트: 덩어리 6개로 나눔
                rgba, alpha = cut(crop(max(row, key=lambda b: b[2] - b[0])))
                l2, n = ndi.label(ndi.binary_dilation(alpha, iterations=7))
                parts = sorted((s for s in ndi.find_objects(l2) if (s[0].stop - s[0].start) * (s[1].stop - s[1].start) > 6000), key=lambda s: s[1].start)
                assert len(parts) == 6, (code, len(parts))
                cells = []
                for i, s in enumerate(parts, 1):
                    sub = np.zeros_like(alpha); sub[s] = alpha[s] & (l2[s] == l2[s].max())
                    sub = alpha & (l2 == l2[s][alpha[s]].flat[0]); cells.append((rgba, sub))
            for (rgba, alpha), pose in zip(cells, MOTION):
                if pose: save(rgba, alpha, f'{code}_{pose}', 128, 1.08)
            print('완료', code)
    else:
        cells = [b for row in rows for b in row]
        for b, name in zip(cells, names):
            rgba, alpha = cut(crop(b), drop_label=True)
            if name.endswith('*'):
                l2, n = ndi.label(ndi.binary_dilation(alpha, iterations=10))
                parts = [s for s in ndi.find_objects(l2) if (s[0].stop - s[0].start) * (s[1].stop - s[1].start) > 2500]
                parts.sort(key=lambda s: (round(s[0].start / 200), s[1].start))
                for i, s in enumerate(parts):
                    sub = np.zeros_like(alpha); sub[s] = alpha[s]
                    save(rgba, sub, name[:-1] + 'abcdefgh'[i], 256)
            else:
                save(rgba, alpha, name, 256 if kind == 'icon' else 360)
            print('완료', name)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])

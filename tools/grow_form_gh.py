# Rhino 8의 Python 3 Script 컴포넌트에 그대로 붙여 넣으세요
"""Sound Letter Sea: 소리로 자란 형태를 Grasshopper로 불러오기

입력 (컴포넌트에서 + 로 추가)
  path    웹이나 grow_form.py에서 받은 layers CSV의 주소 (Panel)
  layer   층 높이 mm (Number Slider, 기본 1.5)
  relief  소리 무늬의 깊이 (기본 0.35)
  twist   층마다 도는 각도, 라디안 (기본 0.01)
  size    반지름 mm (기본 45)
  time    0에서 1까지. 앞에서부터 얼마나 들었는지 (Number Slider를 재생하면 자라남)
출력
  curves  층마다 닫힌 곡선
  coil    끊기지 않는 나선 한 줄 (압출 경로의 밑그림)
"""
import csv, math
import Rhino.Geometry as rg

SEC, BANDS, SIDES = 0.3, 12, 96
WIDTH = {"waves": 1.22, "quiet": 1.0, "boat": 0.8, "shuck": 0.8, "own": 1.0}


def form(rows, layer=1.5, relief=0.35, twist=0.01, size=45.0):
    """층마다 점 96개를 돌려준다. 웹의 Form 화면과 같은 규칙."""
    w, band, prev, out = 0.62, [0.0] * BANDS, None, []
    for n, row in enumerate(rows):
        goal = WIDTH.get(row["kind"], 1.0) * (0.84 if row["closed"] else 1)
        w += (goal - w) * (0.5 if row["closed"] else 0.08)
        band = [b * 0.6 + v * 0.4 for b, v in zip(band, row["bands"])]
        ring, now = [], []
        for s in range(SIDES):
            a = 2 * math.pi * s / SIDES
            u = abs(((a + twist * n) / math.pi) % 2 - 1) * (BANDS - 1)
            i = min(BANDS - 2, int(u))
            v = band[i] + (band[i + 1] - band[i]) * (u - i)
            r = size * w * (1 + relief * (v - 0.3))
            if prev:  # 아래층에서 너무 튀어나오지 않게 한다
                r = max(prev[s] - 0.9 * layer, min(prev[s] + 0.9 * layer, r))
            now.append(r)
            ring.append((r * math.cos(a), r * 0.79 * math.sin(a), n * layer))
        prev = now
        out.append(ring)
    return out


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return [{"kind": r["kind"], "closed": int(r["closed"]),
                 "bands": [float(r["b%d" % k]) for k in range(BANDS)]}
                for r in csv.DictReader(f)]



def value(name, default):
    v = globals().get(name)
    return default if v is None else v


rows = read_csv(str(path).strip().strip('"'))
rows = rows[:max(2, int(len(rows) * float(value("time", 1.0))))]
h = float(value("layer", 1.5))
rings = form(rows, h, float(value("relief", 0.35)), float(value("twist", 0.01)), float(value("size", 45.0)))

curves, line = [], []
for n, ring in enumerate(rings):
    pts = [rg.Point3d(*p) for p in ring]
    curves.append(rg.Polyline(pts + [pts[0]]).ToNurbsCurve())
    if n < len(rings) - 1:  # 한 바퀴 도는 동안 다음 층으로 조금씩 올라간다
        for s, (a, b) in enumerate(zip(ring, rings[n + 1])):
            k = s / float(SIDES)
            line.append(rg.Point3d(*[u + (v - u) * k for u, v in zip(a, b)]))
coil = rg.Polyline(line).ToNurbsCurve()

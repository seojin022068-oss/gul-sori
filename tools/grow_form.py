"""Sound Letter Sea: 소리를 들려준 시간만큼 자라는 형태

쓰는 법 (numpy 필요)
  python grow_form.py recording.wav      녹음에서 형태 만들기 (16비트 WAV)
  python grow_form.py sound_growth.csv   웹에서 받은 CSV로 형태 만들기

나오는 파일: <이름>_layers.csv, <이름>_path.csv, <이름>.stl
한 층이 0.3초입니다. 오래 들을수록 층이 쌓여 높아집니다. 단위는 mm입니다.
"""
import csv, math, struct, sys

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


def read_wav(path):
    import wave
    import numpy as np
    with wave.open(path) as f:
        if f.getsampwidth() != 2:
            sys.exit("16비트 WAV로 바꿔서 넣어 주세요.")
        rate, ch = f.getframerate(), f.getnchannels()
        d = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, ch).mean(1) / 32768
    step, edge = int(rate * SEC), 60 * (min(9000, rate * 0.45) / 60) ** (np.arange(BANDS + 1) / BANDS)
    raw, low = [], []
    for a in range(0, len(d) - step + 1, step):
        x = d[a:a + step]
        p, f = np.abs(np.fft.rfft(x * np.hanning(step))), np.fft.rfftfreq(step, 1 / rate)
        raw.append([math.sqrt(float((p[(f >= edge[k]) & (f < edge[k + 1])] ** 2).mean() or 0))
                    if ((f >= edge[k]) & (f < edge[k + 1])).any() else 0 for k in range(BANDS)])
        low.append(float(np.sqrt((p[f < 1000] ** 2).sum())) / step)
    top, rows, floor = max(max(r) for r in raw) or 1, [], low[0]
    for r, e in zip(raw, low):  # 1,000Hz 아래 소리가 갑자기 커지면 껍데기를 닫는다
        rows.append({"kind": "own", "closed": int(e > floor * 2.2 + 1e-4),
                     "bands": [min(1.0, v / top) ** 0.55 for v in r]})
        floor += (e - floor) * (0.08 if e > floor else 0.6)
    return rows


def write_stl(path, rings):
    tri, n = [], SIDES
    for l in range(len(rings) - 1):
        a, b = rings[l], rings[l + 1]
        for s in range(n):
            t = (s + 1) % n
            tri += [(a[s], a[t], b[t]), (a[s], b[t], b[s])]
    lo, hi = (0, 0, rings[0][0][2]), (0, 0, rings[-1][0][2])
    for s in range(n):
        t = (s + 1) % n
        tri += [(lo, rings[0][t], rings[0][s]), (hi, rings[-1][s], rings[-1][t])]
    with open(path, "wb") as f:
        f.write(b"\0" * 80 + struct.pack("<I", len(tri)))
        for t in tri:
            f.write(struct.pack("<3f", 0, 0, 0) + b"".join(struct.pack("<3f", *p) for p in t) + b"\0\0")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    name = src.rsplit(".", 1)[0]
    rows = read_wav(src) if src.lower().endswith(".wav") else read_csv(src)
    if len(rows) < 2:
        sys.exit("소리가 너무 짧아요. 1초보다 길게 넣어 주세요.")
    rings = form(rows)
    with open(name + "_layers.csv", "w", newline="", encoding="utf-8") as f:
        o = csv.writer(f)
        o.writerow(["layer", "time", "kind", "closed"] + ["b%d" % k for k in range(BANDS)])
        for i, r in enumerate(rows):
            o.writerow([i, round(i * SEC, 1), r["kind"], r["closed"]] + [round(v, 3) for v in r["bands"]])
    with open(name + "_path.csv", "w", newline="", encoding="utf-8") as f:
        o = csv.writer(f)
        o.writerow(["layer", "x", "y", "z"])
        for i, ring in enumerate(rings):
            o.writerows([i] + [round(v, 3) for v in p] for p in ring)
    write_stl(name + ".stl", rings)
    print("%d층, 높이 %.1f mm, %.1f초" % (len(rings), rings[-1][0][2], len(rings) * SEC))

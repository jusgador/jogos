"""Gera relevo, caminhos, objetos do cenário (terrain.json) e a textura (terrain.jpg).
blender --background --factory-startup --python blender/build_terrain.py"""
import bpy, os, json, math, random
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = os.path.join(ROOT, 'src', 'assets')
X0, X1, Z0, Z1, ST = -150, 150, -150, 90, 1.25
rng = np.random.default_rng(44); random.seed(1944)

LANES = {
    'W': [(-48, 41), (-50, 27), (-37, 15), (-41, 3), (-53, -9), (-47, -24), (-29, -29), (-24, -42), (-9, -47)],
    'C': [(2, 41), (9, 27), (-7, 16), (0, 3), (8, -9), (-6, -20), (3, -31), (0, -41)],
    'E': [(50, 41), (42, 27), (54, 14), (46, 2), (55, -11), (44, -25), (28, -28), (24, -42), (9, -47)],
    'RW': [(-40, -104), (-44, -88), (-25, -80), (-27, -66), (-10, -62), (-4, -56)],
    'RE': [(42, -104), (34, -88), (40, -77), (22, -70), (12, -62), (4, -56)],
}
TOWER = (0, -50)


def spline(P, step=1.5):
    P = [np.array(p, float) for p in P]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        n = max(2, int(np.linalg.norm(c - b) / step))
        for k in range(n):
            t = k / n
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-2])
    return np.array(out)


paths = {k: spline(v) for k, v in LANES.items()}


def upsample(a, H, W):
    h, w = a.shape
    y = np.linspace(0, h - 1, H); x = np.linspace(0, w - 1, W)
    yi = np.minimum(y.astype(int), h - 2); xi = np.minimum(x.astype(int), w - 2)
    fy = (y - yi)[:, None].astype(np.float32); fx = (x - xi)[None, :].astype(np.float32)
    t = a[yi] * (1 - fy) + a[yi + 1] * fy
    return (t[:, xi] * (1 - fx) + t[:, xi + 1] * fx).astype(np.float32)


def noise(H, W, cells, octv=5, seed=0, gain=.5):
    r = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32); amp, tot = 1, 0
    for o in range(octv):
        c = cells * 2 ** o
        ch = max(2, int(c * H / W)) + 2
        g = r.random((ch, int(c) + 2)).astype(np.float32)
        y = np.linspace(0, ch - 1.001, H); x = np.linspace(0, c + .999, W)
        yi, xi = y.astype(int), x.astype(int)
        fy, fx = y - yi, x - xi
        fy = (fy * fy * (3 - 2 * fy))[:, None].astype(np.float32); fx = (fx * fx * (3 - 2 * fx))[None, :].astype(np.float32)
        t = g[yi] * (1 - fy) + g[yi + 1] * fy
        out += amp * (t[:, xi] * (1 - fx) + t[:, np.minimum(xi + 1, g.shape[1] - 1)] * fx)
        tot += amp; amp *= gain
    return out / tot * 2 - 1


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def pathdist(X, Z, names=None):
    d = np.full(X.shape, 1e9, np.float32)
    for k, P in paths.items():
        if names and k not in names:
            continue
        Q = P[::3] if (len(P) - 1) % 3 == 0 else np.vstack([P[::3], P[-1:]])
        for a, b in zip(Q[:-1], Q[1:]):
            ab = b - a; L = (ab ** 2).sum()
            t = np.clip(((X - a[0]) * ab[0] + (Z - a[1]) * ab[1]) / L, 0, 1)
            d = np.minimum(d, (X - a[0] - ab[0] * t) ** 2 + (Z - a[1] - ab[1] * t) ** 2)
    return np.sqrt(d)


# ---------------------------------------------------------------- relevo
nx, nz = int((X1 - X0) / ST) + 1, int((Z1 - Z0) / ST) + 1
X, Z = np.meshgrid(np.linspace(X0, X1, nx), np.linspace(Z0, Z1, nz))
PD = pathdist(X, Z)
wob = noise(nz, nx, 6, 3, 1) * 5
zs = Z + wob * ss(14, 4, PD) * 0 + wob * ss(2, 12, PD)
beach = np.interp(zs, [2, 8, 24, 38, 44, 60, 90], [2.9, 2.4, 1.05, 0, -.8, -3.5, -9])
t = ss(1, -17, zs)
bluff = beach * (1 - t) + 11 * t + noise(nz, nx, 22, 3, 2) * 1.6 * np.sin(np.pi * t)
h = np.where(zs < 2, bluff, beach) + noise(nz, nx, 14, 3, 3) * 1.1 * ss(-14, -30, Z) + noise(nz, nx, 40, 2, 4) * .16 * ss(34, 24, Z)
h += ss(-95, -150, Z) * (9 + 7 * noise(nz, nx, 5, 2, 5)) + ss(88, 150, np.abs(X)) * ss(5, -40, Z) * (7 + 6 * noise(nz, nx, 5, 2, 6))
ramp = np.interp(Z, [-27, -20, -4, 6, 24, 38, 44, 60, 90], [11, 10, 4.6, 2.5, 1.05, 0, -.8, -3.5, -9])
w = ss(9.5, 3.2, PD) * ss(-99, -90, Z)
h = h * (1 - w) + ramp * w
td = np.hypot(X - TOWER[0], Z - TOWER[1])
w = ss(17, 9, td); h = h * (1 - w) + 11.8 * w
craters = []
tries = 0
while len(craters) < 74 and tries < 5000:
    tries += 1
    x, z, r = random.uniform(-85, 85), random.uniform(-88, 34), random.uniform(1.5, 3.3)
    if random.random() < .35: z = random.uniform(-18, 34)
    if math.hypot(x - TOWER[0], z - TOWER[1]) < 13 or any(math.hypot(x - a, z - b) < r + c + .5 for a, b, c in craters):
        continue
    craters.append((x, z, r))
for x, z, r in craters:
    d = np.hypot(X - x, Z - z) / r
    h += (-.36 * r * (1 - ss(0, 1, d)) + .16 * np.exp(-((d - 1.05) / .28) ** 2)) * .8


def hat(x, z):
    fx, fz = (x - X0) / ST, (z - Z0) / ST
    i, j = int(np.clip(fx, 0, nx - 2)), int(np.clip(fz, 0, nz - 2)); fx -= i; fz -= j
    return float((h[j, i] * (1 - fx) + h[j, i + 1] * fx) * (1 - fz) + (h[j + 1, i] * (1 - fx) + h[j + 1, i + 1] * fx) * fz)


def pd1(x, z):
    return float(pathdist(np.array([[x]], float), np.array([[z]], float))[0, 0])


# ---------------------------------------------------------------- campos e objetos
seeds = []
while len(seeds) < 34:
    p = (random.uniform(-150, 150), random.uniform(-150, -20))
    if all(math.hypot(p[0] - q[0], (p[1] - q[1]) * 1.3) > 27 for q in seeds) or random.random() < .002:
        seeds.append(p)
props = []


def put(n, x, z, ry=0, s=1.0, rad=0, dy=0):
    props.append([n, round(x, 2), round(hat(x, z) + dy, 2), round(z, 2), round(ry, 3), round(s, 2), rad])


def free(x, z, r):
    return all(math.hypot(x - p[1], z - p[3]) > r + p[6] for p in props)


for n, x, z, ry, s, r in (('church', -72, -70, .5, 1, 9), ('house1', -58, -58, .9, 1, 5.5), ('house2', -76, -50, .2, 1, 5.5), ('house1', -88, -62, 1.7, 1, 5.5),
                          ('house2', -60, -86, -.5, 1, 5.5), ('house1', 68, -62, -.7, 1, 5.5), ('house2', 80, -76, -1.4, 1, 5.5), ('house1', 64, -84, -2.4, 1, 5.5),
                          ('house1', -86, -88, 2.4, 1, 5.5), ('house2', 84, -14, -.2, 1, 5.5), ('house2', -84, -16, .3, 1, 5.5)):
    put(n, x, z, ry, s, r)
for i in range(len(seeds)):
    for j in range(i + 1, len(seeds)):
        a, b = np.array(seeds[i]), np.array(seeds[j]); m = (a + b) / 2; d = b - a; L = np.linalg.norm(d); u = np.array([-d[1], d[0]]) / L
        for k in range(-12, 13):
            p = m + u * k * 6.4
            D = sorted(math.hypot(p[0] - s[0], p[1] - s[1]) for s in seeds)
            if abs(D[0] - math.hypot(*(p - a))) > .01 or D[2] - D[0] < 1.5: continue
            if not (-140 < p[0] < 140 and -140 < p[1] < -24): continue
            core = abs(p[0]) < 56 and p[1] > -92
            if pd1(*p) < 8 or math.hypot(p[0], p[1] + 50) < 25 or (core and random.random() < .45) or not free(p[0], p[1], 2): continue
            put('hedge', p[0], p[1], -math.atan2(u[1], u[0]), random.uniform(.9, 1.1), 2.6)
            if random.random() < (.18 if core else .5):
                q = p + d / L * random.uniform(-2.5, 2.5); put(random.choice(['tree1', 'tree2', 'tree3']), q[0], q[1], random.uniform(0, 6), random.uniform(.8, 1.2), 1.6)
n = 0
while n < 170:
    x, z = random.uniform(-146, 146), random.uniform(-146, -20)
    if (abs(x) < 60 and z > -96) or pd1(x, z) < 6 or not free(x, z, 1): n += .05; continue
    put(random.choice(['tree1', 'tree2', 'tree3', 'tree1']), x, z, random.uniform(0, 6), random.uniform(.8, 1.35), 1.6); n += 1
for _ in range(400):
    x, z = random.uniform(-110, 110), random.uniform(-110, -1)
    if pd1(x, z) < 6 or math.hypot(x, z + 50) < 16 or not free(x, z, 1): continue
    if abs(x) < 60 and random.random() < .6: continue
    put(random.choice(['bush', 'bush', 'rock']), x, z, random.uniform(0, 6), random.uniform(.6, 1.3), 0)
for x, z, r in ((-66, -36, 1), (-70, -33, 2.4), (-63, -31, 4), (72, -40, .5), (76, -36, 3), (-30, -98, 2), (60, -48, 1.4)):
    if free(x, z, 1.5): put('cow', x, z, r, 1, 1.2)
for x in np.arange(-117, 118, 6.05):
    if pd1(x, 4.2) < 6.5: continue
    put('seawall', x, 4.2, 0, 1, 2, -.3)
for row, (z, kinds, st) in enumerate(((33, ['gate'], 9.5), (28.5, ['beam'], 7), (22, ['hedgehog'], 5.2), (16.5, ['hedgehog'], 6.3))):
    for x in np.arange(-100, 101, st):
        x += random.uniform(-1.3, 1.3); zz = z + random.uniform(-1.4, 1.4)
        if pd1(x, zz) < 4.6 or random.random() < .12: continue
        k = random.choice(kinds); put(k, x, zz, random.uniform(-.25, .25) if k != 'hedgehog' else random.uniform(0, 6), random.uniform(.9, 1.1), 1.1, -.1)
for x in np.arange(-100, 101, 4.3):
    z = -1.5 + 1.2 * math.sin(x)
    if pd1(x, z) > 6.5 and random.random() < .75: put('fence', x, z, random.uniform(-.1, .1), 1, 0)
for x, z, r in ((-13, -57, .4), (12.5, -56, 2), (-14, -44, 1.2), (14, -44, .2), (-56, -50, 1)):
    if free(x, z, 1.5): put('crates', x, z, r, 1, 1.6)
for _ in range(60):
    x, z = random.uniform(-100, 100), random.uniform(6, 36)
    if pd1(x, z) > 4 and free(x, z, .5): put('rock', x, z, random.uniform(0, 6), random.uniform(.25, .7), 0)

json.dump({'x0': X0, 'z0': Z0, 'step': ST, 'nx': nx, 'nz': nz, 'tower': [TOWER[0], round(hat(*TOWER), 2), TOWER[1]],
           'heights': [int(round(v * 100)) for v in h.flatten()],
           'lanes': {k: [[round(float(a), 2), round(float(b), 2)] for a, b in P] for k, P in paths.items()},
           'props': props}, open(os.path.join(OUT, 'terrain.json'), 'w'), separators=(',', ':'))
print('PROPS', len(props))

# ---------------------------------------------------------------- textura
W, H = 4096, int(4096 * (Z1 - Z0) / (X1 - X0))


def L(hx):
    return np.array([int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


Xf, Zf = np.meshgrid(np.linspace(X0, X1, W, dtype=np.float32), np.linspace(Z0, Z1, H, dtype=np.float32))
hf = upsample(h.astype(np.float32), H, W)
gz, gx = np.gradient(h, ST); slope = upsample(np.hypot(gx, gz).astype(np.float32), H, W)
cx, cz = np.meshgrid(np.linspace(X0, X1, 1200), np.linspace(Z0, Z1, 960)); pdf = upsample(pathdist(cx, cz).astype(np.float32), H, W)
n1, n2, n3 = noise(H, W, 18, 6, 11), noise(H, W, 90, 5, 12), noise(H, W, 700, 3, 13, .7)
C = np.empty((H, W, 3), np.float32)


def mix(col, k):
    global C
    k = np.clip(k, 0, 1)[..., None]
    C = C * (1 - k) + (L(col) if isinstance(col, str) else col) * k


C[:] = L('#dcc596')
mix('#c9ad78', .5 + n1 * 1.2); mix('#ead9b0', n2 * 1.6)
rip = np.sin(Zf * 5.2 + n1 * 9 + n2 * 3) * .5 + .5; mix('#c2a774', rip * .35 * ss(6, 14, Zf))
mix('#9a845c', ss(1.0, .15, hf + n1 * .35)); mix('#7f7556', ss(.1, -1.2, hf)); mix('#4f6a64', ss(-1.0, -5, hf))
sh = ss(5, 7, Zf + n1 * 3) * ss(14, 9.5, Zf + n1 * 3); mix('#a89d88', sh * (.55 + n3)); mix('#e2dac6', sh * ss(.3, .55, n3)); mix('#6f675a', sh * ss(-.3, -.55, n3))
# falésia e capim de duna
g = ss(4, -4, Zf + n1 * 6 + n2 * 4); mix('#8c9150', g); mix('#6f7c3f', g * (.4 + n1 * 1.4)); mix('#b3aa66', g * ss(.1, .5, n2) * .8)
mix('#b08f5e', ss(.42, .75, slope + n2 * .3) * ss(6, 0, Zf)); mix('#8d6f47', ss(.6, .95, slope + n2 * .35) * ss(6, 0, Zf) * .8)
# colcha de retalhos do bocage
s = np.array(seeds, np.float32)
gx_, gz_ = np.meshgrid(np.linspace(X0, X1, 1500, dtype=np.float32), np.linspace(Z0, Z1, 1200, dtype=np.float32))
d1 = np.full(gx_.shape, 1e9, np.float32); idx = np.zeros(gx_.shape, np.int32)
for i, (a, b) in enumerate(s):
    d = (gx_ - a) ** 2 + (gz_ - b) ** 2; m = d < d1; d1 = np.where(m, d, d1); idx = np.where(m, i, idx)
yi = np.linspace(0, 1199, H).astype(int); xi = np.linspace(0, 1499, W).astype(int); idx = idx[yi][:, xi]
pal = np.array([L(c) for c in ('#7f8a4c', '#939455', '#6f7c48', '#c0a868', '#9a865c', '#858f50', '#afa264')])
kind = np.array([random.choice([0, 1, 2, 2, 3, 4, 5, 6, 0]) for _ in seeds]); ang = np.array([random.uniform(0, math.pi) for _ in seeds], np.float32)
kk, aa = kind[idx], ang[idx]
fld = ss(-20, -29, Zf + n1 * 8) * ss(13, 22, np.hypot(Xf, Zf + 50) + n1 * 5)
mix(pal[kk], fld * .85)
fur = np.sin((Xf * np.cos(aa) + Zf * np.sin(aa)) * 3.6 + n2 * .8) * .5 + .5
C *= 1 - (fur * fld * np.where((kk == 3) | (kk == 4) | (kk == 6), .22, .05))[..., None]
mix('#5f7038', fld * ss(.15, .6, n1) * .5)
# caminhos
e = pdf + n1 * 1.4 + n2 * .8
road = ss(4.4, 2.4, e); on = ss(12, 0, Zf)
mix('#a98d61', road * (.35 + .6 * on)); mix('#8a7049', road * (ss(.65, .2, np.abs(pdf - 1.15 + n2 * .2)) * .7) * (.45 + .5 * on)); mix('#bca173', ss(.7, .1, pdf + n2 * .5) * .35 * on)
apron = ss(15, 9, np.hypot(Xf, Zf + 50) + n1 * 3 + n2 * 2); mix('#a59272', apron * .85); mix('#8c7a5d', apron * ss(0, .4, n2) * .6)
for x, z, r in craters:
    j0, j1 = [int(np.clip((v - Z0) / (Z1 - Z0) * H, 0, H)) for v in (z - r * 3, z + r * 3)]; i0, i1 = [int(np.clip((v - X0) / (X1 - X0) * W, 0, W)) for v in (x - r * 3, x + r * 3)]
    if j1 <= j0 or i1 <= i0: continue
    sl = (slice(j0, j1), slice(i0, i1)); d = np.hypot(Xf[sl] - x, Zf[sl] - z) / r; th = np.arctan2(Zf[sl] - z, Xf[sl] - x)
    ray = .5 + .5 * np.sin(th * 11 + n2[sl] * 5)
    for col, k in ((('#7a6242' if z < 3 else '#a48c61'), ss(2.4 , .8, d + n2[sl] * .5 - ray * .4) * .8), ('#5d4c36' if z < 3 else '#83704f', ss(1.0, .2, d + n2[sl] * .5) * .75)):
        k = np.clip(k, 0, 1)[..., None]; C[sl] = C[sl] * (1 - k) + L(col) * k
b = h.copy()
for _ in range(10):
    q = np.pad(b, 1, mode='edge'); b = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + b) / 5
C *= np.clip(1 + upsample(np.clip(h - b, -.8, .8).astype(np.float32), H, W) * .5, .6, 1.25)[..., None]
C *= (1 + n3 * .10 + n2 * .07)[..., None]
img = bpy.data.images.new('terrain', W, H); buf = np.ones((H, W, 4), np.float32); buf[..., :3] = np.clip(C, 0, 1)[::-1]; img.pixels.foreach_set(buf.ravel())
sc = bpy.context.scene; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 86; sc.view_settings.view_transform = 'Standard'
img.filepath_raw = os.path.join(OUT, 'terrain.jpg'); img.file_format = 'JPEG'; img.save(quality=86)
print('OK', os.path.getsize(os.path.join(OUT, 'terrain.jpg')))

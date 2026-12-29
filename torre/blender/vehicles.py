"""Blindados, embarcações e aviões."""
from lib import *
from infantry import crew, STEEL, DARK, WOOD

OD, OD2, ODL = '#6b7044', '#596038', '#7d8152'
YEL, YEL2, GRN = '#b59a62', '#9c8350', '#69704a'
RUB, TRK = '#2b2a28', '#5a544a'
NAVY, NAVY2, DECK = '#7d8f9c', '#5f7280', '#8b7a5e'


def stadium(pts, step):
    """Pontos igualmente espaçados e tangentes de uma linha fechada (z, y)."""
    P = [Vector(p) for p in pts]
    n = len(P)
    L = [(P[(i + 1) % n] - P[i]).length for i in range(n)]
    tot = sum(L)
    k = int(tot / step)
    out, i, acc = [], 0, 0
    for j in range(k):
        d = tot * j / k
        while d > acc + L[i]:
            acc += L[i]; i += 1
        a, b = P[i], P[(i + 1) % n]
        t = (b - a).normalized()
        out.append((a + t * (d - acc), t))
    return out


def arcpts(cz, cy, r, a0, a1, n):
    return [(cz + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * r, cy + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r) for i in range(n + 1)]


def track(b, x, path, w, wheels, step=.27, wc=OD2):
    b.ext(path, w * .82, (x, 0, 0), col='#33302b', r=.9)
    for p, t in stadium(path, step):
        a = math.degrees(math.atan2(-t.y, t.x))
        b.box(w, .085, step * .74, (x, p.y, p.x), (a, 0, 0), TRK, .55, bev=.015)
    s = 1 if x > 0 else -1
    for z, y, r in wheels:
        x0 = x + s * w * .30
        b.tube((x0, y, z), (x0 + s * w * .24, y, z), r, seg=14, col=RUB)
        b.tube((x0, y, z), (x0 + s * w * .28, y, z), r * .78, seg=14, col=wc)
        b.tube((x0, y, z), (x0 + s * w * .34, y, z), r * .28, seg=8, col=wc)


def gun(b, L, r, col, z0=0, brake=False, r1=None):
    b.tube((0, 0, z0), (0, 0, z0 + L * .35), r * 1.35, r * 1.2, 10, col)
    b.tube((0, 0, z0 + L * .3), (0, 0, z0 + L), r, r1 or r * .82, 10, col)
    if brake:
        b.tube((0, 0, z0 + L - .02), (0, 0, z0 + L + .34), r * 1.7, r * 1.5, 10, col)
        for sx in (-1, 1):
            b.box(.04, r * 1.3, .12, (sx * r * 1.55, 0, z0 + L + .16), col=DARK, bev=.004)
    b.tube((0, 0, z0 + L + (.33 if brake else -.01)), (0, 0, z0 + L + (.35 if brake else .012)), r * .6, seg=8, col='#0c0c0c')


def sherman(name='sherman'):
    m = Model(name, True, 1.6, ('#8a7656', 1.3))
    h = m.part('hull')
    path = arcpts(2.45, .78, .42, 70, -60, 4) + [(1.9, .05), (-1.9, .05)] + arcpts(-2.5, .72, .38, -120, -260, 4) + [(-1.6, 1.12), (1.7, 1.16)]
    for sx in (-1, 1):
        track(h, sx * 1.14, path, .62, [(z, .36, .31) for z in (-1.85, -1.2, -.4, .25, 1.05, 1.7)] + [(2.45, .78, .34), (-2.5, .72, .3)])
        for z in (-1.5, -.05, 1.38):
            h.box(.22, .45, .5, (sx * 1.38, .66, z), col=OD2, bev=.05)
        for z in (-1.1, .3, 1.5):
            h.tube((sx * 1.0, 1.05, z), (sx * 1.42, 1.05, z), .1, seg=8, col=OD2)
    h.box(1.68, .85, 4.9, (0, .85, -.05), col=OD2)
    h.tube((-.84, .92, 2.42), (.84, .92, 2.42), .47, seg=16, col=OD)
    h.ext([(2.5, 1.2), (1.75, 2.02), (-2.1, 2.02), (-2.75, 1.85), (-2.85, 1.2)], 2.86, col=OD, bev=.07)
    for sx in (-1, 1):
        h.box(.5, .2, .46, (sx * .55, 2.0, 1.55), (-6, 0, 0), OD, bev=.07)
        h.box(.62, .05, .55, (sx * 1.14, 1.27, 2.62), (10, 0, 0), OD, bev=.01)
        h.tube((sx * .95, 1.58, 2.25), (sx * .95, 1.6, 2.42), .09, seg=10, col='#d8d3b8', r=.3)
        h.star(.36, (sx * 1.44, 1.62, -.4), (0, 90 * sx, 0))
        h.box(.42, .34, 1.1, (sx * 1.05, 2.18, -1.9), (0, 0, 0), '#8a7c56', bev=.12)
    h.sph(.14, .14, .14, (-.62, 1.62, 2.12), 8, 6, OD2); h.tube((-.62, 1.62, 2.15), (-.62, 1.66, 2.6), .025, seg=6, col=DARK)
    h.box(1.5, .06, 1.2, (0, 2.04, -1.55), col=OD2, bev=.01)
    for i in range(6):
        h.box(1.3, .05, .07, (0, 2.08, -2.0 + i * .18), col='#474c2e', bev=.01)
    for i in range(3):
        h.sandbag((-.55 + i * .55, 1.42 , 2.42), 0, .9, '#a2946a')
    h.tube((-1.3, 2.08, .5), (-1.3, 2.08, -1.1), .035, seg=6, col=WOOD); h.box(.2, .04, .26, (-1.3, 2.08, .62), col=STEEL)
    h.star(.55, (0, 2.075, -1.15), (-90, 0, 0))
    t = m.part('turret', (0, 2.05, .15))
    t.lathe([(.95, 0), (1.05, .12), (1.02, .38), (.86, .62), (.55, .72), (.02, .74)], 20, OD, m=S(.98, 1, 1.12))
    t.box(1.2, .52, .85, (0, .36, -.98), col=OD, bev=.14)
    t.box(.95, .5, .35, (0, .33, 1.05), col=OD, bev=.1); t.box(.6, .38, .25, (0, .33, 1.22), col=OD2, bev=.08)
    t.tube((-.38, .7, -.15), (-.38, .8, -.15), .33, seg=14, col=OD2); t.tube((.4, .68, .1), (.4, .75, .1), .27, seg=14, col=OD2)
    for sx in (-1, 1):
        t.star(.3, (sx * 1.0, .36, .1), (-10, 90 * sx, 0))
    t.tube((-.38, .8, .2), (-.38, 1.12, .2), .035, seg=6, col=DARK); t.tube((-.38, 1.14, -.15), (-.38, 1.16, 1.0), .03, seg=6, col=DARK); t.box(.12, .14, .5, (-.38, 1.14, 0), col=DARK)
    t.box(.16, .16, .2, (-.55, 1.12, .05), col='#5d6138')
    t.tube((.45, .6, -.9), (.55, 2.3, -1.15), .014, seg=4, col=DARK)
    crew(t, 'us', (-.38, -.45, -.18), 0, None, 'stand', s=.9)
    g = m.part('gun', (0, 2.38, 1.45)); gun(g, 1.75, .095, OD)
    return m


def crocodile():
    m = Model('croc', True, 1.6, ('#8a7656', 1.3))
    c, c2 = '#5f6844', '#4e5638'
    h = m.part('hull')
    path = arcpts(2.75, 1.05, .5, 90, -50, 5) + [(1.9, .05), (-2.3, .05)] + arcpts(-2.95, .95, .5, -130, -270, 5)
    for sx in (-1, 1):
        track(h, sx * 1.22, path, .6, [(z, .3, .22) for z in (-2.2, -1.7, -1.2, -.7, -.2, .3, .8, 1.3, 1.8)] + [(2.75, 1.05, .34), (-2.95, .95, .34)], wc=c2)
        h.box(.1, .55, 4.5, (sx * 1.54, 1.05, -.1), col=c, bev=.02)
        h.box(.5, .32, .7, (sx * 1.24, 1.25, .1), col=c2)
        h.box(.62, .06, 5.2, (sx * 1.22, 1.62, -.1), col=c, bev=.015)
        h.star(.28, (sx * 1.61, 1.08, -.8), (0, 90 * sx, 0))
    h.box(1.85, 1.35, 5.2, (0, 1.05, -.15), col=c)
    h.box(1.8, .5, .8, (0, 1.75, 1.6), (0, 0, 0), c, bev=.05)
    h.sph(.2, .2, .2, (.45, 1.3, 2.42), 10, 6, c2); h.tube((.45, 1.3, 2.45), (.45, 1.32, 3.15), .06, seg=8, col=DARK, r=.4); h.tube((.45, 1.32, 3.1), (.45, 1.32, 3.25), .1, seg=8, col=STEEL)
    for i in range(5):
        h.box(1.5, .05, .1, (0, 1.76, -2.3 + i * .22), col='#3d4430')
    # reboque blindado de combustível
    h.tube((0, .8, -2.8), (0, .7, -3.9), .07, seg=6, col=DARK)
    h.box(1.9, .95, 1.7, (0, 1.05, -4.6), col=c, bev=.2)
    for sx in (-1, 1):
        h.tube((sx * 1.0, .5, -4.6), (sx * 1.28, .5, -4.6), .5, seg=16, col=RUB); h.tube((sx * 1.0, .5, -4.6), (sx * 1.31, .5, -4.6), .28, seg=12, col=c2)
    t = m.part('turret', (0, 1.75, .15))
    t.box(1.65, .72, 1.9, (0, .36, -.1), col=c, bev=.12, top=(.92, .95))
    t.box(.9, .5, .25, (0, .36, .95), col=c2, bev=.08)
    t.tube((-.35, .72, -.3), (-.35, .9, -.3), .32, seg=14, col=c2); t.tube((.4, .72, 0), (.4, .77, 0), .24, seg=12, col=c2)
    t.box(1.2, .45, .4, (0, .4, -1.2), col='#8a7c56', bev=.06)
    t.tube((.6, .7, -.8), (.65, 2.2, -1.0), .014, seg=4, col=DARK)
    g = m.part('gun', (0, 2.1, 1.2)); gun(g, 1.7, .08, c)
    return m


def panzer():
    m = Model('panzer', True, 1.6, ('#7a684a', 1.2))
    h = m.part('hull')
    path = arcpts(2.55, .85, .36, 85, -70, 4) + [(2.0, .05), (-2.0, .05)] + arcpts(-2.6, .75, .33, -110, -265, 4) + [(-1.0, 1.1), (1.0, 1.12)]
    for sx in (-1, 1):
        track(h, sx * 1.12, path, .56, [(-1.85 + i * .53, .3, .245) for i in range(8)] + [(2.55, .85, .3), (-2.6, .75, .26)], wc=YEL2)
        h.box(.68, .05, 5.6, (sx * 1.14, 1.27, 0), col=YEL, bev=.01)
        for i in range(5):       # saias laterais
            h.box(.045, .72, .98, (sx * 1.52, 1.18, -2.0 + i * 1.0), (0, 0, -sx * 3), [YEL, GRN, YEL, '#a88c55', GRN][i], bev=.01)
        h.cross(.44, (sx * 1.38, 1.62, -.9), (0, 90 * sx, 0))
    h.box(1.62, .8, 5.0, (0, .85, 0), col=YEL2)
    h.ext([(2.75, .75), (2.62, 1.15), (1.85, 1.32), (1.7, 1.95), (-2.0, 1.95), (-2.7, 1.7), (-2.75, .8)], 1.68, col=YEL, bev=.04)
    h.box(2.7, .62, 3.5, (0, 1.6, -.1), col=YEL, bev=.05)
    h.box(2.5, .5, .9, (0, 1.55, -2.1), col=GRN, bev=.05)
    h.box(.5, .16, .06, (.55, 1.68, 1.68), col=DARK, bev=.02)
    h.sph(.16, .16, .16, (-.6, 1.62, 1.66), 8, 6, YEL2); h.tube((-.6, 1.62, 1.7), (-.6, 1.62, 2.1), .025, seg=6, col=DARK)
    for i in range(4):
        h.box(.34, .13, .3, (-.7 + i * .46, 1.12, 2.5), (-62, 0, 0), TRK, .55, bev=.03)
    h.tube((-1.05, 1.42, 2.15), (-1.05, 1.42, 2.32), .1, seg=10, col=DARK)
    h.tube((-.9, 1.35, -2.72), (.9, 1.35, -2.72), .2, seg=12, col='#5b4a3a')
    for sx in (-1, 1):
        h.box(.55, .04, .8, (sx * .55, 1.95, -1.9), col=YEL2, bev=.01)
    t = m.part('turret', (0, 1.95, .2))
    t.ext([(1.0, 0), (.95, .62), (-1.0, .68), (-1.15, 0)], 1.6, col=YEL, bev=.12)
    t.box(.75, .45, .3, (0, .34, 1.05), col=YEL2, bev=.08)
    t.box(1.1, .42, .5, (0, .36, -1.35), col=GRN, bev=.05)
    for sx in (-1, 1):
        t.box(.04, .66, 2.3, (sx * 1.12, .36, -.45), (0, sx * 5, 0), YEL if sx > 0 else '#a88c55', bev=.01)
        t.cross(.36, (sx * 1.15, .38, -.7), (0, 90 * sx, 0))
    t.box(1.7, .6, .04, (0, .36, -1.72), col=YEL, bev=.01)
    t.tube((0, .66, -.45), (0, .95, -.45), .36, seg=16, col=YEL2)
    for k in range(5):
        a = k * 72
        t.box(.18, .1, .06, (math.sin(math.radians(a)) * .35, .85, -.45 + math.cos(math.radians(a)) * .35), (0, a, 0), DARK, bev=.01)
    crew(t, 'ger', (0, -.42, -.5), 0, None, 'stand', s=.88)
    g = m.part('gun', (0, 2.29, 1.35)); gun(g, 2.3, .085, YEL, brake=True)
    return m


# ------------------------------------------------------------ embarcações
def lcvp():
    m = Model('lcvp', False, 1.6)
    c, c2 = '#74808a', '#5d6a74'
    h = m.part('hull')
    prof = [(3.6, 0), (3.6, 1.55), (-4.2, 1.35), (-4.2, -.25), (2.4, -.25)]
    for sx in (-1, 1):
        h.ext(prof, .22, (sx * 1.6, 0, 0), col=c, bev=.03)
        h.box(.34, .12, 7.8, (sx * 1.6, 1.47, -.3), (1.45, 0, 0), c2, bev=.03)
        for i in range(6):
            h.box(.1, 1.2, .1, (sx * 1.45, .75, -3.2 + i * 1.2), col='#8d7c5c', bev=.01)
        h.box(.03, .4, .8, (sx * 1.725, .95, 2.4), col='#dcd9cc', bev=.002)
    h.ext([(3.55, 0), (2.4, -.25), (-4.2, -.25), (-4.2, .02), (3.5, .1)], 3.1, col='#8d7c5c')
    h.box(3.2, 1.6, .2, (0, .55, -4.15), col=c)
    h.box(3.1, .1, 1.3, (0, 1.1, -3.5), col=c2)
    h.box(1.0, .75, .7, (.9, 1.35, -3.2), col=c2); h.box(.8, .25, .05, (.9, 1.55, -2.84), col='#20282c', r=.2)
    crew(h, 'us', (.0, .35, -3.2), 0, None, 'stand')
    for sx in (-1, 1):
        h.tube((sx * 1.1, 1.0, -3.7), (sx * 1.1, 1.75, -3.7), .05, seg=6, col=DARK); h.tube((sx * 1.1, 1.75, -3.7), (sx * 1.1, 1.8, -3.0), .04, seg=6, col=DARK)
        h.lathe([(.4, 0), (.42, .3), (.36, .5)], 12, c2, m=T(sx * 1.1, 1.1, -3.7))
    h.tube((-1.35, 1.2, -4.0), (-1.35, 3.1, -4.1), .03, seg=6, col=WOOD)
    h.box(.03, .5, .8, (-1.35, 2.8, -4.5), col='#c9c4b2', bev=.002); h.box(.034, .24, .34, (-1.35, 2.92, -4.28), col='#2c3f6b', bev=.002)
    for k in range(3):
        h.box(.036, .07, .8 if k else .44, (-1.35, 2.62 + k * .15, -4.5 if k < 2 else -4.68), col='#9d2f2a', bev=.002)
    r = m.part('ramp', (0, .0, 3.55))
    r.box(3.0, 1.75, .14, (0, .88, .02), col=c, bev=.03)
    for i in range(6):
        r.box(2.7, .06, .06, (0, .25 + i * .26, -.07), col=c2)
    r.box(1.2, .22, .05, (0, 1.4, .08), col='#20282c', bev=.01)
    return m


def lct():
    m = Model('lct', False, 2)
    c, c2 = '#6f7d88', '#586670'
    h = m.part('hull')
    prof = [(6.2, 0), (6.6, 1.9), (-7.4, 1.7), (-7.4, -.4), (4.6, -.4)]
    for sx in (-1, 1):
        h.ext(prof, .7, (sx * 2.35, 0, 0), col=c, bev=.06)
        h.box(.8, .1, 13.6, (sx * 2.35, 1.82, -.4), (.8, 0, 0), c2, bev=.02)
        for i in range(7):
            h.tube((sx * 2.68, 1.8, -5.5 + i * 1.8), (sx * 2.68, 2.5, -5.5 + i * 1.8), .035, seg=5, col=DARK)
        h.tube((sx * 2.68, 2.5, -5.6), (sx * 2.68, 2.55, 5.3), .025, seg=5, col=DARK)
    h.ext([(6.2, .02), (4.6, -.4), (-7.4, -.4), (-7.4, .12), (6.1, .12)], 4.1, col='#7d725c')
    h.box(5.2, 2.2, 3.0, (0, .9, -6.2), col=c, bev=.1)
    h.box(2.4, 1.5, 1.8, (0, 2.7, -6.2), col='#8696a1', bev=.06)
    h.box(2.1, .35, .06, (0, 3.0, -5.28), col='#1f292e', r=.2)
    h.tube((0, 3.4, -6.6), (0, 6, -6.7), .05, seg=6, col=DARK); h.box(.8, .05, .05, (0, 5.2, -6.65), col=DARK)
    for sx in (-1, 1):
        h.tube((sx * 1.9, 2.0, -6.4), (sx * 1.9, 2.7, -6.4), .5, .45, 12, c2); h.tube((sx * 1.9, 2.8, -6.4), (sx * 1.9, 3.2, -5.0), .05, seg=6, col=DARK)
        h.box(.03, .7, 1.1, (sx * 2.715, .95, 4.3), col='#dcd9cc', bev=.002)
    r = m.part('ramp', (0, .1, 6.3))
    r.box(3.9, 2.3, .2, (0, 1.12, .02), col=c, bev=.04)
    for i in range(7):
        r.box(3.5, .08, .08, (0, .25 + i * .3, -.12), col=c2)
    return m


def hullrings(L, W, D, sheer, n=13, bow=.32, y1=0):
    """Casco de navio com proa em lâmina e popa redonda; +z é a proa."""
    rings = []
    for i in range(n):
        t = i / (n - 1)
        z = -L / 2 + L * t
        w = 1 if t < 1 - bow else max(0, math.cos((t - (1 - bow)) / bow * math.pi / 2)) ** .8
        if t < .14:
            w = math.sqrt(max(0, 1 - ((.14 - t) / .14) ** 2)) * .35 + .62
        w = max(w, .02) * W / 2
        top = y1 + sheer * max(0, (t - .45) / .55) ** 2
        rings.append([(-w, top, z), (-w * .93, -D * .35, z * (1 if t < .9 else .985)), (-w * .6, -D, z * .97), (w * .6, -D, z * .97), (w * .93, -D * .35, z * (1 if t < .9 else .985)), (w, top, z)])
    return rings


def nturret(m, name, pos, w, guns, L, r, col=NAVY):
    t = m.part(name, pos)
    t.tube((0, -.6, 0), (0, .05, 0), w * .42, seg=16, col=NAVY2)
    t.box(w, w * .38, w * 1.15, (0, w * .2, -w * .1), col=col, bev=w * .06, top=(.9, .85), sh=(0, -w * .06))
    for i in range(guns):
        x = (i - (guns - 1) / 2) * w * .3
        t.tube((x, w * .22, w * .4), (x, w * .22 + L * .1, w * .4 + L), r * 1.2, r * .8, 8, col)
        t.tube((x, w * .22 + L * .1, w * .4 + L - .02), (x, w * .22 + L * .1 + .005, w * .4 + L + .03), r * .55, seg=8, col='#101214')
    for sx in (-1, 1):
        t.box(.3, .2, .3, (sx * w * .5, w * .26, -w * .4), col=NAVY2, bev=.05)


def destroyer():
    m = Model('destroyer', False, 3)
    h = m.part('hull')
    rr = hullrings(34, 4.4, 2.2, 1.4, y1=1.3)
    h.loft(rr, NAVY, .7, False)
    h.loft([[(x * .97, y + .06, z * .985) for x, y, z in (r[0], r[5])] + [(r[5][0] * .97, r[5][1] - .05, r[5][2] * .985), (r[0][0] * .97, r[0][1] - .05, r[0][2] * .985)] for r in rr], '#6d6a5e', .9, False)
    h.box(3.0, 1.3, 5.5, (0, 2.0, 4.8), col=NAVY); h.box(2.6, 1.2, 3.4, (0, 3.2, 4.6), col='#8b9ca8'); h.box(2.2, .9, 2.0, (0, 4.2, 4.4), col=NAVY)
    h.box(2.0, .3, .06, (0, 4.3, 5.42), col='#1c262b', r=.2); h.box(2.4, .3, .06, (0, 3.45, 6.32), col='#1c262b', r=.2)
    h.tube((0, 4.6, 3.6), (0, 10.5, 3.0), .12, .06, 8, NAVY2); h.box(2.6, .08, .08, (0, 8.2, 3.25), col=NAVY2); h.box(1.3, .5, .1, (0, 9.6, 3.1), col=DARK)
    h.tube((0, 4.5, 5), (0, 5.5, 5), .6, .5, 12, NAVY2)
    for z in (1.0, -3.6):
        h.push(T(0, 1.9, z) @ R(-8, 0, 0)); h.lathe([(.85, -.5), (.85, 2.6), (.92, 2.62), (.92, 2.9), (.7, 2.92), (.7, 2.4)], 14, NAVY, m=S(.8, 1, 1.25)); h.pop()
        h.box(2.4, .9, 3.2, (0, 1.9, z), col=NAVY2)
    h.box(2.4, 1.1, 3.0, (0, 1.95, -7.8), col=NAVY)
    for sx in (-1, 1):
        h.box(.5, .4, 2.6, (sx * 1.6, 3.0, -.8), (0, 0, 0), '#cfc9b6', bev=.18)
        for i in range(12):
            h.tube((sx * (2.05 if i < 8 else 2.05 - (i - 7) * .3), 1.3 + max(0, i - 6) * .13, -14 + i * 2.35), (sx * (2.05 if i < 8 else 2.05 - (i - 7) * .3), 2.1 + max(0, i - 6) * .13, -14 + i * 2.35), .03, seg=4, col=NAVY2)
        h.tube((sx * 1.3, 2.6, -7.0), (sx * 1.6, 3.2, -6.2), .06, seg=6, col=DARK)
        h.box(.05, .8, .5, (sx * 1.72, .6, 12.4), (0, sx * 12, 0), '#e4e2d8', bev=.01)
    nturret(m, 'tA', (0, 2.1, 9.6), 2.0, 1, 2.6, .13); nturret(m, 'tB', (0, 2.0, -11.2), 2.0, 1, 2.6, .13)
    return m


def battleship():
    m = Model('battleship', False, 5)
    h = m.part('hull')
    rr = hullrings(72, 11, 4, 1.8, 15, .36, y1=3)
    h.loft(rr, NAVY, .7, False)
    h.loft([[(x * .97, y + .1, z * .985) for x, y, z in (r[0], r[5])] + [(r[5][0] * .97, r[5][1] - .05, r[5][2] * .985), (r[0][0] * .97, r[0][1] - .05, r[0][2] * .985)] for r in rr], DECK, .9, False)
    h.box(8, 2, 20, (0, 4, 1), col=NAVY, bev=.2); h.box(6.4, 2, 9, (0, 6, 5), col='#8b9ca8', bev=.2); h.box(5, 2, 6, (0, 8, 5.4), col=NAVY, bev=.2); h.box(4, 1.6, 4, (0, 9.8, 5.2), col='#8b9ca8', bev=.15)
    for y, w, z in ((8.4, 4.6, 8.42), (10, 3.6, 7.22)):
        h.box(w, .45, .06, (0, y, z), col='#1c262b', r=.2)
    for sx in (-1, 1):
        for d in (-1, 1):
            h.tube((sx * 1.3, 10, 3 + d), (0, 18, 3), .16, .1, 6, NAVY2)
        for z in (-6, -2.5, 6.5, 9.5):
            h.box(1.7, 1.2, 2, (sx * 4.2, 5.4, z), col=NAVY2, bev=.2); h.tube((sx * 4.9, 5.6, z), (sx * 6.8, 6.1, z + .4), .13, seg=6, col=DARK)
        h.box(1, .8, 5, (sx * 3.4, 5.6, -10), col='#cfc9b6', bev=.3)
    h.box(3, 1.4, 3, (0, 18, 3), col=NAVY, bev=.2); h.box(4.4, .4, .5, (0, 19, 3), col=DARK); h.tube((0, 18, 3), (0, 25, 3), .09, seg=5, col=DARK)
    h.push(T(0, 5, -4)); h.lathe([(2, 0), (1.9, 8), (2.1, 8.1), (2.1, 8.8), (1.6, 8.85), (1.6, 7)], 18, NAVY, m=S(.8, 1, 1.2)); h.pop()
    h.tube((0, 5, -11), (0, 16, -11), .2, .1, 6, NAVY2); h.box(3.4, 1, 3, (0, 11, -11), col=NAVY, bev=.15)
    nturret(m, 'tA', (0, 4.6, 24), 5.6, 3, 7.5, .36); nturret(m, 'tB', (0, 6.6, 16), 5.6, 3, 7.5, .36); nturret(m, 'tC', (0, 4.4, -22), 5.6, 3, 7.5, .36)
    h.tube((0, 3, 16), (0, 6.2, 16), 2.4, seg=16, col=NAVY2)
    return m


# ------------------------------------------------------------ aviões
def oval(w, h, y, z, n=14, k=1.0):
    return [(math.sin(2 * math.pi * i / n) * w, y + math.cos(2 * math.pi * i / n) * h * (k if math.cos(2 * math.pi * i / n) > 0 else 1), z) for i in range(n)]


def foil(x, zf, zb, y, th):
    c = zf - zb
    return [(x, y, zf), (x, y + th * .8, zf - c * .15), (x, y + th, zf - c * .35), (x, y + th * .5, zf - c * .7), (x, y, zb), (x, y - th * .35, zf - c * .6), (x, y - th * .5, zf - c * .2)]


def wing(b, st, cols, r=.7):
    """st = lista de (x, zfrente, ztras, y, espessura)."""
    for sx in (-1, 1):
        b.loft([foil(sx * s[0], *s[1:]) for s in st], cols, r, True)


def prop(m, name, pos, rad, blades=3, spin='#3a3d33', tip='#d3b13a'):
    p = m.part(name, pos)
    p.sph(.16 * rad ** .5, .16 * rad ** .5, .26, (0, 0, .05), 10, 6, spin)
    for i in range(blades):
        p.push(R(0, 0, 360 / blades * i))
        p.box(.13 * rad ** .5, rad * .86, .035, (0, rad * .43, 0), (0, 25, 0), '#25262a', bev=.008); p.box(.13 * rad ** .5, rad * .14, .036, (0, rad * .93, 0), (0, 25, 0), tip, bev=.008)
        p.pop()


def c47():
    m = Model('c47', False, 2)
    b = m.part('body')
    O, U, W, K = '#666b43', '#8c9496', '#e6e3d8', '#1e1f1e'
    zs = [(5.9, .06, .08, -.1), (5.6, .42, .45, -.05), (5.0, .72, .75, .02), (4.2, .9, .98, .1), (3, 1, 1.08, .1), (0, 1, 1.08, .1), (-1.6, .96, 1.02, .12), (-2.1, .92, .98, .14), (-2.6, .87, .93, .16), (-3.1, .82, .88, .18), (-3.6, .76, .82, .21), (-4.1, .7, .75, .24), (-5.6, .42, .48, .38), (-7, .12, .2, .52)]
    seg = [O, O, O, O, O, O, W, K, W, K, W, O, O]
    b.loft([oval(w, h, y, z) for z, w, h, y in zs], seg, .7)
    b.box(1.2, .42, .5, (0, .78, 4.55), (-32, 0, 0), '#22303a', .15, bev=.06)
    for sx in (-1, 1):
        for i in range(6):
            b.box(.04, .26, .3, (sx * 1.0, .35, 2.6 - i * .75), col='#22303a', r=.15, bev=.02)
        b.star(.42, (sx * 1.02, .1, -1.0), (0, 90 * sx, 0))
    b.box(.06, 1.3, .9, (.97, .02, -1.35), (0, 0, 0), '#15170f', bev=.05)
    st = [(0, 1.9, -1.4, -.55, .26), (2.6, 1.85, -1.3, -.5, .24), (3.6, 1.6, -1.15, -.38, .21), (4.1, 1.48, -1.1, -.32, .2), (4.6, 1.36, -1.05, -.26, .19), (5.1, 1.24, -1.0, -.2, .18), (5.6, 1.12, -.95, -.14, .16), (6.1, 1.0, -.9, -.08, .15), (8.2, .45, -.65, .16, .1), (8.9, .05, -.5, .24, .03)]
    wing(b, st, [O, O, W, K, W, K, W, O, O])
    wing(b, [(0, -5.4, -6.9, .5, .09), (2.6, -5.75, -6.75, .55, .06), (3, -6.1, -6.65, .56, .02)], O)
    b.loft([[(x, y, z) for x, z in ((0, zf), (.1, zf - .4), (.07, zb + .4), (0, zb), (-.07, zb + .4), (-.1, zf - .4))] for y, zf, zb in ((.6, -4.6, -7.0), (1.6, -5.4, -7.2), (2.5, -6.1, -7.2), (2.75, -6.5, -7.0))], O, .7)
    for sx in (-1, 1):
        b.loft([oval(.42 * k, .45 * k, -.35, z, 12) for z, k in ((-1.0, .1), (0, .7), (1.2, 1), (2.6, 1.12), (3.0, 1.05), (3.05, .8))], [O, O, O, O, K], .6, m=T(sx * 2.4, 0, 0))
    for sx in (-1, 1):
        b.star(.55, (sx * 7.35, .19, -.05), (-88, 0, 0))
    prop(m, 'propL', (2.4, -.35, 3.15), 1.45); prop(m, 'propR', (-2.4, -.35, 3.15), 1.45)
    return m


def p47():
    m = Model('p47', False, 1.4)
    b = m.part('body')
    A, W, K, O = '#a7adb0', '#e6e3d8', '#1e1f1e', '#5d6340'
    zs = [(2.75, .5, .58, 0), (2.7, .62, .7, 0), (2.0, .68, .78, 0), (.8, .62, .78, 0), (-.7, .52, .68, .03), (-1.0, .49, .64, .05), (-1.3, .46, .6, .07), (-1.6, .42, .55, .09), (-1.9, .39, .5, .11), (-2.2, .35, .45, .13), (-3.4, .14, .22, .26), (-3.8, .03, .08, .3)]
    b.loft([oval(w, h, y, z) for z, w, h, y in zs], [K, '#b8322a', A, A, W, K, W, K, W, A, A], .4)
    b.sph(.32, .42, .95, (0, .68, .1), 12, 8, '#27363f', .12); b.box(.05, .7, .05, (0, .78, .35), (-25, 0, 0), A)
    b.box(.5, .03, 1.7, (0, .79, 1.6), (4, 0, 0), O, bev=.005)
    wing(b, [(0, 1.5, -.8, -.3, .16), (1.5, 1.4, -.72, -.22, .14), (1.8, 1.36, -.7, -.2, .135), (2.1, 1.3, -.67, -.18, .13), (2.4, 1.24, -.64, -.16, .12), (2.7, 1.16, -.6, -.14, .11), (3.0, 1.06, -.56, -.12, .1), (4.2, .5, -.4, -.02, .06), (4.6, .1, -.25, .02, .02)], [A, W, K, W, K, W, A, A], .45)
    wing(b, [(0, -2.6, -3.7, .3, .06), (1.4, -2.95, -3.6, .32, .04), (1.6, -3.2, -3.5, .32, .01)], A, .45)
    b.loft([[(x, y, z) for x, z in ((0, zf), (.06, zf - .3), (0, zb), (-.06, zf - .3))] for y, zf, zb in ((.4, -2.3, -3.7), (1.1, -2.9, -3.95), (1.6, -3.3, -3.8))], '#b8322a', .5)
    for sx in (-1, 1):
        for i in range(4):
            b.tube((sx * (1.55 + i * .16), -.2, 1.3), (sx * (1.55 + i * .16), -.2, 1.62 - i * .04), .025, seg=5, col=DARK)
        b.star(.26, (sx * .57, .05, -.5), (0, 90 * sx, 0), '#e8e6da'); b.star(.42, (sx * 3.45, .08, .15), (-88, 0, 0))
        b.lathe([(.02, -.5), (.14, -.3), (.16, .1), (.02, .5)], 8, OD, m=T(sx * 1.2, -.55, .3) @ R(90, 0, 0))
    prop(m, 'prop', (0, 0, 2.85), 1.35, 4)
    return m


def stuka():
    m = Model('stuka', False, 1.4)
    b = m.part('body')
    G, U, Y = '#5c6650', '#8fa0a4', '#cfae3c'
    zs = [(3.2, .3, .34, -.05), (3.0, .42, .5, -.08), (2.2, .48, .62, -.1), (1.2, .52, .72, -.02), (-.5, .5, .66, 0), (-2, .36, .46, .08), (-2.3, .33, .43, .1), (-2.8, .28, .37, .13), (-4.0, .1, .2, .2), (-4.2, .03, .08, .22)]
    b.loft([oval(w, h, y, z) for z, w, h, y in zs], [G, G, G, G, G, G, Y, G, G], .6)
    b.box(.62, .5, 2.3, (0, .72, -.1), col='#2a3940', r=.12, bev=.16)
    for z in (-1.0, -.4, .2, .8):
        b.box(.66, .54, .05, (0, .72, z), col=G, bev=.02)
    b.box(.7, .5, .9, (0, -.55, 2.6), col='#4d5644', bev=.12)
    wing(b, [(0, 1.5, -.7, -.35, .15), (1.4, 1.45, -.7, -.7, .15), (4.2, 1.0, -.45, -.12, .09), (4.7, .6, -.35, -.05, .04)], G)
    wing(b, [(0, -3.0, -4.0, .3, .06), (1.6, -3.1, -3.95, .3, .05)], G)
    b.loft([[(x, y, z) for x, z in ((0, zf), (.07, zf - .3), (0, zb), (-.07, zf - .3))] for y, zf, zb in ((.3, -3.0, -4.3), (1.2, -3.4, -4.4), (1.45, -3.6, -4.3))], G)
    for sx in (-1, 1):
        b.box(.32, 1.0, .75, (sx * 1.4, -1.15, .85), (0, 0, 0), G, bev=.12, top=(1, .8)); b.tube((sx * 1.4 - .1, -1.7, .85), (sx * 1.4 + .1, -1.7, .85), .32, seg=12, col=RUB)
        b.cross(.6, (sx * .46, .08, -1.0), (0, 90 * sx, 0)); b.cross(.8, (sx * 3.2, -.17, .3), (-94, 0, 0))
    b.lathe([(.02, -.75), (.22, -.45), (.24, .3), (.02, .8)], 10, '#54564a', m=T(0, -.85, .7) @ R(90, 0, 0))
    prop(m, 'prop', (0, -.05, 3.3), 1.35, 3)
    return m


def all_vehicles():
    return [sherman(), crocodile(), panzer(), lcvp(), lct(), destroyer(), battleship(), c47(), p47(), stuka()]

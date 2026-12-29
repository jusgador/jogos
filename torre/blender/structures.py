"""Defesas do Eixo, a torre de comando e o cenário."""
from lib import *
from infantry import crew, weapon, STEEL, DARK, WOOD
from vehicles import YEL, YEL2, GRN, RUB, gun

CON, CON2, CON3 = '#a9a498', '#8f8b80', '#77746b'
MUD, GREY = '#7d6a4a', '#5f6a62'


def mg():
    m = Model('mg', True, 1)
    b = m.part('base')
    b.lathe([(1.75, -.3), (1.7, .06), (1.2, .1), (.01, .08)], 16, MUD, .95)
    b.bagring(1.45, 5, -125, 125)
    b.bagring(1.62, 3, -70, 70)
    b.box(.5, .32, .32, (-.95, .24, -.75), (0, 25, 0), '#59624a'); b.box(.42, .3, .3, (-.9, .55, -.8), (0, 10, 0), '#59624a')
    b.box(.5, .32, .32, (.95, .24, -.85), (0, -30, 0), '#6b5a3c')
    for i in range(3):
        b.tube((.55 + i * .13, .1, -1.05), (.55 + i * .13, .42, -1.05), .05, seg=6, col='#a88c3a', r=.35)
    g = m.part('gun', (0, 0, 0))
    for a in (0, 130, 230):
        g.tube((0, .95, .55), (math.sin(math.radians(a)) * .5, .08, .55 + math.cos(math.radians(a)) * .45), .035, seg=6, col=DARK)
    g.push(T(0, 1.05, .6) @ S(1.35)); weapon(g, 'mg'); g.pop()
    g.box(.2, .22, .26, (.18, .98, .62), col='#59624a')
    crew(g, 'ger', (-.05, 0, -.18), 0, None, 'kneel')
    crew(g, 'ger', (.75, 0, -.35), -12, None, 'kneel')
    return m


def pak():
    m = Model('pak', True, 1.2)
    b = m.part('base')
    b.lathe([(2.3, -.3), (2.2, .05), (1.6, .09), (.01, .07)], 18, MUD, .95)
    b.bagring(2.1, 3, -80, 80)
    for i in range(3):
        b.box(.85, .22, .26, (-1.3, .2 + i * .23, -1.5), (0, 70 + i * 5, 0), '#6b5a3c')
    g = m.part('gun')
    for sx in (-1, 1):
        g.tube((sx * .72, .5, .1), (sx * .98, .5, .1), .5, seg=18, col=RUB); g.tube((sx * .72, .5, .1), (sx * 1.01, .5, .1), .33, seg=14, col=YEL2)
        g.tube((sx * .25, .5, 0), (sx * .95, .2, -2.5), .085, .06, 8, YEL2); g.box(.4, .3, .1, (sx * .95, .16, -2.5), (0, 0, 0), YEL2)
        g.box(.82, .95, .05, (sx * .62, 1.08, .52), (-14, sx * -18, 0), YEL if sx > 0 else GRN, bev=.012)
    g.box(.6, .42, .06, (0, .78, .55), (-14, 0, 0), YEL, bev=.012)
    g.box(1.5, .14, .2, (0, .5, .1), col=YEL2)
    g.box(.3, .26, 1.3, (0, .86, .1), col=YEL2)
    crew(g, 'ger', (-.65, 0, -.75), 12, None, 'kneel'); crew(g, 'ger', (.7, 0, -1.3), -15, None, 'kneel')
    t = m.part('barrel', (0, 1.02, .2)); gun(t, 2.5, .075, YEL, -.9, True); t.box(.26, .28, .4, (0, 0, -.8), col=YEL2)
    return m


def mortar():
    m = Model('mortar', True, 1.2)
    b = m.part('base')
    b.lathe([(1.9, -.4), (1.85, .1), (1.45, .14), (1.35, .04), (.01, .03)], 18, MUD, .95)
    b.bagring(1.65, 4, 0, 325)
    for i in range(6):
        b.tube((-1.0 + (i % 3) * .16, .05, -.7 - (i // 3) * .16), (-1.0 + (i % 3) * .16, .5, -.7 - (i // 3) * .16), .055, .02, 7, '#4b5145')
    g = m.part('gun')
    g.tube((0, .1, -.25), (0, .16, -.25), .38, seg=14, col=GREY)
    g.push(T(0, .15, -.2) @ R(28, 0, 0)); g.tube((0, 0, 0), (0, 1.5, 0), .1, .095, 12, GREY, .5); g.tube((0, 1.49, 0), (0, 1.51, 0), .07, seg=10, col='#0c0c0c'); g.pop()
    for sx in (-1, 1):
        g.tube((0, 1.1, .32), (sx * .42, .06, .8), .03, seg=6, col=DARK)
    crew(g, 'ger', (-.62, 0, -.35), 60, None, 'kneel'); crew(g, 'ger', (.68, 0, .0), -70, None, 'kneel')
    return m


def flak():
    m = Model('flak', True, 1.2)
    b = m.part('base')
    b.lathe([(2.5, -.4), (2.45, .1), (2.0, .14), (1.9, .06), (.01, .05)], 20, MUD, .95)
    b.bagring(2.25, 3, 0, 320)
    for a in (0, 120, 240):
        b.push(R(0, a, 0)); b.box(.28, .16, 1.5, (0, .16, .75), col=GREY); b.tube((0, .05, 1.4), (0, .2, 1.4), .22, seg=10, col=GREY); b.pop()
    b.tube((0, .1, 0), (0, .55, 0), .42, .36, 14, GREY)
    for i in range(2):
        b.box(.5, .35, .7, (-1.45, .25 + i * .36, -.9), (0, 50 + i * 8, 0), '#59624a')
    g = m.part('gun', (0, .55, 0))
    g.box(1.1, .18, 1.3, (0, .05, -.1), col=GREY)
    for sx in (-1, 1):
        g.box(.1, .75, .7, (sx * .42, .42, .1), col=GREY)
        g.box(.72, 1.1, .05, (sx * .62, .72, .62), (-10, sx * -14, 0), YEL, bev=.012)
    g.box(.5, .5, .05, (0, .4, .66), (-10, 0, 0), YEL, bev=.012)
    g.box(.36, .1, .36, (0, .38, -.7), col=DARK); crew(g, 'ger', (0, -.03, -.78), 0, None, 'sit')
    t = m.part('barrel', (0, 1.25, .1))
    for sx in (-1, 1):
        for y in (-.16, .16):
            t.box(.14, .17, .9, (sx * .26, y, .0), col=GREY, r=.5)
            t.tube((sx * .26, y, .4), (sx * .26, y, 2.0), .038, .028, 8, DARK, .4); t.tube((sx * .26, y, 1.98), (sx * .26, y, 2.2), .05, .06, 8, DARK, .4)
            t.box(.2, .1, .24, (sx * .42, y, -.05), col='#59624a')
    return m


def casemate():
    m = Model('casemate', True, 2.2)
    b = m.part('base')
    # bloco com embrasura escalonada voltada para +z
    b.box(6.2, 1.0, 6.4, (0, .1, -.9), col=CON2, bev=.12)
    b.box(6.0, 3.6, 2.6, (0, 1.8, -2.6), col=CON, bev=.18)
    for sx in (-1, 1):
        b.box(1.25, 3.5, 3.0, (sx * 2.38, 1.75, -.1), col=CON, bev=.15)
        for i in range(3):
            b.box(.3, 2.3, .5, (sx * (1.72 - i * .02 + (.28 if i else 0) * i), 1.35, .3 + i * .42), col=CON2 if i % 2 else CON, bev=.03)
        b.ext([(1.2, 0), (-3.8, 3.4), (-4.2, 0)], 1.8, (sx * 3.7, -.1, 0), col='#66703f', r=.95, bev=.5)
        b.ext([(1.6, -.2), (-3.0, 1.9), (-4.6, -.2)], 1.8, (sx * 4.7, -.1, 0), col='#717b46', r=.95, bev=.6)
    b.box(6.3, .95, 4.6, (0, 3.75, -1.55), col=CON, bev=.22); b.box(5.2, .4, 3.4, (0, 4.35, -1.8), col=CON2, bev=.18)
    for i in range(3):
        b.box(6.33, .035, 4.63, (0, 3.5 + i * .2, -1.55), col=CON3, bev=.005)
    b.box(5.6, .4, 3, (0, 4.6, -1.9), col='#6c7643', r=.95, bev=.18)
    for i in range(7):
        b.sph(.5, .28, .45, (random.uniform(-2.3, 2.3), 4.75, random.uniform(-3, -.8)), 7, 4, random.choice(['#5d6b38', '#7a8248', '#4f5c30']), lump=.5)
    b.box(3.4, .06, 2.4, (0, .62, 0), col=CON3)
    g = m.part('gun', (0, .6, -.3))
    g.tube((0, 0, 0), (0, .5, 0), .85, .7, 18, GREY)
    for sx in (-1, 1):
        g.box(.16, 1.0, 1.2, (sx * .5, .85, 0), col=GREY)
    g.box(1.7, 1.5, .08, (0, 1.15, .75), (-8, 0, 0), GREY, bev=.02)
    t = m.part('barrel', (0, 1.85, .1)); gun(t, 3.6, .17, GREY, -.6, False); t.box(.5, .5, .7, (0, 0, -.5), col=STEEL)
    return m


def watch():
    m = Model('watch', True, 1.6)
    b = m.part('base')
    W, W2 = '#8a6a45', '#6f5335'
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.tube((sx * 1.15, -.3, sz * 1.15), (sx * .85, 6.8, sz * .85), .11, .09, 7, W)
    for y0, y1 in ((.3, 2.3), (2.3, 4.2)):
        for k in range(4):
            b.push(R(0, 90 * k, 0))
            w0, w1 = 1.15 - .3 * y0 / 7, 1.15 - .3 * y1 / 7
            b.tube((-w0, y0, w0), (w1, y1, w1), .05, seg=5, col=W2); b.tube((-w1, y1, w1), (w1, y1, w1), .055, seg=5, col=W2)
            b.pop()
    b.box(2.5, .12, 2.5, (0, 4.4, 0), col=W2)
    for k in range(4):
        b.push(R(0, 90 * k, 0))
        for i in range(3):
            b.box(2.3, .24, .07, (0, 4.62 + i * .27, 1.17), (0, 0, random.uniform(-1, 1)), random.choice([W, '#7d603e', '#94734c']), bev=.01)
        b.pop()
    for sx in (-1, 1):
        b.box(1.75, .1, 3.0, (sx * .75, 7.05, 0), (0, 0, -sx * 24), '#5c4a33', bev=.02)
        for i in range(5):
            b.box(1.7, .05, .06, (sx * .78, 7.12, -1.2 + i * .6), (0, 0, -sx * 24), '#4a3b29', bev=.01)
    for i in range(9):
        b.tube((-.25, .3 + i * .45, 1.2 - .02 * i), (.25, .3 + i * .45, 1.2 - .02 * i), .03, seg=5, col=W)
    for sx in (-1, 1):
        b.tube((sx * .27, 0, 1.25), (sx * .27, 4.5, 1.05), .04, seg=5, col=W)
    b.bagring(1.75, 2, 20, 340)
    g = m.part('gun', (0, 4.46, 0)); crew(g, 'smock', (0, 0, -.1), 0, 'sniper', 'stand', s=.95)
    return m


def wire():
    m = Model('wire', True, .8)
    b = m.part('base')
    for z in (-.7, .7):
        for i in range(5):
            x = -3.2 + i * 1.6
            b.tube((x, -.2, z), (x + random.uniform(-.1, .1), 1.05, z + random.uniform(-.1, .1)), .055, seg=6, col='#6b5236')
        for k, rr in ((0, .42),):
            N = 110
            pts = [(-3.3 + 6.6 * i / N, .47 + math.cos(i * .62) * rr, z * .9 + math.sin(i * .62) * rr) for i in range(N)]
            for i in range(N - 1):
                b.tube(pts[i], pts[i + 1], .017, seg=3, col='#8b8983', r=.4)
                if i % 3 == 0:
                    p = pts[i]; b.box(.12, .018, .018, p, (random.uniform(0, 90), random.uniform(0, 90), 40), '#a09d95', .4, bev=.002)
    return m


def mines():
    m = Model('mines', True, .5)
    b = m.part('base')
    random.seed(5)
    for i in range(9):
        a, r = i * 2.4, .35 + i * .22
        x, z = math.sin(a) * r * 1.2, math.cos(a) * r
        b.lathe([(.36, -.02), (.3, .05), (.05, .08)], 9, '#6f5d3f', .95, m=T(x, 0, z))
        b.lathe([(.2, .04), (.2, .13), (.16, .15), (.07, .16), (.06, .2)], 12, '#4d5645', .5, m=T(x, 0, z))
    b.tube((1.9, 0, 1.2), (1.9, 1.15, 1.2), .04, seg=6, col=WOOD); b.box(.75, .42, .05, (1.9, 1.05, 1.24), (0, 0, 4), '#d9d3bf', bev=.01)
    b.sph(.1, .1, .02, (1.9, 1.09, 1.275), 9, 5, '#26231f'); b.box(.32, .035, .02, (1.9, .95, 1.275), (0, 0, 25), '#26231f', bev=.004); b.box(.32, .035, .02, (1.9, .95, 1.275), (0, 0, -20), '#26231f', bev=.004)
    return m


def hogparts(b, s=1.0):
    RUST = '#7c5138'
    for ax in ((1, 1, 0), (-.5, 1, .87), (-.5, 1, -.87)):
        d = Vector(ax).normalized() * 1.05 * s
        q = Vector((0, 1, 0)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        b.push(T(0, .72 * s, 0) @ q)
        L = 2.1 * s
        b.box(.24 * s, L, .05 * s, (0, 0, .1 * s), col=RUST, r=.7, bev=.006); b.box(.24 * s, L, .05 * s, (0, 0, -.1 * s), col='#6b4530', r=.7, bev=.006); b.box(.05 * s, L, .18 * s, (0, 0, 0), col='#5e3c2a', r=.7, bev=.005)
        b.pop()
    b.box(.42 * s, .42 * s, .42 * s, (0, .72 * s, 0), (20, 30, 10), '#6b4530')


def hedgehog():
    m = Model('hedgehog', True, 1); hogparts(m.part('base')); return m


def hogs():
    m = Model('hogs', True, 1)
    b = m.part('base')
    for x, z, a in ((-2.3, .4, 10), (0, -.4, 60), (2.3, .4, 35)):
        b.push(T(x, 0, z) @ R(0, a, 0)); hogparts(b, 1.1); b.pop()
    return m


def tower():
    """Torre de direção de tiro: concreto em D, com viseiras voltadas para o mar (+z)."""
    m = Model('tower', True, 3)
    b = m.part('base')

    def dring(rx, zf, zb, y, n=12):
        r = [(math.cos(math.pi * i / n) * rx, y, zf - rx + math.sin(math.pi * i / n) * rx) for i in range(n + 1)]
        return r + [(-rx, y, zb), (rx, y, zb)]

    def dblock(rx, zf, zb, y0, y1, col, ch=.12, r=.9):
        b.loft([dring(rx - ch, zf - ch, zb + ch, y0), dring(rx, zf, zb, y0 + ch), dring(rx, zf, zb, y1 - ch), dring(rx - ch, zf - ch, zb + ch, y1)], col, r, True)

    dblock(5.6, 6.4, -5.4, -.5, 1.0, CON2, .2)
    dblock(4.6, 5.2, -4.6, .8, 3.6, CON, .15)
    y = 3.6
    for i in range(4):
        rx = 3.7 - i * .12
        dblock(rx - .35, 4.2 - i * .12 - .35, -3.6, y - .05, y + .95, '#23231f' if False else CON3, .02)     # recuo da viseira
        dblock(rx - .3, 4.2 - i * .12 - .3, -3.65, y + .28, y + .72, '#15161a', .02, .3)
        dblock(rx + .25, 4.2 - i * .12 + .4, -3.85, y + .85, y + 1.35, CON, .12)     # aba
        dblock(rx, 4.2 - i * .12, -3.8, y + 1.25, y + 2.95, [CON, '#a39e91', CON, '#aea99c'][i], .06)
        for k in range(3):      # marcas das fôrmas de madeira
            dblock(rx + .015, 4.2 - i * .12 + .015, -3.815, y + 1.6 + k * .42, y + 1.63 + k * .42, CON3, .005)
        for k in range(-2, 3):
            a = math.radians(k * 33)
            b.box(.2, .95, .3, (math.sin(a) * (rx - .1), y + .45, 4.2 - i * .12 - rx + math.cos(a) * (rx - .1)), (0, math.degrees(a), 0), CON2, bev=.02)
        y += 2.9
    dblock(4.2, 4.7, -4.1, y, y + .55, CON, .15); top = y + .55
    for k in range(9):
        a = math.radians(-100 + 25 * k)
        b.box(.95, .6, .3, (math.sin(a) * 3.85, top + .28, .5 + math.cos(a) * 3.85), (0, math.degrees(a), 0), CON2, bev=.05)
    for sx in (-1, 1):
        b.box(.3, .6, 3.6, (sx * 3.9, top + .28, -2.1), col=CON2, bev=.05)
    b.box(7.8, .6, .3, (0, top + .28, -3.85), col=CON2, bev=.05)
    b.box(2.2, 1.9, 1.8, (-1.9, top + .9, -2.4), col=CON, bev=.1); b.box(2.5, .22, 2.1, (-1.9, top + 1.9, -2.4), col=CON2, bev=.06)
    # telêmetro
    b.tube((0, top, 1.6), (0, top + 1.2, 1.6), .5, .4, 14, GREY); b.tube((-1.9, top + 1.45, 1.6), (1.9, top + 1.45, 1.6), .2, seg=12, col=GREY); b.box(.8, .7, .8, (0, top + 1.4, 1.6), col=GREY)
    for sx in (-1, 1):
        b.tube((sx * 1.7, top + 1.45, 1.6), (sx * 2.0, top + 1.45, 1.6), .27, seg=12, col=DARK)
    crew(b, 'ger', (1.6, top, .5), 20, None, 'stand'); crew(b, 'ger', (-2.4, top, 1.6), -30, None, 'stand')
    # porta traseira e janelas
    b.box(1.6, 2.4, .3, (0, 1.9, -4.62), col=CON2, bev=.04); b.box(1.15, 2.0, .2, (0, 1.75, -4.75), col='#4a5650', r=.5, bev=.03)
    for k in range(3):
        for sx in (-1, 1):
            b.box(.6, .7, .12, (sx * 1.6, 6.0 + k * 2.9, -3.8), col='#15161a', r=.3, bev=.02)
    for i in range(24):
        b.tube((2.75, 3.8 + i * .5, -3.95), (3.2, 3.8 + i * .5, -3.95), .03, seg=4, col=DARK)
    b.bagring(6.6, 3, -60, 60); b.bagring(6.4, 3, 130, 172); b.bagring(6.4, 3, 188, 230)
    for sx in (-1, 1):
        b.box(1.3, 1.1, 1.3, (sx * 5.3, .5, -3.4), (0, sx * 12, 0), CON, bev=.1)
    b.tube((2.6, top, -3.0), (2.6, top + 6.5, -3.0), .09, .06, 8, '#cfcabb')
    f = m.part('flag', (2.6, top + 5.2, -3.0))
    n = 9
    f.loft([[(-.05 - i * .33, -.75 + math.sin(i * .9) * .05, math.sin(i * .9) * .16 - .02), (-.05 - i * .33, .75 + math.sin(i * .9) * .05, math.sin(i * .9) * .16 - .02), (-.05 - i * .33, .75 + math.sin(i * .9) * .05, math.sin(i * .9) * .16 + .02), (-.05 - i * .33, -.75 + math.sin(i * .9) * .05, math.sin(i * .9) * .16 + .02)] for i in range(n)], ['#8f2f28', '#8f2f28', '#8f2f28', '#d9d4c4', '#d9d4c4', '#262626', '#262626', '#262626'][::1], .9)
    r = m.part('radar', (2.0, top, -.9))
    r.tube((0, 0, 0), (0, 1.0, 0), .4, .3, 12, GREY); r.box(.9, .5, .5, (0, 1.2, 0), col=GREY)
    r.push(T(0, 1.75, .3) @ R(65, 0, 0))
    r.lathe([(.1, -.05), (.8, .1), (1.35, .38), (1.6, .68), (1.63, .68), (1.38, .34), (.82, .04), (.1, -.12)], 22, '#7e8a80', .55)
    r.tube((0, 0, 0), (0, .95, 0), .04, seg=6, col=DARK); r.box(.5, .05, .05, (0, .95, 0), col=DARK)
    for i in range(8):
        r.push(R(0, 45 * i, 0)); r.box(.03, .03, 1.45, (0, .33, .85), (-23, 0, 0), GREY, bev=.004); r.pop()
    r.pop()
    return m


# ------------------------------------------------------------ cenário
def tree(name, h, cr, cols, seed, blobs=9, tall=1.0):
    random.seed(seed)
    m = Model(name, True, 2.5)
    b = m.part('base')
    b.tube((0, -.4, 0), (.1, h * .5, 0), h * .055, h * .035, 8, '#6b543c', .95); b.tube((.1, h * .45, 0), (-.1, h * .85, .1), h * .036, h * .015, 6, '#6b543c', .95)
    for k in range(4):
        a = k * 1.7
        b.tube((.05, h * .4, 0), (math.sin(a) * cr * .6, h * .68, math.cos(a) * cr * .6), h * .022, h * .008, 5, '#6b543c', .95)
    for i in range(blobs):
        a = i * 2.4; q = (i / blobs) ** .6
        rr = cr * .62 * math.sin(math.pi * min(1, .25 + q * .75))
        s = cr * random.uniform(.42, .6)
        b.sph(s, s * .8 * tall, s, (math.sin(a) * rr, h * (.55 + .42 * q), math.cos(a) * rr), 9, 6, random.choice(cols), .95, lump=.55, fr=1.6)
    return m


def hedge():
    random.seed(9)
    m = Model('hedge', True, 1.6)
    b = m.part('base')
    b.loft([[(x, -.5, -1.3), (x, .5 + random.uniform(-.1, .1), -.6), (x, .55 + random.uniform(-.1, .1), .6), (x, -.5, 1.3)] for x in (-3.4, -1.7, 0, 1.7, 3.4)], '#776746', .95)
    for i in range(15):
        s = random.uniform(.7, 1.05)
        b.sph(s, s * random.uniform(.75, 1.15), s * .85, (-3.1 + i * .44, random.uniform(.9, 1.5), random.uniform(-.3, .3)), 8, 5, random.choice(['#4c6130', '#5a7038', '#66793c', '#435629']), .95, lump=.6, fr=1.8)
    return m


def bush():
    random.seed(4)
    m = Model('bush', True, 1.2); b = m.part('base')
    for i in range(5):
        s = random.uniform(.45, .75)
        b.sph(s, s * .8, s, (math.sin(i * 2.4) * .5, s * .5, math.cos(i * 2.4) * .5), 8, 5, random.choice(['#5a7038', '#6d8042', '#4c6130', '#8a8a4c']), .95, lump=.6)
    return m


def grass():
    random.seed(2)
    m = Model('grass', True, .5); b = m.part('base')
    for i in range(9):
        a, h = random.uniform(0, 6.28), random.uniform(.4, .85)
        x, z = random.uniform(-.28, .28), random.uniform(-.28, .28)
        dx, dz = math.sin(a), math.cos(a); w = .05
        b.add([(x - dz * w, -.05, z + dx * w), (x + dz * w, -.05, z - dx * w), (x + dx * w, -.05, z + dz * w), (x + dx * h * .4, h, z + dz * h * .4)], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)], random.choice(['#8b9650', '#7a8a46', '#a8a25c', '#6b7d3e']), .95)
    return m


def rock():
    random.seed(3)
    m = Model('rock', True, .8); b = m.part('base')
    b.sph(.8, .5, .65, (0, .15, 0), 8, 5, '#9a9384', .9, lump=.7, smooth=False); b.sph(.35, .25, .4, (.85, .05, .3), 7, 4, '#857f72', .9, lump=.7, smooth=False)
    return m


def house(name, ruin=False, seed=1):
    random.seed(seed)
    m = Model(name, True, 2.4)
    b = m.part('base')
    ST, ST2, SL, SH = '#cbbd9b', '#b5a684', '#5d6870', '#5f7d86'
    W, D, H = 8, 5.4, 4.4
    if not ruin:
        b.box(W, H + .6, D, (0, H / 2 - .3, 0), col=ST, bev=.05)
        b.ext([(D / 2 + .02, H - .05), (0, H + 2.7), (-D / 2 - .02, H - .05)], W - .02, col=ST)
        for sz in (-1, 1):
            b.box(W + .5, .16, 3.95, (0, H + 1.3, sz * 1.42), (sz * 44, 0, 0), SL, .7, bev=.03)
            for i in range(9):
                b.box(W + .52, .04, .1, (0, H - .05 + i * .32, sz * (2.83 - i * .33)), (sz * 44, 0, 0), '#4e585f', .7, bev=.01)
        for sx in (-1, 1):
            b.box(.95, 1.9, 1.1, (sx * 3.4, H + 2.5, 0), col=ST2, bev=.05); b.box(1.1, .2, 1.25, (sx * 3.4, H + 3.45, 0), col='#a5644a', bev=.03)
    else:
        for x, z, w, d, h in ((-3.7, 0, .6, D, 4.6), (3.7, -.6, .6, D - 1.2, 2.6), (-1.6, 2.4, 4.0, .6, 3.6), (2.6, 2.4, 2.0, .6, 1.7), (0, -2.4, W, .6, 3.0)):
            b.box(w, h + .6, d, (x, h / 2 - .3, z), col=ST, bev=.05)
            for i in range(int(max(w, d) / .8)):
                t = (i + .5) / int(max(w, d) / .8) - .5
                b.box(.75, random.uniform(.3, 1.5), .58, (x + (t * w if w > d else 0), h + .1, z + (t * d if d > w else 0)), (0, 0 if w > d else 90, 0), ST2, bev=.04)
        for i in range(5):
            b.tube((-3 + i * 1.4, 3.9 - i * .5, -2.4), (-2.6 + i * 1.4, 1.2 if i % 2 else 5.2 - i * .4, 1.0), .11, seg=6, col='#453629')
        for i in range(22):
            s = random.uniform(.25, .7)
            b.box(s, s * .7, s, (random.uniform(-3, 4.8), s * .2, random.uniform(-2.2, 3.6)), (random.uniform(0, 60), random.uniform(0, 90), 0), random.choice([ST, ST2, '#8d8069', SL]), bev=.04)
    for sx in (-1, 1):
        for i in range(8):
            b.box(.55 if i % 2 else .4, .5, .06, (sx * (W / 2 - .24), .25 + i * .54, D / 2 + .02), col='#dccfb0', bev=.01) if not ruin or (sx < 0 and i < 6) else None
    for x in ((-2.4, 2.4) if not ruin else (-2.4,)):
        for y in ((1.4, 3.3) if not ruin else (1.6,)):
            for sz in ((1, -1) if not ruin else (1,)):
                zz = sz * (D / 2 + .01)
                b.box(1.15, 1.35, .1, (x, y, zz), col='#dccfb0', bev=.02); b.box(.85, 1.1, .14, (x, y, zz), col='#22292c', r=.2, bev=.01); b.box(.06, 1.1, .17, (x, y, zz), col='#e4decb', bev=.005); b.box(.85, .06, .17, (x, y, zz), col='#e4decb', bev=.005)
                for sx in (-1, 1):
                    b.box(.48, 1.15, .07, (x + sx * .85, y, zz + sz * .04), (0, 0, 0 if not ruin else sx * 9), SH, bev=.01)
    if not ruin:
        for sz in (1, -1):
            b.box(1.35, 2.35, .1, (0, 1.12, sz * (D / 2 + .01)), col='#dccfb0', bev=.02); b.box(1.05, 2.1, .16, (0, 1.03, sz * (D / 2 + .01)), col='#6d4a33', bev=.02)
    return m


def church():
    random.seed(8)
    m = Model('church', True, 3); b = m.part('base')
    ST, ST2, SL = '#c4b795', '#ad9f7d', '#58636b'
    b.box(7, 6.6, 13, (0, 2.8, -2), col=ST, bev=.06); b.push(R(0, 90, 0) @ T(2, 0, 0))
    b.pop()
    # empena ao longo de z
    b.push(T(0, 0, -2) @ R(0, 90, 0))
    b.ext([(3.52, 6), (0, 10), (-3.52, 6)], 12.98, col=ST)
    for sz in (-1, 1):
        b.box(13.5, .18, 5.6, (0, 8.0, sz * 1.92), (sz * 49, 0, 0), SL, .7, bev=.03)
    b.pop()
    b.box(4.4, 13, 4.4, (0, 6, 5.6), col=ST, bev=.08)
    for y in (4, 8.2, 12.3):
        b.box(4.75, .3, 4.75, (0, y, 5.6), col=ST2, bev=.06)
    b.loft([[(-2.4, 12.4, 3.2), (2.4, 12.4, 3.2), (2.4, 12.4, 8), (-2.4, 12.4, 8)], [(-.05, 20, 5.55), (.05, 20, 5.55), (.05, 20, 5.65), (-.05, 20, 5.65)]], SL, .7, False)
    b.tube((0, 19.7, 5.6), (0, 21.4, 5.6), .06, seg=6, col=DARK); b.box(.8, .1, .1, (0, 20.9, 5.6), col=DARK)
    for k in range(4):
        b.push(T(0, 0, 5.6) @ R(0, 90 * k, 0))
        for sx in (-1, 1):
            b.box(.75, 2.1, .12, (sx * .85, 10.3, 2.2), col='#1f2325', bev=.02)
            for i in range(4):
                b.box(.75, .08, .2, (sx * .85, 9.6 + i * .5, 2.22), (30, 0, 0), ST2, bev=.01)
        b.pop()
    for sx in (-1, 1):
        for i in range(4):
            b.box(.5, 5.2, .9, (sx * 3.7, 2.2, -7.4 + i * 3.1), col=ST2, bev=.06, top=(.8, .7)); b.box(.12, 2.7, 1.0, (sx * 3.5, 3.4, -5.9 + i * 3.1), col='#27323a', r=.2, bev=.02)
    b.box(1.8, 3.2, .16, (0, 1.4, 7.82), col=ST2, bev=.05); b.box(1.3, 2.8, .2, (0, 1.25, 7.82), col='#5b3d2a', bev=.03)
    return m


def props():
    out = [hedgehog()]
    m = Model('beam', True, 1); b = m.part('base')          # estaca com rampa de troncos
    b.tube((0, -.5, -1.4), (0, 2.4, -.9), .15, .13, 8, '#5b4733'); b.tube((0, .0, 2.6), (0, 2.5, -1.0), .15, .13, 8, '#6a533a')
    b.tube((0, -.4, .6), (0, 1.3, .5), .12, seg=7, col='#5b4733'); b.lathe([(.22, 0), (.22, .1), (.1, .13)], 10, '#3f4640', .5, m=T(0, 2.55, -1.05)); out.append(m)
    m = Model('gate', True, 1); b = m.part('base')          # portão belga
    RS = '#6f4a34'
    for i in range(7):
        b.box(.1, 2.5, .1, (-1.5 + i * .5, 1.35, 0), col=RS, r=.7, bev=.01)
    for y in (.2, 1.3, 2.55):
        b.box(3.2, .14, .14, (0, y, 0), col='#5e3c2a', r=.7, bev=.01)
    for sx in (-1, 1):
        b.tube((sx * 1.3, 2.4, 0), (sx * 1.3, .05, -2.0), .06, seg=6, col=RS); b.box(.14, .12, 2.4, (sx * 1.3, .06, -1.0), col='#5e3c2a', r=.7, bev=.01)
    out.append(m)
    m = Model('seawall', True, 1.5); b = m.part('base')
    b.ext([(1.0, -1.5), (.55, 1.1), (.75, 1.45), (.7, 1.7), (-.5, 1.7), (-.6, -1.5)], 6.0, col=CON, bev=.05)
    for i in range(3):
        b.box(.05, 1.6, .05, (-2 + i * 2, .6, .75), (10, 0, 0), CON3, bev=.004)
    b.box(6.0, .05, .05, (0, .4, .72), col=CON3, bev=.004); out.append(m)
    m = Model('fence', True, .8); b = m.part('base')
    for x in (-2, 0, 2):
        b.tube((x, -.3, 0), (x + .05, 1.15, 0), .06, seg=6, col='#6b5236')
    for y in (.35, .7, 1.05):
        b.tube((-2.1, y, .06), (2.1, y - .03, .06), .014, seg=3, col='#8b8983', r=.4)
        for i in range(10):
            b.box(.1, .015, .015, (-1.9 + i * .42, y - .01, .06), (0, 0, 45 if i % 2 else -45), '#a09d95', .4, bev=.002)
    out.append(m)
    m = Model('crates', True, .9); b = m.part('base'); random.seed(6)
    for x, y, z, a in ((-.6, .3, 0, 8), (.45, .3, .1, -14), (-.1, .88, 0, 22)):
        b.push(T(x, y, z) @ R(0, a, 0)); b.box(.9, .56, .62, col='#7d6540', bev=.02)
        for sx in (-1, 1):
            b.box(.08, .6, .66, (sx * .32, 0, 0), col='#66512f', bev=.01)
        b.pop()
    for x, z in ((1.5, -.2), (1.4, .55)):
        b.lathe([(.3, 0), (.32, .02), (.3, .3), (.33, .32), (.3, .34), (.3, .6), (.33, .62), (.3, .64), (.3, .9), (.05, .9)], 14, '#59624a', .5, m=T(x, 0, z))
    out.append(m)
    m = Model('cow', True, 1.0); b = m.part('base')
    b.box(.85, .95, 1.8, (0, 1.2, 0), col='#ece5d6', bev=.2); b.box(.5, .55, .6, (0, 1.55, 1.15), (15, 0, 0), '#ece5d6', bev=.12); b.box(.36, .36, .4, (0, 1.42, 1.5), (15, 0, 0), '#c99a86', bev=.08)
    for x, y, z, s in ((.3, 1.45, .3, .35), (-.28, 1.3, -.5, .4), (.32, 1.1, -.55, .3)):
        b.sph(.2, s, s * 1.1, (x, y, z), 9, 6, '#5b3a26')
    for sx in (-1, 1):
        b.box(.3, .12, .16, (sx * .36, 1.72, 1.02), col='#5b3a26')
        for z in (-.65, .62):
            b.box(.2, .85, .22, (sx * .28, .4, z), col='#e2d9c8', bev=.05)
    out.append(m)
    m = Model('balloon', False, 3); b = m.part('base')
    zs = [(4.6, .1), (4.2, .9), (3.2, 1.55), (1.6, 1.95), (0, 1.95), (-2, 1.6), (-3.8, .9), (-4.8, .15)]
    b.loft([[(math.sin(2 * math.pi * i / 16) * r, math.cos(2 * math.pi * i / 16) * r, z) for i in range(16)] for z, r in zs], '#b9bfc0', .5)
    for a in (0, 120, 240):
        b.push(T(0, 0, -3.9) @ R(0, 0, a + 180)); b.sph(.42, 1.5, 1.7, (0, 1.5, -.3), 10, 6, '#aab1b3', .5); b.pop()
    b.tube((0, -1.8, 0), (0, -30, 0), .035, seg=4, col=DARK); out.append(m)
    # projéteis e paraquedas
    m = Model('shell', False, .5); b = m.part('base'); b.push(R(90, 0, 0)); b.lathe([(.12, -.35), (.14, -.3), (.14, .1), (.1, .3), (.01, .48)], 10, '#54503f', .5); b.pop(); out.append(m)
    m = Model('bomb', False, .5); b = m.part('base'); b.push(R(90, 0, 0)); b.lathe([(.05, -.8), (.2, -.4), (.26, 0), (.22, .4), (.02, .7)], 10, '#59603f', .6); b.pop()
    for a in (45, 135):
        b.push(R(0, 0, a)); b.box(.6, .02, .4, (0, 0, -.7), col='#454b32', bev=.003); b.pop()
    out.append(m)
    m = Model('chute', False, 1.5); b = m.part('base', (0, 0, 0))
    N = 20
    def canopy(k, dy):
        rs = []
        for i in range(7):
            t = i / 6; a = t * math.pi * .47
            rs.append([(math.sin(2 * math.pi * j / N) * math.sin(a) * 2.1 * k * (1 + (.03 if j % 2 else -.03) * t * 2), 4.2 + dy + math.cos(a) * 1.5 * k, math.cos(2 * math.pi * j / N) * math.sin(a) * 2.1 * k * (1 + (.03 if j % 2 else -.03) * t * 2)) for j in range(N)])
        return rs
    o, i_ = canopy(1, 0), canopy(.96, -.02)
    b.loft(o + i_[::-1], ['#cfc6a2', '#bdb48f'] * 6 + ['#a39b79'], .9, True, False)
    for j in range(10):
        a = 2 * math.pi * j / 10
        b.tube((math.sin(a) * 2.05, 4.35, math.cos(a) * 2.05), (.2 if j < 5 else -.2, 1.5, 0), .012, seg=3, col='#d8d2bd')
    out.append(m)
    return out


def all_structures():
    G1, G2 = ['#54692f', '#63793a', '#48592a', '#718343'], ['#6d7d3a', '#7f8c45', '#5c6d33']
    return [mg(), pak(), mortar(), flak(), casemate(), watch(), wire(), mines(), hogs(), tower(),
            tree('tree1', 7.5, 3.4, G1, 1), tree('tree2', 6.2, 2.9, G2, 2, 8), tree('tree3', 9.5, 2.0, ['#4c6130', '#587037'], 3, 10, 1.5),
            hedge(), bush(), grass(), rock(), house('house1'), house('house2', True, 3), church()] + props()

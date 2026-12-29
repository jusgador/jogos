"""Soldados: corpo, braços+arma e pernas são peças separadas, animadas no jogo."""
from lib import *

SKIN = '#d9a27c'
WOOD, STEEL, DARK = '#7a4d2b', '#4a4e52', '#26282a'

PAL = {
    'us':   dict(coat='#8a8558', trou='#6f6a45', hel='#5d6138', web='#b5a678', boot='#5b3f28', pack='#8f855a', hs='m1'),
    'eng':  dict(coat='#7f8a5a', trou='#6a7048', hel='#5d6138', web='#c4b27c', boot='#5b3f28', pack='#5b4a33', hs='m1'),
    'para': dict(coat='#a3905f', trou='#98855a', hel='#565a36', web='#6e6a48', boot='#6d4426', pack='#7d7650', hs='m1'),
    'med':  dict(coat='#8a8558', trou='#6f6a45', hel='#5d6138', web='#b5a678', boot='#5b3f28', pack='#d8d2bd', hs='m1'),
    'ger':  dict(coat='#66705f', trou='#585f58', hel='#474d46', web='#35302a', boot='#1f1c1a', pack='#7a7259', hs='st'),
    'smock':dict(coat='#7b7d58', trou='#585f58', hel='#5c6147', web='#35302a', boot='#1f1c1a', pack='#7a7259', hs='st'),
}


def helmet(b, P, y, s=1.0, extra=None):
    c = P['hel']
    if P['hs'] == 'm1':
        b.lathe([(.275 * s, y - .02), (.268 * s, y + .05), (.245 * s, y + .14), (.17 * s, y + .225), (.06 * s, y + .255)], 14, c, .6, m=S(1, 1, 1.1))
        b.lathe([(.27 * s, y - .035), (.295 * s, y - .03), (.29 * s, y), (.265 * s, y + .005)], 14, c, .6, m=S(1, 1, 1.12))
    else:
        b.lathe([(.265 * s, y + .03), (.262 * s, y + .09), (.235 * s, y + .17), (.15 * s, y + .235), (.05 * s, y + .255)], 14, c, .6, m=S(1, 1, 1.08))
        # aba baixa atrás e dos lados, viseira curta na frente
        rings = []
        for (rr, yy, back) in ((.262, .04, 0), (.29, .0, -.05), (.325, -.03, -.09), (.31, -.035, -.09), (.25, .02, 0)):
            ring = []
            for k in range(14):
                a = 2 * math.pi * k / 14
                f = (1 - math.cos(a)) / 2
                ring.append((math.sin(a) * rr, y + yy + back * f, math.cos(a) * rr * 1.08))
            rings.append(ring)
        b.loft(rings, c, .6)
    if extra == 'med':
        b.box(.16, .16, .02, (0, y + .1, .275), (-14, 0, 0), '#e9e6dc')
        b.box(.05, .13, .02, (0, y + .1, .285), (-14, 0, 0), '#b02820', bev=.002)
        b.box(.13, .05, .02, (0, y + .1, .285), (-14, 0, 0), '#b02820', bev=.002)


def torso(b, P, y=.85, kit=None):
    """y = altura do quadril."""
    b.box(.46, .30, .30, (0, y + .10, 0), col=P['trou'], bev=.06)
    b.box(.50, .52, .31, (0, y + .43, 0), col=P['coat'], bev=.08, top=(1.12, .95))
    b.box(.525, .07, .345, (0, y + .21, 0), col=P['web'], bev=.015)
    for sx in (-1, 1):
        b.box(.075, .5, .02, (sx * .14, y + .45, .155), (0, 0, sx * 4), P['web'], bev=.004)
        b.box(.15, .13, .09, (sx * .16, y + .23, .185), col=P['web'], bev=.02)
        b.sph(.115, .1, .12, (sx * .275, y + .63, 0), 8, 5, P['coat'])
    b.box(.34, .36, .17, (0, y + .47, -.23), col=P['pack'], bev=.04)
    b.tube((-.2, y + .68, -.23), (.2, y + .68, -.23), .07, col=P['web'], seg=8)
    b.tube((.24, y + .08, -.12), (.24, y + .27, -.12), .075, .06, 8, '#6b6a50')
    b.tube((0, y + .66, 0), (0, y + .78, .01), .085, seg=8, col=SKIN)
    b.sph(.165, .185, .175, (0, y + .87, .015), 12, 8, SKIN)
    b.box(.05, .06, .05, (0, y + .85, .19), (0, 0, 0), '#cf956f', bev=.02)
    for sx in (-1, 1):
        b.box(.035, .035, .02, (sx * .065, y + .885, .175), col='#2a1d18', bev=.005)
        b.tube((sx * .165, y + .95, .03), (sx * .1, y + .74, .1), .012, col='#3a2f22', seg=4)
    helmet(b, P, y + .92, extra='med' if kit == 'med' else None)
    if kit == 'eng':
        for i in (-1, 0, 1):
            b.tube((i * .1, y + .15, -.36), (i * .1 + .05, y + 1.05, -.36), .035, seg=6, col='#8c8f86')
    if kit == 'mortar':
        b.tube((-.18, y + .1, -.38), (.2, y + 1.1, -.36), .075, seg=10, col='#4c5340', r=.45)
        b.box(.42, .3, .05, (0, y + .45, -.37), (0, 0, 20), '#4c5340')
    if kit == 'med':
        for sx in (-1, 1):
            b.box(.14, .22, .2, (sx * .33, y + .15, -.02), col='#cfc7ab', bev=.03)
            b.box(.02, .1, .1, (sx * .405, y + .16, -.02), col='#b02820', bev=.003)
    if kit == 'para':
        b.box(.36, .2, .16, (0, y + .3, .2), col='#c2b48a', bev=.04)
    if kit == 'flame':
        for sx in (-1, 1):
            b.tube((sx * .1, y + .1, -.38), (sx * .1, y + .75, -.38), .09, seg=10, col='#59603f', r=.5)


def leg(b, P, bend=0):
    b.push(R(-bend, 0, 0))
    b.box(.2, .46, .23, (0, -.2, 0), col=P['trou'], bev=.05, top=(1.12, 1.1))
    b.push(T(0, -.41, 0) @ R(bend * 1.7, 0, 0))
    b.box(.165, .36, .18, (0, -.14, 0), col=P['trou'], bev=.04)
    b.box(.185, .16, .2, (0, -.24, 0), col=P['web'] if P['hs'] == 'm1' else P['boot'], bev=.03)
    b.box(.18, .13, .34, (0, -.375, .06), col=P['boot'], bev=.035)
    b.pop(); b.pop()


# ---- armas: a mão direita (x < 0) fica na origem, o cano aponta para +z
def weapon(b, kind):
    if kind in ('rifle', 'kar', 'sniper'):
        b.ext([(-.34, -.13), (-.34, .02), (-.05, .05), (.52, .05), (.52, .0), (.1, -.02), (-.06, -.07)], .055, col=WOOD, r=.6)
        b.tube((0, .06, .05), (0, .06, .86), .018, seg=6, col=DARK, r=.35)
        b.box(.05, .06, .22, (0, .06, .04), col=STEEL, r=.4)
        if kind == 'rifle':
            b.box(.02, .05, .3, (0, .045, .98), col='#8d9296', r=.3, bev=.004)
        if kind == 'sniper':
            b.tube((0, .135, -.08), (0, .135, .2), .03, seg=8, col=DARK, r=.35)
    elif kind == 'smg':
        b.box(.06, .1, .42, (0, .03, .12), col=STEEL, r=.4)
        b.tube((0, .05, .3), (0, .05, .6), .022, seg=6, col=DARK, r=.35)
        b.box(.05, .1, .26, (0, -.03, -.22), (12, 0, 0), WOOD, r=.6)
        b.box(.04, .26, .07, (0, -.13, .2), (-8, 0, 0), DARK, r=.4)
        b.box(.05, .1, .05, (0, -.06, .36), col=WOOD)
    elif kind == 'mp40':
        b.tube((0, .03, -.05), (0, .03, .34), .035, seg=8, col=DARK, r=.4)
        b.tube((0, .03, .3), (0, .03, .55), .016, seg=6, col=DARK, r=.35)
        b.box(.04, .3, .06, (0, -.14, .22), col=DARK, r=.4)
        b.tube((0, .02, -.05), (0, -.04, -.32), .012, seg=4, col=STEEL)
    elif kind == 'bazooka':
        b.tube((0, .24, -.75), (0, .24, .8), .07, seg=10, col='#5b6142', r=.5)
        b.tube((0, .24, .78), (0, .24, .86), .07, .11, 10, '#3f4430')
        b.tube((0, .24, -.85), (0, .24, -.74), .1, .07, 10, '#3f4430')
        b.box(.04, .2, .06, (0, .1, .05), col=WOOD); b.box(.04, .2, .06, (0, .1, .35), col=WOOD)
    elif kind == 'pfaust':
        b.tube((0, .2, -.45), (0, .2, .45), .035, seg=8, col='#a89a62')
        b.lathe([(.03, 0), (.11, .08), (.11, .16), (.02, .32)], 10, '#a89a62', m=T(0, .2, .42) @ R(90, 0, 0))
    elif kind == 'flame':
        b.tube((0, .02, -.1), (0, .02, .75), .035, seg=8, col=STEEL, r=.4)
        b.tube((0, .02, .7), (0, .02, .86), .06, seg=8, col=DARK, r=.4)
        b.tube((0, -.02, 0), (-.05, -.1, -.45), .025, seg=6, col=DARK)
    elif kind == 'mg':
        b.tube((0, .05, .1), (0, .05, .85), .045, seg=8, col=DARK, r=.35)
        b.tube((0, .05, .85), (0, .05, .95), .03, .05, 8, STEEL)
        b.box(.09, .12, .45, (0, .03, -.05), col=STEEL, r=.4)
        b.box(.05, .12, .28, (0, -.02, -.4), (8, 0, 0), WOOD, r=.6)


def arms(b, P, kind):
    """Origem no centro dos ombros."""
    wx, wy, wz = (-.12, -.26, .3)
    if kind in ('bazooka', 'pfaust'):
        wx, wy, wz = (-.24, -.12, .22)
    hands = [(wx, wy - .02, wz), (wx + (.03 if kind not in ('bazooka', 'pfaust') else 0), wy - .01, wz + .36)]
    for sx, h in ((-1, hands[0]), (1, hands[1])):
        s = (sx * .3, 0, 0)
        e = (sx * .37, -.27, .08) if sx < 0 else (.33, -.25, .2)
        b.tube(s, e, .085, .07, 8, P['coat'])
        b.tube(e, h, .072, .055, 8, P['coat'])
        b.sph(.07, .07, .07, h, 7, 5, SKIN)
    b.push(T(wx, wy + .02, wz) @ R(0, 0, 0))
    weapon(b, kind)
    b.pop()


def soldier(name, pal, weap, kit=None):
    P = PAL[pal]
    m = Model(name, True, .8)
    b = m.part('body'); torso(b, P, .85, kit)
    a = m.part('arms', (0, 1.46, 0)); arms(a, P, weap)
    for n, sx in (('legL', 1), ('legR', -1)):
        leg(m.part(n, (sx * .13, .85, 0)), P)
    return m


def crew(b, pal, pos, ry=0, weap=None, pose='stand', kit=None, s=1.0):
    """Tripulante parado, fundido à peça b."""
    P = PAL[pal]
    drop = {'stand': 0, 'kneel': .36, 'sit': .45}[pose]
    b.push(T(*pos) @ R(0, ry, 0) @ S(s))
    b.push(T(0, -drop, 0))
    torso(b, P, .85, kit)
    b.push(T(0, 1.46, 0))
    if weap:
        arms(b, P, weap)
    else:
        for sx in (-1, 1):
            b.tube((sx * .3, 0, 0), (sx * .36, -.24, .16), .085, .07, 8, P['coat'])
            b.tube((sx * .36, -.24, .16), (sx * .16, -.2, .44), .072, .055, 8, P['coat'])
            b.sph(.07, .07, .07, (sx * .16, -.2, .44), 7, 5, SKIN)
    b.pop(); b.pop()
    if pose == 'stand':
        for sx in (-1, 1):
            b.push(T(sx * .13, .85, 0)); leg(b, P); b.pop()
    elif pose == 'kneel':
        b.push(T(.13, .49, 0))
        b.tube((0, 0, 0), (0, .02, .42), .11, .09, 8, P['trou']); b.tube((0, .02, .42), (0, -.42, .4), .09, .08, 8, P['trou'])
        b.box(.18, .13, .34, (0, -.42, .46), col=P['boot'], bev=.03); b.pop()
        b.push(T(-.13, .49, 0))
        b.tube((0, 0, 0), (0, -.4, .1), .11, .09, 8, P['trou']); b.tube((0, -.4, .1), (0, -.42, -.35), .085, .08, 8, P['boot']); b.pop()
    else:
        for sx in (-1, 1):
            b.push(T(sx * .15, .4, 0))
            b.tube((0, 0, 0), (0, .02, .42), .11, .09, 8, P['trou']); b.tube((0, .02, .42), (0, -.36, .44), .09, .08, 8, P['trou'])
            b.box(.18, .13, .34, (0, -.36, .5), col=P['boot'], bev=.03); b.pop()
    b.pop()


def all_infantry():
    return [
        soldier('rifle', 'us', 'rifle'), soldier('engineer', 'eng', 'smg', 'eng'),
        soldier('bazooka', 'us', 'bazooka'), soldier('mortarman', 'us', 'smg', 'mortar'),
        soldier('medic', 'med', 'smg', 'med'), soldier('para', 'para', 'smg', 'para'),
        soldier('gren', 'ger', 'kar'), soldier('pgren', 'smock', 'pfaust'),
    ]

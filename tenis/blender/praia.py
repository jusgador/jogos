"""Porto das Dunas: mar aberto para -z e dunas com eólicas para +z.
Malhas fixas: areia, mar, vila, praia. O jogo repete coqueiro1..3, sombra e arbusto nos lugares da lista `lugares`
(em extras) e anima espuma1..4, jangada, kite, pipa, eolica e rotor."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cenario import *

r = np.random.default_rng(12)
AREIA, AREIA2, MOLHADA, RESTINGA = cor(0xf2dfb4), cor(0xd9bb84), cor(0xc4a470), cor(0x8fa35a)
MAR = -.16                                                                                   # nível do mar


def ruido(x, z):
    return .5 + .25 * (np.sin(x * .031 + 1.3 * np.sin(z * .017)) + np.sin(z * .043 + 1.7 * np.sin(x * .023) + 2))


def orla(x):
    """z da beira d'água: reta em frente à arena, com uma ponta de terra à esquerda."""
    ponta = suave(-x, 30, 52) * (1 - suave(-x, 165, 215))
    return -33 + 1.6 * np.sin(x * .05 + .6) + 1.1 * np.sin(x * .13) - 158 * ponta * (.82 + .18 * np.sin(x * .06))


def altura(x, z):
    d = z - orla(x)
    praia = -.03 - .17 * np.clip((9 - d) / 9, 0, None) ** 1.4 - .06 * np.clip(-d, 0, 60)
    fora = np.maximum(suave(z, 50, 105), suave(np.abs(x), 62, 120) * suave(z, -4, 40))
    u = (z * .92 + x * .30 + 13 * np.sin(x * .030 + 1) + 6 * np.sin(x * .071)) / 47                # cristas de duna: subida longa e descida curta
    f = u - np.floor(u); p = np.where(f < .72, suave(f, 0, .72), 1 - suave(f, .72, 1))
    a = (5.5 + 9 * ruido(x * 1.7, z)) * (.75 + .9 * suave(z, 90, 210))
    return np.maximum(praia, -6) + fora * (p * a + 5 * suave(z, 110, 230) * ruido(x, z * 1.3))


def corAreia(x, y, z, ny):
    d = z - orla(x)
    c = mistura(AREIA2, AREIA, suave(ny, .72, .98))
    c = c * (1 + .035 * np.sin(z * 1.9 + 3 * np.sin(x * .21)) * suave(y, .5, 3))[..., None]            # marcas do vento
    c = mistura(c, RESTINGA, .75 * suave(ruido(x * 2.3 + 40, z * 2.1), .60, .82) * suave(ny, .93, .99) * suave(np.maximum(z, np.abs(x) - 20), 34, 60) * suave(d, 25, 45))
    return mistura(MOLHADA, c, suave(d, .5, 7))


def faixa(a, b, n, k):
    """Coordenadas mais juntas perto de zero."""
    t = np.linspace(-1, 1, n); s = np.sign(t) * np.abs(t) ** k; return np.where(s < 0, -s * a, s * b)


areia = relevo(faixa(-300, 300, 92, 1.45), np.concatenate([np.linspace(-215, -62, 22), np.linspace(-55, 40, 34), np.linspace(44, 270, 58)]), altura, corAreia)

# ---------- mar ----------
def corMar(x, y, z, ny):
    f = np.clip(orla(x) - z, 0, None); banco = .5 + .5 * np.sin(z * .16 + 2 * np.sin(x * .04))
    c = mistura(cor(0x9deee0), cor(0x3cc4cf), suave(f, 0, 12)); c = mistura(c, cor(0x1f95c6), suave(f, 10, 45)); c = mistura(c, cor(0x0f6aa8), suave(f, 40, 150))
    return mistura(c, cor(0x7fe0d6), .35 * suave(banco, .6, 1) * suave(f, 6, 16) * (1 - suave(f, 40, 70)))


mar = relevo(faixa(-900, 900, 70, 1.9), np.concatenate([-np.linspace(1, 0, 28) ** 2.6 * 900 - 34, np.linspace(-32.5, -24, 9)]), lambda x, z: np.full(np.shape(x), MAR), corMar, 'agua')


def espuma(desl, larg, sem, alto=0.0):
    """Renda de espuma acompanhando a beira."""
    q = np.random.default_rng(sem); fa = q.uniform(0, 6, 4); xs = np.linspace(-58, 130, 150); v, f = [], []
    for i, x in enumerate(xs):
        z = float(orla(np.array(x))) + desl if desl > -4 else -33 + desl + 1.5 * math.sin(x * .06 + fa[3])
        w = larg * (.35 + .65 * abs(math.sin(x * .42 + fa[0])) ** .7 * (.6 + .4 * math.sin(x * .17 + fa[1]))) * max(.05, math.sin((i / 149) * math.pi) ** .3)
        if desl <= -4:
            w *= max(0, math.sin(x * .055 + fa[2])) ** .6 + .02                                    # ao largo a onda quebra em trechos
        v += [(x, .03, z + w * .5), (x, .03 + alto, z), (x, .03, z - w * .8)]
        if i:
            a = 3 * i; f += [(a - 3, a, a + 1, a - 2), (a - 2, a + 1, a + 2, a - 1)]
    v = np.array(v); f = f if lisa(v, f)[:, 1].mean() > 0 else [k[::-1] for k in f]
    return Peca(v - [0, 0, 0], f, np.tile([0, 1.0, 0], (len(v), 1)), np.ones(3), 'espuma')


# ---------- coqueiro ----------
def coqueiro(sem, h, incl):
    q = np.random.default_rng(sem); ps = []
    tronco = [(0, -.4, 0), (incl * h * .10, h * .30, 0), (incl * h * .38, h * .68, 0), (incl * h, h, 0)]
    N = 13; ps.append(tubo(tronco, lambda u: (.30 - .13 * u + .10 * max(0, 1 - u * 9)) * (1.10 if round(u * (N - 1)) % 2 else .93), 7, lambda u: cor(0x9a7a55) * (.72 + .40 * (round(u * (N - 1)) % 2)) * (.8 + .2 * u), N))
    topo = np.array(tronco[-1], float)
    for k in range(13):
        a = k * 2.39996 + q.uniform(-.2, .2); novo = k >= 10; el = q.uniform(.9, 1.15) if novo else q.uniform(.15, .75); L = q.uniform(3.1, 4.0) * (.75 if novo else 1)
        d, w, n = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)]), 8
        P = [topo + d * (L * s * math.cos(el * (1 - s))) + np.array([0, L * (math.sin(el) * s - (.95 if not novo else .45) * s ** 2.1), 0]) for s in np.linspace(0, 1, n + 1)]
        v, c, f = [], [], []; tom = q.uniform(.85, 1.12)
        for i, p in enumerate(P):
            s = i / n; la = .78 * math.sin(math.pi * min(1, .10 + s * .88)) ** .65 * (1 if i % 2 else .52)            # borda serrilhada = folíolos
            v += [p, p + w * la - np.array([0, la * .55, 0]) + d * la * .35, p - w * la - np.array([0, la * .55, 0]) + d * la * .35]
            g = mistura(cor(0x2c7d34), cor(0x8cc04a), s * .55 + (.25 if novo else 0)) * tom; c += [g * .72, g * 1.08, g * 1.08]
            if i:
                b = 3 * i; f += [(b - 3, b, b + 1, b - 2), (b - 3, b - 1, b + 2, b)]
        v = np.array(v); m = lisa(v, f); s = 1 if m[:, 1].mean() > 0 else -1
        ps.append(Peca(v, f if s > 0 else [t[::-1] for t in f], m * s * .5 + np.array([0, .5, 0]), np.array(c), 'folha'))
    for k in range(5):
        a = k * 1.26; ps.append(mover(COCO, topo + np.array([math.cos(a) * .27, -.32, math.sin(a) * .27])))
    return ps


COCO = esculpir(lambda x, y, z: elipsoide(x, y, z, (0, 0, 0), (.17, .21, .17)), (-.25,) * 3, (.25,) * 3, .06, 24, cor(0x7a8a34), 'estadio')
sombra = Peca([(0, .012, 0)] + [(math.sin(i / 18 * 2 * math.pi) * (3.0 if i % 2 else 1.7) - 4.2, .012, math.cos(i / 18 * 2 * math.pi) * (3.0 if i % 2 else 1.7) - 3.0) for i in range(18)], [(0, 1 + i, 1 + (i + 1) % 18) for i in range(18)], [(0, 1, 0)] * 19, np.ones(3) * .1, 'sombra')
sombra.v[0] = (-4.2, .012, -3.0)
arbusto = copa(0x9ab35a, 0x4f6b32, 60, 3); arbusto.v = arbusto.v * [1.3, .62, 1.3] + [0, .25, 0]

# ---------- barracas, guarda-sóis e jangadas na areia ----------
PALHA, PALHA2, MAD, BRANCO = cor(0xc9a563), cor(0x9c7a42), cor(0x7a5230), cor(0xf6f3ea)


def barraca(x, z, larg, prof, giro):
    L = Lote(); a, b = larg / 2, prof / 2
    L.caixa((-a - .6, 0, -b - .6), (a + .6, .28, b + .6), cor(0xb98d5c), 1.6)
    for px in np.linspace(-a, a, 4):
        for pz in (-b, b):
            L.cilindro((px, pz), .13, .11, .28, 3.1, MAD, 6, 1, False)
    L.caixa((-a * .62, .28, -b * .35), (a * .62, 1.35, b * .30), cor(0xd98a4a), 1.2); L.caixa((-a * .70, 1.35, -b * .45), (a * .70, 1.46, b * .42), MAD)
    L.caixa((-a * .55, 2.0, -b * .10), (a * .55, 2.75, 0), cor(0x1f8fb0)); L.caixa((-a * .50, 2.15, .0), (a * .50, 2.6, .03), BRANCO)
    for k, (e, y0, y1) in enumerate(((1.25, 2.75, 3.75), (.92, 3.55, 4.55), (.56, 4.35, 5.35))):                # telhado de palha em três camadas
        c = PALHA * (1.05 - .06 * k); t = e * .30
        q = [(-a * e, y0, -b * e), (a * e, y0, -b * e), (a * e, y0, b * e), (-a * e, y0, b * e)]; tp = [(-a * t - .3, y1, 0), (a * t + .3, y1, 0)]
        for p, o, tt in ((q[3], q[2], (tp[1], tp[0])), (q[1], q[0], (tp[0], tp[1]))):
            L.quad(p, o, tt[0], tt[1], c, 10, 2)
        L.quad(q[2], q[1], tp[1], tp[1], c * .9, 4, 1); L.quad(q[0], q[3], tp[0], tp[0], c * .9, 4, 1)
        for p, o in ((q[3], q[2]), (q[2], q[1]), (q[1], q[0]), (q[0], q[3])):                                    # franja
            p, o = np.array(p), np.array(o); n = 12
            for i in range(n):
                u, w = p + (o - p) * i / n, p + (o - p) * (i + 1) / n; m = (u + w) / 2 - [0, .42, 0]; L.quad(u, m, w, w, PALHA2)
        for p, o, tt in ((q[2], q[3], tp[0]), (q[0], q[1], tp[1])):
            L.quad(p, o, tt, tt, PALHA2 * .6)
    return mover(L.peca('estadio'), (x, 0, z), 1, giro)


def guardaSol(x, z, c, giro):
    L = Lote(); L.cilindro((0, 0), .05, .05, 0, 2.5, BRANCO, 6, 1, False)
    P = lambda k, ra, y: (math.sin(k / 10 * 2 * math.pi) * ra, y, math.cos(k / 10 * 2 * math.pi) * ra)
    for k in range(10):
        t = cor(c) if k % 2 else BRANCO; L.quad(P(k, 1.75, 2.18), P(k + 1, 1.75, 2.18), P(k + 1, .9, 2.62), P(k, .9, 2.62), t); L.quad(P(k, .9, 2.62), P(k + 1, .9, 2.62), (0, 2.78, 0), (0, 2.78, 0), t)
        L.quad(P(k + 1, 1.75, 2.17), P(k, 1.75, 2.17), (0, 2.6, 0), (0, 2.6, 0), t * .72)
    for s in (-1, 1):                                                                              # espreguiçadeiras
        m = lambda p, s=s: np.array([p[0] * 1.0 + s * 1.15, p[1], p[2]])
        L.caixa((-.32, .30, -.5), (.32, .38, 1.1), BRANCO, None, 'xXyYzZ', m)
        L.quad(m(np.array([-.32, .36, -.5])), m(np.array([.32, .36, -.5])), m(np.array([.32, .92, -1.05])), m(np.array([-.32, .92, -1.05])), cor(c)); L.quad(m(np.array([.32, .35, -.5])), m(np.array([-.32, .35, -.5])), m(np.array([-.32, .91, -1.07])), m(np.array([.32, .91, -1.07])), cor(c) * .7)
        for dz in (-.4, 1.0):
            L.caixa((-.30, 0, dz - .04), (.30, .30, dz + .04), BRANCO * .8, None, 'xXzZ', m)
    return mover(L.peca('estadio'), (x, 0, z), 1, giro)


def jangada(c1, c2):
    """Jangada cearense: casco de tábuas, banco, mastro curvo e vela triangular."""
    ps = [tubo([(-2.9, .42, dz), (-1.6, .22, dz), (1.6, .20, dz), (2.9, .52, dz * .8)], .20, 6, cor(0xb98a56) * (.88 + .12 * (i % 2)), 7, fecha=True) for i, dz in enumerate((-.85, -.51, -.17, .17, .51, .85))]
    L = Lote(); L.caixa((-1.5, .85, -.75), (-1.1, .95, .75), MAD); L.caixa((1.0, .80, -.55), (1.3, .90, .55), MAD)
    for x0 in (-1.3, 1.15):
        for z0 in (-.6, .6):
            L.barra((x0, .3, z0), (x0, .9, z0), .08, .08, MAD)
    ps.append(L.peca('estadio'))
    mastro = curva([(1.15, .3, 0), (1.0, 2.6, .05), (.55, 4.9, .10), (-.15, 6.6, .12)], 9); ps.append(tubo(mastro, lambda u: .085 - .05 * u, 6, MAD))
    pe = np.array([-2.9, 1.25, .75]); v, c, f, n = [], [], [], 7
    for i, p in enumerate(mastro[1:]):                                                             # vela estufada entre o mastro e a ponta da retranca
        for j in range(n):
            t = j / (n - 1); q = p * (1 - t) + (pe + (p - pe) * (i / 7) ** 1.0 * .985) * t; q = q + np.array([.1, 0, .62]) * math.sin(math.pi * t) * math.sin(math.pi * min(1, .15 + (1 - i / 7) * .85)); v.append(q); c.append(cor(c1) if (i // 2) % 2 == 0 else cor(c2))
    for i in range(7):
        for j in range(n - 1):
            f.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
    v = np.array(v); m = lisa(v, f); ps.append(Peca(v, f, m, np.array(c), 'folha')); ps.append(tubo([mastro[1], pe], .05, 5, MAD, 3))
    return ps


praia = [barraca(-41, -20, 11, 7, .25), barraca(38, -21, 12, 7, -.18), barraca(66, -19, 9, 6.5, .1), barraca(-40, 2, 9, 6.5, 1.5)]
UMB = (0xff3b4e, 0xffd23a, 0x2f7bff, 0x22c55e, 0xff7a1a, 0xff5fa8)
ocup = [(-41, -20, 9), (38, -21, 9), (66, -19, 8), (-40, 2, 8)]
livre = lambda x, z, d: all(math.hypot(x - a, z - b) > d + e for a, b, e in ocup)
fora = lambda x, z: abs(x) > 28 or z > 34 or (z < -22.5 and abs(x) > 7.5)
for x in (-24, -17.5, -11, 10.5, 16, 22.5, 29, 47, 54, 76, 84, 95, 104):
    z = -27.2 + r.uniform(-.8, 1.2)
    if fora(x, z) and livre(x, z, 1):
        praia.append(guardaSol(x, z, UMB[r.integers(6)], math.pi + r.uniform(-.25, .25))); ocup.append((x, z, 2.2))
for x, g, a, b in ((-31, 1.9, 0xffffff, 0xff7a1a), (59, 1.3, 0xffd23a, 0x1f8fd0)):
    praia += [mover(p, (x, .05, -28), 1, g) for p in jangada(a, b) if p.mat != 'folha']; ocup.append((x, -28, 3.5))
    velaNaAreia = [mover(p, (x, .05, -28), 1, g) for p in jangada(a, b) if p.mat == 'folha']; praia += velaNaAreia

# ---------- vila na ponta: hotéis, toboágua e casas nas dunas ----------
vila = Lote(); TELHA = cor(0xc8643c)


def hotel(x, z, w, d, andares, c, giro):
    L = Lote(); h = andares * 3.2; L.caixa((-w / 2, -.6, -d / 2), (w / 2, h, d / 2), cor(c), 6, 'xXzZ')
    for a in range(andares):
        y = a * 3.2
        for s in (-1, 1):
            z0 = s * d / 2
            for i in range(int(w / 3.4)):
                x0 = -w / 2 + 1.0 + i * 3.4; q = [(x0, y + .5, z0 + s * .04), (x0 + 2.1, y + .5, z0 + s * .04), (x0 + 2.1, y + 2.5, z0 + s * .04), (x0, y + 2.5, z0 + s * .04)]; L.quad(*(q if s > 0 else q[::-1]), cor(0x3f6f8c))
            L.caixa((-w / 2, y + 2.75, min(z0, z0 + s * 1.2)), (w / 2, y + 2.95, max(z0, z0 + s * 1.2)), BRANCO)
    e = 1.0; q = [(-w / 2 - e, h, -d / 2 - e - .8), (w / 2 + e, h, -d / 2 - e - .8), (w / 2 + e, h, d / 2 + e + .8), (-w / 2 - e, h, d / 2 + e + .8)]; k = d * .30; tp = [(-w / 2 + d * .4, h + k, 0), (w / 2 - d * .4, h + k, 0)]
    L.quad(q[3], q[2], tp[1], tp[0], TELHA); L.quad(q[1], q[0], tp[0], tp[1], TELHA * .92); L.quad(q[2], q[1], tp[1], tp[1], TELHA * .96); L.quad(q[0], q[3], tp[0], tp[0], TELHA * .96); L.quad(*q, BRANCO * .8)
    return mover(L.peca('estadio'), (x, float(altura(np.array(float(x)), np.array(float(z)))), z), 1, giro)


predios = [hotel(-100, -146, 34, 12, 5, 0xf3e6cf, .25), hotel(-140, -156, 28, 12, 4, 0xf6f1e6, -.2), hotel(-92, -112, 22, 10, 3, 0xf0d9b8, .5), hotel(-128, -120, 30, 12, 5, 0xf3e6cf, .1), hotel(-62, -96, 16, 9, 2, 0xffffff, .3),
           hotel(92, 30, 26, 10, 3, 0xf6f1e6, 1.3), hotel(-94, 26, 24, 10, 3, 0xf3e6cf, 1.7), hotel(112, -4, 20, 9, 2, 0xf0d9b8, .1)]
TX, TZ, H = -53.0, -150.0, 34.0; T = Lote()                                                          # torre do toboágua do parque aquático
for sx in (-1, 1):
    for sz in (-1, 1):
        T.barra((TX + sx * 3.4, -.5, TZ + sz * 3.4), (TX + sx * 1.9, H, TZ + sz * 1.9), .5, .5, BRANCO)
for i in range(6):
    y0, y1 = i * H / 6, (i + 1) * H / 6; e0, e1 = 3.4 - 1.5 * i / 6, 3.4 - 1.5 * (i + 1) / 6
    for s in (-1, 1):
        T.barra((TX - e0, y0, TZ + s * e0), (TX + e1, y1, TZ + s * e1), .22, .22, cor(0x2f9bd8)); T.barra((TX + s * e0, y0, TZ + e0), (TX + s * e1, y1, TZ - e1), .22, .22, cor(0x2f9bd8))
T.caixa((TX - 3, H, TZ - 3), (TX + 3, H + .5, TZ + 3), cor(0x2f9bd8)); T.cilindro((TX, TZ), 3.4, .2, H + 3.4, H + 5.6, cor(0xffc93a), 10)
for sx in (-1, 1):
    for sz in (-1, 1):
        T.barra((TX + sx * 2.6, H, TZ + sz * 2.6), (TX + sx * 2.6, H + 3.5, TZ + sz * 2.6), .2, .2, BRANCO)
desc = [(TX - 2.5, H + .8, TZ + 1), (TX - 6, H - 1.5, TZ + 2), (TX - 10, H * .45, TZ + 3), (TX - 15, 4.0, TZ + 5), (TX - 22, 1.6, TZ + 8), (TX - 30, 1.4, TZ + 11)]
predios += [T.peca('estadio'), tubo(desc, .95, 7, cor(0xffd23a), 26), tubo([(TX + 2.0, H * .62, TZ), (TX + 7, H * .55, TZ + 5), (TX + 5, H * .42, TZ + 12), (TX - 3, H * .32, TZ + 11), (TX - 4, H * .20, TZ + 4), (TX + 3, H * .10, TZ + 6), (TX + 1, 1.2, TZ + 15)], .9, 7, cor(0xff5a4e), 44)]

# ---------- peças animadas ----------
def aerogerador():
    B = cor(0xf4f6f8); torre = [revolucao([(1.9, -3, B * .9), (1.6, 12, B), (1.0, 38, B), (.9, 39, B)], 12)]
    nac = esculpir(lambda x, y, z: corte(elipsoide(x, y, z, (0, 0, .9), (1.5, 1.45, 4.6)), z - 4.4, .3), (-2, -2, -4), (2, 2, 5), .35, 160, B, 'estadio'); torre.append(mover(nac, (0, 39.9, 0)))
    pas = [mover(esculpir(lambda x, y, z: elipsoide(x, y, z, (0, 0, -.2), (1.15, 1.15, 1.5)), (-1.4, -1.4, -2), (1.4, 1.4, 1.6), .25, 90, B, 'estadio'), (0, 0, 0))]
    for k in range(3):
        a = k * 2 * math.pi / 3; v, f, n = [], [], 9
        for i in range(n):
            s = i / (n - 1); y = .8 + 19.5 * s; w = (.55 + 1.15 * math.sin(math.pi * min(1, s * 3.2 + .12)) if s < .28 else 1.62 * (1 - s) ** .8 + .12); tw = .5 * (1 - s) ** 2; e = .24 * (1 - s) + .04
            for px, pz in ((-w * .35, 0), (w * .1, -e), (w * .65, 0), (w * .1, e)):
                qx, qz = px * math.cos(tw) - pz * math.sin(tw), px * math.sin(tw) + pz * math.cos(tw) - .3; v.append((qx * math.cos(a) - y * math.sin(a), qx * math.sin(a) + y * math.cos(a), qz))
        for i in range(n - 1):
            for q in range(4):
                f.append((i * 4 + q, i * 4 + (q + 1) % 4, i * 4 + 4 + (q + 1) % 4, i * 4 + 4 + q))
        f.append(tuple((n - 1) * 4 + q for q in range(4))); v = np.array(v); m = lisa(v, f); cen = np.repeat([v[i * 4:i * 4 + 4].mean(0) for i in range(n)], 4, 0)
        if np.sum(m * (v - cen)) < 0:
            f, m = [t[::-1] for t in f], -m
        cc = np.repeat([B if i < n - 2 else cor(0xe5533d) for i in range(n)], 4, 0); pas.append(Peca(v, f, m, cc, 'estadio'))
    return torre, pas


torre, rotor = aerogerador()
# kitesurf: a pipa em arco (com os cabos) e a pessoa na prancha
v, c, f, n = [], [], [], 13
for i in range(n):
    a = (i / (n - 1) - .5) * 2.5; w = 1.25 * math.cos(a * .55) ** 1.2 + .25
    for t in (0, .5, 1):
        v.append((math.sin(a) * 3.3, math.cos(a) * 2.4 + .35 * math.sin(math.pi * t), (t - .5) * 2 * w)); c.append(cor(0xffffff) if i % 4 == 2 else np.array([.92, .92, .92]) * [1, .16, .10] if t else np.array([1.0, .75, .05]))
    if i:
        b = 3 * i; f += [(b - 3, b, b + 1, b - 2), (b - 2, b + 1, b + 2, b - 1)]
v = np.array(v) + [0, 9.5, -7]; m = lisa(v, f); pipa = [Peca(v, f, m if m[:, 1].mean() > 0 else -m, np.array(c), 'folha')]
L = Lote()
for s in (-1, 1):
    L.barra((s * .25, 1.45, -.35), (s * 3.0, 10.4, -7), .035, .035, BRANCO * .8)
L.caixa((-.95, .02, -.24), (.95, .10, .24), cor(0xffd23a)); L.caixa((-.55, .10, -.10), (-.35, .75, .10), cor(0x2a2a30)); L.caixa((.35, .10, -.10), (.55, .75, .10), cor(0x2a2a30)); L.caixa((-.30, .70, -.02), (.30, 1.35, .30), cor(0x1f8fb0)); L.barra((-.3, 1.42, -.38), (.3, 1.42, -.38), .05, .05, cor(0x2a2a30))
for s in (-1, 1):
    L.barra((s * .30, 1.25, .1), (s * .22, 1.42, -.36), .09, .09, cor(0xc68642))
kite = [L.peca('estadio'), mover(COCO, (0, 1.55, .12))]; kite[1].c = np.broadcast_to(cor(0xb97a4a), kite[1].c.shape).copy()

# ---------- lugares repetidos: tipo, x, y, z, giro, escala ----------
lug = []
def planta(t, x, z, e, d):
    if not fora(x, z) or not livre(x, z, d):
        return False
    y = float(altura(np.array(float(x)), np.array(float(z))))
    lug.append((t, x, y, z, r.uniform(0, 6.28) if z > -24 else -math.pi / 2 + r.uniform(-.7, .7) + math.pi, e)); ocup.append((x, z, d)); return True


for x in np.arange(-56, 140, 6.4):                                                                 # fileira da beira
    planta(r.integers(3), x + r.uniform(-1.5, 1.5), float(orla(np.array(x))) + r.uniform(8.0, 10.5), r.uniform(.85, 1.15), 2.2)
for x, z, k in ((-34, -8, 5), (-36, 14, 5), (34, -6, 5), (36, 12, 5), (-30, 40, 5), (0, 44, 6), (30, 41, 5), (50, -10, 4), (-52, -14, 4), (70, 8, 4), (-66, 14, 4)):   # touceiras
    for i in range(k):
        planta(r.integers(3), x + r.uniform(-7, 7), z + r.uniform(-6, 6), r.uniform(.8, 1.2), 2.0)
for i in range(60):                                                                                # ponta de terra
    x = r.uniform(-150, -44); z = float(orla(np.array(x))) + r.uniform(9, 85)
    if z < -44 and all(math.hypot(p.v[:, 0].mean() - x, p.v[:, 2].mean() - z) > 15 for p in predios):
        planta(r.integers(3), x, z, r.uniform(.9, 1.3), 3)
nCoq = len(lug)
for i in range(260):                                                                                # restinga
    x, z = r.uniform(-150, 150), r.uniform(-10, 190)
    if ruido(np.array(x * 2.3 + 40), np.array(z * 2.1)) > .62 and (z > 38 or abs(x) > 34) and altura(np.array(x), np.array(z)) < 9:
        e = r.uniform(.5, 1.3); lug.append((3, x, float(altura(np.array(x), np.array(z))), z, r.uniform(0, 6), e))
EOL = [(x + r.uniform(-6, 6), z + r.uniform(-8, 8)) for x, z in ((-120, 205), (-82, 188), (-44, 212), (-10, 192), (30, 210), (66, 190), (104, 206), (-60, 252), (8, 255), (80, 250))]

fixas = praia + predios
iluminar(fixas, 2.2, 16, .72, .55, chao=-.03)
areia.c = areia.c * (1 - .42 * (1 - oclusao(areia.v, areia.n, arvore(fixas + [areia]), 6.0, 20, .15)))[:, None]

a = objeto('areia', [areia]); objeto('mar', [mar]); objeto('vila', predios)
solidas, panos = [p for p in praia if p.mat != 'folha'], [p for p in praia if p.mat == 'folha']
objeto('praia', solidas); objeto('panos', panos)
for i, (d, w, al) in enumerate(((1.0, 1.0, 0), (-1.0, .65, 0), (-9, 1.3, .3), (-19, 1.6, .45))):
    objeto(f'espuma{i + 1}', [espuma(d, w, i + 3, al)])
for i, (h, inc) in enumerate(((9.5, .16), (12, .24), (10.5, .05))):
    q = coqueiro(i + 5, h, inc); objeto(f'coqueiro{i + 1}', [p for p in q if p.mat != 'folha']); objeto(f'folhas{i + 1}', [p for p in q if p.mat == 'folha'])
objeto('sombra', [sombra]); objeto('arbusto', [arbusto]); objeto('eolica', torre); objeto('rotor', rotor); objeto('kite', kite); objeto('pipa', pipa)
j = jangada(0xffffff, 0xff7a1a); objeto('jangada', [p for p in j if p.mat != 'folha']); objeto('vela', [p for p in j if p.mat == 'folha'])
a['lugares'] = [int(round(k * (1 if i == 0 else 100))) for l in lug for i, k in enumerate(l)]
a['eolicas'] = [int(round(k * 100)) for x, z in EOL for k in (x, float(altura(np.array(x), np.array(z))), z)]
print('TRIS', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects}, 'COQUEIROS', nCoq, 'ARBUSTOS', len(lug) - nCoq)
exportar('praia.glb', extras=True)
if argumento('--imagem'):
    C = lambda n: bpy.data.objects[n]
    for t, x, y, z, g, e in lug:
        for n in ((f'coqueiro{t + 1}', f'folhas{t + 1}') if t < 3 else ('arbusto',)):
            o = bpy.data.objects.new('i', C(n).data); o.location = (x, -z, y); o.rotation_euler[2] = g; o.scale = (e, e, e); bpy.context.scene.collection.objects.link(o)
    for x, z in EOL:
        for n in ('eolica', 'rotor'):
            o = bpy.data.objects.new('i', C(n).data); o.location = (x, -z + (2.6 if n == 'rotor' else 0), float(altura(np.array(x), np.array(z))) + (39.9 if n == 'rotor' else 0)); bpy.context.scene.collection.objects.link(o)
    for n in ('coqueiro1', 'folhas1', 'coqueiro2', 'folhas2', 'coqueiro3', 'folhas3', 'arbusto', 'eolica', 'rotor', 'sombra'):
        C(n).hide_render = True
    for n in ('kite', 'pipa'):
        C(n).location = (18, 62, 0)
    for n in ('jangada', 'vela'):
        C(n).location = (-6, 50, 0); C(n).scale = (1.3,) * 3
    previa(argumento('--imagem'), [(0, 5), (180, 6), (35, 22)], px=520, alvo=(0, 4, -10), dist=34, persp=62)

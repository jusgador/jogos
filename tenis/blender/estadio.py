"""Estádio principal: muretas, arquibancadas, cobertura, refletores, molduras do placar, bancos, nuvens e colinas.
O sol e a sombra ambiente são calculados aqui e gravados na cor dos vértices: não custam nada durante o jogo.
Nós do GLB: `lados` (vale para toda arena com arquibancada), `fundos` (só no estádio), `beira` (bancos), `cobertura`, `luzes`,
`nuvem1..3` e `colinas`. O nó `lados` leva em extras a lista de assentos, com a luz de cada um."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *

HL, HDW = 23.77 / 2, 10.97 / 2
AX, AZ = HDW + 4.6, HL + 6.4               # muretas
ZS = HL + 6                                # meio comprimento das arquibancadas laterais
SOL = np.array([14, 32, 10.0]); SOL /= np.linalg.norm(SOL)
CONC, CONC2, VERDE, AZUL, AZUL2, BRANCO, METAL, ESCURO = [cor(h) for h in (0xc3cad6, 0xaab3c2, 0x1b5a43, 0x1f3f86, 0x2f62c4, 0xf4f6fa, 0xd3d9e2, 0x1a2340)]
AMARELO = cor(0xffc93a)
CORREDORES_Z, CORREDORES_X, LARG = (-12.4, -4.2, 4.2, 12.4), (-3.9, 3.9), 1.15


class Lote:
    """Quadriláteros soltos (faces planas, sem vértice compartilhado)."""
    def __init__(s):
        s.v, s.c = [], []

    def quad(s, a, b, c, d, cor_, nu=1, nv=1):
        a, b, c, d = [np.array(p, float) for p in (a, b, c, d)]
        for i in range(nu):
            for j in range(nv):
                p = lambda u, w: (a * (1 - u) + b * u) * (1 - w) + (d * (1 - u) + c * u) * w
                s.v.append([p(i / nu, j / nv), p((i + 1) / nu, j / nv), p((i + 1) / nu, (j + 1) / nv), p(i / nu, (j + 1) / nv)]); s.c.append(cor_)

    def caixa(s, mn, mx, cor_, passo=None, faces='xXyYzZ', m=None):
        """Caixa alinhada; `passo` divide as faces longas para a sombra gravada ter resolução; `m` transforma os cantos."""
        x0, y0, z0 = mn; x1, y1, z1 = mx
        n = lambda t: max(1, int(round(abs(t) / passo))) if passo else 1
        F = {'x': ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), n(z1 - z0), n(y1 - y0)), 'X': ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), n(z1 - z0), n(y1 - y0)),
             'y': ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), n(x1 - x0), n(z1 - z0)), 'Y': ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), n(x1 - x0), n(z1 - z0)),
             'z': ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), n(x1 - x0), n(y1 - y0)), 'Z': ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), n(x1 - x0), n(y1 - y0))}
        for k in faces:
            a, b, c, d, u, v = F[k]
            if m is not None:
                a, b, c, d = [m(np.array(p, float)) for p in (a, b, c, d)]
            s.quad(a, b, c, d, cor_, u, v)

    def barra(s, a, b, larg, alt, cor_):
        """Barra de seção retangular entre dois pontos."""
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); w = (b - a) / L
        u = np.cross([0, 1, 0], w); u = np.array([1.0, 0, 0]) if np.linalg.norm(u) < 1e-3 else u / np.linalg.norm(u); t = np.cross(w, u)
        s.caixa((-larg / 2, -alt / 2, 0), (larg / 2, alt / 2, L), cor_, m=lambda p: a + u * p[0] + t * p[1] + w * p[2])

    def cilindro(s, c, r0, r1, y0, y1, cor_, lados=10, nv=1, topo=True):
        P = lambda i, r, y: (c[0] + math.sin(i / lados * 2 * math.pi) * r, y, c[1] + math.cos(i / lados * 2 * math.pi) * r)
        for i in range(lados):
            s.quad(P(i, r0, y0), P(i + 1, r0, y0), P(i + 1, r1, y1), P(i, r1, y1), cor_, 1, nv)
            if topo:
                s.quad(P(i, r1, y1), P(i + 1, r1, y1), (c[0], y1, c[1]), (c[0], y1, c[1]), cor_)

    def espelho(s, eixo):
        """Acrescenta a cópia espelhada em x (0) ou z (2)."""
        for q, c in list(zip(s.v, s.c)):
            r = [p.copy() for p in q][::-1]
            for p in r:
                p[eixo] *= -1
            s.v.append(r); s.c.append(c)

    def junta(s, o):
        s.v += o.v; s.c += o.c; return s

    def peca(s, mat):
        v = np.array(s.v).reshape(-1, 3); n = np.cross(v[1::4] - v[0::4], v[3::4] - v[0::4]); n2 = np.cross(v[2::4] - v[1::4], v[3::4] - v[1::4])
        n = np.where(np.linalg.norm(n, axis=1, keepdims=True) > 1e-9, n, n2); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        f = [(k, k + 1, k + 2) if np.allclose(v[k + 2], v[k + 3]) else (k, k + 1, k + 2, k + 3) for k in range(0, len(v), 4)]
        return Peca(v, f, np.repeat(n, 4, 0), np.repeat(np.array(s.c), 4, 0), mat)


def vaos(a, b, corredores):
    """Trechos entre os corredores."""
    e = [a]
    for c in corredores:
        e += [c - LARG / 2, c + LARG / 2]
    e.append(b)
    return list(zip(e[::2], e[1::2]))


assentos = []                              # x, y, z, giro (múltiplos de 90°)

# ---------- arquibancada lateral (lado +x; o outro é espelho) ----------
lado = Lote()
for i in range(10):
    topo, x = 1.4 + i * .48, AX + .45 + i * .9
    base = 0 if i == 0 else topo - .48
    lado.quad((x, base, -ZS), (x, base, ZS), (x, topo, ZS), (x, topo, -ZS), CONC2 if i else AZUL, 30, 2 if i == 0 else 1)   # espelho do degrau
    lado.quad((x, topo, ZS), (x + .9, topo, ZS), (x + .9, topo, -ZS), (x, topo, -ZS), CONC, 2, 30)                         # piso
    lado.quad((x - .004, topo - .07, -ZS), (x - .004, topo - .07, ZS), (x - .004, topo, ZS), (x - .004, topo, -ZS), BRANCO, 15)
    for s in (-1, 1):                                                                                               # testeiras
        a, b = (x, 0, s * ZS), (x + .9, 0, s * ZS)
        q = [a, b, (b[0], topo, b[2]), (a[0], topo, a[2])]; lado.quad(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), CONC2, 1, 3)
    for c in CORREDORES_Z:
        if i < 9:
            lado.caixa((x + .45, topo, c - LARG / 2), (x + .9, topo + .24, c + LARG / 2), CONC * .96, faces='xYzZ')
            lado.quad((x + .446, topo + .17, c - LARG / 2), (x + .446, topo + .17, c + LARG / 2), (x + .446, topo + .24, c + LARG / 2), (x + .446, topo + .24, c - LARG / 2), AMARELO)
XF = AX + .45 + 9
lado.caixa((XF, 0, -ZS), (XF + .3, 7.0, ZS), CONC2, 2.4, 'xXYzZ')                                                    # parede do fundo
lado.caixa((XF - .02, 6.2, -ZS), (XF + .32, 6.75, ZS), AZUL2, 2.4, 'xXyYzZ')
lado.barra((AX + .5, 2.02, -ZS), (AX + .5, 2.02, ZS), .06, .06, BRANCO)                                              # guarda-corpo
for z in np.linspace(-ZS + .1, ZS - .1, 16):
    lado.barra((AX + .5, 1.4, z), (AX + .5, 2.0, z), .05, .05, BRANCO)
# mureta da quadra
lado.caixa((AX - .125, 0, -AZ), (AX + .125, 1.06, AZ), VERDE, 1.3, 'xXYzZ')
lado.caixa((AX - .16, 1.06, -AZ - .16), (AX + .16, 1.14, AZ + .16), BRANCO, 2.6)
lado.caixa((AX - .15, 0, -AZ), (AX + .15, .10, AZ), VERDE * .6, 2.6, 'xXY')

# ---------- cobertura ----------
def perfil(u):
    """u = 0 na borda da quadra, 1 atrás."""
    return AX + 1.7 + 9.6 * u, 11.55 - .55 * u - .95 * u * u


cob, N = Lote(), 7
for k in range(N):
    (xa, ya), (xb, yb) = perfil(k / N), perfil((k + 1) / N)
    cob.quad((xa, ya, ZS), (xb, yb, ZS), (xb, yb, -ZS), (xa, ya, -ZS), BRANCO, 1, 6)
    cob.quad((xa, ya - .16, -ZS), (xb, yb - .16, -ZS), (xb, yb - .16, ZS), (xa, ya - .16, ZS), cor(0xdfe7f2), 1, 14)
    for s in (-1, 1):
        q = [(xa, ya - .16, s * ZS), (xb, yb - .16, s * ZS), (xb, yb, s * ZS), (xa, ya, s * ZS)]; cob.quad(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), AZUL2)
xa, ya = perfil(0)
cob.caixa((xa - .12, ya - .55, -ZS), (xa, ya + .12, ZS), AZUL, 3, 'xXyYzZ')
cob.caixa((xa - .135, ya - .30, -ZS), (xa - .12, ya - .18, ZS), BRANCO, None, 'xyY')
for z in np.linspace(-ZS + 1.2, ZS - 1.2, 8):                                                                       # tesouras e pilares
    for k in range(4):
        (x0, y0), (x1, y1) = perfil(k / 4), perfil((k + 1) / 4)
        cob.barra((x0, y0 - .30 - .10 * k, z), (x1, y1 - .40 - .10 * k, z), .16, .34 + .06 * k, METAL)
    xb, yb = perfil(1)
    cob.barra((XF + .55, 0, z), (xb - .3, yb - .3, z), .30, .42, METAL)
    x2, y2 = perfil(.42); cob.barra((XF + .15, 7.0, z), (x2, y2 - .45, z), .14, .18, METAL)
for u in (.30, .62):                                                                                                # terças
    x2, y2 = perfil(u); cob.barra((x2, y2 - .24, -ZS), (x2, y2 - .24, ZS), .10, .14, METAL)

# ---------- arquibancada do fundo (-z; o outro é espelho) ----------
fundo, XE = Lote(), AX + .2
for i in range(8):
    topo, z = 1.6 + i * .55, -(AZ + 2.725 + i * .95)
    base = 0 if i == 0 else topo - .55
    fundo.quad((-XE, base, z), (XE, base, z), (XE, topo, z), (-XE, topo, z), CONC2 if i else AZUL, 18, 2 if i == 0 else 1)
    fundo.quad((-XE, topo, z), (XE, topo, z), (XE, topo, z - .95), (-XE, topo, z - .95), CONC, 18, 2)
    fundo.quad((-XE, topo - .07, z + .004), (XE, topo - .07, z + .004), (XE, topo, z + .004), (-XE, topo, z + .004), BRANCO, 9)
    for s in (-1, 1):
        q = [(s * XE, 0, z), (s * XE, 0, z - .95), (s * XE, topo, z - .95), (s * XE, topo, z)]; fundo.quad(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), CONC2, 1, 3)
    for c in CORREDORES_X:
        if i < 7:
            fundo.caixa((c - LARG / 2, topo, z - .95), (c + LARG / 2, topo + .275, z - .475), CONC * .96, faces='xXYZ')
            fundo.quad((c - LARG / 2, topo + .205, z - .471), (c + LARG / 2, topo + .205, z - .471), (c + LARG / 2, topo + .275, z - .471), (c - LARG / 2, topo + .275, z - .471), AMARELO)
ZF = -(AZ + 2.725 + 8 * .95)
fundo.caixa((-XE, 0, ZF - .3), (XE, 6.5, ZF), CONC2, 2.4, 'xXYzZ'); fundo.caixa((-XE - .02, 5.85, ZF - .32), (XE + .02, 6.3, ZF + .02), AZUL2, 2.4)
fundo.barra((-XE, 2.22, -(AZ + 2.78)), (XE, 2.22, -(AZ + 2.78)), .06, .06, BRANCO)
for x in np.linspace(-XE + .1, XE - .1, 10):
    fundo.barra((x, 1.6, -(AZ + 2.78)), (x, 2.2, -(AZ + 2.78)), .05, .05, BRANCO)
fundo.quad((-AX, 0, -AZ), (AX, 0, -AZ), (AX, 0, -AZ - 2.725), (-AX, 0, -AZ - 2.725), CONC2, 14, 2)                    # passagem
fundo.quad((AX, .0, -ZS + .4), (AX + 13.5, .0, -ZS + .4), (AX + 13.5, .0, -AZ - 13), (AX, .0, -AZ - 13), CONC, 8, 8)     # praça dos cantos
fundo.quad((-AX - 13.5, .0, -ZS + .4), (-AX, .0, -ZS + .4), (-AX, .0, -AZ - 13), (-AX - 13.5, .0, -AZ - 13), CONC, 8, 8)
for s in (-1, 1):                                                                                                   # torres de escada com bandeiras
    c = (s * (AX + 5.4), -(AZ + 5.2))
    fundo.cilindro(c, 2.7, 2.7, 0, 7.6, BRANCO, 20, 4)
    for y0, y1, r, k in ((1.2, 1.5, 2.74, AZUL2), (3.3, 3.9, 2.73, AZUL), (5.5, 6.1, 2.73, AZUL), (7.6, 8.1, 2.95, AZUL)):
        fundo.cilindro(c, r, r, y0, y1, k, 20, 1, y1 > 8)
    for k, h in enumerate((0xe3242b, 0xffffff, 0x1f6b3a)):
        a = (k - 1) * .9; x, z = c[0] + a * 1.5, c[1]
        fundo.barra((x, 8.0, z), (x, 11.6, z), .07, .07, METAL)
        for w in range(4):                                                                                          # pano ondulado, dos dois lados
            f = lambda t: (x + t * .42, .10 * math.sin(t * 1.9))
            (x0, d0), (x1, d1) = f(w), f(w + 1); q = [(x0, 10.6, z + d0), (x1, 10.6, z + d1), (x1, 11.5, z + d1), (x0, 11.5, z + d0)]
            fundo.quad(*q, cor(h)); fundo.quad(*q[::-1], cor(h))

# mureta dos fundos e molduras do placar: valem em todas as arenas com estádio
comum_ = Lote()
comum_.caixa((-AX, 0, -AZ - .125), (AX, 1.06, -AZ + .125), VERDE, 1.3, 'xXYzZ')
comum_.caixa((-AX, 1.06, -AZ - .16), (AX, 1.14, -AZ + .16), BRANCO, 2.6)
comum_.caixa((-AX, 0, -AZ - .15), (AX, .10, -AZ + .15), VERDE * .6, 2.6, 'YzZ')
zp, yp = -(AZ + 11.5), 9.3
comum_.caixa((-4.75, yp - 2.05, zp - .35), (4.75, yp + 2.05, zp + .24), ESCURO, 1.6)
for a, b in (((-4.75, yp + 1.72), (4.75, yp + 2.05)), ((-4.75, yp - 2.05), (4.75, yp - 1.72)), ((-4.75, yp - 1.72), (-4.34, yp + 1.72)), ((4.34, yp - 1.72), (4.75, yp + 1.72))):
    comum_.caixa((a[0], a[1], zp + .24), (b[0], b[1], zp + .42), AZUL2, None, 'xXyYZ')
for x in (-3.2, 3.2):
    comum_.caixa((x - .22, 0, zp - .32), (x + .22, yp - 2.0, zp + .12), METAL, 1.6, 'xXzZ')
comum_.barra((-3.2, 5.6, zp - .1), (3.2, 5.6, zp - .1), .16, .20, METAL)

# ---------- refletores ----------
luz = Lote()
P = np.array([AX + 13, 0, -(AZ + 9)])
comum_.cilindro((P[0], P[2]), .38, .24, 0, 21.4, METAL, 8, 4, False)
w = -np.array([P[0], 22.6, P[2]]); w /= np.linalg.norm(w); u = np.cross([0, 1, 0], w); u /= np.linalg.norm(u); t = np.cross(w, u); O = np.array([P[0], 22.6, P[2]])
m = lambda p: O + u * p[0] + t * p[1] + w * p[2]
comum_.caixa((-2.3, -1.45, -.28), (2.3, 1.45, -.12), METAL * .8, m=m)
for i in range(4):
    for j in range(3):
        cx, cy = (i - 1.5) * 1.1, (j - 1) * .92
        comum_.caixa((cx - .46, cy - .38, -.12), (cx + .46, cy + .38, .14), ESCURO, faces='xXyY', m=m)
        luz.caixa((cx - .42, cy - .34, 0), (cx + .42, cy + .34, .12), cor(0xfff6da), faces='Z', m=m)

# ---------- beira da quadra: bancos e guarda-sóis (atrás do limite de corrida dos jogadores) ----------
beira = Lote()
for s in (-1, 1):
    x, z = -(AX - .62), s * 3.3
    beira.caixa((x - .26, .40, z - .95), (x + .24, .47, z + .95), BRANCO, .6)
    beira.caixa((x - .32, .50, z - .95), (x - .25, .95, z + .95), BRANCO, .6)
    for dz in (-.8, .8):
        beira.caixa((x - .24, 0, z + dz - .04), (x + .20, .40, z + dz + .04), METAL)
    beira.caixa((x - .05, .47, z - .85), (x + .22, .74, z - .30), cor(0xe3242b if s > 0 else 0x2f7bff)); beira.caixa((x + .05, .74, z - .66), (x + .12, .82, z - .48), ESCURO)
    beira.caixa((x - .22, 0, z + s * 1.55 - .28), (x + .22, .42, z + s * 1.55 + .28), cor(0x2f9bff)); beira.caixa((x - .24, .42, z + s * 1.55 - .30), (x + .24, .50, z + s * 1.55 + .30), BRANCO)
    beira.cilindro((x - .30, z), .035, .035, 0, 2.7, METAL, 6)
    for k in range(8):                                                                                              # guarda-sol
        p = lambda a, r, y: (x - .30 + .25 + math.sin(a / 8 * 2 * math.pi) * r, y, z + math.cos(a / 8 * 2 * math.pi) * r)
        c = AZUL2 if k % 2 else BRANCO; topo = (x - .05, 2.86, z)
        beira.quad(p(k, 1.25, 2.36), p(k + 1, 1.25, 2.36), topo, topo, c); beira.quad(p(k + 1, 1.25, 2.35), p(k, 1.25, 2.35), topo, topo, c * .8)

# ---------- montagem dos lados ----------
lado.espelho(0); cob.espelho(0); fundo.espelho(2)
comum2 = Lote(); comum2.junta(comum_)
torre = Lote(); lz2 = Lote(); lz2.junta(luz)
# refletor, mureta e placar: o refletor existe nos quatro cantos; mureta e placar só espelham em z
nf = next(i for i, q in enumerate(comum_.v) if abs(q[0][0]) > AX + 12)
fixo, torre = Lote(), Lote(); fixo.v, fixo.c = comum_.v[:nf], comum_.c[:nf]; torre.v, torre.c = comum_.v[nf:], comum_.c[nf:]
fixo.espelho(2); torre.espelho(2); torre.espelho(0); luz.espelho(2); luz.espelho(0)
lados = Lote().junta(lado).junta(fixo).junta(torre)
P_b = beira.peca('estadio')
P_l, P_c, P_f, P_z = lados.peca('estadio'), cob.peca('cobertura'), fundo.peca('estadio'), luz.peca('luz')

# assentos na mesma ordem do jogo: laterais primeiro
for sx in (-1, 1):
    for i in range(10):
        for a, b in vaos(-ZS + .25, ZS - .25, CORREDORES_Z):
            n = int((b - a - .1) / .62)
            for k in range(n):
                assentos.append((sx * (AX + .9 + i * .9), 1.4 + i * .48, (a + b) / 2 + (k - (n - 1) / 2) * .62, -1 if sx > 0 else 1))
nLados = len(assentos)
for sz in (-1, 1):
    for i in range(8):
        for a, b in vaos(-XE + .2, XE - .2, CORREDORES_X):
            n = int((b - a - .1) / .62)
            for k in range(n):
                assentos.append(((a + b) / 2 + (k - (n - 1) / 2) * .62, 1.6 + i * .55, sz * (AZ + 3.2 + i * .95), 2 if sz > 0 else 0))

# ---------- luz gravada ----------
chao = Peca([(-60, -.01, 60), (60, -.01, 60), (60, -.01, -60), (-60, -.01, -60)], [(0, 1, 2, 3)], [(0, 1, 0)] * 4, BRANCO)
bvh = arvore([P_l, P_c, P_f, P_b, chao]); sol = Vector(SOL)


def iluminar(p, alcance=3.2, raios=20, sombra=.70, amb=.58):
    # canto um pouco para dentro da face: evita que o raio nasça dentro da peça vizinha
    c = np.repeat(np.array([p.v[k:k + 4].mean(0) for k in range(0, len(p.v), 4)]), 4, 0); q = p.v * .94 + c * .06
    ao = oclusao(q, p.n, bvh, alcance, raios, .02)
    s = np.array([1.0 if (n @ SOL) <= 0 or bvh.ray_cast(Vector(a + n * .03), sol, 80)[0] is None else 0.0 for a, n in zip(q, p.n)])
    frio = np.array([.88, .95, 1.10])                                                                               # a sombra puxa para o azul do céu
    p.c = p.c * (1 - amb * (1 - ao))[:, None] * np.where(s[:, None] > 0, 1.0, sombra * frio)


for p in (P_l, P_f):
    iluminar(p)
iluminar(P_b, .5, 20, 1.0, .6)                                                                                     # a sombra do sol nos bancos é a do jogo
iluminar(P_c, 2.0, 16, .9, .5)
luzAssento = []
for x, y, z, g in assentos:
    o = Vector((x, y + .75, z)); luzAssento.append(1.0 if bvh.ray_cast(o, sol, 80)[0] is None else .72)

# ---------- nuvens e colinas ----------
def nuvem(semente):
    r = np.random.default_rng(semente); b = [(0, 0, 0, .34)]
    for k in range(9):
        x = r.uniform(-.85, .85); ra = (.32 - .16 * abs(x)) * r.uniform(.75, 1.1); b.append((x, ra * .45 + r.uniform(-.02, .14) * (1 - abs(x)), r.uniform(-.22, .22), ra))

    def f(x, y, z):
        d = None
        for bx, by, bz, ra in b:
            e = np.sqrt((x - bx) ** 2 + (y - by) ** 2 + (z - bz) ** 2) - ra; d = e if d is None else uniao(d, e, .07)
        return corte(d, -y - .04, .06)                                                                               # base achatada
    return esculpir(f, (-1.35, -.3, -.75), (1.35, .85, .75), .045, 420, lambda x, y, z: mistura(cor(0xb9cbe6), cor(0xffffff), suave(y, -.05, .35)), 'nuvem')


nuvens = [nuvem(s) for s in (3, 8, 21)]
U, R = 96, (110, 135, 165, 200, 245)
hv, hc = [], []
for j, r in enumerate(R):
    for i in range(U):
        a = i / U * 2 * math.pi
        h = [0, .35, .85, 1.0, .6][j] * (9 + 7 * math.sin(a * 3 + 1) + 5 * math.sin(a * 7 + j) + 3 * math.sin(a * 13 + 2 * j)) if j else -1
        hv.append((math.cos(a) * r, max(h, -1), math.sin(a) * r)); hc.append(mistura(cor(0x64b356), cor(0x8fc79a), min(1, .15 + j * .2)))
hf = [(j * U + i, (j + 1) * U + i, (j + 1) * U + (i + 1) % U, j * U + (i + 1) % U) for j in range(len(R) - 1) for i in range(U)]
hv = np.array(hv); n = lisa(hv, hf)
if n[:, 1].mean() < 0:
    hf = [q[::-1] for q in hf]; n = -n
colinas = Peca(hv, hf, n, np.array(hc), 'estadio')


def arvores(lugares):
    """Copas arredondadas em volta do estádio."""
    copa = esculpir(lambda x, y, z: uniao(uniao(elipsoide(x, y, z, (0, 0, 0), (1, .9, 1)), elipsoide(x, y, z, (.55, -.25, .3), (.62, .55, .6)), .15), elipsoide(x, y, z, (-.5, -.2, -.35), (.66, .58, .6)), .15), (-1.4, -1.2, -1.4), (1.4, 1.2, 1.4), .09, 150, lambda x, y, z: mistura(cor(0x1f6b37), cor(0x5fb04e), suave(y, -.8, .8)), 'estadio')
    o = []
    for x, z, h, k in lugares:
        o.append(Peca(copa.v * [h * .36, h * .36, h * .36] + [x, h * .72, z], copa.f, copa.n, copa.c * k, 'estadio'))
        t = Lote(); t.cilindro((x, z), h * .045, h * .035, 0, h * .5, cor(0x6b4a2f), 6, 1, False); o.append(t.peca('estadio'))
    return o


r = np.random.default_rng(5); L = []
for sz in (-1, 1):
    for x in np.linspace(-34, 34, 13):
        L.append((x + r.uniform(-1.5, 1.5), sz * (AZ + 17 + r.uniform(0, 7)), r.uniform(5.5, 9), r.uniform(.85, 1.1)))
verde = arvores(L)
plano = [colinas] + verde

a = objeto('lados', [P_l], plano=True); objeto('beira', [P_b], plano=True); objeto('cobertura', [P_c], plano=True); objeto('fundos', [P_f], plano=True); objeto('luzes', [P_z], plano=True)
for i, p in enumerate(nuvens):
    objeto(f'nuvem{i + 1}', [p])
objeto('colinas', plano)
a['assentos'] = [int(round(k)) for (x, y, z, g), l in zip(assentos, luzAssento) for k in (x * 100, y * 100, z * 100, g, l * 100)]
a['nLados'] = nLados
print('TRIS', {'lados': P_l.tris, 'cobertura': P_c.tris, 'fundos': P_f.tris, 'luzes': P_z.tris, 'nuvens': sum(p.tris for p in nuvens), 'colinas': sum(p.tris for p in plano)}, 'ASSENTOS', nLados, len(assentos))
exportar('estadio.glb', extras=True)
if argumento('--imagem'):
    for o in list(bpy.data.objects):
        if o.name.startswith('nuvem'):
            bpy.data.objects.remove(o)
    previa(argumento('--imagem'), [(0, 11), (40, 24)], px=640, alvo=(0, 3, -4), dist=30, persp=58)

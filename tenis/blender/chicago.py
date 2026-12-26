"""Chicago, vista do Grant Park: norte em -z, lago Michigan a leste (+x).
Norte: Cloud Gate, Pritzker Pavilion, Aon, Two Prudential, Crain, Aqua, St. Regis, Marina City, Trump e John Hancock.
Sul: Buckingham Fountain, Willis Tower, 311 South Wacker, CNA (vermelho) e Field Museum. Oeste: o trem elevado.
As fachadas saem em três malhas (vidro, tijolo, concreto), com UV em metros: a textura de janelas é feita pelo jogo.
O jogo anima trem, roda, gondola, jatos e veleiro, e repete arvore1..2 e poste nos lugares da lista `lugares`."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cenario import *

r = np.random.default_rng(23)
LAGO, CW, CH = 75, 12.8, 14.4                                                                # beira do lago; a textura cobre 4 x 4 janelas
F = {k: Lote() for k in ('vidro', 'tijolo', 'concreto')}
S = Lote(); lisas = []                                                                       # peças sem janelas
BRANCO, PEDRA, METAL, PRETO = cor(0xf4f3ee), cor(0xd9d3c6), cor(0xb9c0c9), cor(0x24262b)


def ret(x, z, w, d, g=0.0, canto=0.0):
    """Planta retangular (com cantos chanfrados, se pedido), no sentido anti-horário visto de cima."""
    a, b, k = w / 2, d / 2, canto
    P = [(-a + k, b), (a - k, b), (a, b - k), (a, -b + k), (a - k, -b), (-a + k, -b), (-a, -b + k), (-a, b - k)] if k else [(-a, b), (a, b), (a, -b), (-a, -b)]
    c, s = math.cos(g), math.sin(g); return [(x + p * c + q * s, z - p * s + q * c) for p, q in P]


def circ(x, z, ra, n, fase=0.0):
    return [(x + math.sin(i / n * 2 * math.pi + fase) * ra, z + math.cos(i / n * 2 * math.pi + fase) * ra) for i in range(n)]


def prisma(P, y0, Q, y1, c, estilo, teto=None, ku=1.0, kv=1.0, tom=None):
    """Paredes entre a planta P (em y0) e a planta Q (em y1), com janelas; teto liso por cima."""
    n, u = len(P), 0.0; c = cor(c) if isinstance(c, int) else c; L = F.get(estilo, S)
    t = tom or (lambda y: .70 + .34 * min(1, y / 45))                                         # mais escuro perto da rua
    k0, k1 = c * t(y0), c * t(y1)
    for i in range(n):
        j = (i + 1) % n; w = math.dist(P[i], P[j]); u0, u1 = round(u / 3.2) * 3.2 if n < 9 else u, 0; u1 = u0 + (max(1, round(w / 3.2)) * 3.2 if n < 9 else w); u += w
        uv = None if L is S else [(u0 * ku / CW, y0 * kv / CH), (u1 * ku / CW, y0 * kv / CH), (u1 * ku / CW, y1 * kv / CH), (u0 * ku / CW, y1 * kv / CH)]
        L.quad((P[i][0], y0, P[i][1]), (P[j][0], y0, P[j][1]), (Q[j][0], y1, Q[j][1]), (Q[i][0], y1, Q[i][1]), np.array([k0, k0, k1, k1]), uv=uv)
    if teto is not False:
        m = np.mean(Q, 0); k = (cor(teto) if isinstance(teto, int) else c * .62) * t(y1)
        for i in range(n):
            j = (i + 1) % n; S.quad((Q[i][0], y1, Q[i][1]), (Q[j][0], y1, Q[j][1]), (m[0], y1, m[1]), (m[0], y1, m[1]), k)


def torre(x, z, w, d, h, c, estilo, y0=0.0, g=0.0, canto=0.0, **k):
    P = ret(x, z, w, d, g, canto); prisma(P, y0, P, y0 + h, c, estilo, **k)


def mastro(x, z, y0, h, ra, c=BRANCO):
    S.cilindro((x, z), ra, ra * .45, y0, y0 + h, c, 6, 1, False)


ocup = [(0, 0, 44), (-14, -54, 20), (24, -66, 19), (12, 58, 26)]
def reserva(x, z, ra):
    ocup.append((x, z, ra))


LONGE, TAM = 1.60, .90                                                                      # o skyline fica mais longe e um pouco menor, para caber inteiro no quadro


def longe(f, x, z, *a):
    """Constrói em (x, z) e afasta o prédio do parque, sem mudar a direção em que ele aparece."""
    lotes = list(F.values()) + [S]; n0 = [len(L.v) for L in lotes]; m0 = len(lisas); f(x, z, *a); C = np.array([x, 0, z], float)
    T = lambda q: C * LONGE + (np.asarray(q) - C) * TAM
    for L, n in zip(lotes, n0):
        for i in range(n, len(L.v)):
            L.v[i] = [T(q) for q in L.v[i]]
    for q in lisas[m0:]:
        q.v = T(q.v)


# ---------- marcos do norte ----------
def aon(x, z):
    torre(x, z, 21, 21, 4, 0x8d9095, 'concreto'); torre(x, z, 20, 20, 120, 0xf3f1ea, 'concreto', 4, ku=2.0); torre(x, z, 20.2, 20.2, 3.2, 0xb9b6ad, 'liso', 118); torre(x, z, 12, 12, 3, 0x9a9890, 'liso', 124); reserva(x, z, 17)


def prudential(x, z):
    c = 0x9db3bd; torre(x, z, 20, 20, 78, c, 'vidro')
    for i, (w, h) in enumerate(((17, 8), (13.5, 8), (10, 7))):
        y = 78 + i * 8; torre(x, z, w, w, h, c, 'vidro', y, g=0); torre(x, z, w * .72, w * 1.16, h + 1.5, 0xc7ccd0, 'vidro', y)
    P = ret(x, z, 9, 9, math.pi / 4); prisma(P, 101, [(x, z)] * 4, 118, 0xd6dde2, 'vidro', teto=False); mastro(x, z, 112, 26, .45); reserva(x, z, 17)


def crain(x, z):
    """Topo cortado em losango, voltado para o parque."""
    P = ret(x, z, 21, 21, math.pi / 4); f = max(range(4), key=lambda i: P[i][1]); alt = lambda i: {0: 52, 1: 70, 2: 90, 3: 70}[(i - f) % 4]; c = cor(0xe9ebee)
    for i in range(4):
        j = (i + 1) % 4; h0, h1 = alt(i), alt(j)
        F['concreto'].quad((P[i][0], 0, P[i][1]), (P[j][0], 0, P[j][1]), (P[j][0], h1, P[j][1]), (P[i][0], h0, P[i][1]), np.array([c * .72, c * .72, c, c]), uv=[(0, 0), (21 / CW, 0), (21 / CW, h1 / CH), (0, h0 / CH)])
    q = [np.array((P[i][0], alt(i), P[i][1])) for i in ((f) % 4, (f + 1) % 4, (f + 2) % 4, (f + 3) % 4)]
    S.quad(*q, cor(0x6f94b0)); up = np.array([0, .25, .25])
    for t in np.linspace(.08, .92, 7):                                                           # caixilhos claros da vidraça
        a, b = q[0] + (q[1] - q[0]) * t + up, q[3] + (q[2] - q[3]) * t + up; S.barra(a, b, .5, .3, BRANCO)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (0, 2)):
        S.barra(q[a] + up, q[b] + up, .9, .5, BRANCO)
    reserva(x, z, 17)


def lajes(x, z, ys, contorno, e, c):
    """Lajes finas com o contorno dado por contorno(y) -> [(x, z)]."""
    v, cc, f = [], [], []
    for y in ys:
        P = contorno(y); n = len(P); b = len(v); k = c * (.78 + .24 * min(1, y / 45))
        for dy, t in ((0, .62), (e, 1.0)):
            v += [(x + p, y + dy, z + q) for p, q in P]; cc += [k * t] * n
        f += [(b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i) for i in range(n)]
        v += [(x, y, z), (x, y + e, z)]; cc += [k * .5, k * .92]
        f += [(b + (i + 1) % n, b + i, b + 2 * n) for i in range(n)] + [(b + n + i, b + n + (i + 1) % n, b + 2 * n + 1) for i in range(n)]
    v = np.array(v); lisas.append(Peca(v, f, lisa(v, f), np.array(cc), 'estadio'))


def aquaTorre(x, z):
    w, d, H = 24, 15, 88; torre(x, z, w, d, H, 0x8fbccd, 'vidro'); n = 34

    def cont(y):
        o = []
        for i in range(n):
            a = i / n * 2 * math.pi; sx, sz = math.sin(a), math.cos(a); k = min(w / 2 / max(abs(sx), 1e-6), d / 2 / max(abs(sz), 1e-6)); q = .35 + 1.7 * max(0, math.sin(a * 3 + y * .075) * math.cos(a * 2 - y * .05) + .30); o.append((sx * (k + q), sz * (k + q)))
        return o
    lajes(x, z, np.arange(3, H + 1, 3.2), cont, .45, BRANCO); torre(x, z, 12, 8, 3.5, 0x9aa0a6, 'liso', H); reserva(x, z, 17)


def regis(x, z):
    """Três prismas de troncos de pirâmide empilhados."""
    for k, (dx, H, c) in enumerate(((-9, 92, 0x6fa6bf), (0, 130, 0x4f8fb0), (9, 68, 0x86b8c8))):
        n = int(round(H / 13)); h = H / n
        for i in range(n):
            a, b = (9.6, 12.4) if (i + k) % 2 else (12.4, 9.6); prisma(ret(x + dx, z + dx * .25, 9.4, a), i * h, ret(x + dx, z + dx * .25, 9.4, b), (i + 1) * h, c, 'vidro', teto=(0x8a97a0 if i == n - 1 else False))
    reserva(x, z, 20)


def trump(x, z):
    c = 0xa9c4da
    for w, d, y0, y1 in ((26, 17, 0, 52), (22, 15, 52, 78), (18, 13, 78, 112), (12, 10, 112, 128)):
        torre(x + (26 - w) * .18, z, w, d, y1 - y0, c, 'vidro', y0, canto=3.0); torre(x + (26 - w) * .18, z, w + .5, d + .5, .9, 0xdfe7ee, 'liso', y1 - .9, canto=3.1)
    mastro(x + 2.4, z, 128, 30, .8); reserva(x, z, 18)


def marina(x, z):
    H = 60; P = circ(x, z, 4.7, 16); prisma(P, 0, P, H, 0xb9bec6, 'concreto')
    pet = lambda R: (lambda y: [(math.sin(i / 32 * 2 * math.pi) * R * (1.05 if i % 2 else .93), math.cos(i / 32 * 2 * math.pi) * R * (1.05 if i % 2 else .93)) for i in range(32)])
    lajes(x, z, np.arange(2.2, 20, 1.7), lambda y: [(p, q) for p, q in circ(0, 0, 6.5, 24, y * .3)], .75, cor(0xe4e1d8))   # rampas de estacionamento
    lajes(x, z, np.arange(22.5, H, 2.5), pet(6.8), 1.05, cor(0xf0eee6)); S.cilindro((x, z), 3.4, 3.4, H, H + 3.5, cor(0xd9dcdf), 14); mastro(x, z, H + 3.5, 7, .2); reserva(x, z, 10)


def hancock(x, z):
    H, c = 142, cor(0x2b2d32); pl = lambda y, o=0.0: ret(x, z, 2 * (17 - 7 * y / H + o), 2 * (11 - 4.5 * y / H + o)); prisma(pl(0), 0, pl(H), H, c, 'vidro', tom=lambda y: 1.0)
    for k in range(5):
        y0, y1 = k * H / 5, (k + 1) * H / 5; A, B = pl(y0, .3), pl(y1, .3)
        for i in range(4):
            j = (i + 1) % 4; p = lambda P, y: (P[0], y, P[1])
            S.barra(p(A[i], y0), p(B[j], y1), .9, .6, cor(0x565c66)); S.barra(p(A[j], y0), p(B[i], y1), .9, .6, cor(0x565c66)); S.barra(p(B[i], y1), p(B[j], y1), 1.2, .6, cor(0x565c66)); S.barra(p(A[i], y0), p(B[i], y1), 1.1, 1.1, cor(0x43474f))
    prisma(pl(H - 5, .35), H - 5, pl(H, .35), H, 0x15161a, 'liso'); torre(x, z, 14, 8, 4, 0x3a3d44, 'liso', H)
    for s in (-1, 1):
        mastro(x + s * 4.5, z, H + 4, 14, .9); mastro(x + s * 4.5, z, H + 18, 18, .4, cor(0xe04a3a)); mastro(x + s * 4.5, z, H + 28, 9, .3)
    reserva(x, z, 24)


# ---------- marcos do sul ----------
def willis(x, z):
    T, HS = 9.2, ((98, 160, 133), (133, 160, 98), (74, 133, 74))
    for i in range(3):
        for j in range(3):
            a, b, h = x + (i - 1) * T, z + (j - 1) * T, HS[j][i]; torre(a, b, T, T, h, 0x2e3138, 'vidro', tom=lambda y: .9 + .2 * min(1, y / 80))
            for y in (40, 71, h - 5):
                torre(a, b, T + .25, T + .25, 4, 0x101114, 'liso', y)
    for s in (-1, 1):
        S.cilindro((x + s * 3.4, z - 4), .95, .95, 160, 172, BRANCO, 8); mastro(x + s * 3.4, z - 4, 172, 24 if s > 0 else 20, .55)
    reserva(x, z, 22)


def wacker311(x, z):
    c = 0xc79a86; torre(x, z, 20, 20, 58, c, 'concreto'); torre(x, z, 17, 17, 22, c, 'concreto', 58, canto=4.5); P = circ(x, z, 6.6, 16); prisma(P, 80, P, 93, 0xeaf4f8, 'vidro', teto=0xf5fafc)
    for a in range(4):
        q = a * math.pi / 2 + math.pi / 4; S.cilindro((x + math.sin(q) * 7.6, z + math.cos(q) * 7.6), 1.9, 1.9, 80, 86, cor(0xeaf4f8), 10)
    reserva(x, z, 16)


def cna(x, z):
    torre(x, z, 25, 15, 74, 0xc63a2c, 'concreto', tom=lambda y: .85 + .2 * min(1, y / 45)); torre(x, z, 14, 8, 4, 0x8e281e, 'liso', 74); reserva(x, z, 16)


def nema(x, z):
    for w, h, dx in ((22, 58, 0), (15, 26, -3.5), (8, 16, -7)):
        y = {22: 0, 15: 58, 8: 84}[w]; torre(x + dx, z, w, 14, h, 0x7d9db3, 'vidro', y)
    reserva(x, z, 16)


def museu(x, z):
    """Field Museum: pedra branca, colunata e frontão."""
    c = cor(0xf1ece0); S.caixa((x - 21, 0, z - 8), (x + 21, 1.6, z + 9), c * .86, 3); S.caixa((x - 20, 1.6, z - 5.5), (x + 20, 10.2, z + 8), c * .92, 3); S.caixa((x - 20.8, 10.2, z - 6.4), (x + 20.8, 11.4, z + 8.6), c, 4)
    S.caixa((x - 7.4, 1.6, z - 8), (x + 7.4, 2.0, z - 5), c); S.caixa((x - 7.8, 10.2, z - 8.4), (x + 7.8, 11.6, z - 5), c)
    a, b, t = (x + 7.8, 11.6, z - 8.4), (x - 7.8, 11.6, z - 8.4), (x, 15.0, z - 8.4); S.quad(a, b, t, t, c * .9)
    for s in (-1, 1):
        q = [(x + s * 8.2, 11.6, z - 8.8), (x + s * 8.2, 11.6, z + 4), (x, 15.3, z + 4), (x, 15.3, z - 8.8)]; S.quad(*(q if s < 0 else q[::-1]), cor(0x8fa39a))
    for i in range(6):
        S.cilindro((x - 6.4 + i * 2.56, z - 7.3), .62, .52, 2.0, 10.2, c, 10, 1, False)
    for s in (-1, 1):
        for i in range(6):
            S.cilindro((x + s * (9.6 + i * 2.0), z - 5.9), .34, .30, 1.6, 10.2, c, 8, 1, False)
    reserva(x, z, 23)


for f, x, z in ((aon, 19, -170), (prudential, -8, -176), (crain, -28, -150), (aquaTorre, 40, -172), (regis, 57, -204), (trump, -50, -214), (marina, -64, -160), (marina, -52, -163), (hancock, 6, -262)):
    longe(f, x, z)
reserva(6, -232, 20)
for f, x, z in ((willis, -42, 206), (wacker311, -70, 178), (cna, -10, 184), (nema, 40, 190)):
    longe(f, x, z)
museu(38, 128)

# ---------- quarteirões ----------
TIJ, CON, VID = (0xa5583c, 0x8c5a42, 0xb87a56, 0x9c4a38, 0xc29a72), (0xd8cdb8, 0xc9b79a, 0xe0dccf, 0xb5aea2, 0xcfc6b4), (0x8fb0c8, 0x6f8fa8, 0x9fb8c0, 0x5f7f98, 0x84a89c)


def caixaDagua(x, y, z):
    for a in (-1, 1):
        for b in (-1, 1):
            S.barra((x + a * 1.0, y, z + b * 1.0), (x + a * .9, y + 2.6, z + b * .9), .18, .18, PRETO)
    S.cilindro((x, z), 1.5, 1.45, y + 2.6, y + 5.6, cor(0x8a5f3c), 9); S.cilindro((x, z), 1.7, .1, y + 5.6, y + 7.0, cor(0x5a4a3c), 9, 1, False)


def predio(x, z, w, d, h, g=0.0):
    e = r.choice(['tijolo', 'concreto', 'vidro'], p=[.36, .36, .28]) if h < 62 else r.choice(['tijolo', 'concreto', 'vidro'], p=[.08, .40, .52]); c = {'tijolo': TIJ, 'concreto': CON, 'vidro': VID}[e][r.integers(5)]
    torre(x, z, w + .5, d + .5, 5, 0xcfc8ba if e != 'vidro' else 0x5b6670, 'vidro' if e == 'vidro' else 'concreto', g=g, kv=.72); y = 5
    if e == 'vidro':
        corpo = h - 5; torre(x, z, w, d, corpo, c, e, y, g, canto=2.2 if r.random() < .3 else 0); y += corpo
        if r.random() < .5:
            torre(x, z, w * .68, d * .68, h * .28, c, e, y, g); y += h * .28
        torre(x, z, w * .4, d * .4, 3.2, 0x7a828a, 'liso', y, g)
        if r.random() < .3:
            mastro(x, z, y + 3, r.uniform(9, 17), .3)
        return
    for k in range(1 if h < 36 else r.integers(1, 4)):                                            # recuos no estilo dos anos 20
        q = 1 - .20 * k; hh = (h - 5) * (.62 if k == 0 and h >= 36 else .24 if k else 1); torre(x, z, w * q, d * q, hh, c, e, y, g); y += hh
        torre(x, z, w * q + 1.1, d * q + 1.1, 1.0, 0xe6dfcf if e == 'tijolo' else c, 'liso', y - .6, g)                         # cornija
    if r.random() < .55:
        caixaDagua(x + w * .16, y + .4, z - d * .12)
    torre(x - w * .14, z + d * .1, w * .22, d * .25, 2.6, 0x8a8f94, 'liso', y + .4, g)


z = -128.0
while z < 150:                                                                                    # paredão da Michigan Avenue
    d = r.uniform(12, 19)
    if all(math.hypot(-60 - a, z + d / 2 - b) > c + 9 for a, b, c in ocup):
        predio(-60 - r.uniform(0, 2), z + d / 2, 17, d - .8, r.uniform(26, 52)); ocup.append((-60, z + d / 2, 11))
    z += d
nPred = t = 0
while nPred < 105 and t < 9000:
    t += 1; a, q = r.uniform(0, 2 * math.pi), r.uniform(104, 300); x, z = math.cos(a) * q, math.sin(a) * q; w, d = r.uniform(13, 24), r.uniform(13, 22); ra = max(w, d) * .72
    if x + ra > LAGO - 12 or abs(x + 40) < ra + 6 or any(math.hypot(x - i, z - j) < ra + k for i, j, k in ocup):
        continue
    if abs(math.degrees(math.atan2(x, abs(z)))) < 23 and q < 222:
        continue                                                                                  # corredor de vista atrás de cada fundo: só os marcos
    if abs(math.degrees(math.atan2(x, abs(z)))) > 62 and q > 190:
        continue                                                                                  # atrás do paredão: nunca aparece
    longe(predio, x, z, w, d, r.uniform(24, 58) + r.uniform(0, 48) * (q - 104) / 180, r.uniform(-.05, .05)); ocup.append((x, z, ra)); nPred += 1

# ---------- trem elevado ----------
LX, ACO = -40, cor(0x6b5a48)
S.caixa((LX - 2.9, 6.0, -300), (LX + 2.9, 6.45, 300), ACO, None)
for s in (-1, 1):
    S.caixa((LX + s * 2.9 - .15, 5.6, -300), (LX + s * 2.9 + .15, 7.0, 300), ACO * 1.12); S.caixa((LX + s * 3.05 - .05, 7.75, -300), (LX + s * 3.05 + .05, 7.85, 300), ACO * .9)
    for t in (-.72, .72):
        S.caixa((LX + s * 1.35 + t - .06, 6.45, -300), (LX + s * 1.35 + t + .06, 6.62, 300), METAL)
for i, z in enumerate(np.arange(-294, 295, 12)):
    perto_ = abs(z) < 170
    for s in (-1, 1):
        S.caixa((LX + s * 2.3 - .24, 0, z - .24), (LX + s * 2.3 + .24, 6, z + .24), ACO * .9, None, 'xXzZ')
        if perto_:
            for q in (-1, 1):
                S.barra((LX + s * 2.3, 4.2, z), (LX + s * 2.6, 5.8, z + q * 2.4), .18, .18, ACO)
    if perto_:
        S.caixa((LX - 2.6, 5.3, z - .2), (LX + 2.6, 6.0, z + .2), ACO)
for s in (-1, 1):                                                                                 # estação
    x0 = LX + s * 4.3; S.caixa((x0 - 1.3, 6.4, -92), (x0 + 1.3, 6.9, -56), cor(0xa9895f), 4); S.caixa((x0 - 1.6, 9.9, -90), (x0 + 1.6, 10.15, -58), cor(0x3f7f6a), 4)
    for z in np.arange(-88, -58, 7):
        S.caixa((x0 - .1, 6.9, z - .1), (x0 + .1, 9.9, z + .1), cor(0x3f7f6a)); S.caixa((x0 + s * .9 - .15, 0, z - .15), (x0 + s * .9 + .15, 6.4, z + .15), ACO)
    S.caixa((x0 + s * 1.2 - .05, 6.9, -92), (x0 + s * 1.2 + .05, 8.0, -56), BRANCO * .85)
trem = Lote()
for k in range(4):
    z = (k - 1.5) * 14.7; trem.caixa((-1.2, .75, z - 7), (1.2, 3.35, z + 7), cor(0xc9cfd6)); trem.caixa((-1.0, 3.35, z - 6.8), (1.0, 3.62, z + 6.8), cor(0x9aa2ab)); trem.caixa((-1.0, .15, z - 6), (1.0, .75, z + 6), PRETO)
    for s in (-1, 1):
        for a, b in ((-6.4, -4.9), (-3.2, -.4), (.4, 3.2), (4.9, 6.4)):
            q = [(s * 1.215, 1.95, z + a), (s * 1.215, 1.95, z + b), (s * 1.215, 2.95, z + b), (s * 1.215, 2.95, z + a)]; trem.quad(*(q if s < 0 else q[::-1]), cor(0x2a3644))
        for a in (-4.4, 3.5):
            q = [(s * 1.22, .95, z + a), (s * 1.22, .95, z + a + 1.0), (s * 1.22, 3.05, z + a + 1.0), (s * 1.22, 3.05, z + a)]; trem.quad(*(q if s < 0 else q[::-1]), cor(0x8d97a3))
        for y0, y1, c in ((1.35, 1.55, 0x1f5fd1), (1.20, 1.33, 0xd8232f)):
            q = [(s * 1.225, y0, z - 7), (s * 1.225, y0, z + 7), (s * 1.225, y1, z + 7), (s * 1.225, y1, z - 7)]; trem.quad(*(q if s < 0 else q[::-1]), cor(c))
for s in (-1, 1):
    z = s * 29.08; q = [(-.95, 1.9, z), (.95, 1.9, z), (.95, 3.0, z), (-.95, 3.0, z)]; trem.quad(*(q if s > 0 else q[::-1]), cor(0x1d2732))
    for x in (-.8, .8):
        trem.caixa((x - .18, 1.1, min(z, z + s * .08)), (x + .18, 1.4, max(z, z + s * .08)), cor(0xfff3c4))

# ---------- parque, praças e lago ----------
chao = Lote()
RUA, CALC, GRAMA, GRAMA2 = cor(0x6d7178), cor(0xbdb8ad), cor(0x67a552), cor(0x7bb562)
chao.quad((-640, -.06, 640), (LAGO, -.06, 640), (LAGO, -.06, -640), (-640, -.06, -640), RUA, 40, 60)


def piso(x0, z0, x1, z1, y, c, nu=1, nv=1):
    chao.quad((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), c, nu, nv)


piso(-34, -112, LAGO - 3, 112, -.035, CALC, 14, 28)
for x0, z0, x1, z1 in ((-33, -108, -4, -78), (0, -108, 44, -86), (-33, -40, -20, -20), (-33, -16, -24, 40), (24, -44, 46, 44), (50, -108, 70, 108), (-33, 44, -8, 108), (34, 48, 46, 108), (-4, 84, 30, 108), (-33, -76, -29, -44), (2, -48, 20, -30)):
    piso(x0, z0, x1, z1, -.012, GRAMA, max(1, int((x1 - x0) / 8)), max(1, int((z1 - z0) / 8)))
    for k in np.arange(z0, z1 - 2, 6.0):
        piso(x0, k, x1, min(k + 3, z1), -.006, GRAMA2, max(1, int((x1 - x0) / 8)))
piso(47, -640, 49.5, 640, -.008, cor(0x4c5057), 1, 40)                                             # Lake Shore Drive
for k in np.arange(-320, 320, 9):
    piso(48.15, k, 48.35, k + 4, -.002, BRANCO)
for ra, c, y in ((15.5, 0xcfc9bd, -.004), (12.5, 0xe2ddd1, .0), (11.2, 0xc2bbad, .004)):
    P = circ(-14, -54, ra, 40)
    for i in range(40):
        a, b = P[i], P[(i + 1) % 40]; chao.quad((a[0], y, a[1]), (b[0], y, b[1]), (-14, y, -54), (-14, y, -54), cor(c) * (1 if i % 2 else .95))
P0, P1 = circ(12, 58, 17.6, 48), circ(12, 58, 25, 48)
for i in range(48):
    j = (i + 1) % 48; chao.quad((P1[i][0], 0, P1[i][1]), (P1[j][0], 0, P1[j][1]), (P0[j][0], 0, P0[j][1]), (P0[i][0], 0, P0[i][1]), cor(0xd9b8a4) * (1 if i % 2 else .93))
for i, (dy, dx) in enumerate(((.45, 0), (.15, .8), (-.2, 1.6))):                                    # degraus da orla
    S.caixa((LAGO - 3 + dx, -.6, -640), (LAGO - 2.2 + dx, dy, 640), PEDRA * (1 - .06 * i))
agua = relevo(LAGO - 1 + np.linspace(0, 1, 18) ** 2.4 * 900, np.linspace(-900, 900, 40), lambda x, z: np.full(np.shape(x), -.25), lambda x, y, z, n: mistura(cor(0x4fb3c4), cor(0x1f6fa0), suave(x, LAGO, LAGO + 70)), 'agua')
S.caixa((150, -.5, -60), (153, .8, 150), PEDRA * .8, 12); S.cilindro((151.5, -66), 2.2, 1.6, 0, 9, BRANCO, 10); S.cilindro((151.5, -66), 1.9, 1.9, 9, 11, cor(0xd8322a), 10); S.cilindro((151.5, -66), 2.1, .1, 11, 13, cor(0xd8322a), 10)   # quebra-mar e farol

# Cloud Gate: feijão com o arco por baixo
feijao = esculpir(lambda x, y, z: corte(corte(elipsoide(x, y, z, (0, 4.5, 0), (10.2, 4.9, 6.4)), -elipsoide(x, y, z, (0, -.4, 0), (6.0, 4.0, 9.5)), 1.6), .02 - y, .5), (-11, -.6, -7.5), (11, 10, 7.5), .28, 2600, np.ones(3), 'espelho')
feijao = mover(feijao, (-14, 0, -54), 1, .12)

# Pritzker Pavilion: concha de placas de aço retorcidas e palco de madeira
pav = Lote(); px, pz = 24, -70
pav.caixa((px - 11, 0, pz - 5), (px + 11, 1.2, pz + 6), PEDRA, 3); pav.caixa((px - 9.5, 1.2, pz - 5), (px + 9.5, 8.2, pz - 4), cor(0xb9713c), 2); pav.quad((px - 9.5, 8.2, pz - 4), (px + 9.5, 8.2, pz - 4), (px + 10.5, 9.4, pz + 4), (px - 10.5, 9.4, pz + 4), cor(0xa8652f), 4, 2)
for s in (-1, 1):
    pav.caixa((min(px + s * 9.5, px + s * 10.3), 1.2, pz - 5), (max(px + s * 9.5, px + s * 10.3), 9, pz + 3), cor(0xb9713c), 2)
velas = []
for x0, y0, w, h, inc, tor in ((-13, 5, 8, 7, 1.0, .9), (-9, 9, 9, 8, .55, .7), (-3.5, 11, 8, 9, .15, -.6), (3, 11.5, 8, 8.5, -.12, .6), (8.5, 9.5, 9, 8, -.55, -.7), (13, 5.5, 8, 7, -1.0, -.9), (0, 9.5, 12, 4.5, 0, .3)):
    v, f, n = [], [], 9                                                                          # folha retorcida, com avesso
    for i in range(n):
        for j in range(n):
            a, b = i / (n - 1) - .5, j / (n - 1); X, Y = a * w * (1 - .25 * b), b * h; Z = 5 + 3.4 * math.sin(b * 2.2 + tor) * (.6 + abs(a)) + 2.2 * a * tor * b * 2
            v.append((px + x0 + X * math.cos(inc) - Y * math.sin(inc) * .8, y0 + X * math.sin(inc) * .5 + Y * math.cos(inc) * .8, pz + Z))
    f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]; v = np.array(v); m = lisa(v, f); m = m if m[:, 2].mean() > 0 else -m
    velas.append(Peca(v, f, m, np.array(cor(0xdfe4ea)) * np.repeat(.80 + .28 * np.linspace(0, 1, n), n)[:, None].reshape(n, n).T.reshape(-1, 1), 'chapa'))
for k in range(6):                                                                                 # treliça sobre o gramado
    z0 = pz + 9 + k * 4.4; velas.append(tubo([(px - 15, 0, z0), (px - 9, 6.8, z0), (px, 9.0, z0), (px + 9, 6.8, z0), (px + 15, 0, z0)], .16, 5, METAL, 12))

# Buckingham Fountain
G, G2, AG = cor(0xe0b8a2), cor(0xc99a86), cor(0x55b4dc); fx, fz = 12, 58; fonte = []
rev = lambda perf, lob=0, amp=0.0, s=32: fonte.append(revolucao(perf, s, (fx, 0, fz), 'estadio', lob, amp))
rev([(17.2, 0, G2), (17.2, .9, G), (16.2, .95, G), (16.0, .45, G2)], 4, .035, 48); rev([(16.1, .62, AG), (8, .64, cor(0x7fd0ea)), (.1, .64, cor(0xc9f0fa))], 4, .035, 48)
rev([(4.6, .5, G2), (5.0, 1.6, G), (6.6, 2.5, G), (7.0, 3.1, G), (6.4, 3.15, G), (6.2, 2.85, G2)], 16, .02); rev([(6.3, 2.98, AG), (.1, 3.0, cor(0xc9f0fa))])
rev([(2.0, 2.9, G2), (2.2, 4.4, G), (3.5, 5.2, G), (3.8, 5.7, G), (3.4, 5.75, G), (3.2, 5.5, G2)], 12, .02, 24); rev([(3.3, 5.6, AG), (.1, 5.62, cor(0xc9f0fa))], 0, 0, 24)
rev([(.8, 5.5, G2), (.9, 6.8, G), (1.7, 7.4, G), (1.8, 7.7, G), (.1, 7.75, AG)], 0, 0, 16)
BZ = cor(0x5f9a86)
for k in range(4):                                                                                 # cavalos-marinhos de bronze
    a = k * math.pi / 2 + math.pi / 4; d = np.array([math.sin(a), 0, math.cos(a)]); o = np.array([fx, 0, fz]) + d * 11.6; fonte.append(tubo([o - d * 2.0 + [0, .7, 0], o - d * 1.4 + [0, 1.5, 0], o + [0, 1.5, 0], o + d * .9 + [0, 2.5, 0], o + d * 1.3 + [0, 3.4, 0], o + d * 2.0 + [0, 3.3, 0]], lambda u: .28 + .42 * math.sin(math.pi * min(1, u * 1.1 + .05)) ** 1.0 * (1 - .4 * u), 7, BZ, 14, fecha=True))


def jato(p, d, alc, alt, ra, n=9):
    p, d = np.array(p, float), np.array(d, float); return tubo([p + d * alc * t + np.array([0, alt * 4 * t * (1 - t) - (p[1] - .7) * t * t, 0]) for t in np.linspace(0, 1, n)], lambda u: ra * (.55 + 1.3 * u), 5, np.ones(3), None, 'jato')


jatos = [revolucao([(.32, 0, np.ones(3)), (.42, 7, np.ones(3)), (.95, 12.2, np.ones(3)), (.35, 14.5, np.ones(3))], 9, (0, 0, 0), 'jato')]
for k in range(16):
    a = k / 16 * 2 * math.pi; jatos.append(jato((math.sin(a) * 1.6, .1, math.cos(a) * 1.6), (math.sin(a), 0, math.cos(a)), 3.2, 3.0, .07))
for k in range(20):
    a = k / 20 * 2 * math.pi; jatos.append(jato((math.sin(a) * 15.2, -6.9, math.cos(a) * 15.2), (-math.sin(a), 0, -math.cos(a)), 7.6, 6.2, .10))

# ---------- Navy Pier ----------
WX, WY, WZ, WR = LAGO + 16, 27.0, -118, 21.0; NP = Lote()
NP.caixa((LAGO - 2, -.5, WZ - 9), (LAGO + 120, 1.2, WZ + 9), PEDRA, 6); NP.caixa((LAGO + 34, 1.2, WZ - 6), (LAGO + 100, 8, WZ + 6), cor(0xd9ccb2), 5)
for k in range(14):
    x0 = LAGO + 36 + k * 4.6
    for s in (-1, 1):
        q = [(x0, 2.2, WZ + s * 6.05), (x0 + 3, 2.2, WZ + s * 6.05), (x0 + 3, 6.6, WZ + s * 6.05), (x0, 6.6, WZ + s * 6.05)]; NP.quad(*(q if s > 0 else q[::-1]), cor(0x58788c))
for s in (-1, 1):
    q = [(LAGO + 33, 8, WZ + s * 6.8), (LAGO + 101, 8, WZ + s * 6.8), (LAGO + 101, 11, WZ), (LAGO + 33, 11, WZ)]; NP.quad(*(q if s > 0 else q[::-1]), cor(0x5f8f86), 6, 1)
for x0 in (LAGO + 6, LAGO + 108):
    for s in (-1, 1):
        NP.caixa((x0 - 2.4, 1.2, WZ + s * 6 - 2.4), (x0 + 2.4, 15, WZ + s * 6 + 2.4), cor(0xb0603f), 4); NP.cilindro((x0, WZ + s * 6), 3.0, .2, 15, 19, cor(0x5f8f86), 8)
for s in (-1, 1):
    for q in (-1, 1):
        NP.barra((WX + q * 9.5, 1.2, WZ + s * 3.6), (WX, WY, WZ + s * 2.4), .8, .8, BRANCO)
    NP.barra((WX - 5.6, 11.8, WZ + s * 3.1), (WX + 5.6, 11.8, WZ + s * 3.1), .4, .4, BRANCO)
roda = []
for s in (-1, 1):
    for ra, e in ((WR, .30), (WR - 1.7, .20)):
        roda.append(tubo([(math.cos(i / 48 * 2 * math.pi) * ra, math.sin(i / 48 * 2 * math.pi) * ra, s * 1.5) for i in range(49)], e, 5, BRANCO))
R = Lote()
for k in range(24):
    a = k / 24 * 2 * math.pi; e = np.array([math.cos(a), math.sin(a), 0]); b = np.array([math.cos(a + math.pi / 24), math.sin(a + math.pi / 24), 0])
    for s in (-1, 1):
        R.barra(e * 1.2 + [0, 0, s * 1.7], e * (WR - 1.7) + [0, 0, s * 1.5], .13, .13, cor(0x9fc4e8)); R.barra(e * (WR - 1.7) + [0, 0, s * 1.5], b * WR + [0, 0, s * 1.5], .14, .14, BRANCO); R.barra(b * WR + [0, 0, s * 1.5], np.array([math.cos(a + math.pi / 12), math.sin(a + math.pi / 12), 0]) * (WR - 1.7) + [0, 0, s * 1.5], .14, .14, BRANCO)
    R.barra(e * WR + [0, 0, -1.5], e * WR + [0, 0, 1.5], .16, .16, BRANCO)
cubo = tubo([(0, 0, -2.7), (0, 0, 2.7)], 1.3, 12, cor(0x2f62c4), fecha=True); roda += [R.peca('estadio'), cubo]
gond = Lote(); gond.caixa((-.95, -2.5, -1.15), (.95, -1.55, 1.15), cor(0x2456b8)); gond.caixa((-.92, -1.55, -1.12), (.92, -.65, 1.12), cor(0xa9d4ea)); gond.caixa((-1.0, -.65, -1.2), (1.0, -.45, 1.2), BRANCO); gond.barra((0, -.45, 0), (0, 0, 0), .16, .16, BRANCO)
vel = Lote(); vel.caixa((-2.6, -.1, -.75), (2.2, .55, .75), BRANCO); vel.quad((2.2, .55, -.75), (2.2, .55, .75), (3.6, .6, 0), (3.6, .6, 0), BRANCO); vel.quad((2.2, -.1, .75), (3.6, .6, 0), (2.2, .55, .75), (2.2, .55, .75), BRANCO * .9); vel.quad((3.6, .6, 0), (2.2, -.1, -.75), (2.2, .55, -.75), (2.2, .55, -.75), BRANCO * .9); vel.barra((.5, .5, 0), (.5, 8.2, 0), .12, .12, METAL)
for a, b, c, k in (((.4, 1.1, 0), (-2.5, 1.2, .5), (.4, 7.9, 0), BRANCO), ((3.4, .8, 0), (.8, 1.2, .5), (.55, 6.8, 0), cor(0xf3f6fb) * .95)):
    vel.quad(a, b, c, c, k); vel.quad(b, a, c, c, k)

# ---------- árvores, postes e bancos ----------
arv = []
for s, (cl, es) in enumerate(((0x6fb552, 0x2a7038), (0x8fbe4e, 0x3f7f35))):
    q = copa(cl, es, 120, s + 2); arv.append([mover(q, (0, 3.6, 0), 1.9), tubo([(0, -.2, 0), (.05, 2.4, 0)], lambda u: .24 - .08 * u, 6, cor(0x6b4f36))])
poste = Lote(); poste.cilindro((0, 0), .16, .07, 0, 4.0, cor(0x2b3a34), 6, 1, False); poste.caixa((-.25, 4.0, -.25), (.25, 4.6, .25), cor(0xfff2cc)); poste.caixa((-.32, 4.6, -.32), (.32, 4.75, .32), cor(0x2b3a34))
lug = []
def poe(t, x, z, e):
    if (abs(x) < 23.5 and abs(z) < 21.5) or (abs(x) < 25 and abs(z) < 20) or math.hypot(x + 14, z + 54) < 13.5 or math.hypot(x - 12, z - 58) < 20 or (abs(x - 24) < 14 and -78 < z < -62) or (abs(x + 40) < 6.5) or 45.5 < x < 51 or any(l[0] == t and math.hypot(l[1] - x, l[2] - z) < 3.6 for l in lug):
        return
    lug.append((t, x, z, r.uniform(0, 6.28), e))


for x0, z0, x1, z1, n in ((-33, -108, -4, -80, 26), (0, -108, 44, -88, 28), (-33, -74, -28, -44, 9), (-33, 44, -10, 108, 34), (34, 48, 46, 108, 22), (-4, 84, 30, 108, 18), (52, -108, 70, 108, 44), (25, -44, 45, -22, 10), (25, 22, 45, 44, 10)):
    for _ in range(n):
        poe(int(r.integers(2)), r.uniform(x0, x1), r.uniform(z0, z1), r.uniform(.75, 1.25))
for k in range(18):                                                                                # alamedas em volta das praças
    a = k / 18 * 2 * math.pi
    if abs(math.cos(a)) < .72:                                                                     # sem árvores na frente do Cloud Gate
        poe(0, -14 + math.sin(a) * 18.5, -54 + math.cos(a) * 18.5, .85)
    poe(1, 12 + math.sin(a) * 27.5, 58 + math.cos(a) * 27.5, .85)
for k in range(12):
    a = k / 12 * 2 * math.pi + .2; poe(2, -14 + math.sin(a) * 15.2, -54 + math.cos(a) * 15.2, 1); poe(2, 12 + math.sin(a) * 24.4, 58 + math.cos(a) * 24.4, 1)

# ---------- luz gravada e exportação ----------
solidos = S.peca('estadio'); P_pav, P_np = pav.peca('estadio'), NP.peca('estadio'); P_ch = chao.peca('estadio')
pertoV = np.hypot(P_ch.v[:, 0], P_ch.v[:, 2]) < 115
bv = arvore([mover(arv[t][0], (x, 0, z), e, g) for t, x, z, g, e in lug if t < 2] + [feijao, P_pav] + fonte + velas)
q = np.array([1.0 if not p or bv.ray_cast(Vector(v + [0, .05, 0]), Vector(SOL), 60)[0] is None else .70 for v, p in zip(P_ch.v, pertoV)]); P_ch.c = P_ch.c * q[:, None]
iluminar([P_pav] + fonte, 2.2, 16, .72, .5, extra=velas, chao=-.03)
nomes = {k: objeto(k, [L.peca(k)], plano=True) for k, L in F.items()}
a = objeto('solidos', [solidos], plano=True); objeto('lisas', lisas); objeto('chao', [P_ch], plano=True); objeto('agua', [agua])
objeto('feijao', [feijao]); objeto('pavilhao', [P_pav], plano=True); objeto('chapas', [setattr(q, 'mat', 'chapa') or q for q in velas]); objeto('fonte', fonte); objeto('jatos', jatos); objeto('pier', [P_np], plano=True)
objeto('roda', roda); objeto('gondola', [gond.peca('estadio')], plano=True); objeto('trem', [trem.peca('estadio')], plano=True); objeto('veleiro', [vel.peca('estadio')], plano=True)
for i, p in enumerate(arv):
    objeto(f'arvore{i + 1}', p)
objeto('poste', [poste.peca('estadio')], plano=True)
a['lugares'] = [int(round(k * (1 if i == 0 else 100))) for l in lug for i, k in enumerate(l)]
a['roda'] = [WX, WY, WZ, WR]
print('TRIS', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects}, 'LUGARES', len(lug), 'PREDIOS', nPred)
exportar('chicago.glb', extras=True)
if argumento('--imagem'):
    C = lambda k: bpy.data.objects[k]
    for t, x, z, g, e in lug:
        o = bpy.data.objects.new('i', C(('arvore1', 'arvore2', 'poste')[t]).data); o.location = (x, -z, 0); o.rotation_euler[2] = g; o.scale = (e, e, e); bpy.context.scene.collection.objects.link(o)
    for k in ('arvore1', 'arvore2', 'poste', 'gondola', 'veleiro'):
        C(k).hide_render = True
    C('roda').location = (WX, -WZ, WY); C('trem').location = (LX - 1.35, 95, 6.6); C('jatos').location = (fx, -fz, 7.6)
    previa(argumento('--imagem'), [(0, 4), (180, 4), (-28, 16)], px=520, alvo=(0, 8, -10), dist=34, persp=62)

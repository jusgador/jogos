"""As nove raquetes, em coordenadas da mão: cabo ao longo de y (base em +.04), cabeça para -y e cordas no plano xy.
Gera raquetes.glb (um nó por raquete; o jogo desenha as cordas) e raquetes.webp (fotos para o menu)."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
from estudio import *
from raquetes_pecas import estrela, folhinha

CY, RX, RY = -.520, .155, .196                                                               # cabeça: centro e raios
MN, MX = (-.20, -.75, -.045), (.20, .07, .045)


def contorno(n=46):
    """Do cabo, pela esquerda, em volta da cabeça e de volta ao cabo."""
    a = [(-.011, -.185, 0), (-.022, -.235, 0), (-.058, -.300, 0), (-.100, -.362, 0)]
    e = [(RX * math.sin(t), CY + RY * math.cos(t), 0) for t in np.linspace(-.80, -2 * math.pi + .80, 22)]
    b = [(-x, y, z) for x, y, z in a[::-1]]; return curva(a + e + b, n)


BASE = contorno()


def segmentos(P, x, y, z, ra, ach=1.35):
    """Tubo achatado ao longo de P: devolve distância e posição (0 a 1) no caminho."""
    d, s = np.full(np.shape(x), 9.0), np.zeros(np.shape(x)); z = z / ach
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; ab = b - a; L = ab @ ab; t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1] + (z - a[2]) * ab[2]) / L, 0, 1)
        q = np.sqrt((x - a[0] - t * ab[0]) ** 2 + (y - a[1] - t * ab[1]) ** 2 + (z - a[2] - t * ab[2]) ** 2); m = q < d; d = np.where(m, q, d); s = np.where(m, (i + t) / (len(P) - 1), s)
    return d - (ra(s) if callable(ra) else ra), s


PONTE = [(-.093, -.352, 0), (-.05, -.334, 0), (0, -.328, 0), (.05, -.334, 0), (.093, -.352, 0)]


def aro(x, y, z, ra=.0125, sulco=.0016, ponte=True):
    d, s = segmentos(BASE, x, y, z, ra)
    if sulco:
        d = d + sulco * np.exp(-(z / .0035) ** 2) * (np.hypot(x / RX, (y - CY) / RY) > 1.03) * (y < -.36)          # canaleta das cordas
    if ponte:
        d = uniao(d, mecha(x, y, z / 1.2, PONTE, lambda u: .0105, 9), .008)
    return uniao(d, capsula(x, y, z, (0, -.150, 0), (0, -.200, 0), .0185, .0165), .012)


def cabo(x, y, z, trama=0):
    r = np.sqrt(x * x + z * z); a = np.arctan2(z, x); oito = .0009 * np.cos(a * 8)
    f = (y / .021 + a / (2 * math.pi)) % 1; e = np.where(f < .12, -.0013 * np.sin(f / .12 * math.pi), 0)            # fita enrolada
    if trama:
        e = .0012 * np.sin(y * 420) * np.sin(a * 8)
    ra = np.interp(y, [-.165, -.02, .020, .036, .046], [.0222, .0228, .0240, .0275, .0262]); return corte(r - ra - oito * .6 - e, np.maximum(y - .046, -.168 - y), .003)


pec = lambda f, tris, c, mat, mn=MN, mx=MX, v=.0046: esculpir(f, mn, mx, v, tris, c, mat)
W, PRETO = cor(0xf6f7fa), cor(0x20232b)
CABO = ((-.035, -.18, -.035), (.035, .055, .035))
anel = lambda y0, y1, ra: (lambda x, y, z: corte(np.sqrt(x * x + z * z) - ra, np.maximum(y0 - y, y - y1), .002))
aqui = lambda x, y, z: segmentos(BASE, x, y, z, 0)[1]                                          # posição ao longo do aro
faixas = lambda c0, c1, onde: (lambda x, y, z: mistura(c0, c1, onde(aqui(x, y, z), x, y, z)))
entre = lambda s, a, b: ((s > a) & (s < b)) | ((s > 1 - b) & (s < 1 - a))
padrao = lambda cGrip, trama=0: [pec(lambda x, y, z: cabo(x, y, z, trama), 420, cGrip, 'tecido', *CABO, .0034), pec(anel(-.176, -.160, .0245), 70, W, 'tecido', *CABO, .0036), pec(anel(.040, .050, .0235), 60, W * .9, 'tecido', *CABO, .0036)]


def louros(c, mat):
    o = []
    for s in (-1, 1):
        for i in range(6):
            t = .055 + i * .020; P = BASE[int(t * (len(BASE) - 1))] * [s * -1 if s < 0 else 1, 1, 1]; P = np.array([s * abs(P[0]), P[1], 0])
            o.append(folhinha(P + [0, 0, .012], (s * .9, -.55, 0), .036, .0085, c, mat)); o.append(folhinha(P + [0, 0, .012], (-s * .1, -1, 0), .034, .0080, c * .92, mat)); o += [mover_z(q) for q in o[-2:]]
    return o


def mover_z(p):
    return Peca(p.v * [1, 1, -1], [q[::-1] for q in p.f], p.n * [1, 1, -1], p.c, p.mat)


def classica():
    c = lambda s, x, y, z: .95 * (entre(s, .30, .315) | entre(s, .335, .345))
    q = [pec(aro, 1500, faixas(np.ones(3), np.ones(3), c), 'aro')]
    q.append(pec(lambda x, y, z: corte(aro(x, y, z, .0134, 0, False), np.where(entre(segmentos(BASE, x, y, z, 0)[1], .225, .300), -.004, .004), .001), 260, W, 'tecido')); return q + padrao(cor(0x262a33))


def coqueiro():
    V, T = cor(0x2fa84f), cor(0xe2c68c)
    q = [pec(lambda x, y, z: aro(x, y, z) - .0016 * np.exp(-(((aqui(x, y, z) * 26) % 1 - .5) / .10) ** 2), 1900, lambda x, y, z: mistura(mistura(V * .8, V * 1.15, .5 + .5 * np.sin(aqui(x, y, z) * 26 * 2 * math.pi)), T, np.exp(-(((aqui(x, y, z) * 26) % 1 - .5) / .09) ** 2) * .9), 'brilho')]   # colmo com nós
    for s in (-1, 1):
        for a, L in ((.55, .085), (.95, .095), (1.35, .085)):
            for lado in (1, -1):
                q.append(folhinha((s * .012, -.222, lado * .018), (s * math.sin(a), -math.cos(a) + .10, .16 * lado), L, .013, cor(0x5fc24a) * (1.1 - .2 * a), 'folha'))
    q += [pec(lambda x, y, z: elipsoide(x, y, z, (dx, -.212 + dy, dz), (.0135, .0150, .0135)), 60, cor(0x7a4a26), 'brilho', (dx - .02, -.24, dz - .02), (dx + .02, -.18, dz + .02), .004) for dx, dy, dz in ((-.014, 0, .020), (.014, 0, .020), (0, .012, .024), (0, 0, -.022))]
    return q + padrao(T, 1)


def clube():
    G, M = cor(0x1f6b3a), cor(0xc08a4e)
    q = [pec(aro, 1700, lambda x, y, z: mistura(mistura(W, G, 1.0 * (entre(aqui(x, y, z), .27, .285) | entre(aqui(x, y, z), .295, .31) | (np.abs(aqui(x, y, z) - .5) < .035))), M, 1.0 * (y > -.335) * (y < -.205)), 'brilho')]
    esc = lambda x, y, z: corte(np.maximum(np.abs(x) - .024 * np.sqrt(np.clip((y + .372) / .055, 0.02, 1)), np.maximum(y + .318, -.372 - y)), np.abs(z) - .013, .003)
    q += [pec(esc, 160, G, 'brilho', (-.035, -.385, -.02), (.035, -.305, .02), .0034), pec(anel(-.200, -.178, .0235), 80, cor(0xd9b24a), 'metal', *CABO, .0036)]
    for l in (1, -1):
        q.append(estrela(0, -.340, .014, 5, .0045, cor(0xffd75e), 'metal', l * .0125))
    return q + padrao(G)


def neon():
    N = cor(0xff2fd0); q = [pec(aro, 1500, cor(0x1c1426), 'brilho')]
    for dz in (.0170, -.0170):
        q.append(tubo_([(x, y, dz) for x, y, _ in BASE[2:-2]], .0036, N, 'luz')); q.append(tubo_([(x * 1.0, y, dz * .78) for x, y, _ in PONTE], .0030, cor(0x4ff0ff), 'luz'))
    q.append(tubo_([(x * 1.082, CY + (y - CY) * 1.066, 0) for x, y, _ in BASE[9:-9]], .0036, cor(0x4ff0ff), 'luz'))
    q.append(pec(anel(-.182, -.158, .0250), 80, N, 'luz', *CABO, .0036)); return q + padrao(cor(0x2a1838))[:1] + padrao(PRETO)[2:]


def tubo_(P, ra, c, mat, lados=5):
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); v, nn = [], []
    for p, t in zip(P, T):
        a = np.array([0, 0, 1.0]); b = np.cross(t, a)
        for k in range(lados):
            w = k / lados * 2 * math.pi; d = a * math.cos(w) + b * math.sin(w); v.append(p + d * ra); nn.append(d)
    f = [(i * lados + k, i * lados + (k + 1) % lados, (i + 1) * lados + (k + 1) % lados, (i + 1) * lados + k) for i in range(len(P) - 1) for k in range(lados)]
    v = np.array(v); f = f if np.sum(lisa(v, f) * nn) > 0 else [q[::-1] for q in f]; return Peca(v, f, nn, c, mat)


def pneu():
    A = cor(0xffd23a)

    def f(x, y, z):
        d, s = segmentos(BASE, x, y, z, lambda s: .0135 + .0040 * suave(np.minimum(s, 1 - s), .13, .20), 1.45); fora = suave(np.hypot(x / RX, (y - CY) / RY), 1.0, 1.05) * suave(np.minimum(s, 1 - s), .15, .19)
        g = np.abs(((s * 62 + np.sign(z) * .25 + np.abs(z) * 16) % 1) - .5); d = d + .0042 * fora * (1 - suave(g, .10, .17)) + .0030 * fora * np.exp(-(z / .0022) ** 2)       # gomos da banda de rodagem
        return uniao(uniao(d, mecha(x, y, z / 1.2, PONTE, lambda u: .0110, 9), .008), capsula(x, y, z, (0, -.150, 0), (0, -.200, 0), .0185, .0165), .012)
    q = [pec(f, 3000, lambda x, y, z: mistura(cor(0x24262a), cor(0x3a3d43), suave(np.abs(z), .010, .018)), 'tecido', v=.0040)]
    for dz in (.0205, -.0205):
        q.append(tubo_([(x * .985, CY + (y - CY) * .988, dz) for x, y, _ in BASE[8:-8]], .0022, A, 'tecido', 4))
    for l in (1, -1):
        q.append(estrela(0, -.300, .020, 5, .006, cor(0xcfd6de), 'metal', l * .010, .62))
    return q + padrao(A)


def relampago():
    C = cor(0x3ad7ff); k = int(np.argmax(BASE[:, 1] < -.392)); E = BASE[k:-k]; esq = [(-.011, -.190, 0), (-.054, -.252, 0), (-.024, -.266, 0), (-.090, -.330, 0), (-.060, -.344, 0), tuple(E[0])]

    def f(x, y, z):
        d, s = segmentos(E, x, y, z, .0125)
        for m in (1, -1):
            d = uniao(d, segmentos(np.array(esq if m > 0 else [(-a, b, c) for a, b, c in esq]), x, y, z, .0108, 1.5)[0], .003)                                          # braços em zigue-zague
        return uniao(uniao(d, mecha(x, y, z / 1.2, PONTE, lambda u: .0100, 9), .006), capsula(x, y, z, (0, -.150, 0), (0, -.200, 0), .0185, .0165), .010)
    q = [pec(f, 1900, lambda x, y, z: mistura(cor(0x1b4fb8), C, suave(-y, .20, .50)), 'brilho')]
    raio = np.array([(.10, 1.0), (-.55, -.05), (-.06, -.05), (-.30, -1.0), (.55, .22), (.05, .22), (.42, 1.0)])
    for l in (1, -1):                                                                              # raio na ponta da cabeça e no coração
        for cx, cy, k in ((0, -.712, .024), (0, -.300, .026)):
            v = np.array([(cx + a * k, cy + b * k, l * .0215) for a, b in raio]); f_ = [(0, 1, 2), (0, 2, 5), (2, 3, 4), (2, 4, 5), (0, 5, 6)]; f_ = f_ if lisa(v, f_)[0][2] * l > 0 else [t[::-1] for t in f_]; q.append(Peca(v, f_, np.tile([0, 0, float(l)], (7, 1)), cor(0xffe14a), 'luz'))
    for dz in (.0170, -.0170):
        q.append(tubo_([(x, y, dz) for x, y, _ in E], .0028, cor(0xc9f7ff), 'luz'))
    return q + padrao(cor(0x16305e))


def djoko():
    A, R = cor(0x1f3c88), cor(0xd61f26)
    q = [pec(aro, 1700, lambda x, y, z: mistura(mistura(A, R, 1.0 * (entre(aqui(x, y, z), .40, .47))), W, 1.0 * (entre(aqui(x, y, z), .375, .40) | entre(aqui(x, y, z), .47, .4999))), 'brilho')]
    for l in (1, -1):
        q.append(estrela(0, -.298, .026, 5, .007, cor(0xffd23a), 'metal', l * .004))
    return q + padrao(R)


def metalica(c, gema, coroa):
    q = [pec(lambda x, y, z: aro(x, y, z) - .0009 * np.sin(aqui(x, y, z) * 2 * math.pi * 60) * (np.abs(z) > .009), 1900, c, 'metal')] + louros(c * 1.0, 'metal')
    for l in (1, -1):
        q.append(pec(lambda x, y, z: elipsoide(x, y, z, (0, -.296, l * .006), (.0155, .0195, .0125)), 90, gema, 'gema', (-.022, -.32, l * .006 - .018), (.022, -.27, l * .006 + .018), .0036)); q.append(estrela(0, -.296, .034, 8, .004, c, 'metal', l * .002, .72))
    if coroa:
        for i, a in enumerate((-.42, -.21, 0, .21, .42)):
            p = np.array([RX * math.sin(a) * 1.05, CY - RY * math.cos(a) * 1.045, 0]); d = np.array([math.sin(a), -math.cos(a), 0]); q.append(pec(lambda x, y, z: uniao(capsula(x, y, z, p, p + d * (.030 if i % 2 == 0 else .020), .0075, .0025), np.sqrt((x - p[0] - d[0] * (.032 if i % 2 == 0 else .022)) ** 2 + (y - p[1] - d[1] * (.032 if i % 2 == 0 else .022)) ** 2 + z * z) - .0048, .002), 70, c, 'metal', p - .045, p + .045, .0042))
    return q + [pec(lambda x, y, z: cabo(x, y, z), 420, PRETO if not coroa else cor(0x5a1220), 'tecido', *CABO, .0034), pec(anel(-.178, -.156, .0250), 80, c, 'metal', *CABO, .0036), pec(anel(.038, .050, .0275), 70, c, 'metal', *CABO, .0036)]


PRATA, OURO = np.array([.86, .89, .94]), np.array([1.0, .60, .11])
TODAS = [('cla', classica), ('coq', coqueiro), ('clu', clube), ('neo', neon), ('pne', pneu), ('rel', relampago), ('djo', djoko), ('pra', lambda: metalica(PRATA, cor(0x2f7bff), False)), ('our', lambda: metalica(OURO, cor(0xe3122b), True))]
CORDA = {'neo': cor(0x8df6ff), 'pne': cor(0xffd23a), 'our': cor(0xffe9a8), 'coq': cor(0xf3e6c4)}


def cordas(c):
    """Cordas de verdade, só para as fotos."""
    o = []
    for i in range(-7, 8):
        x = i * .0190; h = RY * math.sqrt(max(0, 1 - (x / RX) ** 2)); o.append(tubo_([(x, CY - h, 0), (x, CY, .0006 * (-1) ** i), (x, CY + h, 0)], .0011, c, 'tecido', 4))
    for i in range(-9, 10):
        y = i * .0195; h = RX * math.sqrt(max(0, 1 - (y / RY) ** 2)); o.append(tubo_([(-h, CY + y, 0), (0, CY + y, 0), (h, CY + y, 0)], .0011, c, 'tecido', 4))
    return o


feitas = {}
for nome, f in TODAS:
    ps = f(); b = arvore(ps)
    for p in ps:
        if p.mat not in ('luz', 'gema'):
            p.c = p.c * (1 - .55 * (1 - oclusao(p.v, p.n, b, .035, 20, .0012)))[:, None]
    feitas[nome] = ps; objeto(nome, ps)
print('TRIS', {k: sum(p.tris for p in v) for k, v in feitas.items()})
exportar('raquetes.glb')
if '--sem-fotos' not in sys.argv:
    limpar(); PX, fotos = 200, []; estudio(PX, .72, (0, -.335, 0), (.42, .10, 1.0), amostras=40)
    ordem = [('cla', c) for c in (0x1f6dff, 0x1b3d2c, 0xff4fa0, 0xff7a1a)] + [(n, None) for n, _ in TODAS[1:]]
    for nome, c in ordem:
        ps = []
        for p in feitas[nome] + cordas(CORDA.get(nome, W)):
            q = Peca(p.v.copy(), p.f, p.n, p.c * (cor(c) if c is not None and p.mat == 'aro' else 1), p.mat); a = 2.52; k = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])   # cabeça para cima, inclinada
            m = np.array([0, -.335, 0]); q.v = (q.v - m) @ k.T + m; q.n = q.n @ k.T; ps.append(q)
        o = objeto('foto', ps); fotos.append(foto(PX)); bpy.data.objects.remove(o)
    gravar(fotos, 6, 'raquetes.webp')

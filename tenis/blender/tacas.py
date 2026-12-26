"""Taças da sala de troféus: uma por campeonato (Porto das Dunas, Golf Ville, Chicago) e a do Grand Slam,
em bronze, prata e ouro. Gera só a folha de fotos tacas.webp: uma linha por taça, uma coluna por metal."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cenario import *
from estudio import *
from raquetes_pecas import estrela, folhinha

U = np.ones(3); PEDRA, MADEIRA, VERDE, AZUL, VERM = cor(0x20232c), cor(0x5a3420), cor(0x1f6b3a), cor(0x2f8fd8), cor(0xd8232f)
rev = lambda perf, mat='metal', c=U, segs=72, lob=0, amp=0.0: revolucao([(r, y, c) for r, y in perf], segs, (0, 0, 0), mat, lob, amp)


def liso(pts, n=40):
    """Perfil suave a partir de poucos pontos (raio, altura)."""
    return [(max(.0005, a), b) for a, b, _ in curva([(x, y, 0) for x, y in pts], n)]


def base(mat, c, r=.21, h=.12, placa=True):
    q = [rev([(.001, 0), (r, 0), (r, .015), (r * .97, .022), (r * .93, h - .012), (r * .90, h), (.001, h)], mat, c)]
    if placa:
        a = [math.radians(k) for k in range(-34, 35, 4)]; v = [(math.sin(t) * r * .985, y, math.cos(t) * r * .985) for t in a for y in (h * .30, h * .78)]; f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(a) - 1)]
        q.append(Peca(np.array(v), f, np.array([(x, 0, z) for x, _, z in v]) / (r * .985), U, 'metal'))
    return q


def alcas(P, ra, n=26):
    return [tubo([(s * x, y, z) for x, y, z in P], ra, 9, U, n, 'metal') for s in (-1, 1)]


def dunas():
    """Bojo ondulado como o mar, alças em forma de onda e uma jangada no alto."""
    q = base('fosco', MADEIRA); q.append(rev(liso([(.13, .12), (.10, .15), (.035, .21), (.030, .27), (.055, .31), (.15, .36), (.225, .46), (.245, .58), (.262, .66)]), lob=9, amp=.022)); q.append(rev([(.262, .66), (.272, .668), (.266, .678), (.235, .664), (.20, .62), (.001, .60)], lob=9, amp=.022))
    q += alcas([(.215, .44, 0), (.33, .43, 0), (.40, .53, 0), (.36, .64, 0), (.29, .62, 0), (.30, .56, 0), (.335, .57, 0)], lambda u: .021 - .012 * u, 30)
    a = np.linspace(-2.4, 2.4, 60)
    for k, (y, am) in enumerate(((.50, .010), (.545, .008))):                                       # ondas gravadas no bojo
        r = .236 + .010 * k + .004; q.append(tubo([(math.sin(t) * r * (1 + .022 * math.cos(t * 9)), y + am * math.sin(t * 9 * 1.0 + k * 1.6), math.cos(t) * r * (1 + .022 * math.cos(t * 9))) for t in a], .0055, 5, AZUL * 1.1, None, 'brilho'))
    casco = esculpir(lambda x, y, z: corte(elipsoide(x, y, z, (0, .715, 0), (.115, .036, .040)), y - .722, .006), (-.13, .66, -.06), (.13, .75, .06), .006, 300, U, 'metal'); q.append(casco); q.append(tubo([(.038, .71, 0), (.036, .82, 0), (.008, .93, 0)], .0055, 6, U, 8, 'metal'))
    v, f, n = [], [], 9; M = curva([(.037, .735, 0), (.036, .82, 0), (.008, .925, 0)], n); T = np.array([-.115, .742, .015])
    for lado in (1, -1):
        b = len(v)
        for i in range(n):
            for j in range(6):
                t = j / 5; p = M[i] * (1 - t) + (T + (M[i] - T) * (i / (n - 1))) * t; v.append(p + np.array([0, 0, .032 * math.sin(math.pi * t) * math.sin(math.pi * min(1, .2 + .8 * (1 - i / (n - 1)))) + lado * .0012]))
        g = [(b + i * 6 + j, b + i * 6 + j + 1, b + i * 6 + j + 7, b + i * 6 + j + 6) for i in range(n - 1) for j in range(5)]; f += g if lado > 0 else [x[::-1] for x in g]
    v = np.array(v); q.append(Peca(v, f, lisa(v, f), U, 'metal')); return q


def clube():
    """Taça clássica de duas alças com tampa, louros e a bola de tênis no alto; base de mármore verde."""
    q = base('pedra', VERDE); q.append(rev(liso([(.12, .12), (.095, .14), (.030, .19), (.042, .225), (.028, .26), (.070, .30), (.165, .37), (.205, .47), (.200, .57), (.215, .63)]))); q.append(rev([(.215, .63), (.228, .636), (.228, .650), (.20, .652)])); q.append(rev(liso([(.21, .652), (.17, .695), (.09, .735), (.035, .755), (.022, .775)], 24)))
    for y in (.41, .425):
        i = np.interp(y, [.37, .47], [.165, .205]); q.append(rev([(i + .012, y - .004), (i + .017, y), (i + .012, y + .004)]))
    q += alcas([(.185, .41, 0), (.27, .39, 0), (.345, .46, 0), (.35, .57, 0), (.29, .635, 0), (.215, .60, 0)], lambda u: .013 + .008 * math.sin(math.pi * u))
    for s in (-1, 1):                                                                               # coroa de louros na frente
        for i in range(8):
            t = -2.5 + i * .31; x, y = s * math.cos(t + math.pi / 2 + .5) * .082, .515 + math.sin(t + math.pi / 2 + .5) * .082; z = .206 * math.sqrt(max(0, 1 - (x / .206) ** 2)) + .010
            for w in (.6, -.4):
                q.append(folhinha((x, y, z), (s * math.sin(t + .9 + w) * -1, math.cos(t + .9 + w), 0), .046, .010, U, 'metal'))
    B = .062; q.append(rev([(B * math.sin(t), .835 - B * math.cos(t)) for t in np.linspace(.02, math.pi - .02, 30)], 'tecido', cor(0xd6f03c), 48))
    cost = [(B * 1.012 * p[0], .835 + B * 1.012 * p[1], B * 1.012 * p[2]) for p in [(lambda a: (lambda v: v / np.linalg.norm(v))(np.array([math.cos(a) * .9 + .1 * math.cos(3 * a), .62 * math.sin(2 * a), math.sin(a) * .9 - .1 * math.sin(3 * a)])))(a) for a in np.linspace(0, 2 * math.pi, 70)]]
    q.append(tubo(cost, .0050, 5, U * .95, None, 'tecido')); return q


def chicago():
    """Torre art déco em degraus com a estrela de seis pontas da bandeira da cidade."""
    q = base('pedra', PEDRA, .22, .11); L = Lote()

    def bloco(w, y0, y1):
        for a, b in ((w, w * .62), (w * .62, w)):
            L.caixa((-a, y0, -b), (a, y1, b), U)
    for w, y0, y1 in ((.150, .11, .20), (.128, .20, .36), (.104, .36, .50), (.080, .50, .60), (.056, .60, .67)):
        bloco(w, y0, y1)
        for k in np.linspace(-.52, .52, 5):                                                         # nervuras verticais das quatro faces
            for s in (-1, 1):
                L.caixa((k * w - .0045, y0, s * w - .007), (k * w + .0045, y1 + .012, s * w + .007), U); L.caixa((s * w - .007, y0, k * w - .0045), (s * w + .007, y1 + .012, k * w + .0045), U)
    q.append(L.peca('metal')); F = Lote()
    for y in (.215, .245):                                                                          # as duas faixas azuis da bandeira
        for s in (-1, 1):
            F.caixa((-.0795, y, min(s * .128, s * .1385)), (.0795, y + .014, max(s * .128, s * .1385)), AZUL); F.caixa((min(s * .128, s * .1385), y, -.0795), (max(s * .128, s * .1385), y + .014, .0795), AZUL)
    q.append(F.peca('brilho')); q.append(tubo([(0, .66, 0), (0, .72, 0)], .014, 10, U, 4, 'metal')); q.append(estrela(0, .835, .135, 6, .038, U, 'metal', 0, .56))
    for l in (1, -1):
        q.append(estrela(0, .835, .070, 6, .030, VERM, 'brilho', l * .022, .56))
    q += [tubo([(s * .15, .16, 0), (s * .245, .20, 0), (s * .255, .34, 0), (s * .19, .46, 0), (s * .105, .47, 0)], .0125, 9, U, 22, 'metal') for s in (-1, 1)]; return q


def slam():
    """Grand Slam: grande bojo com gomos, asas, três estrelas e coroa."""
    q = base('pedra', PEDRA, .25, .10); q.append(rev([(.20, .10), (.20, .125), (.185, .135), (.001, .135)])); q.append(rev(liso([(.14, .13), (.105, .16), (.040, .21), (.052, .245), (.034, .28), (.090, .32), (.21, .39), (.272, .50), (.262, .60), (.285, .67)]), lob=20, amp=.012, segs=120)); q.append(rev([(.285, .67), (.300, .678), (.300, .694), (.28, .700), (.245, .67), (.001, .64)]))
    for s in (-1, 1):                                                                               # asas no lugar das alças
        for i in range(7):
            a = -.15 + i * .23; q.append(folhinha((s * (.245 + .006 * i), .47 + i * .021, 0), (s * math.cos(a), math.sin(a), 0), .20 - .012 * i, .026, U * (1 - .02 * i), 'metal'))
    for k, x in enumerate((-.115, 0, .115)):
        y = .50 + (.018 if k == 1 else 0); z = .272 * math.sqrt(1 - (x / .272) ** 2) + .012; e = estrela(0, 0, .046 if k == 1 else .036, 5, .014, U * 1.0, 'metal', 0, .46); a = math.asin(x / .272); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); e.v = e.v @ R.T + [x, y, z]; e.n = e.n @ R.T; q.append(e)
    q.append(rev([(.150, .69), (.158, .70), (.155, .755), (.146, .755), (.142, .70)], segs=90))
    for i in range(10):
        a = i / 10 * 2 * math.pi; o = np.array([math.sin(a) * .152, .75, math.cos(a) * .152]); q.append(tubo([o, o + [0, .038, 0], o + [math.sin(a) * .006, .070, math.cos(a) * .006]], lambda u: .017 * (1 - u) + .003, 7, U, 6, 'metal')); g = VERM if i % 2 == 0 else AZUL
        q.append(revolucao([(.001, .078, g), (.0095, .086, g), (.0001, .096, g)], 10, (o[0] * 1.04, .74, o[2] * 1.04), 'gema'))
    return q


METAIS = (np.array([.86, .42, .17]), np.array([.88, .91, .96]), np.array([1.0, .76, .27])); PX, fotos = 224, []
pedidas = (argumento('--taca') or 'dunas,clube,chicago,slam').split(',')
for nome in pedidas:
    ps = globals()[nome](); b = arvore(ps)
    for m in METAIS:
        o = objeto('taca', [Peca(p.v, p.f, p.n, p.c * (m if p.mat == 'metal' else 1), p.mat) for p in ps])
        if not fotos:
            estudio(PX, 1.08, (0, .485, 0), (.30, .22, 1.0), ceu=1.05, amostras=48)
        fotos.append(foto(PX)); bpy.data.objects.remove(o)
gravar(fotos, 3, 'tacas.webp' if len(pedidas) == 4 else 'taca_teste.webp', 88)

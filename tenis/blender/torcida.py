"""Torcida: peças bem leves, repetidas mais de mil vezes pelo jogo (InstancedMesh). A cor da camisa, da pele e do
cabelo vem do jogo e multiplica o tom gravado aqui. Cada peça tem a origem onde o jogo a posiciona:
corpo no assento, cabeça e cabelo no pescoço, braço no ombro."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *


def tubo(secoes, lados, c, fecha=(True, True), giro=0.5):
    """Tubo por seções (y, raio x, raio z, desvio z, tom)."""
    v, n, cs = [], [], []
    for y, a, b, dz, tom in secoes:
        for i in range(lados):
            p = (i + giro) / lados * 2 * math.pi
            v.append((math.sin(p) * a, y, math.cos(p) * b + dz)); cs.append(np.asarray(c) * tom)
    f = []
    for j in range(len(secoes) - 1):
        for i in range(lados):
            k = (i + 1) % lados; a = j * lados; f.append((a + i, a + k, a + lados + k, a + lados + i))
    if fecha[0]:
        f.append(tuple(range(lados))[::-1])
    if fecha[1]:
        a = (len(secoes) - 1) * lados; f.append(tuple(a + i for i in range(lados)))
    v = np.array(v)
    if secoes[-1][0] < secoes[0][0]:
        f = [q[::-1] for q in f]
    return Peca(v, f, lisa(v, f), np.array(cs))


def junta(*ps):
    v, f, n, c, k = [], [], [], [], 0
    for p in ps:
        v.append(p.v); n.append(p.n); c.append(p.c); f += [tuple(i + k for i in q) for q in p.f]; k += len(p.v)
    return Peca(np.vstack(v), f, np.vstack(n), np.vstack(c))


B = np.ones(3)
# corpo sentado: tronco e colo com as pernas (tom escuro = calça)
tronco = tubo([(0, .175, .130, -.02, .60), (.36, .215, .132, -.01, 1.0), (.52, .130, .088, 0, .95), (.58, .055, .050, 0, .7)], 5, B, (False, False), 0)
colo = tubo([(0, .165, .070, 0, .20), (.36, .155, .065, 0, .26)], 4, B, (False, True))
colo.v = np.stack([colo.v[:, 0], .055 + colo.v[:, 2], colo.v[:, 1] + .02], 1); colo.f = [q[::-1] for q in colo.f]; colo.n = lisa(colo.v, colo.f)
corpo = junta(tronco, colo)
# cabeça arredondada com pescoço
cabeca = tubo([(-.03, .060, .060, 0, .70), (.09, .148, .142, .008, .95), (.24, .138, .132, .004, 1.0), (.315, .050, .050, 0, 1.0)], 5, B, (False, False), 0)
# cabelos: curto, comprido e boné
curto = tubo([(.13, .172, .108, -.058, .75), (.24, .162, .152, -.012, 1.0), (.345, .055, .055, -.008, 1.15)], 5, B, (False, True), 0)
longo = tubo([(-.09, .172, .078, -.085, .62), (.23, .170, .154, -.014, 1.0), (.35, .055, .055, -.008, 1.15)], 5, B, (False, True), 0)
copa = tubo([(.19, .168, .160, 0, .80), (.28, .145, .140, 0, 1.0), (.335, .070, .068, 0, 1.08)], 5, B, (False, True), 0)
aba = Peca([(-.12, .200, .12), (.12, .200, .12), (.085, .185, .27), (-.085, .185, .27)], [(0, 3, 2, 1), (0, 1, 2, 3)], [(0, 1, 0)] * 4, B * .85)
bone = junta(copa, aba)
# braço pendurado no ombro
braco = tubo([(.02, .060, .062, 0, 1.0), (-.42, .034, .038, .05, .95)], 4, B, (False, True), 0)
for nome, p in (('corpo', corpo), ('cabeca', cabeca), ('cabelo_curto', curto), ('cabelo_longo', longo), ('bone', bone), ('braco', braco)):
    objeto(nome, [p]); print('TRIS', nome, p.tris)
# assento de plástico: concha com encosto
frente = [(-.24, .02, .20), (-.24, .00, -.12), (-.23, .38, -.21)]
v = np.array(frente + [(-a, b, c) for a, b, c in frente]); f = [(0, 3, 4, 1), (1, 4, 5, 2)]
esp = v + [0, -.035, -.045]; k = len(v)
ass = Peca(np.vstack([v, esp]), f + [tuple(i + k for i in q[::-1]) for q in f] + [(2, 5, 5 + k, 2 + k), (0, k, 3 + k, 3)], np.zeros((2 * k, 3)), np.array([[1.0] * 3, [.62] * 3, [1.12] * 3] * 2 + [[.45] * 3] * 6))
g = [q[::-1] for q in ass.f]; ass.f = g if lisa(ass.v, ass.f)[1][1] < 0 else ass.f; ass.n = lisa(ass.v, ass.f)
objeto('assento', [ass]); print('TRIS assento', ass.tris)
exportar('torcida.glb')
if argumento('--imagem'):
    # uma pessoa montada, com cores de exemplo, repetida com os três cabelos
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    ps = []
    for i, (cab, cc) in enumerate(((curto, 0x4a2c18), (longo, 0xc9a46e), (bone, 0xe3242b))):
        def poe(p, c, d, rz=0):
            q = Peca(p.v.copy(), p.f, p.n.copy(), p.c * cor(c)); q.v = q.v + np.array(d) + [i * .8 - .8, 0, 0]; ps.append(q)
        poe(corpo, (0x2f7bff, 0xff5fa8, 0xffd23a)[i], (0, 0, 0)); poe(cabeca, 0xe0ac69, (0, .58, 0)); poe(cab, cc, (0, .58, 0)); poe(ass, 0x36508c, (0, 0, 0))
        for s in (-1, 1):
            poe(braco, (0x2f7bff, 0xff5fa8, 0xffd23a)[i], (s * .25, .50, 0))
    objeto('x', ps); previa(argumento('--imagem'), [(20, 15), (90, 8), (200, 20)], escala=2.6, alvo=(0, .45, 0))

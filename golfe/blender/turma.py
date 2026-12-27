"""Gera a turma do Golf Ville: os personagens do Campos Tennis vestidos para o golfe.
Uso: blender -b --factory-startup --python turma.py -- --quem licia   (saída em golfe/modelos)
O corpo, os cabelos e o esqueleto vêm de tenis/blender, que este script só lê. O que muda aqui: mãos fechadas em volta
do cabo do taco, luva branca na esquerda, bermuda mais comprida, nada escrito nas costas e, na Lícia, nem viseira, nem mecha grisalha, nem detalhes
na cor da viseira."""
import math, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
TENIS = os.path.normpath(os.path.join(AQUI, '..', '..', 'tenis', 'blender'))
sys.path.insert(0, TENIS)
import numpy as np
import comum, cabelos, fichas

comum.SAIDA = os.path.normpath(os.path.join(AQUI, '..', 'modelos'))
QUEM = comum.argumento('--quem') or 'leonardo'
F = fichas.FICHAS[QUEM]
F.pop('nome', None)
pentear, BRANCO = cabelos.cabelos, comum.cor(0xf7f8fa)

if QUEM == 'licia':
    F.pop('detalhe')
    MECHA, misturar = comum.cor(0xe2e4e8), comum.mistura
    cabelos.mistura = lambda a, b, t: a if np.array_equal(b, MECHA) else misturar(a, b, t)


GIRO, PEGA = .70, (-.016, -.054, .008)                                                       # direção e centro do cabo na mão: iguais aos de PUNHO, no index.html


def vestir(pecas, pesoBraco, PELE, OX, OY, CY, MY, GB, FEM):
    """Muda as peças do tênis já esculpidas; roda antes da sombra ser gravada."""
    cap, eli, uni = comum.capsula, comum.elipsoide, comum.uniao
    g, d = .93 if FEM else 1, np.array([0, -math.cos(GIRO), math.sin(GIRO)])                 # d: para onde o taco aponta

    def braco(x, y, z):
        """Braço esquerdo com as medidas do tênis; muda a mão, que lá segura uma raquete."""
        x = x - OX; topo = 0 if FEM else -.02
        b = cap(x, y, z, (0, OY + topo, 0), (0, CY, 0), .058 * GB, .049 * GB)
        if FEM:
            b = uni(b, eli(x, y, z, (-.004, OY - .004, 0), (.064 * GB, .070 * GB, .066 * GB)), .02)
        b = uni(b, eli(x, y, z, (.004, OY - .13, .010), (.053 * GB, .085, .056 * GB)), .03)
        b = uni(b, cap(x, y, z, (0, CY, 0), (0, MY + .012, 0), .049 * GB, .037 * GB), .02)
        b = uni(b, eli(x, y, z, (.004, CY - .062, .006), (.050 * GB, .078, .051 * GB)), .03)
        y = y - MY; px, py, pz = x - PEGA[0], y - PEGA[1], z - PEGA[2]
        h = py * d[1] + pz * d[2]; r = np.sqrt(px * px + (py - h * d[1]) ** 2 + (pz - h * d[2]) ** 2)
        m = eli(x, y, z, (.012, -.040, .002), (.027 * g, .046, .040 * g))
        for o, rd in ((-.036, .0145), (-.012, .0155), (.012, .0155), (.036, .0145)):         # dedos em volta do cabo
            m = uni(m, np.sqrt((r - .0325) ** 2 + (h - o) ** 2) - rd * g, .0055)
        a = np.array(PEGA) + [.010, .006, .030]
        m = uni(m, cap(x, y, z, a, a + d * .046, .0150 * g, .0125 * g), .008)                # polegar ao longo do cabo
        return uni(b, m, .020)
    pecas[:] = [p for p in pecas if not (p.grupo.startswith('braco') and p.mat == 'pele')]
    p = comum.esculpir(braco, (OX - .10, .62, -.10), (OX + .10, OY + .08, .12), .0062, 1050, PELE, 'pele', 'braco_l', pesoBraco('l'))
    pecas += [p, p.espelho('braco_r', pesoBraco('r'))]
    p.c[p.v[:, 1] < MY + .012] = BRANCO                                                      # a pele por baixo da luva não aparece
    for p in pecas:
        if not FEM and p.grupo == 'tronco' and p.v[:, 1].min() < .60:                        # bermuda: a barra desce de .495 para .445
            y = p.v[:, 1]; p.v[:, 1] = np.where(y < .70, .70 - (.70 - y) * 1.244, y)
            k = comum.suave(y, .69, .80); p.v[:, 0] *= 1 - .22 * k; p.v[:, 2] *= np.where(p.v[:, 2] > 0, 1 - .28 * comum.suave(p.v[:, 1], .60, .72), 1 - .20 * k)   # cós mais fino, para não furar a camisa quando o tronco gira
    punho = MY + .030
    luva = lambda x, y, z: comum.corte(braco(x, y, z) - .0035 - .0030 * comum.suave(y, punho - .014, punho - .008), y - punho, .003)
    pecas.append(comum.esculpir(luva, (OX - .08, .62, -.10), (OX + .08, punho + .01, .12), .0056, 760, BRANCO, 'tecido', 'braco_l', pesoBraco('l')))


def cabelosDoGolfe(F, C):                                                                    # a última etapa antes da sombra
    vestir(*(jogo[k] for k in ('pecas', 'pesoBraco', 'PELE', 'OX', 'OY', 'CY', 'MY', 'GB', 'FEM')))
    return [p for p in pentear(F, C) if QUEM != 'licia' or p.mat == 'cabelo']                # nela, a viseira é a única peça de tecido


cabelos.cabelos = cabelosDoGolfe
ARQ = os.path.join(TENIS, 'personagem.py')
jogo = {'__name__': '__main__', '__file__': ARQ}
exec(compile(open(ARQ, encoding='utf-8').read(), ARQ, 'exec'), jogo)

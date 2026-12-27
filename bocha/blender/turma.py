"""Gera a turma da Bocha do Clube: os personagens do Campos Tennis sem o que é do tênis.
Uso: blender -b --factory-startup --python turma.py -- --quem licia   (saída em bocha/modelos)
O corpo, os cabelos e o esqueleto vêm de tenis/blender, que este script só lê. O que muda aqui: sai o nome das
costas e, na Lícia, saem a viseira, a mecha grisalha e os detalhes na cor da viseira. O cós da bermuda é mais fino."""
import os, sys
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
pentear = cabelos.cabelos

if QUEM == 'licia':
    F.pop('detalhe')
    MECHA, misturar = comum.cor(0xe2e4e8), comum.mistura
    cabelos.mistura = lambda a, b, t: a if np.array_equal(b, MECHA) else misturar(a, b, t)


def cabelosDaBocha(F, C):                                                                # a última etapa antes de a sombra ser gravada
    for p in jogo['pecas']:
        if not jogo['FEM'] and p.grupo == 'tronco' and p.v[:, 1].min() < .60:            # cós mais fino, para não furar a camisa quando o tronco se inclina
            k = comum.suave(p.v[:, 1], .69, .80); p.v[:, 0] *= 1 - .22 * k; p.v[:, 2] *= np.where(p.v[:, 2] > 0, 1 - .28 * comum.suave(p.v[:, 1], .60, .72), 1 - .20 * k)
    return [p for p in pentear(F, C) if QUEM != 'licia' or p.mat == 'cabelo']            # nela, a viseira é a única peça de tecido


cabelos.cabelos = cabelosDaBocha

ARQ = os.path.join(TENIS, 'personagem.py')
jogo = {'__name__': '__main__', '__file__': ARQ}
exec(compile(open(ARQ, encoding='utf-8').read(), ARQ, 'exec'), jogo)

"""Gera a turma da Bocha do Clube: os personagens do Campos Tennis sem o que é do tênis.
Uso: blender -b --factory-startup --python turma.py -- --quem licia   (saída em bocha/modelos)
O corpo, os cabelos e o esqueleto vêm de tenis/blender, que este script só lê. O que muda aqui: sai o nome das
costas e, na Lícia, saem a viseira, a mecha grisalha e os detalhes na cor da viseira."""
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

if QUEM == 'licia':
    F.pop('detalhe')
    MECHA, misturar, pentear = comum.cor(0xe2e4e8), comum.mistura, cabelos.cabelos
    cabelos.mistura = lambda a, b, t: a if np.array_equal(b, MECHA) else misturar(a, b, t)
    cabelos.cabelos = lambda F, C: [p for p in pentear(F, C) if p.mat == 'cabelo']      # a viseira é a única peça de tecido

ARQ = os.path.join(TENIS, 'personagem.py')
exec(compile(open(ARQ, encoding='utf-8').read(), ARQ, 'exec'), {'__name__': '__main__', '__file__': ARQ})

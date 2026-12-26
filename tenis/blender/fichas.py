"""Aparência de cada personagem. Cores em 0xrrggbb, iguais às das fichas CHARS, PROS e UMPIRE do index.html."""
FICHAS = {
    'leonardo': dict(pele=0xf2c48d, cabelo=0xa0682f, camisa=0x2f7bff, shorts=0xf7f8fa, trim=0xf7f8fa, estilo='onda', nome='LEO'),
    'ricardo': dict(pele=0xe5b07a, cabelo=0x3d2a1c, camisa=0x22b573, shorts=0x24324a, trim=0xf7f8fa, estilo='grisalho', nome='RICARDO'),
    'beatriz': dict(pele=0xf5d2ad, cabelo=0x6b3b1e, camisa=0xff5fa8, shorts=0xf7f8fa, trim=0xf7f8fa, estilo='princesa', fem=True, nome='BIA'),
    'licia': dict(pele=0xeab98a, cabelo=0xc9a46e, camisa=0xffb31a, shorts=0xf7f8fa, trim=0xf7f8fa, estilo='chanel', viseira=0x14b8c4, detalhe=0x14b8c4, fem=True, nome='LÍCIA'),
    'djokovic': dict(pele=0xeec39a, cabelo=0x2a1f18, camisa=0x1f3c88, shorts=0xf7f8fa, trim=0xf7f8fa, detalhe=0xd61f26, faixa=(.255, .285, 0xd61f26), estilo='curto', nome='DJOKOVIC'),
    'nadal': dict(pele=0xd9a77a, cabelo=0x3a2618, camisa=0xa3e635, shorts=0xf7f8fa, trim=0x1a1a1a, detalhe=0xff7a1a, regata=True, estilo='faixaLongo', faixaCabeca=0xff7a1a, nome='NADAL', corNome=0x1a1a1a),
    'federer': dict(pele=0xeec39a, cabelo=0x4a3020, camisa=0xf4f4f4, shorts=0xf7f8fa, trim=0xd61f26, detalhe=0xd61f26, estilo='faixaCurto', faixaCabeca=0xf7f8fa, nome='FEDERER', corNome=0xd61f26),
    'guga': dict(pele=0xeec39a, cabelo=0x4a2c18, camisa=0xffd400, shorts=0x1f5fd1, trim=0x1f5fd1, detalhe=0x1f5fd1, estilo='cachos', nome='GUGA', corNome=0x1f5fd1),
    'alcaraz': dict(pele=0xe5b07a, cabelo=0x3a2618, camisa=0x14b8a6, shorts=0x1d2a44, trim=0xf7f8fa, regata=True, estilo='topete', nome='ALCARAZ'),
    'monteiro': dict(pele=0xc68c5c, cabelo=0x1d1712, camisa=0x16a34a, shorts=0x1d4ed8, trim=0xffd23a, detalhe=0xffd23a, gola='careca', estilo='crespo', nome='MONTEIRO', corNome=0xffd23a),
    'juiz': dict(pele=0xd9a066, cabelo=0x2b1d14, camisa=0x1d2a44, shorts=0x3a4666, trim=0xffd23a, detalhe=0x1d2a44, tenis=0x2b2f3a, estilo='bone', juiz=True),
}

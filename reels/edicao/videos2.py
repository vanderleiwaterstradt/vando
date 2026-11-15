import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edit2 import *

HL = 1060; FACE = (540, 760)
A, B = (1.0, 1.05), (1.15, 1.10)

V1 = ('REELS_TROFEUS', [
    dict(src='7882', a=0.50, b=5.30, z=A, c=FACE,
         subs=[(0.62, 2.05, None), (2.20, 3.42, 'Então presta atenção'), (3.42, 5.30, 'nesse diferencial do Caminhos do Warnow')],
         cards=[(0.55, 2.15, ('VOCÊ GOSTA DE\n*COMPETIR?*', 'hl'), HL)]),
    dict(src='7883', a=0.95, b=3.90, z=B, c=FACE,
         subs=[(0.98, 2.12, 'Aqui a premiação'), (2.12, 3.90, 'não para no terceiro lugar')]),
    dict(src='7885', a=5.05, b=10.85, z=A, c=FACE,
         subs=[(5.10, 6.75, 'são 5 colocações premiadas'), (6.80, 7.90, 'tanto no masculino,'),
               (8.10, 9.14, 'quanto no feminino geral'), (9.14, 10.85, 'e por suas faixas etárias.')],
         cards=[(5.15, 6.75, ('AQUI A PREMIAÇÃO\nVAI ATÉ O *5º LUGAR!*', 'hl'), HL),
                (6.80, 9.10, ('GERAL *MASCULINO*\nE *FEMININO*', 'hl'), HL),
                (9.20, 10.85, ('TAMBÉM POR\n*FAIXA ETÁRIA*', 'hl'), HL)]),
    dict(src='7886', a=0.75, b=5.60, z=B, c=FACE,
         subs=[(0.82, 2.08, 'É mais uma oportunidade'), (2.08, 3.66, 'você subir no pódio'),
               (3.66, 5.60, 'e reconhecer todo seu esforço.')],
         cards=[(1.0, 2.9, ('5º LUGAR', 'sol', 120), HL), (3.70, 5.60, ('MAIS CHANCES DE\n*RECONHECIMENTO*', 'hl'), HL)],
         broll=[('DdHymJVlgkr_11', 8.0, 3.66, 5.60, 0.42)]),
    dict(src='7887', a=6.48, b=10.95, z=A, c=FACE, wipe=True,
         subs=[(6.50, 8.64, 'Dia 28 de fevereiro de 2027,'), (9.00, 9.88, 'a gente espera aqui,'), (9.90, 10.95, 'no Caminhos do Warnow.')],
         cards=[(6.55, 9.0, ('date', 520), HL), (9.0, 10.95, ('PARQUE JORGE HARDT\n*INDAIAL/SC*', 'hl'), HL)]),
    dict(src='7887', a=0.55, b=6.48, z=B, c=FACE,
         subs=[(0.62, 2.34, 'Dia 22 de novembro'), (2.34, 3.65, 'finaliza o primeiro lote,'),
               (3.75, 4.75, 'então não perca tempo'), (4.75, 6.48, 'e se inscreva no link da bio.')],
         cards=[(0.70, 3.70, ('1º LOTE ATÉ 22/11', 'sol'), HL), (4.75, 6.48, ('INSCREVA-SE PELO\n*LINK DA BIO*', 'hl'), HL)]),
], dict(dur=3.4, items=[
    (0.05, ('logo', 420)),
    (0.35, ('PREMIAÇÃO ATÉ O *5º LUGAR*', 'hl', 70)),
    (0.55, ('date', 430)),
    (0.70, ('INDAIAL • SC', 'hl', 62)),
    (0.85, ('INSCREVA-SE PELO *LINK DA BIO*', 'hl', 62)),
    (1.05, ('1º LOTE ATÉ 22/11', 'sol', 84))]))

V2 = ('REELS_LARGADA', [
    dict(src='7890', a=0.50, b=7.62, z=(1.0, 1.03), c=FACE, freeze=6.80,
         subs=[(0.62, 1.22, 'Você já pensou'), (1.22, 1.80, 'em estar aqui'), (1.80, 3.72, 'no dia 28 de fevereiro de 2027,'),
               (3.85, 5.00, 'sentindo aquela ansiedade'), (5.00, 5.80, 'pra largada?'),
               (6.00, 6.68, 'Esse aqui é o local'), (6.68, 7.62, 'onde vai ser a prova.')],
         cards=[(0.55, 1.80, ('logo', 380), HL), (1.85, 3.80, ('date', 520), HL),
                (6.00, 7.62, ('SUA PRÓXIMA LARGADA\n*PODE SER AQUI!*', 'hl'), HL)],
         broll=[('DdHymJVlgkr_2', 45.0, 3.85, 5.85, 0.5)]),
    dict(src='7891', a=0.45, b=5.85, z=(1.0, 1.03), c=FACE,
         subs=[(0.56, 1.76, 'Aqui vai começar'), (1.76, 2.70, 'o seu desafio,'), (2.75, 3.62, 'tanto a corrida,'),
               (3.70, 4.40, 'a caminhada,'), (4.45, 5.85, 'e para as crianças, o Kids.')],
         cards=[(0.56, 2.72, ('PARQUE MUNICIPAL JORGE HARDT\n*INDAIAL/SC*', 'hl', 80), HL),
                (2.78, None, ('modal', 0, 440), 856, 'slide', 'm'),
                (3.10, None, ('modal', 1, 440), 978, 'slide', 'm'),
                (3.40, None, ('modal', 2, 440), 1118, 'slide', 'm'),
                (4.52, None, ('row', 'KIDS', 'CORRIDA', 440), 1250, 'slide', 'm')]),
    dict(src='7895', a=0.70, b=5.56, z=A, c=FACE, wipe=True,
         subs=[(0.78, 1.90, 'Só falta uma coisa:'), (2.00, 3.32, 'você escolher o seu trajeto'), (3.32, 5.56, 'entre 6, 11 e 15 km')],
         cards=[(3.40, 5.56, ('*6K*  •  *11K*  •  *15K*', 'hl', 124), HL)]),
    dict(src='7895', a=5.56, b=10.85, z=B, c=FACE,
         subs=[(5.56, 7.10, 'e fazer a sua inscrição'), (7.10, 8.44, 'garantindo no primeiro lote'),
               (8.44, 9.94, 'até o dia 22 de novembro'), (9.94, 10.85, 'no link da bio.')],
         cards=[(7.15, 9.94, ('1º LOTE ATÉ 22/11', 'sol'), HL), (9.94, 10.85, ('*LINK NA BIO*', 'hl'), HL)]),
], dict(dur=3.6, items=[
    (0.05, ('logo', 320)),
    (0.30, ('modal', 0, 470)), (0.42, ('modal', 1, 470)), (0.54, ('modal', 2, 470)),
    (0.66, ('row', 'KIDS', 'CORRIDA', 470)),
    (0.85, ('ESCOLHA SUA MODALIDADE\nE GARANTA SUA INSCRIÇÃO.', 'hl', 58)),
    (1.05, ('1º LOTE ATÉ 22/11 — LINK NA BIO', 'sol', 60))]))

def cap_track(t):
    pts = [(0.0, 470, 740), (0.6, 540, 720), (1.2, 560, 700), (2.2, 430, 640), (3.2, 450, 600)]
    for (t0, x0, y0), (t1, x1, y1) in zip(pts, pts[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0); return (x0 + (x1 - x0) * k, y0 + (y1 - y0) * k)
    return pts[-1][1:]

V3 = ('REELS_KIT_PREMIUM', [
    dict(src='7896', a=0.30, b=3.45, z=(1.55, 1.05), zd=1.1, c=cap_track,
         subs=[(0.45, 2.05, None), (2.15, 3.45, 'Então deixa eu te contar uma coisa.')],
         cards=[(0.32, 2.15, ('GOSTOU DESSE\nBONÉ?', 'sol', 118), HL), (2.15, 3.45, ('OLHA DE ONDE\n*ELE É!*', 'hl'), HL)]),
    dict(src='7898', a=1.00, b=2.90, z=(1.08, 1.30), zd=1.5, c=(540, 700),
         subs=[(1.05, 2.30, 'Ele faz parte do...')],
         cards=[(2.22, 2.90, ('KIT PREMIUM', 'sol', 130), 1000, 'pop', 'k'),
                (2.30, 2.90, ('DO *DESAFIO CAMINHOS DO WARNOW*', 'hl', 58), 1135, 'pop', 'k')]),
    dict(src='7900', a=0.55, b=4.10, z=B, c=FACE,
         subs=[(0.62, 1.75, 'Não é só o boné,'), (1.80, 2.86, 'o kit premium inclui'), (2.86, 4.10, 'vários outros itens:')],
         cards=[(0.55, 1.90, ('KIT PREMIUM', 'sol', 130), 1000, 'static', 'k'),
                (0.55, 1.90, ('DO *DESAFIO CAMINHOS DO WARNOW*', 'hl', 58), 1135, 'static', 'k'),
                (1.95, 4.10, ('BONÉ EXCLUSIVO\nDO *KIT PREMIUM*', 'hl'), HL)]),
    dict(src='7900', a=4.10, b=8.25, z=A, c=FACE,
         subs=[(4.12, 4.80, 'sacochila,'), (4.90, 5.95, 'camisa oficial do evento,'), (6.15, 6.80, 'copo térmico'),
               (6.80, 8.25, 'e vários outros itens.')],
         cards=[(4.18, None, ('row', '', 'SACOCHILA PERSONALIZADA', 820, True), 900, 'slide', 'i'),
                (4.96, None, ('row', '', 'CAMISETA OFICIAL', 820, True), 1050, 'slide', 'i'),
                (6.22, None, ('row', '', 'COPO TÉRMICO', 820, True), 1200, 'slide', 'i'),
                (6.95, None, ('E MUITO MAIS!', 'sol', 80), 1340, 'pop', 'i')]),
    dict(src='7901', a=0.60, b=3.82, z=A, c=FACE, wipe=True,
         subs=[(0.64, 1.60, 'Agora me conta:'), (1.65, 2.90, 'você é do kit básico'), (2.90, 3.82, 'ou do kit premium?')],
         cards=[(0.70, 3.82, ('VOCÊ É *TIME BÁSICO*\nOU *TIME PREMIUM?*', 'hl'), HL)]),
    dict(src='7903', a=0.55, b=6.30, z=B, c=FACE,
         subs=[(0.62, 1.54, 'Escolha o seu kit'), (1.54, 2.90, 'e faça sua inscrição,'), (3.00, 3.80, 'link na bio.'),
               (3.85, 5.15, 'Dia 22 de novembro'), (5.20, 6.30, 'encerra o primeiro lote.')],
         cards=[(0.70, 3.80, ('ESCOLHA SEU KIT E\n*FAÇA SUA INSCRIÇÃO*', 'hl'), HL), (3.90, 6.30, ('1º LOTE ATÉ 22/11', 'sol'), HL)]),
], dict(dur=3.4, items=[
    (0.05, ('logo', 420)),
    (0.35, ('KIT PREMIUM', 'sol', 100)),
    (0.55, ('ESCOLHA SEU KIT E\nFAÇA SUA INSCRIÇÃO.', 'hl', 72)),
    (0.80, ('1º LOTE ATÉ *22/11.*', 'hl', 74)),
    (1.00, ('LINK NA BIO.', 'sol', 92))]))

ALL = {'1': V1, '2': V2, '3': V3}
for k in (sys.argv[1:] or ['1', '2', '3']):
    build(*ALL[k])

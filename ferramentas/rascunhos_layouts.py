"""Rascunhos (sugestões) dos 12 layouts do Caderno de Arte → saida/layouts_rascunhos.png. Só ideia: medidas finais vêm dos layouts da Rayana."""
from PIL import Image, ImageDraw, ImageFont
K = 2.2
VERDE = (78, 88, 54); PAPEL = (236, 232, 224); AZUL = (13, 71, 107); IMG = (190, 190, 190); BR = (255, 255, 255)
fH = lambda s: ImageFont.truetype('fontes/Caveat-VF.ttf', int(s))
fT = lambda s: ImageFont.truetype('fontes/WorkSans-VF.ttf', int(s))
def pg(w=210):
    im = Image.new('RGB', (int(w * K), int(297 * K)), PAPEL); return im, ImageDraw.Draw(im)
def r(d, b, fill=IMG, lbl=None):
    x0, y0, x1, y1 = [v * K for v in b]; d.rectangle([x0, y0, x1, y1], fill=fill)
    d.line([x0, y0, x1, y1], fill=(165, 165, 165), width=2); d.line([x0, y1, x1, y0], fill=(165, 165, 165), width=2)
    if lbl: d.multiline_text(((x0 + x1) / 2, (y0 + y1) / 2), lbl, fill=(70, 70, 70), font=fT(20), anchor='mm', align='center')
def fita(d, x, y, w=24): d.rectangle([x * K, y * K, (x + w) * K, (y + 7) * K], fill=(232, 214, 170))
def t(d, x, y, s, size, col=AZUL, f=fH, anchor='la'): d.multiline_text((x * K, y * K), s, fill=col, font=f(size * 1.7), anchor=anchor)
def linhas(d, b, col=AZUL, step=5):
    x0, y0, x1, y1 = b; y = y0
    while y < y1: d.line([x0 * K, y * K, x1 * K, y * K], fill=col, width=2); y += step
out = []
im, d = pg(420); r(d, [0, 0, 420, 297], lbl='FOTO / COLAGEM DA CAPA\n(sangra nas 2 páginas)'); t(d, 25, 190, 'Caderno\nde Arte', 44, BR); t(d, 320, 250, 'por Maria Pastore\ne Rosa Albergaria', 12, BR); out.append(('L01 · Capa do caderno (dupla)', im))
im, d = pg(); d.rectangle([0, 0, 210 * K, 297 * K], fill=VERDE); t(d, 105, 95, 'Conceito\nde Arte', 34, BR, anchor='mm'); linhas(d, [56, 150, 147, 225], BR, 5); out.append(('L02 · Divisão com texto', im))
im, d = pg(); d.rectangle([0, 0, 210 * K, 297 * K], fill=VERDE); t(d, 105, 140, 'Concept dos\nPersonagens', 34, BR, anchor='mm'); r(d, [125, 205, 185, 265], lbl='foto\n(opcional)'); fita(d, 143, 201); out.append(('L03 · Divisão só título', im))
im, d = pg(); linhas(d, [24.9, 21.1, 195, 274.2]); t(d, 197, 120, 'nota\nna\nmargem', 8); out.append(('L04 · Texto corrido', im))
im, d = pg(); r(d, [0, 0, 210, 297], lbl='IMAGEM / PRANCHA\npágina inteira'); d.rectangle([15 * K, 15 * K, 100 * K, 38 * K], fill=BR); t(d, 20, 15, 'Moodboard', 20); fita(d, 45, 11); out.append(('L05 · Imagem inteira', im))
im, d = pg(); d.rectangle([0, 0, 210 * K, 297 * K], fill=VERDE); t(d, 20, 18, 'Melchior', 34, BR); t(d, 22, 52, 'biotipo', 10, BR, fT)
r(d, [70, 40, 190, 110], lbl='1'); fita(d, 120, 36); r(d, [25, 115, 120, 195], lbl='2'); fita(d, 60, 111); r(d, [100, 175, 190, 255], lbl='3'); fita(d, 135, 171)
t(d, 128, 118, 'Rosto de criança,\natividades de adulto', 11, BR); t(d, 22, 200, 'Doçura e dureza\nque coexistem', 11, BR); t(d, 22, 266, '(1) crédito (2) crédito (3) crédito', 6, BR, fT); out.append(('L06 · Abertura de personagem', im))
im, d = pg(); t(d, 112, 22, 'Life Style', 28); r(d, [25, 20, 105, 140], lbl='1'); r(d, [25, 145, 105, 250], lbl='2'); r(d, [112, 62, 195, 180], lbl='3'); r(d, [112, 185, 195, 275], lbl='4'); t(d, 160, 42, 'Introspecção\ncontemplativa', 9); t(d, 25, 255, '(1) crédito (2) crédito\n(3) crédito (4) crédito', 6, AZUL, fT); out.append(('L07 · Galeria 4 imagens', im))
im, d = pg(); t(d, 105, 45, 'Body Language', 28, anchor='mm'); r(d, [40, 65, 175, 150], lbl='1'); fita(d, 95, 61); r(d, [40, 155, 175, 235], lbl='2'); t(d, 40, 239, '(1) crédito (2) crédito', 6, AZUL, fT); t(d, 105, 258, 'Corpo aflito,\num pouco deprimido', 12, anchor='mm'); out.append(('L08 · Galeria 2 imagens', im))
im, d = pg(420); r(d, [0, 0, 420, 297], lbl='DESENHO DE PRODUÇÃO\n(atravessa as 2 páginas)'); d.rectangle([20 * K, 212 * K, 140 * K, 262 * K], fill=BR); fita(d, 65, 208); t(d, 25, 213, 'Túmulo de Moritz', 22); t(d, 25, 248, 'desenho de produção', 10, AZUL, fT); out.append(('L09 · Desenho de produção (dupla)', im))
im, d = pg(); t(d, 105, 35, 'Cartela de Cores', 28, anchor='mm'); cs = [(60, 70, 50), (140, 40, 60), (200, 190, 170), (40, 50, 80), (170, 120, 90), (90, 110, 100)]
for i, c in enumerate(cs):
    x = 30 + (i % 3) * 55; y = 62 + (i // 3) * 75; d.rectangle([x * K, y * K, (x + 45) * K, (y + 45) * K], fill=c); t(d, x, y + 48, '#HEX', 8, AZUL, fT)
r(d, [30, 215, 180, 270], lbl='referência / tecido'); out.append(('L10 · Cartela de cores', im))
im, d = pg(); t(d, 24.9, 18, 'Memorial Descritivo', 28)
for i in range(12): y = 60 + i * 16; d.line([24.9 * K, y * K, 195 * K, y * K], fill=AZUL, width=2)
for x in (24.9, 70, 130, 195): d.line([x * K, 60 * K, x * K, 236 * K], fill=AZUL, width=2)
t(d, 28, 63, 'ITEM', 7, AZUL, fT); t(d, 73, 63, 'DESCRIÇÃO', 7, AZUL, fT); t(d, 133, 63, 'AMBIENTE', 7, AZUL, fT); t(d, 25, 245, 'observação à mão', 10); out.append(('L11 · Tabela', im))
im, d = pg(); d.rectangle([0, 0, 210 * K, 297 * K], fill=VERDE); t(d, 105, 85, 'Equipe de Arte', 32, BR, anchor='mm')
for i, (a, b) in enumerate([('Direção de arte', 'Maria Pastore e Rosa Albergaria'), ('Figurino', 'Maria Pastore e Rosa Albergaria'), ('Assistente de arte', 'Guilherme Fonseca'), ('Maquiagem', 'Duda Pellegrino')]):
    t(d, 105, 120 + i * 26, a, 12, BR, fT, 'mm'); t(d, 105, 131 + i * 26, b, 8, BR, fT, 'mm')
out.append(('L12 · Equipe', im))
S = 0.5; pad = 50; pw = int(210 * K * S); ph = int(297 * K * S)
W = 4 * pw + 5 * pad; x = pad; y = pad; rowh = ph + 110; pos = []
for n, i in out:
    i = i.resize((int(i.width * S), int(i.height * S)))
    if x + i.width > W: x = pad; y += rowh
    pos.append((n, i, x, y)); x += i.width + pad
sheet = Image.new('RGB', (W, y + rowh + pad), 'white'); d = ImageDraw.Draw(sheet)
for n, i, x, y in pos:
    a, b = n.split(' · ')
    d.text((x, y), a, fill=(0, 0, 0), font=fT(30)); d.text((x, y + 36), b, fill=(60, 60, 60), font=fT(22))
    sheet.paste(i, (x, y + 75)); d.rectangle([x, y + 75, x + i.width, y + 75 + i.height], outline=(120, 120, 120))
sheet.save('saida/layouts_rascunhos.png'); print(sheet.size)

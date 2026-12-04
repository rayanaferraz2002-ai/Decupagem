"""Prévia dos 4 ajustes sobre a versão APROVADA (PDF dela + mudanças desenhadas por cima).
Só para aprovação: a aplicação definitiva é no IDML aprovado (indesign/aprovado/)."""
import io, json, re, sys, zipfile
import pymupdf
from PIL import Image, ImageOps
import yaml

R = "patterns/aprovado/"
PDF = pymupdf.open(R + "Melchior_Caderno_de_Arte_final_fundos_APROVADO.pdf")
Z = zipfile.ZipFile(R + "Melchior_Caderno_de_Arte_final_fundos_APROVADO.idml")
M = yaml.safe_load(open("templates/modelos.yaml"))
AJ = M["ajustes_aprovacao"]
LEG = AJ["legenda_sobreposta"]
MM = 72 / 25.4
F_IT = "fontes/Alegreya-Italic-VF.ttf"
F_WS = "fontes/WorkSans-VF.ttf"
FONT = pymupdf.Font(fontfile=F_IT)
FUNDO_CLARO = (236 / 255, 234 / 255, 230 / 255)
SIG = "indesign/arte/links/imagens/signo_completo/"
out = pymupdf.open()
log = []


def r_mm(b):
    return pymupdf.Rect(*[v * MM for v in b])


def base(n, apagar_imgs=(), apagar_txt=(), folio=None):
    """Página n dela numa folha nova; tira imagens (xref) e texto (caixas mm); troca o folio."""
    d = pymupdf.open()
    d.insert_pdf(PDF, from_page=n - 142, to_page=n - 142)
    p = d[0]
    for alvo in apagar_imgs:   # caixa (mm) da imagem dela a tirar
        for i in p.get_image_info(xrefs=True):
            if i["xref"] and all(abs(a / MM - b) < 1.2 for a, b in zip(i["bbox"], alvo)):
                p.delete_image(i["xref"])
    caixas = list(apagar_txt)
    if folio:
        caixas.append([0, 278, 210, 290])
    for b in caixas:
        p.add_redact_annot(r_mm(b))
    if caixas:
        p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE, text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    if folio:
        direita = folio % 2 == 1
        txt = str(folio)
        w = pymupdf.Font(fontfile=F_WS).text_length(txt, 14)
        x = 195 * MM - w if direita else 15 * MM
        p.insert_text((x, 280.5 * MM + 14 * 0.78), txt, fontsize=14, fontname="ws", fontfile=F_WS)
    return d


def so_texto(n, caixa_mm, dpi=600):
    """Recorte só do TEXTO da página dela (sem imagens nem fundos), com transparência — tipografia exata dela."""
    d = pymupdf.open()
    d.insert_pdf(PDF, from_page=n - 142, to_page=n - 142)
    p = d[0]
    for x in {i["xref"] for i in p.get_image_info(xrefs=True) if i["xref"]}:
        p.delete_image(x)
    p.add_redact_annot(p.rect)   # tira desenhos vetoriais também, mantendo o texto
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED, text=pymupdf.PDF_REDACT_TEXT_NONE)
    pm = p.get_pixmap(dpi=dpi, clip=r_mm(caixa_mm))
    im = Image.frombytes("RGB", (pm.width, pm.height), pm.samples).convert("L")
    rgba = Image.new("RGBA", im.size, (0, 0, 0, 0))
    rgba.putalpha(ImageOps.invert(im))
    return rgba


def png(im):
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def caber(img_wh, box):
    w, h = img_wh
    x0, y0, x1, y1 = box
    s = min((x1 - x0) / w, (y1 - y0) / h)
    cw, ch = w * s, h * s
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return [cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2]


def quebra(txt, corpo, larg_pt):
    linhas, atual = [], ""
    for w in txt.split():
        pr = (atual + " " + w).strip()
        if FONT.text_length(pr, corpo) <= larg_pt or not atual:
            atual = pr
        else:
            linhas.append(atual)
            atual = w
    linhas.append(atual)
    return linhas


def legenda(p, img_mm, texto):
    """Ajuste 1: etiqueta Fundo-Claro no canto inferior esquerdo da imagem, recuo e respiro fixos."""
    x0, y0, x1, y1 = img_mm
    rec, res = LEG["recuo_mm"] * MM, LEG["respiro_mm"] * MM
    corpo, lead = 9, 10.8
    linhas = quebra(texto, corpo, (x1 - x0) * MM - 2 * rec - 2 * res)
    w = max(FONT.text_length(l, corpo) for l in linhas) + 2 * res + 0.6 * MM
    h = corpo * 0.75 + lead * (len(linhas) - 1) + corpo * 0.3 + 2 * res
    r = pymupdf.Rect(x0 * MM + rec, y1 * MM - rec - h, x0 * MM + rec + w, y1 * MM - rec)
    p.draw_rect(r, color=None, fill=FUNDO_CLARO)
    y = r.y0 + res + corpo * 0.75
    for l in linhas:
        p.insert_text((r.x0 + res, y), l, fontsize=corpo, fontname="aleg", fontfile=F_IT)
        y += lead


def story_paras(sid):
    import html
    x = Z.read(f"Stories/Story_{sid}.xml").decode()
    x = re.sub(r"<Br\s*/>", "<Content>\u2029</Content>", x)
    txt = "".join(re.findall(r"<Content>(.*?)</Content>", x, re.S))
    return [html.unescape(t) for t in txt.split("\u2029")]


def texto_corrido(p, paras, caixa_mm, corpo, lead, desde=(0, 0)):
    """Justificado (última linha à esquerda), como o estilo Texto dela. Devolve onde parou (parágrafo, linha)."""
    x0, y0, x1, y1 = [v * MM for v in caixa_mm]
    larg = x1 - x0
    y = y0 + 0.645 * corpo   # 1ª linha de base = altura de versal (medido no PDF dela: 7,74 pt a 12 pt)
    pi, li = desde
    while pi < len(paras):
        linhas = quebra(paras[pi], corpo, larg) if paras[pi].strip() else [""]
        while li < len(linhas):
            if y > y1:
                return (pi, li)
            l = linhas[li]
            ult = li == len(linhas) - 1
            pal = l.split()
            if ult or len(pal) < 2:
                p.insert_text((x0, y), l, fontsize=corpo, fontname="aleg", fontfile=F_IT)
            else:
                esp = (larg - sum(FONT.text_length(w, corpo) for w in pal)) / (len(pal) - 1)
                xx = x0
                for w in pal:
                    p.insert_text((xx, y), w, fontsize=corpo, fontname="aleg", fontfile=F_IT)
                    xx += FONT.text_length(w, corpo) + esp
            y += lead
            li += 1
        pi, li = pi + 1, 0
    return None


def anexar(d, rotulo):
    out.insert_pdf(d)
    log.append(rotulo)


# ---------------- AJUSTE 1 — legendas sobrepostas (p.150 dela) ----------------
d = base(150, apagar_txt=[[101, 255, 186, 278]])
caps = ["(1) 42nd Street Series (1970-80), de Larry Clark", "(2) Teenager asleep  (1976), de Larry Clark",
        "(3) Imagem retiradas do Pinterest", "(4) Caio (2024), dir. Clar Kowarick e Anita Monteiro"]
# quadros dela (inventário do IDML): 3=42nd street, 1=teenager, 2=pinterest, 4=caio (nº no nome do arquivo = nº da legenda)
quadros = [[102.1, 20.1, 185.0, 144.3], [102.1, 148.5, 185.0, 252.1], [15.0, 66.3, 98.0, 190.7], [15.0, 194.0, 97.9, 276.9]]
for q, t in zip(quadros, caps):
    legenda(d[0], q, t)
anexar(d, "Ajuste 1 · p.150 (dela) — legendas sobre as imagens")

# ---------------- AJUSTE 2 — Texto 14/16,33 (Figurino, pp.189–190 + continuação) ----------------
E = AJ["estilos"]["Texto"]
paras = story_paras("u172b")
d = base(189, apagar_txt=[[46.0, 122.0, 174.0, 217.0]])
pos = texto_corrido(d[0], paras, [46.5, 124.5, 173.0, 216.0], E["corpo"], E["entrelinha"])
anexar(d, "Ajuste 2 · p.189 — Texto 14/16,33")
d = base(190, apagar_txt=[[14.5, 19.0, 186.0, 254.0]])
pos = texto_corrido(d[0], paras, [15.0, 21.1, 185.1, 253.0], E["corpo"], E["entrelinha"], pos)
anexar(d, "Ajuste 2 · p.190 — continua")
if pos:   # sobra → nova página do MESMO modelo (fundo 4 como a 190/221; ímpar = direita)
    d = base(221, apagar_imgs=[[24.9, 128.3, 195.0, 227.0]],
             apagar_txt=[[24, 50, 196, 106]], folio=191)
    resto = texto_corrido(d[0], paras, [24.9, 21.1, 195.0, 253.0], E["corpo"], E["entrelinha"], pos)
    anexar(d, "Ajuste 2 · p.191 NOVA — continuação do texto")
    log.append(f"   sobra depois da nova página: {resto}")

# ---------------- AJUSTE 3 — tabela ≥ 8 pt, página deitada (Memorial Túmulo de Moritz, p.175) ----------------
A = AJ["tabela"]
lk = "indesign/arte_v3/Links/memorial_cenografia_T_mulo_Moritz_100.png"
cmin = json.load(open(lk + ".json"))["corpo_min"]
im = Image.open(lk)
wmm, hmm = im.width / 300 * 25.4, im.height / 300 * 25.4
X0, Y0, X1, Y1 = 24.9, 21.1, 195.0, 274.2          # mancha da página ímpar (direita)
L, V = Y1 - Y0, X1 - X0
s = min(L / wmm, (V - A["deitada_tabela_y_mm"]) / hmm, A["escala_max"])
xr = [[24.9, 158.7, 195.0, 186.4]]
tit = so_texto(175, [24.9, 101.3, 195.0, 136.9])
d = base(175, apagar_imgs=xr, apagar_txt=[[24.0, 100.0, 196.0, 138.0]])
p = d[0]
tw, th = 170.1, 35.6
rt = tit.rotate(90, expand=True)     # anti-horário: lê-se virando o livro no sentido horário
# faixa do título: x = X0 .. X0+40 (base do título junto da tabela), começando no pé da mancha
p.insert_image(r_mm([X0 + A["deitada_titulo_mm"] - th, Y1 - tw, X0 + A["deitada_titulo_mm"], Y1]), stream=png(rt))
w_, h_ = wmm * s, hmm * s
p.insert_image(r_mm([X0 + A["deitada_tabela_y_mm"], Y1 - w_, X0 + A["deitada_tabela_y_mm"] + h_, Y1]), filename=lk, rotate=90)
anexar(d, f"Ajuste 3 · p.175 — tabela deitada: {cmin * s:.1f} pt (hoje {cmin * 170.1 / wmm:.1f} pt)")

# ---------------- AJUSTE 4 — Signo Plástico do Melchior: todas as imagens, inteiras, com legenda ----------------
caixas_par = [[31.9, 73.5, 167.9, 152.1], [32.1, 155.6, 167.9, 230.4]]   # quadros dela na p.152 (página par)
d = base(152, apagar_imgs=[[31.9, 73.0, 167.9, 152.6], [32.1, 155.1, 167.9, 230.9]])
for b, f in zip(caixas_par, ["signo_mel_7.png", "signo_mel_6.png"]):   # 151_signo_1 / _2 = as 2 que ela usou
    im = Image.open(SIG + f)
    r = caber(im.size, b)
    d[0].insert_image(r_mm(r), filename=SIG + f)
    legenda(d[0], r, LEG["sem_legenda"])
anexar(d, "Ajuste 4 · p.152 (dela) — imagens inteiras + legenda")
# 1ª página nova (ímpar = direita): mesmo modelo, título dela deslocado para a mancha da direita (+9,9 mm)
tit = so_texto(152, [10.0, 15.6, 190.0, 76.0])
d = base(175, apagar_imgs=xr, apagar_txt=[[24.0, 100.0, 196.0, 138.0]], folio=153)
p = d[0]
p.insert_image(r_mm([19.9, 15.6, 199.9, 76.0]), stream=png(tit))
for b, f in zip(caixas_par, ["signo_mel_1.png", "signo_mel_2.png"]):
    b = [b[0] + 9.9, b[1], b[2] + 9.9, b[3]]
    im = Image.open(SIG + f)
    r = caber(im.size, b)
    p.insert_image(r_mm(r), filename=SIG + f)
    legenda(p, r, LEG["sem_legenda"])
anexar(d, "Ajuste 4 · p.153 NOVA — imagens que faltavam")

out.save(sys.argv[1] if len(sys.argv) > 1 else "saida/Melchior_Arte_ajustes_sobre_aprovado.pdf", garbage=3, deflate=True)
print("\n".join(log))

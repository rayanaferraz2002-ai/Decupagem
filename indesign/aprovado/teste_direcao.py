"""Páginas de TESTE do padrão (docs/padrao.md) com conteúdo real do Caderno de Direção.
Prévia desenhada sobre as páginas-base do caderno aprovado (fundos dela), com as fontes dela:
Alegreya Italic (fontes/) e Gladly Mailed (subconjunto extraído do PDF aprovado, só para a prévia)."""
import json, sys
import pymupdf

PDF = pymupdf.open("patterns/aprovado/Melchior_Caderno_de_Arte_final_fundos_APROVADO.pdf")
MM = 72 / 25.4
F_IT, F_RG, F_WS, F_GM = "fontes/Alegreya-Italic-VF.ttf", "fontes/Alegreya-VF.ttf", "fontes/WorkSans-VF.ttf", "fontes/_pdf/GladlyMailed-Regular.cff"
IT, RG, WS, GM = (pymupdf.Font(fontfile=a) for a in (F_IT, F_RG, F_WS, F_GM))
FT = {"it": (F_IT, IT), "rg": (F_RG, RG), "ws": (F_WS, WS), "gm": (F_GM, GM)}
C = json.load(open("indesign/aprovado/teste_direcao_conteudo.json"))
out = pymupdf.open()
notas = []


def base(n, apagar_imgs=(), apagar_txt=(), folio=None):
    d = pymupdf.open()
    if n is None:   # página sem fundo (branca), só folio
        d.new_page(width=595.276, height=841.89)
    else:
        d.insert_pdf(PDF, from_page=n - 142, to_page=n - 142)
    p = d[0]
    if apagar_imgs == "conteudo":   # tira tudo que não é fundo sangrado de página inteira
        apagar_imgs = [[v / MM for v in i["bbox"]] for i in p.get_image_info(xrefs=True)
                       if i["xref"] and (i["bbox"][2] - i["bbox"][0]) / MM < 200]
    for alvo in apagar_imgs:
        for i in p.get_image_info(xrefs=True):
            if i["xref"] and all(abs(a / MM - b) < 1.2 for a, b in zip(i["bbox"], alvo)):
                p.delete_image(i["xref"])
    caixas = list(apagar_txt) + [[0, 278, 210, 290]]   # tira o folio antigo
    for b in caixas:
        p.add_redact_annot(pymupdf.Rect(*[v * MM for v in b]))
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE, text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    if folio:   # Folio: Work Sans 14, linha de base 285,1; E em x 15, D alinhado em 195
        txt = str(folio)
        x = (195 * MM - WS.text_length(txt, 14)) if folio % 2 else 15 * MM
        escreve(p, "ws", x, 285.1 * MM, txt, 14)
    return d


def escreve(p, f, x, y, txt, corpo):
    arq, _ = FT[f]
    p.insert_text((x, y), txt, fontsize=corpo, fontname=f, fontfile=arq)


def respiro_titulo(txt, corpo):
    """Texto começa 8,8 mm abaixo da base do título (regra das pranchas dela: 64,7 → 73,5),
    ou 2 mm abaixo da descendente real do título (g, j, p…) se ela for mais funda — medida renderizando."""
    d = pymupdf.open()
    pg = d.new_page(width=2000, height=400)
    pg.insert_text((10, 200), txt, fontsize=corpo, fontname="gm", fontfile=F_GM)
    pm = pg.get_pixmap(dpi=72, alpha=False)
    fundo = pm.samples
    ult = 200
    for y in range(200, 400):
        linha = fundo[y * pm.stride: y * pm.stride + pm.width * 3]
        if min(linha) < 128:
            ult = y
    return max(8.8, (ult - 200) / MM + 2.0)


def quebra(txt, fnt, corpo, larg):
    linhas, atual = [], ""
    for w in txt.split():
        pr = (atual + " " + w).strip()
        if fnt.text_length(pr, corpo) <= larg or not atual:
            atual = pr
        else:
            linhas.append(atual)
            atual = w
    linhas.append(atual)
    return linhas


def centrado(p, f, caixa, linhas, corpo, lead, base1):
    x0, y0, x1, _ = [v * MM for v in caixa]
    y = y0 + base1
    for l in linhas:
        w = FT[f][1].text_length(l, corpo)
        escreve(p, f, (x0 + x1) / 2 - w / 2, y, l, corpo)
        y += lead
    return y


def justificado(p, paras, caixa, corpo, lead, desde=(0, 0)):
    """Estilo Texto: Alegreya REGULAR (04/12), justificado, última linha à esquerda; 1ª base = CapHeight (0,645 × corpo)."""
    x0, y0, x1, y1 = [v * MM for v in caixa]
    larg, y = x1 - x0, y0 + 0.645 * corpo
    pi, li = desde
    while pi < len(paras):
        linhas = quebra(paras[pi], RG, corpo, larg)
        while li < len(linhas):
            if y > y1:
                return (pi, li)
            pal = linhas[li].split()
            if li == len(linhas) - 1 or len(pal) < 2:
                escreve(p, "rg", x0, y, linhas[li], corpo)
            else:
                esp = (larg - sum(RG.text_length(w, corpo) for w in pal)) / (len(pal) - 1)
                xx = x0
                for w in pal:
                    escreve(p, "rg", xx, y, w, corpo)
                    xx += RG.text_length(w, corpo) + esp
            y += lead
            li += 1
        pi, li = pi + 1, 0
    return None


# ---- Teste 1 — S1 Seção (proposto, lógica do TdS p.11): título no alto + texto na mancha. Base: p.160 dela (E, Fundo 4) sem conteúdo ----
d = base(160, apagar_imgs="conteudo", apagar_txt=[[0, 10, 210, 278]], folio=10)
p = d[0]
escreve(p, "gm", 15.0 * MM, 64.7 * MM, C["justificativa"]["titulo"], 65)        # Titulo-Fino-50 65 pt, base 64,7, alinhado à esquerda
resto = justificado(p, C["justificativa"]["paras"], [15.0, 64.7 + respiro_titulo(C["justificativa"]["titulo"], 65), 185.1, 274.2], 14, 16.33)
out.insert_pdf(d)
notas.append(f"Teste 1 (S1): sobra = {resto}")

# ---- Teste 2 — M3 Texto corrido (modelo p.190, na D; base = p.221 D, Fundo 4 invertido) ----
d = base(221, apagar_imgs="conteudo", apagar_txt=[[0, 10, 210, 278]], folio=11)
fim = justificado(d[0], C["justificativa"]["paras"], [24.9, 21.1, 195.0, 253.0], 14, 16.33, resto)
out.insert_pdf(d)
notas.append(f"Teste 2 (M3): sobra = {fim}")

# ---- Teste 3 — S2 Seção curta (proposto, lógica do TdS p.20): bloco centrado. Base: p.154 dela (E, papel_bolinhas) sem conteúdo ----
d = base(154, apagar_imgs="conteudo", apagar_txt=[[0, 10, 210, 278]], folio=12)
p = d[0]
col = [15.0 + (170.1 - 126.5) / 2, 0, 15.0 + (170.1 - 126.5) / 2 + 126.5, 0]
linhas = quebra(C["logline"]["texto"], RG, 14, 126.5 * MM)
resp = respiro_titulo(C["logline"]["titulo"], 65)
h_bloco = 65 * 0.597 + resp * MM + 14 * 0.645 + 16.33 * (len(linhas) - 1)
y_tit = (21.1 * MM + 274.2 * MM) / 2 - h_bloco / 2 + 65 * 0.597
w = GM.text_length(C["logline"]["titulo"], 65)
escreve(p, "gm", 100.05 * MM - w / 2, y_tit, C["logline"]["titulo"], 65)
justificado(p, [C["logline"]["texto"]], [col[0], y_tit / MM + resp, col[2], 274.2], 14, 16.33)
out.insert_pdf(d)

# ---- Teste 4 — Equipe (Técnica) (modelo p.224, na D, SEM FUNDO: a Rayana coloca a imagem) ----
d = base(None, folio=13)
p = d[0]
dx = 9.9   # mesma composição da 224 (E) levada para a D
centrado(p, "gm", [12.2 + dx, 87.7, 180.8 + dx, 149.7], C["equipe"]["titulo"], 94, 65, 56.1)
x0, x1 = (33.7 + dx) * MM, (160.2 + dx) * MM
y = 145.8 * MM + 12.8
for funcao, nome in C["equipe"]["itens"]:
    for txt, corpo, prox in ((funcao, 20, 20.1), (nome, 12, 23.8)):
        for l in quebra(txt, IT, corpo, x1 - x0):
            escreve(p, "it", (x0 + x1) / 2 - IT.text_length(l, corpo) / 2, y, l, corpo)
            y += prox
notas.append(f"Teste 4 (Equipe Técnica): última linha em {y / MM - 23.8 / MM:.1f} mm (margem inf. 274,2)")
out.insert_pdf(d)

out.save(sys.argv[1] if len(sys.argv) > 1 else "saida/Melchior_Direcao_teste_padrao.pdf", garbage=3, deflate=True)
print("\n".join(notas))

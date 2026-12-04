"""Páginas de TESTE do padrão (docs/padrao.md) com conteúdo real do Caderno de Direção.
Prévia desenhada sobre as páginas-base do caderno aprovado (fundos dela), com as fontes dela:
Alegreya Italic (fontes/) e Gladly Mailed (subconjunto extraído do PDF aprovado, só para a prévia)."""
import json, sys
import pymupdf

PDF = pymupdf.open("patterns/aprovado/Melchior_Caderno_de_Arte_final_fundos_APROVADO.pdf")
MM = 72 / 25.4
F_IT, F_WS, F_GM = "fontes/Alegreya-Italic-VF.ttf", "fontes/WorkSans-VF.ttf", "fontes/_pdf/GladlyMailed-Regular.cff"
IT, WS, GM = pymupdf.Font(fontfile=F_IT), pymupdf.Font(fontfile=F_WS), pymupdf.Font(fontfile=F_GM)
FT = {"it": (F_IT, IT), "ws": (F_WS, WS), "gm": (F_GM, GM)}
C = json.load(open("indesign/aprovado/teste_direcao_conteudo.json"))
out = pymupdf.open()
notas = []


def base(n, apagar_imgs=(), apagar_txt=(), folio=None):
    d = pymupdf.open()
    d.insert_pdf(PDF, from_page=n - 142, to_page=n - 142)
    p = d[0]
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
    """Estilo Texto: Alegreya Italic, justificado, última linha à esquerda; 1ª base = CapHeight (0,645 × corpo)."""
    x0, y0, x1, y1 = [v * MM for v in caixa]
    larg, y = x1 - x0, y0 + 0.645 * corpo
    pi, li = desde
    while pi < len(paras):
        linhas = quebra(paras[pi], IT, corpo, larg)
        while li < len(linhas):
            if y > y1:
                return (pi, li)
            pal = linhas[li].split()
            if li == len(linhas) - 1 or len(pal) < 2:
                escreve(p, "it", x0, y, linhas[li], corpo)
            else:
                esp = (larg - sum(IT.text_length(w, corpo) for w in pal)) / (len(pal) - 1)
                xx = x0
                for w in pal:
                    escreve(p, "it", xx, y, w, corpo)
                    xx += IT.text_length(w, corpo) + esp
            y += lead
            li += 1
        pi, li = pi + 1, 0
    return None


# ---- Teste 1 — M2 Divisão + texto (modelo: p.144 dela, E, mestre B-Mundo, fundo concreto_mao) ----
d = base(144, apagar_txt=[[20, 90, 180, 172], [30, 178, 170, 276]], folio=10)
p = d[0]
centrado(p, "gm", [25.6, 106.5, 174.1, 168.5], [C["justificativa"]["titulo"]], 94, 65, 56.1)
resto = justificado(p, C["justificativa"]["paras"], [36.6, 182.7, 163.1, 274.2], 14, 16.33)
out.insert_pdf(d)
notas.append(f"Teste 1 (M2): sobra = {resto} (None = coube inteiro, sem página M3)")

# ---- Teste 2 — M3 Texto corrido (modelo: p.190 dela na D; base = p.221 D, fundo 4 invertido, sem título/tabela) ----
d = base(221, apagar_imgs=[[24.9, 128.3, 195.0, 227.0]], apagar_txt=[[24, 50, 196, 106]], folio=11)
fim = justificado(d[0], C["justificativa"]["paras"], [24.9, 21.1, 195.0, 253.0], 14, 16.33, resto)
out.insert_pdf(d)
notas.append(f"Teste 2 (M3): sobra = {fim}")

# ---- Teste 3 — Equipe (modelo: p.224 dela; título Titulo-Divisao, função/nome centrados) ----
d = base(224, apagar_txt=[[10, 85, 200, 240]], folio=12)   # fundo do modelo Equipe (p.224: equipe.png)
p = d[0]
centrado(p, "gm", [12.2, 87.7, 180.8, 149.7], C["equipe"]["titulo"], 94, 65, 56.1)
x0, x1 = 33.7 * MM, 160.2 * MM
y = 145.8 * MM + 12.8
for funcao, nome in C["equipe"]["itens"]:
    for txt, corpo, prox in ((funcao, 20, 20.1), (nome, 12, 23.8)):
        for l in quebra(txt, IT, corpo, x1 - x0):
            escreve(p, "it", (x0 + x1) / 2 - IT.text_length(l, corpo) / 2, y, l, corpo)
            y += prox
notas.append(f"Teste 3 (Equipe): última linha em {y / MM - 23.8 / MM:.1f} mm (margem inf. 274,2)")
out.insert_pdf(d)

out.save(sys.argv[1] if len(sys.argv) > 1 else "saida/Melchior_Direcao_teste_padrao.pdf", garbage=3, deflate=True)
print("\n".join(notas))

"""Etapa 2 — pré-textuais + Caderno de Direção, no sistema aprovado (docs/padrao.md).

Ordem = documento "Texto livro" (índice do Drive). Texto = cadernos/direcao/conteudo.json (extraído dos docs
sem alteração). Imagens/PDFs = materiais/direcao/dl (baixados do Drive; fora do git).

Saídas: saida/Melchior_Direcao_previa.pdf, saida/Melchior_Direcao.idml,
        indesign/direcao/Links/ (vínculos novos; fora do git) e cadernos/direcao/relatorio.json.
Uso: python3 indesign/aprovado/direcao.py
"""
import json
import pathlib
import sys

import pymupdf
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import livro as L  # noqa: E402
import desdobra as D  # noqa: E402

RAIZ = L.RAIZ
MM = L.MM
DL = RAIZ / "materiais/direcao/dl"
LINKS = RAIZ / "indesign/direcao/Links"
LINKS.mkdir(parents=True, exist_ok=True)
LINKS_URI = "file:C:/Users/rodri/Desktop/RENAN/Pasta%20Melchior_Caderno_de_Direcao/Links/"
C = json.loads((RAIZ / "cadernos/direcao/conteudo.json").read_text(encoding="utf-8"))
X = L.Idml(LINKS_URI)
AVISOS, REL = [], []

# desdobramento do Arte (desdobra.py, padrao.md §12 de 04/12): mestre + fundos de uma página dela do mesmo lado,
# na sequência dela (pilhas, rotações e páginas só com a mestre incluídas), sem repetir a vizinha
FUNDOS = D.Fundos()
PAPEIS = D.Papeis()

PAGS = []


def nova(sem_fundo=False, mestre="C-Livre", nota="", tipo="normal"):
    """tipo: normal (fundo dela, sem pinceladas sobre o texto) | imagem (qualquer fundo dela) | tabela (só a mestre A, como as tabelas dela) ; sem_fundo: C-Livre branca."""
    n = len(PAGS) + 1
    if n > 400:
        raise SystemExit(f"páginas demais (laço?) — última nota: {PAGS[-1]['nota']}")
    pg = {"n": n, "mestre": mestre, "doadora": None, "itens": [], "xml": [], "nota": nota}
    if mestre is None or sem_fundo:
        pass
    elif tipo == "tabela":
        pg.update(mestre="A-Claro", dela=None)
    else:
        d = FUNDOS.proxima(n, texto=(tipo != "imagem"))
        pg.update(mestre=D.DELA[d]["mestre"], dela=d)
        pg["xml"] += D.fundos_xml(d, X)
    PAGS.append(pg)
    return pg


# ---------------------------------------------------------------- texto
def texto(pg, caixa, paras, vertical="topo", camada="Conteúdo"):
    lin, sobra = L.fluxo(paras, [caixa], vertical)
    if sobra:
        AVISOS.append(f"p.{pg['n']}: texto não coube na caixa {caixa}")
    pg["itens"].append({"t": "texto", "caixa": caixa, "linhas": lin[0]})
    sid = X.story(paras)
    pg["xml"].append(X.quadro_texto(X.caixa_pt(pg["n"], caixa), sid, camada=camada,
                                    vertical="BottomAlign" if vertical == "base" else "TopAlign"))
    return lin[0]


def direcional(pg, caixa, msg):
    pg["itens"].append({"t": "dir", "caixa": caixa, "texto": msg})
    sid = X.story([L.P("Direcional", msg)])
    pg["xml"].append(X.quadro_texto(X.caixa_pt(pg["n"], caixa), sid, camada="Direcionais"))


# Todos os Sons (Direção, pp. 39–47): o texto corre na mancha e, a cada duas páginas, estreita a coluna no pé
# da página para abrir espaço a um elemento artístico (lado externo); na última página, o espaço que sobra
# vira área de elemento (como a p. 43). A área fica marcada na camada Direcionais: a Rayana põe a arte.
ZONA_L, ZONA_GAP, ZONA_Y, ZONA_MIN = 78.0, 6.0, 150.0, 70.0
MSG_ZONA = "[ELEMENTO ARTÍSTICO — espaço reservado para a Rayana (modelo Todos os Sons)]"


def _caixas_pagina(pg, y0, j, pe):
    x0, x1 = L.mancha(pg["n"])
    if j % 2 == 0:
        return [[x0, y0, x1, pe]], None
    yz = max(ZONA_Y, y0 + 40)
    if L.lado(pg["n"]) == "E":
        zona, estreita = [x0, yz, x0 + ZONA_L, pe], [x0 + ZONA_L + ZONA_GAP, yz, x1, pe]
    else:
        zona, estreita = [x1 - ZONA_L, yz, x1, pe], [x0, yz, x1 - ZONA_L - ZONA_GAP, pe]
    return [[x0, y0, x1, yz - 4], estreita], zona


def corrido(pg, caixa1, paras, rotulo, arte=True, j0=0):
    """Texto encadeado a partir de caixa1 (página dada); continua em páginas novas. Com arte=True, segue o TdS."""
    pe1 = caixa1[3]
    specs = [_caixas_pagina(pg, caixa1[1], j0, pe1) if arte else ([caixa1], None)]
    pags = [pg]
    while True:
        caixas = [c for cs, _ in specs for c in cs]
        lin, sobra = L.fluxo(paras, caixas)
        if sobra is None:
            break
        np_ = nova(nota=f"{rotulo} (cont.)")
        pags.append(np_)
        k = len(pags) - 1 + j0
        specs.append(_caixas_pagina(np_, L.TOPO, k, L.PE_M3) if arte else ([[*L.mancha(np_["n"])[:1], L.TOPO, L.mancha(np_["n"])[1], L.PE_M3]], None))
    caixas = [c for cs, _ in specs for c in cs]
    # sem linha viúva: a última página fica com pelo menos 6 linhas (a anterior termina um pouco antes)
    for _ in range(3):
        n_ult = sum(len(lin[caixas.index(c)]) for c in specs[-1][0])
        if len(pags) < 2 or n_ult >= 6:
            break
        specs[-2][0][-1][3] -= (6 - n_ult) * 16.33 / MM
        lin, sobra = L.fluxo(paras, caixas)
        assert sobra is None
    # descarta caixas finais vazias (página de zona cujo texto acabou acima da zona)
    ult = max(k for k, l in enumerate(lin) if l)
    folga = caixas[ult][3] - lin[ult][-1]["base"]
    if folga < 2 * 16.33 / MM:
        AVISOS.append(f"{rotulo}: última caixa com folga de {folga:.1f} mm (InDesign pode compor diferente: conferir excesso)")
    sid = X.story(paras)
    usadas = [(p, c, l) for p, (cs, _) in zip(pags, specs) for c in cs for l in [lin[caixas.index(c)]]][:ult + 1]
    fids = [X.novo("tf") for _ in usadas]
    for k, (p, c, l) in enumerate(usadas):
        p["itens"].append({"t": "texto", "caixa": c, "linhas": l})
        p["xml"].append(X.quadro_texto(X.caixa_pt(p["n"], c), sid, prev=fids[k - 1] if k else "n",
                                       prox=fids[k + 1] if k + 1 < len(fids) else "n", fid=fids[k]))
    if arte:
        cs, zona = specs[-1]
        if zona and not lin[caixas.index(cs[-1])]:       # texto acabou acima da zona: a área vira a do espaço livre
            specs[-1] = (cs[:1], None)
        for p, (cs, zona) in zip(pags, specs):
            if zona:
                direcional(p, zona, MSG_ZONA)
        # última página sem zona: o espaço livre abaixo do texto vira área de elemento (TdS p. 43)
        p, (cs, zona) = pags[-1], specs[-1]
        y_fim = max(l[-1]["base"] for c, l in zip(caixas, lin) if l and c in cs)
        x0, x1 = L.mancha(p["n"])
        fundo_util = L.PE if len(pags) == 1 else L.PE_M3
        if zona is None and fundo_util - y_fim >= ZONA_MIN:
            direcional(p, [x0 + 20, y_fim + 12, x1 - 20, fundo_util], MSG_ZONA)
    return pags


# ---------------------------------------------------------------- títulos
def linhas_titulo(txt, larg_mm):
    """1 linha (Titulo-Fino-50, 65 pt) se couber; senão 2 linhas (Titulo-Fino-Sobre 65/49, como 'Túmulo / desconhecido')."""
    if L.largura(txt, "gm", 65) / MM <= larg_mm:
        return "Titulo-Fino-50", [txt]
    pal = txt.split()
    op = min(range(1, len(pal)), key=lambda k: max(L.largura(" ".join(pal[:k]), "gm", 65), L.largura(" ".join(pal[k:]), "gm", 65)))
    return "Titulo-Fino-Sobre", [" ".join(pal[:op]), " ".join(pal[op:])]


def respiro(linha, corpo=65):
    """8,8 mm entre a base do título e o texto (64,7 → 73,5 nas pranchas dela), ou 2 mm abaixo da descendente real."""
    d = pymupdf.open()
    pg = d.new_page(width=2400, height=400)
    pg.insert_text((10, 200), linha, fontsize=corpo, fontname="gm", fontfile=str(L.ARQ["gm"]))
    pm = pg.get_pixmap(dpi=72, alpha=False)
    ult = 200
    for y in range(200, 400):
        if min(pm.samples[y * pm.stride: y * pm.stride + pm.width * 3]) < 128:
            ult = y
    return max(8.8, (ult - 200) / MM + 2.0)


def titulo_s1(pg, txt):
    x0, x1 = L.mancha(pg["n"])
    est, lns = linhas_titulo(txt, x1 - x0)
    texto(pg, [x0, 8.0, x1, L.BASE_TITULO], [L.P(est, t) for t in lns], vertical="base")
    return L.BASE_TITULO + respiro(lns[-1])


def secao_s1(titulo, paras, rotulo=None):
    pg = nova(nota=f"S1 {titulo}")
    y = titulo_s1(pg, titulo)
    x0, x1 = L.mancha(pg["n"])
    return corrido(pg, [x0, y, x1, L.PE], paras, rotulo or titulo)


CIANO_VEZ = [0]


def titulo_ciano(pg, txt):
    """Título na tira de papel da fita ciano (pp. 167/168 dela: elemento e quadro dela, Titulo-Fino-50 65 pt)."""
    n_dela, quadro = D.CIANO[L.lado(pg["n"])]
    pg["ciano"] = n_dela
    pg["xml"] += D.ciano_xml(n_dela, X)
    texto(pg, quadro, [L.P("Titulo-Fino-50", txt)], vertical="base")


def cabe_ciano(txt):
    return L.largura(txt, "gm", 65) / MM <= D.CIANO_LARG


def secao_s2(titulo, paras):
    pg = nova(nota=f"S2 {titulo}")
    x0, x1 = L.mancha(pg["n"])
    if cabe_ciano(titulo) and CIANO_VEZ[0] % 2 == 0:      # alterna: um S2 com o título na fita, o seguinte centrado
        CIANO_VEZ[0] += 1
        pg["nota"] += " (título na fita)"
        titulo_ciano(pg, titulo)
        cx = (x0 + x1) / 2
        h_txt, _ = L.altura_bloco(paras, L.COL_S2)
        y = (60 + L.PE) / 2 - h_txt / 2
        texto(pg, [cx - L.COL_S2 / 2, y, cx + L.COL_S2 / 2, L.PE], paras)
        return [pg]
    if cabe_ciano(titulo):
        CIANO_VEZ[0] += 1
    est, lns = linhas_titulo(titulo, x1 - x0)
    cx = (x0 + x1) / 2
    col = [cx - L.COL_S2 / 2, cx + L.COL_S2 / 2]
    h_txt, n_l = L.altura_bloco(paras, L.COL_S2)
    resp = respiro(lns[-1])
    h_tit = (len(lns) - 1) * 49 / MM
    bloco = 65 * 0.597 / MM + h_tit + resp + 14 * 0.645 / MM + h_txt
    y_base = (L.TOPO + L.PE) / 2 - bloco / 2 + 65 * 0.597 / MM + h_tit
    texto(pg, [x0, y_base - 60, x1, y_base], [L.P(est, t, aln="centro") for t in lns], vertical="base")
    texto(pg, [col[0], y_base + resp, col[1], L.PE], paras)
    return [pg]


def secao(titulo, paras):
    """S2 se o texto tem até ~10 linhas na coluna de 126,5 mm (padrao.md §7); senão S1 (+ M3)."""
    _, n_l = L.altura_bloco(paras, L.COL_S2)
    return secao_s2(titulo, paras) if n_l <= 10 else secao_s1(titulo, paras)


def Ptx(p):
    return L.P("Texto", runs=p["runs"])


# ---------------------------------------------------------------- imagens
def link_png(nome, im, dpi=72):
    """Salva o vínculo (72 dpi nominais: a resolução efetiva vem da escala no quadro)."""
    arq = LINKS / nome
    im.save(arq, dpi=(dpi, dpi))
    return arq


def imagem(pg, caixa, arq, alinha="centro", rotulo=""):
    im = Image.open(arq)
    r = L.encaixe(im.width, im.height, caixa, alinha)
    ef = L.ppi(im.width, r[2] - r[0])
    REL.append({"pagina": pg["n"], "arquivo": arq.name, "ppi_efetivo": round(ef)})
    if ef < 300:
        AVISOS.append(f"p.{pg['n']}: {rotulo or arq.name} com {ef:.0f} ppi efetivos (mínimo 300)")
    pg["itens"].append({"t": "img", "r": r, "arq": arq})
    rp = X.caixa_pt(pg["n"], r)
    esc = (rp[2] - rp[0]) / im.width
    pg["xml"].append(X.quadro_imagem(rp, arq.name, im.width, im.height, (rp[0], rp[1]), esc))


# imagem sobre papel + fita (padrao.md §12, 04/12): o papel não pode cobrir o fólio (mestre) nem passar da página
Y_PAPEL_MAX = 270.0 - D.MARGEM_PAPEL[3]
Y_PAPEL_MIN = 12.0 + D.MARGEM_PAPEL[1]


def imagem_papel(pg, area, arq, rotulo):
    im = Image.open(arq)
    r = L.encaixe(im.width, im.height, area, "centro")
    PAPEIS.sob(pg, r, X)
    imagem(pg, r, arq, "centro", rotulo)


def secao_imagens(titulo, arquivos, rotulo):
    """Prancha: título S1 + 1ª imagem abaixo; as demais uma por página. Cada imagem sobre papel + fita (desdobra)."""
    pg = nova(tipo="imagem", nota=f"Prancha {titulo}")
    y = titulo_s1(pg, titulo)
    x0, x1 = L.mancha(pg["n"])
    imagem_papel(pg, [x0 + 6, y + 14, x1 - 6, Y_PAPEL_MAX], arquivos[0], rotulo)
    for a in arquivos[1:]:
        p = nova(tipo="imagem", nota=f"{titulo} (cont.)")
        x0, x1 = L.mancha(p["n"])
        imagem_papel(p, [x0 + 6, Y_PAPEL_MIN, x1 - 6, Y_PAPEL_MAX], a, rotulo)


def pendente(titulo, msg):
    pg = nova(nota=f"PENDENTE {titulo}")
    y = titulo_s1(pg, titulo)
    x0, x1 = L.mancha(pg["n"])
    direcional(pg, [x0, y, x1, y + 40], msg)


# ---------------------------------------------------------------- equipe (modelo p.224, sem fundo)
def equipe(titulo_linhas, itens):
    pg = nova(sem_fundo=True, nota="Equipe")
    dx = 0 if pg["n"] % 2 == 0 else 9.9
    texto(pg, [12.2 + dx, 87.7, 180.8 + dx, 149.7], [L.P("Titulo-Divisao", t) for t in titulo_linhas])
    paras = []
    for funcao, nomes in itens:
        paras.append(L.P("Equipe-Funcao", funcao))
        paras += [L.P("Equipe-Nome", n) for n in nomes]
    lin = texto(pg, [33.7 + dx, 145.8, 160.2 + dx, L.PE], paras)
    REL.append({"pagina": pg["n"], "equipe_ultima_linha_mm": round(lin[-1]["base"], 1)})


# ---------------------------------------------------------------- materiais (vínculos novos)
def roteiro_png():
    """PDF do roteiro decupado → uma imagem por página, recortada na mancha de texto do PDF (margens brancas fora)."""
    d = pymupdf.open(DL / "roteiro_decupado_doc.pdf")
    clip = pymupdf.Rect(66, 66, 532, 775)
    out = []
    for i, p in enumerate(d):
        pm = p.get_pixmap(dpi=400, clip=clip, colorspace=pymupdf.csGRAY)
        im = Image.frombytes("L", (pm.width, pm.height), pm.samples)
        out.append(link_png(f"roteiro_decupado_{i + 1:02d}.png", im))
    return out


def analise_png():
    """Scans da análise (CamScanner). Recorte inferior de 5,5% para tirar a marca 'Digitalizada com CamScanner'
    (só o quadro; a imagem não é editada)."""
    out = []
    for nome in ["analise_0_capa", "analise_1", "analise_2", "analise_3", "analise_4", "analise_5"]:
        im = Image.open(DL / f"{nome}.jpg")
        im = im.crop((0, 0, im.width, int(im.height * 0.945)))
        out.append(link_png(f"{nome}.jpg", im.convert("RGB")))
    return out


def storyboard_pecas():
    """Planilha 'Storyboard' (aba Full Shotlist = págs. 1–3 do PDF exportado; a aba 'Loungers' é de outro projeto).
    Tira só as marcas de nota '[n]' da exportação. Corta entre linhas da tabela (nunca no meio de uma linha)."""
    d = pymupdf.open(DL / "storyboard_planilha.pdf")
    x_a, x_b = 49.5, 507.0
    pecas = []
    for pi in range(3):
        p = d[pi]
        for k in range(1, 80):
            for q in p.search_for(f"[{k}]"):
                p.add_redact_annot(q)
        p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                           text=pymupdf.PDF_REDACT_TEXT_REMOVE)
        imgs = [(i["bbox"][1], i["bbox"][3]) for i in p.get_image_info()]
        solidos = []
        for b in p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                solidos.append((ln["bbox"][1], ln["bbox"][3]))
        for dr in p.get_drawings():
            if dr.get("fill") and dr["rect"].height > 3 and min(dr["fill"]) < 0.99:   # faixas coloridas (branco = célula mesclada)
                solidos.append((dr["rect"].y0, dr["rect"].y1))
        tudo = sorted(imgs + solidos)
        topo, pe = tudo[0][0], max(b for _, b in tudo)
        # cortes entre linhas da tabela: bordas das imagens (uma imagem por linha) e vãos, sem atravessar texto/faixa
        cand = sorted({y for a, b in imgs for y in (a, b)} | {a - 0.5 for a, _ in solidos})
        cortes = [y for y in cand if topo < y < pe and not any(a < y < b for a, b in tudo if (a, b) not in imgs)
                  and not any(a + 0.5 < y < b - 0.5 for a, b in imgs)]
        ys = [topo] + cortes + [pe]
        blocos = [[a, b] for a, b in zip(ys, ys[1:]) if b - a > 0.5]
        pecas.append((p, blocos))
    return pecas, (x_a, x_b)


def storyboard(titulo):
    pecas, (xa, xb) = storyboard_pecas()
    larg_mm = (xb - xa) / MM
    LARG = L.PE - L.TOPO                                    # 253,1 mm: a altura da mancha vira a largura da tabela
    s = min(LARG / larg_mm, 1.6)
    corpo = 5.5 * s
    REL.append({"storyboard_corpo_pt": round(corpo, 1), "escala": round(s, 3)})
    if corpo < 8:
        AVISOS.append(f"Storyboard: {corpo:.1f} pt deitado (abaixo de 8)")
    k_img = 0
    pg = None
    usado = 0.0
    for p, blocos in pecas:
        # junta blocos em fatias que cabem na altura disponível da página
        i = 0
        while i < len(blocos):
            if pg is None:
                pg = nova(tipo="tabela", nota=f"Tabela deitada {titulo}")
                X0 = L.mancha(pg["n"])[0]
                primeira = k_img == 0
                if primeira:     # faixa do título: 40 mm, base junto da tabela (ajuste 3, como a p.175)
                    lin, _ = L.fluxo([L.P("Titulo-Fino-50", titulo)], [[0, 0, LARG, 40]], "base")
                    pg["itens"].append({"t": "texto90", "x": X0, "y": L.PE, "L": LARG, "V": 40, "linhas": lin[0]})
                    sx, sy = X.spread_pt(pg["n"], X0, L.PE)
                    sid = X.story([L.P("Titulo-Fino-50", titulo)])
                    pg["xml"].append(X.quadro_texto((0, 0, LARG * MM, 40 * MM), sid, vertical="BottomAlign",
                                                    transf=f"0 -1 1 0 {L.fx(sx)} {L.fx(sy)}"))
                inicio = X0 + (46 if primeira else 0)
                disp = (X0 + 170.1) - inicio
                usado = 0.0
            ini = blocos[i][0] - 1
            j = i
            while j + 1 < len(blocos) and (blocos[j + 1][1] + 1 - ini) / MM * s <= disp - usado:
                j += 1
            if (blocos[j][1] + 1 - ini) / MM * s > disp - usado and usado > 0:
                pg = None
                continue
            if (blocos[j][1] + 1 - ini) / MM * s > disp:
                AVISOS.append("Storyboard: uma linha da tabela passa da página")
            fim = blocos[j][1] + 1
            clip = pymupdf.Rect(xa, ini, xb, fim)
            pm = p.get_pixmap(dpi=int(300 * s), clip=clip)
            im = Image.frombytes("RGB", (pm.width, pm.height), pm.samples)
            k_img += 1
            arq = link_png(f"storyboard_{k_img:02d}.png", im)
            V = (fim - ini) / MM * s
            x = inicio + usado
            pg["itens"].append({"t": "img", "r": [x, L.PE - LARG, x + V, L.PE], "arq": arq, "rot": True})
            sx, sy = X.spread_pt(pg["n"], x, L.PE)
            esc = LARG * MM / im.width
            pg["xml"].append(X.quadro_imagem((0, 0, LARG * MM, V * MM), arq.name, im.width, im.height, (0, 0), esc,
                                             transf=f"0 -1 1 0 {L.fx(sx)} {L.fx(sy)}"))
            usado += V
            i = j + 1
            if disp - usado < 10:
                pg = None


# ================================================================= PRÉ-TEXTUAIS
p1 = nova(sem_fundo=True, mestre=None, nota="Capa do livro")
direcional(p1, [24.9, 120, 195.0, 160], "[CAPA DO LIVRO — falta o arquivo da capa]")

secao("Ficha catalográfica", [Ptx(p) for p in C["ficha"]])
secao("Formandos", [Ptx(p) for p in C["formandos"]])
equipe(["Equipe", "Técnica"], [[f + ":", [n]] for f, n in C["equipe_tecnica"]])
INDICE = ["CADERNO DE DIREÇÃO", "CADERNO DE ASSISTENTE DE DIREÇÃO", "CADERNO DE FOTOGRAFIA", "CADERNO DE PRODUÇÃO",
          "CADERNO DA ARTE", "SOM E TRILHA SONORA", "MONTAGEM E PÓS-PRODUÇÃO"]   # títulos do doc "Texto livro"
pg_ind = nova(nota="Índice")
y = titulo_s1(pg_ind, "Índice")
x0, x1 = L.mancha(pg_ind["n"])
texto(pg_ind, [x0, y, x1, L.PE], [L.P("Texto", t) for t in INDICE])
direcional(pg_ind, [x0, 200, x1, 225], "[Números de página entram na Etapa 3, com o livro montado]")

# ================================================================= CADERNO DE DIREÇÃO
assert len(PAGS) % 2 == 1, "a capa do caderno precisa cair em página par (E), como a 142 dela"
capa = nova(sem_fundo=True, nota="Capa do caderno")
CAPA_RED = L.estilo_local("Titulo-Capa", 108, 75)   # 04/12 Rayana: reduzir o corpo só nesta capa ("de Direção" não cabe a 129)
texto(capa, [18.0, 198.0, 166.6, 263.0], [L.P(CAPA_RED, "Caderno"), L.P(CAPA_RED, "de Direção")])
direcional(capa, [15.0, 60.0, 185.1, 100.0], "[IMAGEM DE CAPA DO CADERNO — falta; no modelo dela a imagem sangra até a página seguinte]")
cred = nova(sem_fundo=True, nota="Crédito")
c1, c2 = C["credito"].split(" e ", 1)                      # "por Dante Simioni" / "e Sofia Hellmeister" (como "por Maria Pastore / e Rosa Albergaria")
texto(cred, [110.0, 238.8, 179.0, 262.8], [L.P("Titulo-Capa-Credito", c1), L.P("Titulo-Capa-Credito", "e " + c2)])

secao("Apresentação", [Ptx(p) for p in C["apresentacao"]])
secao("Justificativa", [Ptx(p) for p in C["justificativa"]])
secao("Objetivos", [Ptx(p) for p in C["objetivos"]])
secao("Público-alvo", [Ptx(p) for p in C["publico_alvo"]])
secao("Características", [Ptx(p) for p in C["caracteristicas"]])
secao("Logline", [Ptx(p) for p in C["logline"]])
secao("Storyline", [Ptx(p) for p in C["storyline"]])
secao("Sinopse", [Ptx(p) for p in C["sinopse"]])
secao("Argumento", [Ptx(p) for p in C["argumento"]])
pendente("Roteiro dramático", "[ROTEIRO DRAMÁTICO — falta o PDF. No doc: 'olhar no docs nao consegui por aqui ta em pdf'. "
                              "O único PDF de roteiro na pasta é o decupado (V4), que entra na seção seguinte]")
secao_imagens("Roteiro decupado", roteiro_png(), "roteiro decupado")
# Perfil: como no TdS (pp. 38–48), cada personagem abre página nova; o 1º vem logo abaixo do título da seção
grupos = []
for p in C["perfil"]:
    if p["personagem"] or not grupos:
        grupos.append([])
    grupos[-1].append(L.P("Subtitulo", runs=p["runs"]) if p["personagem"] else Ptx(p))
secao_s1("Perfil de personagens", grupos[0], "Perfil " + "".join(t for t, _ in grupos[0][0]["runs"])[:12])
for g in grupos[1:]:
    pg = nova(nota="Perfil " + "".join(t for t, _ in g[0]["runs"])[:20])
    x0, x1 = L.mancha(pg["n"])
    corrido(pg, [x0, L.TOPO, x1, L.PE], g, "Perfil")
secao_imagens("Análise de roteiro", analise_png(), "scan da análise")
secao("Conceito de direção", [Ptx(p) for p in C["conceito"]])
pendente("Moodboard da direção", "[MOODBOARD — está só no Canva (link no doc). Preciso do arquivo exportado (PNG/PDF)]")
graf = LINKS / "grafico_emocional.jpg"
Image.open(DL / "grafico_emocional.jpg").save(graf, dpi=(72, 72), quality=95)
secao_imagens("Gráfico emocional", [graf], "gráfico emocional")
storyboard("Storyboard")
equipe(["Equipe", "de Direção"], C["equipe_direcao"])

# ================================================================= saída
if (len(PAGS) - capa["n"] + 1) % 2:      # padrao.md §12 "páginas novas sempre em pares": fecha com página só com fundo
    nova(nota="Página em branco (paridade)")
cad = [p for p in PAGS if p["n"] >= capa["n"]]
destino_pdf = RAIZ / "saida/Melchior_Direcao_previa.pdf"
destino_idml = RAIZ / "saida/Melchior_Direcao.idml"
L.previa(PAGS, destino_pdf, AVISOS)
X.gravar(PAGS, destino_idml, {"Texto": {"FontStyle": "Regular", "PointSize": "14", "Leading": "16.33"}})
rel = {"paginas": [{"n": p["n"], "nota": p["nota"], "fundo_da_pagina_dela": p.get("dela") or p["doadora"], "mestre": p["mestre"]} for p in PAGS],
       "medidas": REL, "avisos": AVISOS, "total": len(PAGS), "caderno_direcao": [cad[0]["n"], cad[-1]["n"]]}
(RAIZ / "cadernos/direcao/relatorio.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{len(PAGS)} páginas; Direção {cad[0]['n']}–{cad[-1]['n']} ({len(cad)} pp.)")
for p in PAGS:
    print(p["n"], p["nota"], p.get("dela"), p["mestre"])
for a in AVISOS:
    print("AVISO:", a)

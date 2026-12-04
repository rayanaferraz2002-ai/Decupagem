"""Etapa 2 — Caderno de Assistente de Direção, no sistema aprovado (docs/padrao.md).

Reaproveita as funções de página do direcao.py (mesmo motor, mesmos modelos) e continua a numeração do livro
depois da Direção. Texto = cadernos/assistencia/conteudo.json (Conceito, do doc da Direção).
Tabelas = "print" das 5 planilhas originais (modelo Tabela, padrao.md §7): xlsx → PDF (LibreOffice, ajustado
a 1 página de largura) → recorte entre linhas da tabela. Regra do ajuste 3: mínimo 8 pt; se não chega em pé, gira 90°.

Saídas: saida/Melchior_Assistencia_previa.pdf, saida/Melchior_Assistencia.idml,
        indesign/assistencia/Links/ (fora do git), cadernos/assistencia/relatorio.json.
Uso: python3 indesign/aprovado/assistencia.py   (antes: extrair_assistencia.py e as planilhas em materiais/assistencia/dl)
"""
import json
import pathlib
import subprocess

import openpyxl
import pymupdf
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
_src = (AQUI / "direcao.py").read_text(encoding="utf-8")
ns = {"__file__": str(AQUI / "direcao.py"), "__name__": "motor"}
exec(compile(_src[:_src.index("# ================================================================= PRÉ-TEXTUAIS")],
             str(AQUI / "direcao.py"), "exec"), ns)
L = ns["L"]
MM = L.MM
RAIZ = L.RAIZ
DL = RAIZ / "materiais/assistencia/dl"
LINKS = RAIZ / "indesign/assistencia/Links"
LINKS.mkdir(parents=True, exist_ok=True)
ns["LINKS"] = LINKS
ns["X"] = X = L.Idml("file:C:/Users/rodri/Desktop/RENAN/Pasta%20Melchior_Caderno_de_Assistencia/Links/")
C = json.loads((RAIZ / "cadernos/assistencia/conteudo.json").read_text(encoding="utf-8"))
AVISOS, REL, PAGS = ns["AVISOS"], ns["REL"], ns["PAGS"]
nova, texto, direcional, secao, link_png = ns["nova"], ns["texto"], ns["direcional"], ns["secao"], ns["link_png"]
linhas_titulo, Ptx = ns["linhas_titulo"], ns["Ptx"]

# numeração continua depois da Direção
ANTES = json.loads((RAIZ / "cadernos/direcao/relatorio.json").read_text(encoding="utf-8"))["total"]
PAGS.extend({"n": k + 1, "fantasma": True} for k in range(ANTES))
MIN_PT = 8.0


# ---------------------------------------------------------------- planilhas → PDF (1 página de largura)
def planilha_pdf(nome):
    fit = DL / "fit"
    pdf = DL / "pdf"
    fit.mkdir(exist_ok=True)
    pdf.mkdir(exist_ok=True)
    wb = openpyxl.load_workbook(DL / f"{nome}.xlsx")
    for ws in wb:
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.print_area = ws.dimensions
    wb.save(fit / f"{nome}.xlsx")
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(pdf), str(fit / f"{nome}.xlsx")],
                   check=True, capture_output=True, timeout=300)
    return pymupdf.open(pdf / f"{nome}.pdf")


def pecas_tabela(doc, paginas=None):
    """Por página do PDF: blocos [y0, y1] cortados entre linhas da tabela (nunca no meio de texto),
    a faixa x do conteúdo e o menor corpo de texto (pt)."""
    pecas, xs, corpos = [], [], []
    for p in doc if paginas is None else [doc[i] for i in paginas]:
        solidos = []
        for b in p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                if "".join(s["text"] for s in ln["spans"]).strip():
                    solidos.append((ln["bbox"][1], ln["bbox"][3]))
                    xs += [ln["bbox"][0], ln["bbox"][2]]
                    corpos += [s["size"] for s in ln["spans"] if s["text"].strip()]
        linhas_h = set()
        for dr in p.get_drawings():
            r = dr["rect"]
            xs += [r.x0, r.x1]
            if dr.get("fill") and 3 < r.height < 20 and min(dr["fill"]) < 0.99:   # faixa de cabeçalho; célula alta colorida não impede corte
                solidos.append((r.y0, r.y1))
            for it in dr["items"]:
                if it[0] == "l" and abs(it[1].y - it[2].y) < 0.5 and abs(it[1].x - it[2].x) > 20:
                    linhas_h.add(it[1].y)
                elif it[0] == "re" and it[1].height < 1.5 and it[1].width > 20:
                    linhas_h.add(it[1].y0)
        if not solidos:
            continue
        topo = min([a for a, _ in solidos] + [y for y in linhas_h if y < min(a for a, _ in solidos)] or [0])
        pe = max([b for _, b in solidos] + list(linhas_h))
        ss = sorted(solidos)
        vaos = [(ss[k][1] + ss[k + 1][0]) / 2 for k in range(len(ss) - 1) if ss[k + 1][0] > max(b for _, b in ss[:k + 1])]
        cand = sorted(set(linhas_h) | set(vaos))      # bordas da tabela e vãos entre linhas de texto
        cortes = [y for y in cand if topo < y < pe and not any(a < y < b for a, b in solidos)]
        ys = [topo] + cortes + [pe]
        pecas.append((p, [[a, b] for a, b in zip(ys, ys[1:]) if b - a > 0.5]))
    return pecas, (min(xs) - 0.5, max(xs) + 0.5), min(corpos)


def _render(p, clip, s, nome):
    pm = p.get_pixmap(dpi=int(300 * s) + 1, clip=clip)
    im = Image.frombytes("RGB", (pm.width, pm.height), pm.samples)
    return link_png(nome, im), im


def faixas_colunas(pecas, xa, xb, larg_pt, titulo):
    """Corta a largura [xa, xb] em blocos de até larg_pt, sempre entre colunas (bordas verticais da tabela ou vãos
    entre textos), nunca atravessando um texto."""
    vert, spans = set(), []
    for p, _ in pecas:
        for b in p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                for sp in ln["spans"]:
                    if sp["text"].strip():
                        spans.append((sp["bbox"][0], sp["bbox"][2]))
        for dr in p.get_drawings():
            for it in dr["items"]:
                if it[0] == "l" and abs(it[1].x - it[2].x) < 0.5 and abs(it[1].y - it[2].y) > 5:
                    vert.add(round(it[1].x, 1))
                elif it[0] == "re" and it[1].width < 1.5 and it[1].height > 5:
                    vert.add(round(it[1].x0, 1))
    ss = sorted(spans)
    vaos = [(ss[k][1] + ss[k + 1][0]) / 2 for k in range(len(ss) - 1) if ss[k + 1][0] > max(b for _, b in ss[:k + 1]) + 1]
    cortes = sorted(x for x in vert | set(vaos) if xa < x < xb and not any(a + 0.2 < x < b - 0.2 for a, b in spans))
    faixas, cur = [], xa
    while cur < xb - 0.5:
        if xb - cur <= larg_pt:
            faixas.append((cur, xb))
            break
        ok = [x for x in cortes if cur + 5 < x <= cur + larg_pt]
        nx = ok[-1] if ok else cur + larg_pt
        if not ok:
            AVISOS.append(f"{titulo}: bloco de colunas cortado sem borda (coluna mais larga que a página)")
        faixas.append((cur, nx))
        cur = nx
    return faixas


def tabela(titulo, doc, chave, paginas=None, folha_por_pagina=False):
    pecas, (xa, xb), corpo0 = pecas_tabela(doc, paginas)
    larg_mm = (xb - xa) / MM
    em_pe = 170.1 / larg_mm * corpo0 >= MIN_PT
    if em_pe:
        return tabela_em_pe(titulo, pecas, xa, xb, corpo0, chave)
    LARG = L.PE - L.TOPO
    s = LARG / larg_mm
    faixas = [(xa, xb)]
    if corpo0 * s < MIN_PT:
        # 04/12 Rayana: "deixe as planilhas como as originais, não mude nada; pode ser 8 pt" → a planilha sai em 8 pt
        # e, como na impressão de planilha larga, continua em blocos de colunas (cortes entre colunas): desce pelas
        # linhas e depois passa ao bloco seguinte, cada bloco começando em página nova.
        s = MIN_PT / corpo0
        faixas = faixas_colunas(pecas, xa, xb, LARG * MM / s, titulo)
    REL.append({"tabela": titulo, "corpo_pt": round(corpo0 * s, 1), "giro": True, "blocos_de_colunas": len(faixas)})
    k_img, pg, usado, disp, inicio = 0, None, 0.0, 0.0, 0.0
    for fi, (xa, xb), p, blocos in [(fi, fx, p, b) for fi, fx in enumerate(faixas) for p, b in pecas]:
        if (folha_por_pagina and usado > 0) or (fi > 0 and p is pecas[0][0]):   # nova folha / novo bloco de colunas
            pg = None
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
            ini = blocos[i][0] - 0.5
            j = i
            while j + 1 < len(blocos) and (blocos[j + 1][1] + 0.5 - ini) / MM * s <= disp - usado:
                j += 1
            if (blocos[j][1] + 0.5 - ini) / MM * s > disp - usado and usado > 0:
                pg = None
                continue
            if (blocos[j][1] + 0.5 - ini) / MM * s > disp:
                AVISOS.append(f"{titulo}: uma linha da tabela passa da página")
            fim = blocos[j][1] + 0.5
            k_img += 1
            arq, im = _render(p, pymupdf.Rect(xa, ini, xb, fim), s, f"{chave}_{k_img:02d}.png")
            V = (fim - ini) / MM * s
            x = inicio + usado
            Lc = (xb - xa) / MM * s                   # comprimento do bloco ao longo da altura da página
            pg["itens"].append({"t": "img", "r": [x, L.PE - Lc, x + V, L.PE], "arq": arq, "rot": True})
            sx, sy = X.spread_pt(pg["n"], x, L.PE)
            pg["xml"].append(X.quadro_imagem((0, 0, Lc * MM, V * MM), arq.name, im.width, im.height, (0, 0),
                                             Lc * MM / im.width, transf=f"0 -1 1 0 {L.fx(sx)} {L.fx(sy)}"))
            usado += V
            i = j + 1
            if disp - usado < 10:
                pg = None


def tabela_em_pe(titulo, pecas, xa, xb, corpo0, chave):
    """Modelo Tabela em pé: título + print na largura da mancha (170,1 mm). Cabe numa página → bloco centrado na
    altura com 20 mm entre a base do título e a tabela (padrao.md §9: base 106–136, tabela 15–25 mm abaixo).
    Não cabe → título no alto (base 64,7) e tabela a partir de 73,5; continua em páginas com a tabela na mancha."""
    s = 170.1 / ((xb - xa) / MM)
    REL.append({"tabela": titulo, "corpo_pt": round(corpo0 * s, 1), "giro": False})
    blocos = [(p, a, b) for p, bl in pecas for a, b in bl]
    alt_total = sum(b - a for _, a, b in blocos) / MM * s
    est, lns = linhas_titulo(titulo, 170.1)
    h_tit = 65 * 0.597 / MM + (len(lns) - 1) * 49 / MM
    k_img = 0
    if h_tit + 20 + alt_total <= L.PE - L.TOPO:
        pg = nova(tipo="tabela", nota=f"Tabela {titulo}")
        x0, x1 = L.mancha(pg["n"])
        y_base = (L.TOPO + L.PE) / 2 - (h_tit + 20 + alt_total) / 2 + h_tit
        texto(pg, [x0, y_base - 60, x1, y_base], [L.P(est, t) for t in lns], vertical="base")
        y = y_base + 20
        limite = L.PE
    else:
        pg = nova(tipo="tabela", nota=f"Tabela {titulo}")
        x0, x1 = L.mancha(pg["n"])
        texto(pg, [x0, 8.0, x1, L.BASE_TITULO], [L.P(est, t) for t in lns], vertical="base")
        y, limite = 73.5, L.PE
    i = 0
    while i < len(blocos):
        p, ini, _ = blocos[i]
        j = i
        while (j + 1 < len(blocos) and blocos[j + 1][0] is p
               and (blocos[j + 1][2] - ini) / MM * s <= limite - y):
            j += 1
        fim = blocos[j][2]
        h = (fim - ini) / MM * s
        if h > limite - y and y > L.TOPO + 0.1:
            pg = nova(tipo="tabela", nota=f"Tabela {titulo} (cont.)")
            x0, x1 = L.mancha(pg["n"])
            y = L.TOPO
            continue
        k_img += 1
        arq, im = _render(p, pymupdf.Rect(xa, ini, xb, fim), s, f"{chave}_{k_img:02d}.png")
        r = [x0, y, x1, y + h]
        pg["itens"].append({"t": "img", "r": r, "arq": arq})
        rp = X.caixa_pt(pg["n"], r)
        pg["xml"].append(X.quadro_imagem(rp, arq.name, im.width, im.height, (rp[0], rp[1]), (rp[2] - rp[0]) / im.width))
        y += h
        i = j + 1


# ================================================================= CADERNO DE ASSISTENTE DE DIREÇÃO
assert len(PAGS) % 2 == 1, "a capa do caderno precisa cair em página par (E)"
capa = nova(sem_fundo=True, nota="Capa do caderno")
LNS = ["Caderno", "de Assistente", "de Direção"]     # título do doc "Texto livro": CADERNO DE ASSISTENTE DE DIREÇÃO
corpo = min(129, int(148.6 / max(L.largura(t, "gm", 1) / MM for t in LNS)))   # §12: reduzir o corpo só nesta capa
lead = round(90 * corpo / 129)
EST_CAPA = L.estilo_local("Titulo-Capa", corpo, lead) if corpo < 129 else "Titulo-Capa"
REL.append({"capa_corpo": corpo, "capa_entrelinha": lead})
texto(capa, [18.0, 263.0 - 65 - 2 * lead / MM, 166.6, 263.0], [L.P(EST_CAPA, t) for t in LNS], vertical="base")
direcional(capa, [15.0, 40.0, 185.1, 80.0], "[IMAGEM DE CAPA DO CADERNO — falta; no modelo dela a imagem sangra até a página seguinte]")
cred = nova(sem_fundo=True, nota="Crédito")
direcional(cred, [110.0, 238.8, 179.0, 262.8], "[CRÉDITO — o doc não traz 'por …' para este caderno]")

secao("Conceito", [Ptx(p) for p in C["conceito"]])
od = planilha_pdf("ordem_do_dia")
tabela("Ordem do dia", od, "ordem_do_dia", folha_por_pagina=True)
tabela("Plano de filmagem", planilha_pdf("plano_filmagem"), "plano_filmagem")
tabela("Tabela de ambiente", planilha_pdf("tabela_ambiente"), "tabela_ambiente")
tabela("Tabela de personagens", planilha_pdf("tabela_personagens"), "tabela_personagens")
tabela("Tabela de filmagem", planilha_pdf("tabela_filmagem"), "tabela_filmagem")

# ================================================================= saída
reais = [p for p in PAGS if not p.get("fantasma")]
if len(reais) % 2:      # §12 "páginas novas sempre em pares"
    nova(nota="Página em branco (paridade)")
    reais = [p for p in PAGS if not p.get("fantasma")]
L.previa(reais, RAIZ / "saida/Melchior_Assistencia_previa.pdf", AVISOS)
X.gravar(reais, RAIZ / "saida/Melchior_Assistencia.idml", {"Texto": {"FontStyle": "Regular", "PointSize": "14", "Leading": "16.33"}})
rel = {"paginas": [{"n": p["n"], "nota": p["nota"], "fundo_da_pagina_dela": p.get("dela") or p["doadora"], "mestre": p["mestre"]} for p in reais],
       "medidas": REL, "avisos": AVISOS, "caderno": [reais[0]["n"], reais[-1]["n"]], "total_livro": reais[-1]["n"]}
(RAIZ / "cadernos/assistencia/relatorio.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Assistência {reais[0]['n']}–{reais[-1]['n']} ({len(reais)} pp.)")
for p in reais:
    print(p["n"], p["nota"], p["doadora"])
for a in AVISOS:
    print("AVISO:", a)

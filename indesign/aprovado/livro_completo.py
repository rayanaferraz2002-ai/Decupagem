"""Etapa 3 (prévia) — junta os cadernos num PDF só, na ordem do índice, e confere numeração e múltiplo de 4.

Direção (+ pré-textuais) · Assistência · Fotografia · Produção · ARTE (PDF aprovado dela, inteiro; só o fólio muda) ·
página de paridade · Som · Montagem · páginas finais em branco até múltiplo de 4.
Saída: saida/Melchior_Livro_previa.pdf (fora do git: contém a agenda da Produção) e cadernos/livro.json.
Uso: python3 indesign/aprovado/livro_completo.py   (depois de rodar os scripts dos cadernos)
"""
import json
import pathlib
import sys

import pymupdf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import livro as L  # noqa: E402
import desdobra as D  # noqa: E402

RAIZ = L.RAIZ
MM = L.MM
rel = lambda c: json.loads((RAIZ / f"cadernos/{c}/relatorio.json").read_text(encoding="utf-8"))
out = pymupdf.open()
mapa = []


def junta(arq, nome):
    d = pymupdf.open(RAIZ / "saida" / arq)
    ini = len(out) + 1
    out.insert_pdf(d)
    mapa.append({"caderno": nome, "paginas": [ini, len(out)]})


def pagina_fundo(n, nota):
    """Página só com mestre A-Claro (papel.jpg), como as páginas de paridade dos cadernos."""
    p = out.new_page(width=L.W, height=L.H)
    p.insert_image(p.rect, stream=D.fundo_png({"n": n, "mestre": "A-Claro"}))
    L.folio(p, n)
    mapa.append({"caderno": nota, "paginas": [n, n]})


junta("Melchior_Direcao_previa.pdf", "Pré-textuais + Direção")
junta("Melchior_Assistencia_previa.pdf", "Assistência de Direção")
junta("Melchior_Fotografia_previa.pdf", "Fotografia")
junta("Melchior_Producao_previa.pdf", "Produção")
# ARTE: o PDF aprovado dela, inteiro; o fólio dela (142…224) é trocado pelo número no livro
arte = rel("arte")
assert len(out) + 1 == arte["caderno"][0], (len(out), arte)
dela = pymupdf.open(L.APROV_PDF)
ini = len(out) + 1
out.insert_pdf(dela)
for k in range(len(dela)):
    p = out[ini - 1 + k]
    n_dela, n = 142 + k, ini + k
    achou = [r for r in p.search_for(str(n_dela)) if r.y0 > 275 * MM]
    for r in achou:
        p.add_redact_annot(r)
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    if achou:
        L.folio(p, n)
mapa.append({"caderno": "Arte (PDF aprovado dela)", "paginas": [ini, len(out)]})
pagina_fundo(len(out) + 1, "Página em branco (paridade antes do Som)")
junta("Melchior_Som_previa.pdf", "Som")
junta("Melchior_Montagem_previa.pdf", "Montagem")
fim = []
while len(out) % 4:
    out.new_page(width=L.W, height=L.H)
    fim.append(len(out))
if fim:
    mapa.append({"caderno": "Páginas finais em branco (múltiplo de 4)", "paginas": [fim[0], fim[-1]]})
# conferência: a sequência de cada caderno bate com a numeração dos relatórios
for c, nome in [("assistencia", "Assistência de Direção"), ("fotografia", "Fotografia"), ("producao", "Produção"),
                ("som", "Som"), ("montagem", "Montagem")]:
    m = next(x for x in mapa if x["caderno"] == nome)
    assert m["paginas"] == rel(c)["caderno"], (nome, m, rel(c)["caderno"])
out.save(RAIZ / "saida/Melchior_Livro_previa.pdf", garbage=3, deflate=True)
info = {"total": len(out), "multiplo_de_4": len(out) % 4 == 0, "cadernos": mapa}
(RAIZ / "cadernos/livro.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(info, ensure_ascii=False, indent=1))

#!/usr/bin/env python3
"""Verifica um caderno e escreve cadernos/<caderno>/relatorio.md.
Uso: python3 verificar.py arte
"""
import datetime
import json
import pathlib
import subprocess
import sys

import yaml
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent
CAD = sys.argv[1] if len(sys.argv) > 1 else "arte"
M = yaml.safe_load((RAIZ / "templates/modelos.yaml").read_text(encoding="utf-8"))
PLANO = yaml.safe_load((RAIZ / f"cadernos/{CAD}/plano.yaml").read_text(encoding="utf-8"))
PAGS = json.loads((RAIZ / f"indesign/{CAD}/dados/{CAD}.json").read_text(encoding="utf-8"))
W, H, S = M["pagina"]["largura"], M["pagina"]["altura"], M["pagina"]["sangria"]
ADOBE = {"Gladly Mailed"}  # ativadas pelo Adobe Fonts, sem arquivo local

res = []  # (ok, item, detalhe)
def checa(ok, item, det=""):
    res.append(("OK" if ok else ("AVISO" if ok is None else "FALHA"), item, det))

# 1. plano → modelos
desconhecidos = [p["modelo"] for p in PLANO["paginas"] if p["modelo"] not in M["modelos"]]
checa(not desconhecidos, "Todos os modelos do plano existem em modelos.yaml", ", ".join(desconhecidos))

# 2. pares de páginas começam em página esquerda
erros = [p["numero"] for p in PAGS if M["modelos"][p["modelo"]].get("paginas") == 2
         and any(e.get("spread") for e in p["elementos"]) and p["lado"] != "esquerda"]
checa(not erros, "Pares de páginas abrem em página esquerda (par)", str(erros))

# 3. estilos e cores referenciados existem
estilos = set(M["estilos"])
usados = {st for p in PAGS for e in p["elementos"] for _, st in e.get("paragrafos", [])}
checa(usados <= estilos, "Estilos usados existem", ", ".join(sorted(usados - estilos)))
cores = set(M["cores"]) | {"Paper", "Black"}
cores_usadas = {e["cor"] for e in M["estilos"].values()} | {v for v in M["paginas_mestre"].values() if v}
checa(cores_usadas <= cores, "Cores usadas existem", ", ".join(sorted(cores_usadas - cores)))

# 4. elementos dentro da página + sangria (pares: dentro do spread)
fora = []
for p in PAGS:
    for e in p["elementos"]:
        x0, y0, x1, y1 = e["box"]
        if e.get("d") == "papel com fita":   # PNG transparente maior que a página: só a mancha de papel aparece
            continue
        larg = 2 * W if e.get("spread") else W
        if x0 < -S - .01 or y0 < -S - .01 or x1 > larg + S + .01 or y1 > H + S + .01:
            fora.append(f"p{p['numero']} {e['tipo']}")
checa(not fora, f"Elementos dentro do corte + sangria ({S} mm)", ", ".join(fora))

# 5. fontes: arquivo local (OFL) ou Adobe Fonts
fontes = sorted({e["fonte"] for e in M["estilos"].values()})
locais = {f.name for f in (RAIZ / "fontes").glob("*.ttf")}
for f in fontes:
    chave = f.replace(" ", "")
    if f in ADOBE:
        checa(None, f"Fonte {f}", "Adobe Fonts: ativar no Creative Cloud; não vai no pacote; prévia usa substituta")
    else:
        checa(any(n.startswith(chave) for n in locais), f"Fonte {f}", "arquivo em fontes/")

# 6. texturas: ppi efetivo na página + sangria
for mestre, arq in M.get("texturas_mestre", {}).items():
    im = Image.open(RAIZ / f"indesign/{CAD}/links/{arq}")
    ppi = min(im.size[0] / ((W + S) / 25.4), im.size[1] / ((H + 2 * S) / 25.4))
    checa(ppi >= M["saida"]["imagem_ppi_min"] or None, f"Textura {arq} ({mestre})",
          f"{im.size[0]}×{im.size[1]} px → {ppi:.0f} ppi efetivos (mín. {M['saida']['imagem_ppi_min']})")

# 7. prévia: nº de páginas e tamanho
prev = RAIZ / f"saida/{CAD}_rascunho.pdf"
info = subprocess.run(["pdfinfo", str(prev)], capture_output=True, text=True).stdout
n = int(next(l.split()[-1] for l in info.splitlines() if l.startswith("Pages:")))
checa(n == len(PAGS), "Prévia tem todas as páginas", f"{n} de {len(PAGS)}")

# 8. pendências abertas
pend = [l[6:].strip() for l in (RAIZ / "docs/pendencias.md").read_text(encoding="utf-8").splitlines() if l.startswith("- [ ]")]

falhas = sum(r[0] == "FALHA" for r in res)
avisos = sum(r[0] == "AVISO" for r in res)
linhas = [f"# Relatório — Caderno de {CAD.title()}", "",
          f"Gerado em {datetime.date.today():%d/%m/%Y} por `verificar.py`. Estado: **rascunho**.", "",
          f"- Páginas: {len(PAGS)} ({PAGS[0]['numero']}–{PAGS[-1]['numero']})",
          f"- Resultado: {len(res) - falhas - avisos} OK · {avisos} avisos · {falhas} falhas", "",
          "| | Verificação | Detalhe |", "|---|---|---|"]
linhas += [f"| {s} | {i} | {d} |" for s, i, d in res]
linhas += ["", "## Ainda não verificável aqui",
           "- PDF/X-4 final (sai do InDesign com `exportar-pdfx4.jsx`; conferir no Acrobat > Preflight).",
           "- Texto dos originais: nenhum texto original recebido ainda.", "",
           "## Pendências abertas (docs/pendencias.md)"] + [f"- {p}" for p in pend]
(RAIZ / f"cadernos/{CAD}/relatorio.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
print(f"{len(res)} verificações: {falhas} falhas, {avisos} avisos → cadernos/{CAD}/relatorio.md")
sys.exit(1 if falhas else 0)

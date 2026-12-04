"""Etapa 2 — Caderno de Produção (ESQUELETO), no sistema aprovado (docs/padrao.md).

Sem material: a pasta "caderno de produção" do Drive só tem as subpastas vazias "conceito de prod" e
"cronograma", e o doc da Direção só traz os títulos. Seções na ordem do doc ("Conceito de prod, agenda da
equipe, cronograma, orçamento, equipe de prod"), com os nomes por extenso como no Todos os Sons (pp. 138–152);
cada uma é uma página com título + nota (Direcional, não imprime) até chegar o conteúdo.
Uso: python3 indesign/aprovado/producao.py
"""
import json
import pathlib

import docx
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
DL = RAIZ / "materiais/producao/dl"
LINKS = RAIZ / "indesign/producao/Links"
LINKS.mkdir(parents=True, exist_ok=True)
ns["LINKS"] = LINKS
ns["X"] = X = L.Idml("file:C:/Users/rodri/Desktop/RENAN/Pasta%20Melchior_Caderno_de_Producao/Links/")
AVISOS, REL, PAGS = ns["AVISOS"], ns["REL"], ns["PAGS"]
nova, texto, direcional, secao, link_png = ns["nova"], ns["texto"], ns["direcional"], ns["secao"], ns["link_png"]
secao_imagens, pendente, Ptx = ns["secao_imagens"], ns["pendente"], ns["Ptx"]

ANTES = json.loads((RAIZ / "cadernos/fotografia/relatorio.json").read_text(encoding="utf-8"))["total_livro"]
PAGS.extend({"n": k + 1, "fantasma": True} for k in range(ANTES))



# ================================================================= CADERNO DE PRODUÇÃO
assert len(PAGS) % 2 == 1, "a capa do caderno precisa cair em página par (E)"
capa = nova(sem_fundo=True, nota="Capa do caderno")
LNS = ["Caderno", "de Produção"]
corpo = min(129, int(148.6 / max(L.largura(t, "gm", 1) / MM for t in LNS)))   # §12: reduzir o corpo só nesta capa
lead = round(90 * corpo / 129)
EST_CAPA = L.estilo_local("Titulo-Capa", corpo, lead) if corpo < 129 else "Titulo-Capa"
REL.append({"capa_corpo": corpo, "capa_entrelinha": lead})
texto(capa, [18.0, 198.0, 166.6, 263.0], [L.P(EST_CAPA, t) for t in LNS], vertical="base")
direcional(capa, [15.0, 60.0, 185.1, 100.0], "[IMAGEM DE CAPA DO CADERNO — falta; no modelo dela a imagem sangra até a página seguinte]")
cred = nova(sem_fundo=True, nota="Crédito")
direcional(cred, [110.0, 238.8, 179.0, 262.8], "[CRÉDITO — falta o 'por …' (direção de produção)]")

FALTA = [
    ("Conceito de produção", "[CONCEITO DE PRODUÇÃO — falta o texto (pasta 'conceito de prod' vazia). Entra no modelo S1/S2]"),
    ("Agenda da equipe", "[AGENDA DA EQUIPE — falta a planilha (no TdS: função, nome, matrícula, telefone, contato). Entra no modelo Tabela]"),
    ("Cronograma", "[CRONOGRAMA — falta o arquivo (pasta 'cronograma' vazia). Entra no modelo Tabela]"),
    ("Orçamento", "[ORÇAMENTO — falta a planilha. Entra no modelo Tabela]"),
    ("Equipe de produção", "[EQUIPE DE PRODUÇÃO — faltam funções e nomes (modelo Equipe, sem fundo)]"),
]
for t, msg in FALTA:
    pendente(t, msg)

# ================================================================= saída
reais = [p for p in PAGS if not p.get("fantasma")]
if len(reais) % 2:      # §12 "páginas novas sempre em pares"
    nova(nota="Página em branco (paridade)")
    reais = [p for p in PAGS if not p.get("fantasma")]
L.previa(reais, RAIZ / "saida/Melchior_Producao_previa.pdf", AVISOS)
X.gravar(reais, RAIZ / "saida/Melchior_Producao.idml", {"Texto": {"FontStyle": "Regular", "PointSize": "14", "Leading": "16.33"}})
(RAIZ / "cadernos/producao").mkdir(parents=True, exist_ok=True)
rel = {"paginas": [{"n": p["n"], "nota": p["nota"], "fundo_da_pagina_dela": p["doadora"]} for p in reais],
       "medidas": REL, "avisos": AVISOS, "caderno": [reais[0]["n"], reais[-1]["n"]], "total_livro": reais[-1]["n"],
       "falta": [m for _, m in FALTA] + ["imagem de capa", "crédito"]}
(RAIZ / "cadernos/producao/relatorio.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Produção {reais[0]['n']}–{reais[-1]['n']} ({len(reais)} pp.)")
for p in reais:
    print(p["n"], p["nota"], p["doadora"])
for a in AVISOS:
    print("AVISO:", a)

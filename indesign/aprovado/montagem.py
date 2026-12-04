"""Etapa 2 — Caderno de Montagem (último do livro), no sistema aprovado + desdobramento. Numeração depois do Som.
Fontes (Drive, 04/12) em materiais/montagem/dl (fora do git). Uso: python3 indesign/aprovado/montagem.py
"""
import json
import pathlib

import pymupdf

AQUI = pathlib.Path(__file__).resolve().parent
_src = (AQUI / "assistencia.py").read_text(encoding="utf-8")
A = {"__file__": str(AQUI / "assistencia.py"), "__name__": "motor_tabelas"}
exec(compile(_src[:_src.index("# ================================================================= CADERNO DE ASSISTENTE")],
             str(AQUI / "assistencia.py"), "exec"), A)
ns, L = A["ns"], A["L"]
MM = L.MM
RAIZ = L.RAIZ
DL = RAIZ / "materiais/montagem/dl"
LINKS = RAIZ / "indesign/montagem/Links"
LINKS.mkdir(parents=True, exist_ok=True)
X = L.Idml("file:C:/Users/rodri/Desktop/RENAN/Pasta%20Melchior_Caderno_de_Montagem/Links/")
A["DL"], A["LINKS"], A["X"] = DL, LINKS, X
ns["LINKS"], ns["X"] = LINKS, X
AVISOS, REL, PAGS = ns["AVISOS"], ns["REL"], ns["PAGS"]
nova, texto, direcional, secao, Ptx = ns["nova"], ns["texto"], ns["direcional"], ns["secao"], ns["Ptx"]
tabela, planilha_pdf = A["tabela"], A["planilha_pdf"]

ANTES = json.loads((RAIZ / "cadernos/som/relatorio.json").read_text(encoding="utf-8"))["total_livro"]
PAGS.extend({"n": k + 1, "fantasma": True} for k in range(len(PAGS), ANTES))


import docx  # noqa: E402

# ---------------------------------------------------------------- texto do doc (sem alteração)
doc = docx.Document(DL / "conceito.docx")
pars = [p for p in doc.paragraphs if p.text.strip()]
assert pars[0].text.strip() == "N3 PRÉ-PROJETO: ROTEIRO" and pars[2].text.strip() == "Conceito de montagem — Melchior"
autor = pars[1].text.strip()
conceito = [[[r.text, bool(r.italic)] for r in p.runs if r.text] for p in pars[3:]]
C = {"fonte": "Drive (links da Rayana 04/12): Conceito de montagem (doc), Formulário de Montagem - Melchior (xlsx)",
     "autor": autor, "conceito": conceito}
(RAIZ / "cadernos/montagem").mkdir(parents=True, exist_ok=True)
(RAIZ / "cadernos/montagem/conteudo.json").write_text(json.dumps(C, ensure_ascii=False, indent=1), encoding="utf-8")

# ================================================================= CADERNO DE MONTAGEM
assert len(PAGS) % 2 == 1, "a capa do caderno precisa cair em página par (E)"
capa = nova(sem_fundo=True, nota="Capa do caderno")
LNS = ["Caderno", "de Montagem"]
corpo = min(129, int(148.6 / max(L.largura(t, "gm", 1) / MM for t in LNS)))   # §12: reduzir o corpo só nesta capa
lead = round(90 * corpo / 129)
EST_CAPA = L.estilo_local("Titulo-Capa", corpo, lead) if corpo < 129 else "Titulo-Capa"
REL.append({"capa_corpo": corpo, "capa_entrelinha": lead})
texto(capa, [18.0, 170.0, 166.6, 263.0], [L.P(EST_CAPA, t) for t in LNS], vertical="base")
direcional(capa, [15.0, 60.0, 185.1, 100.0], "[IMAGEM DE CAPA DO CADERNO — espaço reservado; a Rayana completa]")
cred = nova(sem_fundo=True, nota="Crédito")
texto(cred, [110.0, 238.8, 179.0, 262.8], [L.P("Titulo-Capa-Credito", "por " + autor)])   # autor do doc, como "por Dante Simioni"

secao("Conceito de montagem", [L.P("Texto", runs=r) for r in C["conceito"]])
tabela("Formulário de montagem", planilha_pdf("formulario"), "formulario")

# ================================================================= saída
reais = [p for p in PAGS if not p.get("fantasma")]
if len(reais) % 2:      # §12 "páginas novas sempre em pares"
    nova(nota="Página em branco (paridade)")
    reais = [p for p in PAGS if not p.get("fantasma")]
L.previa(reais, RAIZ / "saida/Melchior_Montagem_previa.pdf", AVISOS)
X.gravar(reais, RAIZ / "saida/Melchior_Montagem.idml", {"Texto": {"FontStyle": "Regular", "PointSize": "14", "Leading": "16.33"}})
rel = {"paginas": [{"n": p["n"], "nota": p["nota"], "fundo_da_pagina_dela": p.get("dela") or p["doadora"], "mestre": p["mestre"]} for p in reais],
       "medidas": REL, "avisos": AVISOS, "caderno": [reais[0]["n"], reais[-1]["n"]], "total_livro": reais[-1]["n"]}
(RAIZ / "cadernos/montagem/relatorio.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Montagem {reais[0]['n']}–{reais[-1]['n']} ({len(reais)} pp.)")
for p in reais:
    print(p["n"], p["nota"], p.get("dela"))
for a in AVISOS:
    print("AVISO:", a)

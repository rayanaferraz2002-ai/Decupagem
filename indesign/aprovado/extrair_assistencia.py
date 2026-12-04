"""Conceito do Caderno de Assistente de Direção (está no doc da Direção) → cadernos/assistencia/conteudo.json.
Mesmo tratamento do extrair_direcao.py: só tira espaço/tab das pontas; nada é corrigido.
A 1ª linha "CONCEITO ASSISTENTE DE DIREÇÃO - MELCHIOR" é o cabeçalho do doc (vira o título da seção), não entra no texto.
Uso: python3 -I indesign/aprovado/extrair_assistencia.py materiais/direcao/dl
"""
import json
import pathlib
import sys

import docx

DL = pathlib.Path(sys.argv[1])
RAIZ = pathlib.Path(__file__).resolve().parents[2]


def limpa(runs):
    rs = [list(r) for r in runs if r[0]]
    while rs and not rs[0][0].strip():
        rs.pop(0)
    while rs and not rs[-1][0].strip():
        rs.pop()
    if not rs:
        return []
    rs[0][0] = rs[0][0].lstrip(" \t")
    rs[-1][0] = rs[-1][0].rstrip(" \t")
    out = []
    for t, it in rs:
        if out and out[-1][1] == it:
            out[-1][0] += t
        else:
            out.append([t, it])
    return out


ps = docx.Document(DL / "direcao.docx").paragraphs
ini = next(k for k, p in enumerate(ps) if p.text.strip().startswith("CONCEITO ASSISTENTE DE DIREÇÃO"))
fim = next(k for k, p in enumerate(ps) if k > ini and p.text.strip().lower() == "ordem do dia")
conceito = [{"runs": limpa([[r.text, bool(r.italic)] for r in p.runs]), "lista": False}
            for p in ps[ini + 1:fim] if p.text.strip()]
C = {"fonte": "doc: Cópia de Caderno de Direção (seção CADERNO DE ASS DE DR) + 5 planilhas do Drive",
     "cabecalho_doc": ps[ini].text.strip(), "conceito": conceito}
dest = RAIZ / "cadernos/assistencia/conteudo.json"
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(C, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", dest, len(conceito), "parágrafos")

"""Extrai o texto dos docs originais (docx exportados do Drive) SEM alterar palavras:
cadernos/direcao/conteudo.json. Guarda os trechos em itálico do original (nomes de obras).

Único tratamento: tira espaço/tab do começo e do fim do parágrafo (o estilo Texto não tem recuo) e junta
as linhas que o doc da ficha quebrou no meio da frase (cópia de PDF). Nada é corrigido.

Uso: python3 -I indesign/aprovado/extrair_direcao.py materiais/direcao/dl
"""
import json
import re
import pathlib
import sys

import docx

DL = pathlib.Path(sys.argv[1])
RAIZ = pathlib.Path(__file__).resolve().parents[2]


def paras(arq):
    out = []
    for p in docx.Document(DL / arq).paragraphs:
        runs = [[r.text, bool(r.italic)] for r in p.runs if r.text]
        lista = p._p.pPr is not None and p._p.pPr.numPr is not None
        out.append({"texto": p.text, "runs": runs, "negrito": bool(p.runs) and all(r.bold for r in p.runs if r.text.strip()),
                    "lista": lista})
    return out


def limpa(runs):
    """Tira espaço/tab do começo e do fim; junta runs vizinhos de mesmo estilo."""
    rs = [list(r) for r in runs]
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


def secao(ps, ini, fim):
    """Parágrafos (não vazios) entre os índices ini e fim (exclusivo)."""
    return [{"runs": limpa(p["runs"]), "lista": p["lista"]} for p in ps[ini:fim] if p["texto"].strip()]


D = paras("direcao.docx")
idx = {p["texto"].strip(): i for i, p in reversed(list(enumerate(D))) if p["negrito"] and p["texto"].strip()}


def entre(a, b):
    return secao(D, idx[a] + 1, idx[b])


C = {"fonte": "docs: Cópia de Caderno de Direção, Perfil personagens - Melchior, formandos, ficha catalográfica (Drive)"}
C["credito"] = D[1]["texto"].strip()                     # "por Dante Simioni e Sofia Hellmeister"
eq = [p for p in D[idx["EQUIPE"] + 1: idx["APRESENTAÇÃO"]] if p["texto"].strip()]   # 1ª lista EQUIPE = Equipe Técnica (04/12)
C["equipe_tecnica"] = [[t.strip() for t in p["texto"].split(":", 1)] for p in eq]
C["apresentacao"] = entre("APRESENTAÇÃO", "JUSTIFICATIVA")
C["justificativa"] = entre("JUSTIFICATIVA", "OBJETIVO")
C["objetivos"] = entre("OBJETIVO", "PÚBLICO ALVO")
C["publico_alvo"] = entre("PÚBLICO ALVO", "CARACTERÍSTICAS")
C["caracteristicas"] = entre("CARACTERÍSTICAS", "LOGLINE")
C["logline"] = entre("LOGLINE", "STORYLINE")
C["storyline"] = entre("STORYLINE", "SINOPSE")
C["sinopse"] = entre("SINOPSE", "ARGUMENTO")
C["argumento"] = entre("ARGUMENTO", "ROTEIRO DRAMÁTICO")
C["conceito"] = entre("CONCEITO DE DIREÇÃO", "MOODBOARD DA DIREÇÃO")
# Equipe de direção: o ÚLTIMO "EQUIPE" do caderno (antes de "CADERNO DE ASS DE DR")
ult = max(i for i, p in enumerate(D) if p["texto"].strip() == "EQUIPE")
fim = next(i for i, p in enumerate(D) if p["texto"].strip().startswith("CADERNO DE ASS"))
grupos = []
for p in D[ult + 1: fim]:
    t = p["texto"].strip()
    if not t:
        continue
    if p["lista"]:
        grupos[-1][1].append(t)
    else:
        grupos.append([t, []])
C["equipe_direcao"] = grupos

P = paras("perfil.docx")
perfil = []
for p in P[1:]:
    if not p["texto"].strip():
        continue
    r = limpa(p["runs"])
    nome = re.match(r"^[A-ZÇÃÕÉÍ]+( \(\d+\))? - ", p["texto"].strip())   # "MELHIOR (16) - Protagonista"
    perfil.append({"runs": r, "personagem": bool(nome)})
C["perfil"] = perfil

F = [p["texto"].strip() for p in paras("ficha.docx") if p["texto"].strip()]
# linhas quebradas no meio da frase (cópia de PDF): "…Wilson" + "Bonifácio…"; "…com" + "Habilitação…" + "…Alvares" + "Penteado…"
ficha, buf = [], ""
for ln in F:
    buf = f"{buf} {ln}".strip() if buf else ln
    if not (buf.endswith("Wilson") or buf.endswith(" com") or buf.endswith("Alvares")):
        ficha.append(buf)
        buf = ""
C["ficha"] = [{"runs": [[t, False]], "lista": False} for t in ficha]

FO = [p["texto"].strip() for p in paras("formandos.docx") if p["texto"].strip()]
C["formandos"] = [{"runs": [[t, False]], "lista": False} for t in FO[1:]]   # 1ª linha "melchior formandos" = título do doc

dest = RAIZ / "cadernos/direcao/conteudo.json"
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(C, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", dest, {k: len(v) for k, v in C.items() if isinstance(v, list)})

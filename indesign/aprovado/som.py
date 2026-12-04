"""Etapa 2 — Caderno de Som, no sistema aprovado (docs/padrao.md). Mesmo motor; a numeração continua depois do
Arte (caderno dela, inteiro) e da página de paridade. Ordem do doc da Direção ("conceito som e trilha", "equipe"), como no Todos os Sons (pp. 308–313).

Fontes (Drive, links da Rayana em 04/12) em materiais/som/dl (fora do git): conceito.pdf ("Conceito_de_Som_-_MELCHIOR")
e equipe.pdf ("Equipe_de_Som"). Texto extraído do PDF sem alteração: as linhas são juntadas com espaço e o
parágrafo termina onde a linha do PDF termina antes da margem. "CONCEITO DE SOM" vira o título; "MELCHIOR" (subtítulo
do doc) e "Página 1 de 1" (rodapé do PDF) não entram.
Uso: python3 indesign/aprovado/som.py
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
DL = RAIZ / "materiais/som/dl"
LINKS = RAIZ / "indesign/som/Links"
LINKS.mkdir(parents=True, exist_ok=True)
X = L.Idml("file:C:/Users/rodri/Desktop/RENAN/Pasta%20Melchior_Caderno_de_Som/Links/")
A["DL"], A["LINKS"], A["X"] = DL, LINKS, X
ns["LINKS"], ns["X"] = LINKS, X
AVISOS, REL, PAGS = ns["AVISOS"], ns["REL"], ns["PAGS"]
nova, texto, direcional, secao, Ptx = ns["nova"], ns["texto"], ns["direcional"], ns["secao"], ns["Ptx"]
tabela, planilha_pdf = A["tabela"], A["planilha_pdf"]

ANTES = json.loads((RAIZ / "cadernos/arte/relatorio.json").read_text(encoding="utf-8"))["total_livro"]   # depois do Arte (dela) + paridade
PAGS.extend({"n": k + 1, "fantasma": True} for k in range(len(PAGS), ANTES))


# ---------------------------------------------------------------- texto (sem alteração; só pontas aparadas)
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



# ---------------------------------------------------------------- texto dos PDFs (sem alteração)
def linhas_pdf(arq):
    out = []
    for p in pymupdf.open(DL / arq):
        for b in p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                t = "".join(s["text"] for s in ln["spans"])
                if t.strip():
                    out.append((t.strip(), ln["bbox"][2]))
    return out


def paragrafos(lns):
    dir_max = max(x for _, x in lns)
    paras, buf = [], []
    for t, x1 in lns:
        buf.append(t)
        if x1 < dir_max - 25:          # linha que acaba antes da margem = fim do parágrafo
            paras.append(" ".join(buf))
            buf = []
    if buf:
        paras.append(" ".join(buf))
    return paras


lc = linhas_pdf("conceito.pdf")
assert lc[0][0] == "CONCEITO DE SOM" and lc[1][0] == "MELCHIOR" and lc[-1][0].startswith("Página")
conceito = paragrafos(lc[2:-1])
le = linhas_pdf("equipe.pdf")
assert le[0][0] == "EQUIPE DE SOM"
equipe = [t for t, _ in le[1:]]
C = {"fonte": "Drive (links da Rayana 04/12): Conceito_de_Som_-_MELCHIOR.pdf, Equipe_de_Som.pdf",
     "conceito": conceito, "equipe": equipe}
(RAIZ / "cadernos/som").mkdir(parents=True, exist_ok=True)
(RAIZ / "cadernos/som/conteudo.json").write_text(json.dumps(C, ensure_ascii=False, indent=1), encoding="utf-8")

# ================================================================= CADERNO DE SOM
assert len(PAGS) % 2 == 1, "a capa do caderno precisa cair em página par (E)"
capa = nova(sem_fundo=True, nota="Capa do caderno")
LNS = ["Caderno", "de Som"]
corpo = min(129, int(148.6 / max(L.largura(t, "gm", 1) / MM for t in LNS)))   # §12: reduzir o corpo só nesta capa
lead = round(90 * corpo / 129)
EST_CAPA = L.estilo_local("Titulo-Capa", corpo, lead) if corpo < 129 else "Titulo-Capa"
REL.append({"capa_corpo": corpo, "capa_entrelinha": lead})
texto(capa, [18.0, 170.0, 166.6, 263.0], [L.P(EST_CAPA, t) for t in LNS], vertical="base")   # base no mesmo lugar; caixa mais alta p/ 2 linhas a 129
direcional(capa, [15.0, 60.0, 185.1, 100.0], "[IMAGEM DE CAPA DO CADERNO — espaço reservado; a Rayana completa]")
cred = nova(sem_fundo=True, nota="Crédito")
direcional(cred, [110.0, 238.8, 179.0, 262.8], "[CRÉDITO 'por …' — espaço reservado; a Rayana completa]")

secao("Conceito de som", [L.P("Texto", t) for t in C["conceito"]])
# Equipe (modelo p.224): cada linha do PDF como está ("Nome (função)"), no estilo de nome
ns["equipe"](["Equipe", "de Som"], [[t, []] for t in C["equipe"]])

# ================================================================= saída
reais = [p for p in PAGS if not p.get("fantasma")]
if len(reais) % 2:      # §12 "páginas novas sempre em pares"
    nova(nota="Página em branco (paridade)")
    reais = [p for p in PAGS if not p.get("fantasma")]
L.previa(reais, RAIZ / "saida/Melchior_Som_previa.pdf", AVISOS)
X.gravar(reais, RAIZ / "saida/Melchior_Som.idml", {"Texto": {"FontStyle": "Regular", "PointSize": "14", "Leading": "16.33"}})
rel = {"paginas": [{"n": p["n"], "nota": p["nota"], "fundo_da_pagina_dela": p.get("dela") or p["doadora"], "mestre": p["mestre"]} for p in reais],
       "medidas": REL, "avisos": AVISOS, "caderno": [reais[0]["n"], reais[-1]["n"]], "total_livro": reais[-1]["n"]}
(RAIZ / "cadernos/som/relatorio.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Som {reais[0]['n']}–{reais[-1]['n']} ({len(reais)} pp.)")
for p in reais:
    print(p["n"], p["nota"], p["doadora"])
for a in AVISOS:
    print("AVISO:", a)

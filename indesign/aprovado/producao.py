"""Etapa 2 — Caderno de Produção, no sistema aprovado (docs/padrao.md). Mesmo motor (direcao.py + tabelas do
assistencia.py); a numeração continua depois da Fotografia. Ordem do doc da Direção ("Conceito de prod, agenda da
equipe, cronograma, orçamento, equipe de prod"); nomes por extenso como no Todos os Sons (pp. 138–152).

Fontes (Drive, links enviados pela Rayana em 04/12) em materiais/producao/dl (fora do git):
  conceito.docx ("conceito de produção - melchior"), equipe.docx ("EQUIPE DE PRODUÇÃO"),
  agenda.xlsx ("Agenda de equipe (Respostas)"), cronograma.xlsx (aba "Cronograma de equipe MELCHIOR"),
  orcamento.xlsx ("ORÇA_WMM_NOVO_02::11", aba "Melchior").
Agenda: só as colunas que o Todos os Sons publica (p.147: função, nome, nome artístico, matrícula, telefone,
contato de emergência) + nome do contato e filme; CPF, problemas de saúde, questões alimentícias, endereço e
carimbo de data/hora ficam de fora (dados pessoais; a confirmar com a Rayana).
Uso: python3 indesign/aprovado/producao.py
"""
import json
import pathlib

import docx
import openpyxl

AQUI = pathlib.Path(__file__).resolve().parent
_src = (AQUI / "assistencia.py").read_text(encoding="utf-8")
A = {"__file__": str(AQUI / "assistencia.py"), "__name__": "motor_tabelas"}
exec(compile(_src[:_src.index("# ================================================================= CADERNO DE ASSISTENTE")],
             str(AQUI / "assistencia.py"), "exec"), A)
ns, L = A["ns"], A["L"]
MM = L.MM
RAIZ = L.RAIZ
DL = RAIZ / "materiais/producao/dl"
LINKS = RAIZ / "indesign/producao/Links"
LINKS.mkdir(parents=True, exist_ok=True)
X = L.Idml("file:C:/Users/rodri/Desktop/RENAN/Pasta%20Melchior_Caderno_de_Producao/Links/")
A["DL"], A["LINKS"], A["X"] = DL, LINKS, X
ns["LINKS"], ns["X"] = LINKS, X
AVISOS, REL, PAGS = ns["AVISOS"], ns["REL"], ns["PAGS"]
nova, texto, direcional, secao, Ptx = ns["nova"], ns["texto"], ns["direcional"], ns["secao"], ns["Ptx"]
tabela, planilha_pdf = A["tabela"], A["planilha_pdf"]

ANTES = json.loads((RAIZ / "cadernos/fotografia/relatorio.json").read_text(encoding="utf-8"))["total_livro"]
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


cps = [p for p in docx.Document(DL / "conceito.docx").paragraphs if p.text.strip()]
# 1ª linha "conceito de produção ____ pedro kinker" = cabeçalho do doc (vira o título da seção)
conceito = [{"runs": limpa([[r.text, bool(r.italic)] for r in p.runs]), "lista": False} for p in cps[1:]]
eq, grupos = [p.text.strip() for p in docx.Document(DL / "equipe.docx").paragraphs if p.text.strip()], []
for t in eq[1:]:                      # 1ª linha = título "EQUIPE DE PRODUÇÃO"
    if t.endswith(":"):
        grupos.append([t, []])
    else:
        grupos[-1][1].append(t)
C = {"fonte": "Drive (links da Rayana 04/12): conceito de produção, EQUIPE DE PRODUÇÃO, agenda, cronograma, orçamento",
     "cabecalho_conceito": cps[0].text.strip(), "conceito": conceito, "equipe": grupos}
(RAIZ / "cadernos/producao").mkdir(parents=True, exist_ok=True)
(RAIZ / "cadernos/producao/conteudo.json").write_text(json.dumps(C, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------------------------------------------------------------- planilhas: só a aba/colunas que entram
def seleciona(origem, destino, aba, tirar_colunas=(), quebra=False):
    wb = openpyxl.load_workbook(DL / f"{origem}.xlsx", data_only=True)     # valores calculados (sem fórmulas)
    for ws in list(wb):
        if ws.title != aba:
            wb.remove(ws)
    ws = wb[aba]
    cab = [str(c.value or "").strip().lower() for c in ws[1]]
    from openpyxl.utils import get_column_letter as letra
    larg = [ws.column_dimensions[letra(i + 1)].width for i in range(len(cab))]   # larguras não andam com delete_cols
    for nome in tirar_colunas:
        k = next(i for i, v in enumerate(cab) if v.startswith(nome))
        ws.delete_cols(k + 1)
        cab.pop(k)
        larg.pop(k)
    if tirar_colunas:
        for i, w in enumerate(larg):
            d = ws.column_dimensions[letra(i + 1)]
            d.width, d.hidden = w, False
        for i in range(len(larg), len(larg) + len(tirar_colunas)):
            ws.column_dimensions[letra(i + 1)].hidden = True
    if quebra:      # planilha de formulário: sem quebra de linha o texto da célula sai cortado no print
        from openpyxl.styles import Alignment
        for row in ws.iter_rows():
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        for r in range(1, ws.max_row + 1):
            ws.row_dimensions[r].height = None
    wb.save(DL / f"{destino}.xlsx")
    return destino


SENSIVEIS = ("carimbo", "cpf", "problemas de saúde", "questões alimentícias", "endereço")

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
direcional(cred, [110.0, 238.8, 179.0, 262.8], "[CRÉDITO — falta o 'por …' (no doc do conceito: 'pedro kinker'; equipe: Rodrigo Lerner e Pedro Kinker)]")

secao("Conceito de produção", [Ptx(p) for p in C["conceito"]])
tabela("Agenda da equipe", planilha_pdf(seleciona("agenda", "agenda_sel", "Respostas do Formulário 1", SENSIVEIS, quebra=True)), "agenda")
tabela("Cronograma", planilha_pdf(seleciona("cronograma", "cronograma_sel", "Cronograma de equipe MELCHIOR")), "cronograma")
tabela("Orçamento", planilha_pdf(seleciona("orcamento", "orcamento_sel", "Melchior")), "orcamento")
ns["equipe"](["Equipe", "de Produção"], C["equipe"])

# ================================================================= saída
reais = [p for p in PAGS if not p.get("fantasma")]
if len(reais) % 2:      # §12 "páginas novas sempre em pares"
    nova(nota="Página em branco (paridade)")
    reais = [p for p in PAGS if not p.get("fantasma")]
L.previa(reais, RAIZ / "saida/Melchior_Producao_previa.pdf", AVISOS)
X.gravar(reais, RAIZ / "saida/Melchior_Producao.idml", {"Texto": {"FontStyle": "Regular", "PointSize": "14", "Leading": "16.33"}})
rel = {"paginas": [{"n": p["n"], "nota": p["nota"], "fundo_da_pagina_dela": p["doadora"]} for p in reais],
       "medidas": REL, "avisos": AVISOS, "caderno": [reais[0]["n"], reais[-1]["n"]], "total_livro": reais[-1]["n"]}
(RAIZ / "cadernos/producao/relatorio.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Produção {reais[0]['n']}–{reais[-1]['n']} ({len(reais)} pp.)")
for p in reais:
    print(p["n"], p["nota"], p["doadora"])
for a in AVISOS:
    print("AVISO:", a)
print(REL[-6:])

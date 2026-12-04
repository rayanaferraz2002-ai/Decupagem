"""Etapa 2 — Caderno de Fotografia, no sistema aprovado (docs/padrao.md). Mesmo motor do direcao.py;
a numeração continua depois da Assistência.

Conteúdo (doc da Direção, seção CADERNO DE FOTOGRAFIA): Conceito de fotografia (texto, sem alteração) →
cadernos/fotografia/conteudo.json; Mood board = os 2 arquivos linkados no doc (jpg "Moodboard de fotografia v2"
e "Mood Board HighQuality.pdf": imagens extraídas na resolução original, sem o fundo branco dos slides);
"Plantas de câmera e mapa de luz" e "Equipe de fotografia" só têm título no doc → páginas pendentes.
Uso: python3 indesign/aprovado/fotografia.py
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
DL = RAIZ / "materiais/fotografia/dl"
LINKS = RAIZ / "indesign/fotografia/Links"
LINKS.mkdir(parents=True, exist_ok=True)
ns["LINKS"] = LINKS
ns["X"] = X = L.Idml("file:C:/Users/rodri/Desktop/RENAN/Pasta%20Melchior_Caderno_de_Fotografia/Links/")
AVISOS, REL, PAGS = ns["AVISOS"], ns["REL"], ns["PAGS"]
nova, texto, direcional, secao, link_png = ns["nova"], ns["texto"], ns["direcional"], ns["secao"], ns["link_png"]
secao_imagens, pendente, Ptx = ns["secao_imagens"], ns["pendente"], ns["Ptx"]

ANTES = json.loads((RAIZ / "cadernos/assistencia/relatorio.json").read_text(encoding="utf-8"))["total_livro"]
PAGS.extend({"n": k + 1, "fantasma": True} for k in range(ANTES))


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


ps = docx.Document(RAIZ / "materiais/direcao/dl/direcao.docx").paragraphs
cad = next(k for k, p in enumerate(ps) if p.text.strip() == "CADERNO DE FOTOGRAFIA")
ini = next(k for k, p in enumerate(ps) if k > cad and p.text.strip().lower() == "conceito de fotografia")
fim = next(k for k, p in enumerate(ps) if k > ini and p.text.strip().lower() == "mood board de fotografia")
C = {"fonte": "doc: Cópia de Caderno de Direção (seção CADERNO DE FOTOGRAFIA) + 2 arquivos de mood board do Drive",
     "conceito": [{"runs": limpa([[r.text, bool(r.italic)] for r in p.runs]), "lista": False}
                  for p in ps[ini + 1:fim] if p.text.strip()]}
(RAIZ / "cadernos/fotografia").mkdir(parents=True, exist_ok=True)
(RAIZ / "cadernos/fotografia/conteudo.json").write_text(json.dumps(C, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------------------------------------------------------------- mood board
def moodboard():
    out = []
    a = LINKS / "moodboard_fotografia_v2.jpg"
    Image.open(DL / "moodboard_v2.jpg").convert("RGB").save(a, dpi=(72, 72), quality=95)
    out.append(a)
    d = pymupdf.open(DL / "moodboard_hq.pdf")
    k = 0
    for p in d:
        for info in sorted(p.get_image_info(xrefs=True), key=lambda i: (round(i["bbox"][1] / 50), i["bbox"][0])):
            px = pymupdf.Pixmap(d, info["xref"])
            if px.n - px.alpha >= 4:
                px = pymupdf.Pixmap(pymupdf.csRGB, px)
            if px.alpha:
                px = pymupdf.Pixmap(px, 0)
            k += 1
            arq = LINKS / f"moodboard_fotografia_hq_{k:02d}.png"
            Image.frombytes("RGB", (px.width, px.height), px.samples).save(arq, dpi=(72, 72))
            out.append(arq)
    return out


# ---------------------------------------------------------------- mood board em colagem (modelo Arte pp. 206–207)
# Ajuste 04/12: "todos os moodboards como os de Arte: colagens, sem fundo branco, todo texto em fonte manuscrita".
# Página E com o papel + fita e o título "Moodboard" da p.206 dela (doadora 206: fundo + papel_fita_ciano; título no
# mesmo quadro [15,4 21,4 141,0 42,6], Titulo-Caixa); página D com o fundo da 207. Imagens do "Mood Board
# HighQuality" (as mesmas da colagem v2, sem o fundo branco), agrupadas por filme como na colagem v2, sobrepostas;
# os nomes dos filmes (texto da colagem v2, sem alteração) em Anotacao (Gladly Mailed), corpo dos rótulos grandes
# dela (29,2 pt, p.207 "Tênis / desgastado").
#   arquivo hq_NN: (x0, y0, largura) em mm; a altura vem da proporção da imagem; a ordem é a de empilhamento.
COLAGEM = {
    "E": {"imgs": [(3, 104, 46, 81), (1, 15, 64, 52), (2, 58, 76, 70),
                   (4, 104, 124, 81),
                   (11, 15, 186, 74), (12, 70, 212, 80), (13, 128, 236, 57)],
          "rotulos": [("Vidas Secas", 132, 108, 185), ("A Balada de narayama", 15, 168, 103),
                      ("Cinzas no paraíso", 15, 258, 69)]},
    "D": {"imgs": [(8, 25, 22, 88), (5, 100, 46, 70), (6, 40, 92, 72),
                   (10, 104, 146, 91), (7, 30, 158, 70), (9, 62, 206, 82)],
          "rotulos": [("Conto de verão", 118, 112, 195), ("Raio verde", 150, 248, 195)]},
}
ROT = L.estilo_local("Anotacao", 29.2, 32)


def colagem(titulo_secao, arquivos):
    pe = nova(sem_fundo=True, nota=f"Moodboard {titulo_secao}")     # C-Livre + fundo/fita ciano da 206 dela
    pe["doadora"] = 206
    pd = nova(sem_fundo=True, nota=f"Moodboard {titulo_secao} (cont.)")
    pd["doadora"] = 207
    assert pe["n"] % 2 == 0, "a colagem abre na página E (como a 206 dela)"
    texto(pe, [15.4, 21.4, 141.0, 42.6], [L.P("Titulo-Caixa", "Moodboard")])
    for pg, lado in ((pe, "E"), (pd, "D")):
        for k, x, y, w in COLAGEM[lado]["imgs"]:
            a = arquivos[k - 1]
            im = Image.open(a)
            h = w * im.height / im.width
            ns["imagem"](pg, [x, y, x + w, y + h], a, "topo", f"mood board hq_{k:02d}")
        for txt, x, y_base, x1 in COLAGEM[lado]["rotulos"]:
            texto(pg, [x, y_base - 20, x1, y_base], [L.P(ROT, txt)], vertical="base")


# ================================================================= CADERNO DE FOTOGRAFIA
assert len(PAGS) % 2 == 1, "a capa do caderno precisa cair em página par (E)"
capa = nova(sem_fundo=True, nota="Capa do caderno")
LNS = ["Caderno", "de Fotografia"]
corpo = min(129, int(148.6 / max(L.largura(t, "gm", 1) / MM for t in LNS)))   # §12: reduzir o corpo só nesta capa
lead = round(90 * corpo / 129)
EST_CAPA = L.estilo_local("Titulo-Capa", corpo, lead) if corpo < 129 else "Titulo-Capa"
REL.append({"capa_corpo": corpo, "capa_entrelinha": lead})
texto(capa, [18.0, 198.0, 166.6, 263.0], [L.P(EST_CAPA, t) for t in LNS], vertical="base")
direcional(capa, [15.0, 60.0, 185.1, 100.0], "[IMAGEM DE CAPA DO CADERNO — falta; no modelo dela a imagem sangra até a página seguinte]")
cred = nova(sem_fundo=True, nota="Crédito")
direcional(cred, [110.0, 238.8, 179.0, 262.8], "[CRÉDITO — o doc não traz 'por …' para este caderno]")

secao("Conceito de fotografia", [Ptx(p) for p in C["conceito"]])
_mb = moodboard()
colagem("de fotografia", _mb[1:])      # a colagem v2 (jpg com fundo branco) não entra: as mesmas imagens vêm do HQ
pendente("Plantas de câmera e mapa de luz", "[PLANTAS DE CÂMERA E MAPA DE LUZ — o doc só traz o título e a pasta do Drive está vazia]")
pendente("Equipe de fotografia", "[EQUIPE DE FOTOGRAFIA — o doc só traz o título; faltam funções e nomes (modelo Equipe, sem fundo)]")

# ================================================================= saída
reais = [p for p in PAGS if not p.get("fantasma")]
if len(reais) % 2:      # §12 "páginas novas sempre em pares"
    nova(nota="Página em branco (paridade)")
    reais = [p for p in PAGS if not p.get("fantasma")]
L.previa(reais, RAIZ / "saida/Melchior_Fotografia_previa.pdf", AVISOS)
X.gravar(reais, RAIZ / "saida/Melchior_Fotografia.idml", {"Texto": {"FontStyle": "Regular", "PointSize": "14", "Leading": "16.33"}})
rel = {"paginas": [{"n": p["n"], "nota": p["nota"], "fundo_da_pagina_dela": p.get("dela") or p["doadora"], "mestre": p["mestre"]} for p in reais],
       "medidas": REL, "avisos": AVISOS, "caderno": [reais[0]["n"], reais[-1]["n"]], "total_livro": reais[-1]["n"]}
(RAIZ / "cadernos/fotografia/relatorio.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Fotografia {reais[0]['n']}–{reais[-1]['n']} ({len(reais)} pp.)")
for p in reais:
    print(p["n"], p["nota"], p["doadora"])
for a in AVISOS:
    print("AVISO:", a)

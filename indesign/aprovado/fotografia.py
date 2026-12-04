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


def _cabe(imgs, col, topo1, vao=3.4):
    """Quantas páginas a grade ocupa com colunas de largura col (mesma regra de encaixe da grade)."""
    pags, alt = 1, [topo1, topo1]
    for a in imgs:
        w, hpx = Image.open(a).size
        h = col * hpx / w
        c = 0 if alt[0] <= alt[1] else 1
        if alt[c] + h > L.PE + 0.01:
            c = 1 - c
            if alt[c] + h > L.PE + 0.01:
                pags, alt, c = pags + 1, [L.TOPO, L.TOPO], 0
        alt[c] += h + vao
    return pags


def grade(titulo, colagem, imgs):
    """Mood board em grade, como no Todos os Sons (pp. 159–160: título + imagens em 2 colunas).
    Geometria do modelo Life Style dela (padrao.md §7): 2 colunas de 83 mm com 4 mm de calha; 3,4 mm entre
    imagens empilhadas (§8). 1ª página: título S1 + a colagem na largura da mancha; o resto das imagens
    entra inteiro (sem recorte), em ordem, sempre na coluna mais curta."""
    COL, CALHA, VAO = 83.0, 4.1, 3.4
    pg = nova(nota=f"Prancha {titulo}")
    y = ns["titulo_s1"](pg, titulo)
    x0, x1 = L.mancha(pg["n"])
    im = Image.open(colagem)
    h = (x1 - x0) * im.height / im.width
    ns["imagem"](pg, [x0, y, x1, y + h], colagem, "topo", "mood board (colagem)")
    topo = y + h + VAO * 2
    # sem página órfã (TdS: páginas de grade cheias): as imagens que passam da 1ª página se dividem por igual
    # entre as páginas de continuação
    na1 = 0
    alt = [topo, topo]
    for a in imgs:
        w, hpx = Image.open(a).size
        h = COL * hpx / w
        c = 0 if alt[0] <= alt[1] else 1
        if alt[c] + h > L.PE + 0.01:
            c = 1 - c
            if alt[c] + h > L.PE + 0.01:
                break
        alt[c] += h + VAO
        na1 += 1
    resto = len(imgs) - na1
    n_cont = _cabe(imgs[na1:], COL, L.TOPO) if resto else 0
    por_pag = -(-resto // n_cont) if n_cont else 0
    REL.append({"grade": {"1a_pagina": na1, "continuacao": n_cont, "por_pagina": por_pag}})
    recuo = (170.1 - 2 * COL - CALHA) / 2
    # 1º passo: posições (página, coluna, y, h); 2º: nas páginas de continuação o bloco fica centrado na altura
    # da mancha (como título + tabela, §9); na 1ª página a grade segue logo abaixo da colagem
    lay, pi, alturas, nesta = [], 0, [topo, topo], 0
    for k, a in enumerate(imgs):
        w, hpx = Image.open(a).size
        h = COL * hpx / w
        c = 0 if alturas[0] <= alturas[1] else 1
        if k == na1 or (k > na1 and nesta >= por_pag):
            pi, alturas, nesta, c = pi + 1, [L.TOPO, L.TOPO], 0, 0
        elif alturas[c] + h > L.PE + 0.01:
            c = 1 - c
        lay.append((pi, c, alturas[c], h, a))
        alturas[c] += h + VAO
        nesta += 1
    desloc = {}
    for p in {l[0] for l in lay if l[0] > 0}:
        fundo = max(y + h for q, _, y, h, _ in lay if q == p)
        desloc[p] = ((L.PE - L.TOPO) - (fundo - L.TOPO)) / 2
    pags = {0: pg}
    for p, c, yy, h, a in lay:
        if p not in pags:
            pags[p] = nova(nota=f"{titulo} (cont.)")
        g = pags[p]
        gx0 = L.mancha(g["n"])[0]
        cx = gx0 + recuo + (0 if c == 0 else COL + CALHA)
        yy += desloc.get(p, 0)
        ns["imagem"](g, [cx, yy, cx + COL, yy + h], a, "topo", "mood board")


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
grade("Mood board de fotografia", _mb[0], _mb[1:])
pendente("Plantas de câmera e mapa de luz", "[PLANTAS DE CÂMERA E MAPA DE LUZ — o doc só traz o título e a pasta do Drive está vazia]")
pendente("Equipe de fotografia", "[EQUIPE DE FOTOGRAFIA — o doc só traz o título; faltam funções e nomes (modelo Equipe, sem fundo)]")

# ================================================================= saída
reais = [p for p in PAGS if not p.get("fantasma")]
if len(reais) % 2:      # §12 "páginas novas sempre em pares"
    nova(nota="Página em branco (paridade)")
    reais = [p for p in PAGS if not p.get("fantasma")]
L.previa(reais, RAIZ / "saida/Melchior_Fotografia_previa.pdf", AVISOS)
X.gravar(reais, RAIZ / "saida/Melchior_Fotografia.idml", {"Texto": {"FontStyle": "Regular", "PointSize": "14", "Leading": "16.33"}})
rel = {"paginas": [{"n": p["n"], "nota": p["nota"], "fundo_da_pagina_dela": p["doadora"]} for p in reais],
       "medidas": REL, "avisos": AVISOS, "caderno": [reais[0]["n"], reais[-1]["n"]], "total_livro": reais[-1]["n"]}
(RAIZ / "cadernos/fotografia/relatorio.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Fotografia {reais[0]['n']}–{reais[-1]['n']} ({len(reais)} pp.)")
for p in reais:
    print(p["n"], p["nota"], p["doadora"])
for a in AVISOS:
    print("AVISO:", a)

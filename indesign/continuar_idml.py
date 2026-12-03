#!/usr/bin/env python3
"""Acrescenta páginas a uma CÓPIA do IDML da Rayana (as páginas dela ficam intactas) e gera a prévia em PDF.

Geometria: templates/modelos.yaml → modelos_v3 (medida no IDML dela; propostas P1–P5 aprovadas na Etapa 2).
Conteúdo:  cadernos/<pasta>/<plano>.yaml
Imagens:   VINCULADAS (não incorporadas). Os arquivos vão para <links_dir>; o vínculo aponta para a mesma pasta
           Links dos vínculos dela — se a pasta for outra, o InDesign reconecta tudo de uma vez (ver LEIA-ME).

Uso: python3 indesign/continuar_idml.py cadernos/arte_v3/piloto.yaml
"""
import io
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape

import openpyxl
import yaml
from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PT = 72 / 25.4
W_MM, H_MM = 210.0, 297.0
W, H = W_MM * PT, H_MM * PT
M = yaml.safe_load((RAIZ / "templates/modelos.yaml").read_text(encoding="utf-8"))
V3 = M["modelos_v3"]
EST = M["estilos"]
PLANO_ARQ = pathlib.Path(sys.argv[1]).resolve()
P = yaml.safe_load(PLANO_ARQ.read_text(encoding="utf-8"))
SAIDA = PLANO_ARQ.parent
LINKS = RAIZ / P["links_dir"]
LINKS.mkdir(parents=True, exist_ok=True)
ALN = {"esquerda": "LeftAlign", "centro": "CenterAlign", "direita": "RightAlign", "justificado": "LeftJustified"}
INV = {"esquerda": "direita", "direita": "esquerda"}
SEM_CS = "CharacterStyle/$ID/[No character style]"
AVISOS = []


def f(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


# ------------------------------------------------------------------------------------------- IDML base (dela)
BASE = RAIZ / P["base_idml"]
zb = zipfile.ZipFile(BASE)
DESIGN = zb.read("designmap.xml").decode("utf-8")
DOM = re.search(r'DOMVersion="([^"]+)"', DESIGN).group(1)
NS = 'xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging"'
CAB = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
CAMADA = {m.group(2): m.group(1) for m in re.finditer(r'<Layer Self="([^"]+)" Name="([^"]+)"', DESIGN)}
MESTRE = {}
for n in zb.namelist():
    if n.startswith("MasterSpreads/"):
        t = zb.read(n).decode("utf-8")
        m = re.search(r'<MasterSpread Self="([^"]+)"[^>]*NamePrefix="([^"]+)" BaseName="([^"]+)"', t)
        MESTRE[f"{m.group(2)}-{m.group(3)}"] = m.group(1)
SECAO = re.search(r'<Section Self="([^"]+)" Length="(\d+)"', DESIGN)
SPREADS_DELA = re.findall(r'<idPkg:Spread src="([^"]+)"', DESIGN)
ULT_Y = max(float(re.search(r'<Spread [^>]*ItemTransform="1 0 0 1 0 ([-\d.]+)"', zb.read(s).decode()).group(1))
            for s in SPREADS_DELA)
PASSO_Y = ULT_Y / (len(SPREADS_DELA) - 1)
PRIMEIRA = int(re.search(r'PageNumberStart="(\d+)"', DESIGN).group(1)) + int(SECAO.group(2))

_n = [0]


def novo(p="z"):
    _n[0] += 1
    return f"{p}cl{_n[0]}"


# ------------------------------------------------------------------------------------------- imagens (vínculos)
def link(spec):
    """Prepara o arquivo vinculado em LINKS e devolve (nome, largura_pt, altura_pt, formato, caminho)."""
    tipo, resto = spec.split(":", 1)
    if tipo == "pdf":
        arq, pag = resto.split("#")
        apara = pag.endswith("!apara")
        pag = int(pag.replace("!apara", ""))
        nome = f"{pathlib.Path(arq).stem}_p{pag}.jpg"
        destino = LINKS / nome
        if not destino.exists():
            with tempfile.TemporaryDirectory() as tmp:
                subprocess.run(["pdftoppm", "-r", "200", "-png", "-singlefile", "-f", str(pag), "-l", str(pag),
                                str(RAIZ / arq), f"{tmp}/p"], check=True)
                im = Image.open(f"{tmp}/p.png").convert("RGB")
            if apara:  # tira só a margem branca da página (não corta o desenho)
                g = im.convert("L").point(lambda v: 255 if v < 245 else 0)
                im = im.crop(g.getbbox())
            im.save(destino, "JPEG", quality=92, dpi=(200, 200))
        dpi = 200
    else:
        origem = RAIZ / resto
        nome = origem.name
        destino = LINKS / nome
        if not destino.exists():
            shutil.copy2(origem, destino)
        im0 = Image.open(destino)
        dpi = float((im0.info.get("dpi") or (72, 72))[0]) or 72
    im = Image.open(destino)
    fmt = "$ID/Portable Network Graphics (PNG)" if nome.lower().endswith(".png") else "$ID/JPEG"
    return nome, im.size[0] * 72 / dpi, im.size[1] * 72 / dpi, fmt, destino, dpi


# ------------------------------------------------------------------------------------------- geometria
def lado(n):
    return "esquerda" if n % 2 == 0 else "direita"


def espelha(box, n):
    """Caixa medida na página direita → página n."""
    if lado(n) == "direita":
        return list(box)
    x0, y0, x1, y1 = box
    return [W_MM - x1, y0, W_MM - x0, y1]


def aln_lado(a, n):
    return INV.get(a, a) if (a and lado(n) == "esquerda") else a


def pt_spread(box, n, spread=False):
    """mm na página n (ou no spread, se spread=True: 0–420) → pt no sistema do spread (origem: lombada, meio)."""
    x0, y0, x1, y1 = box
    ox = 0 if (spread or lado(n) == "esquerda") else W_MM
    return ((x0 + ox) * PT - W, y0 * PT - H / 2, (x1 + ox) * PT - W, y1 * PT - H / 2)


def caminho(x0, y0, x1, y1):
    pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    a = "".join(f'<PathPointType Anchor="{f(x)} {f(y)}" LeftDirection="{f(x)} {f(y)}" RightDirection="{f(x)} {f(y)}"/>'
                for x, y in pts)
    return (f'<Properties><PathGeometry><GeometryPathType PathOpen="false"><PathPointArray>{a}'
            '</PathPointArray></GeometryPathType></PathGeometry></Properties>')


# ------------------------------------------------------------------------------------------- textos (stories)
STORIES = {}


def cr(txt, attrs=""):
    partes = txt.split("\n")
    out = []
    for i, p in enumerate(partes):
        if p:
            out.append(f"<Content>{escape(p)}</Content>")
        if i < len(partes) - 1:
            out.append("<Br/>")
    return f'<CharacterStyleRange AppliedCharacterStyle="{SEM_CS}"{attrs}>{"".join(out)}</CharacterStyleRange>'


def psr(paras):
    """paras: [(texto, estilo, {justificacao, corpo})] → ParagraphStyleRanges."""
    out = []
    for k, (txt, est, op) in enumerate(paras):
        a = f' Justification="{ALN[op["aln"]]}"' if op.get("aln") else ""
        c = f' PointSize="{f(op["corpo"])}"' if op.get("corpo") else ""
        fim = f'<CharacterStyleRange AppliedCharacterStyle="{SEM_CS}"><Br/></CharacterStyleRange>' if k < len(paras) - 1 else ""
        out.append(f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{est}"{a}>{cr(txt, c)}{fim}</ParagraphStyleRange>')
    return "".join(out)


def story(miolo):
    sid = novo("st")
    STORIES[sid] = (CAB + f'<idPkg:Story {NS} DOMVersion="{DOM}"><Story Self="{sid}" AppliedTOCStyle="n" TrackChanges="false" '
                    'StoryTitle="$ID/" AppliedNamedGrid="n"><StoryPreference OpticalMarginAlignment="false" '
                    'OpticalMarginSize="12" FrameType="TextFrameType" StoryOrientation="Horizontal" '
                    f'StoryDirection="LeftToRightDirection"/>{miolo}</Story></idPkg:Story>\n')
    return sid


def quadro_texto(r, sid, camada="Conteúdo", vertical="TopAlign", prev="n", prox="n", fid=None):
    return (f'<TextFrame Self="{fid or novo("tf")}" ParentStory="{sid}" PreviousTextFrame="{prev}" NextTextFrame="{prox}" '
            f'ContentType="TextType" ItemLayer="{CAMADA[camada]}" FillColor="Swatch/None" StrokeColor="Swatch/None" '
            f'StrokeWeight="0" ItemTransform="1 0 0 1 0 0">{caminho(*r)}'
            f'<TextFramePreference TextColumnCount="1" FirstBaselineOffset="CapHeight" VerticalJustification="{vertical}" '
            'InsetSpacing="0 0 0 0"/></TextFrame>')


def quadro_imagem(r, lk, caber=True, rot180=False):
    nome, gw, gh, fmt, _, _ = lk
    x0, y0, x1, y1 = r
    esc = (min if caber else max)((x1 - x0) / gw, (y1 - y0) / gh)
    if rot180:  # quadro girado 180° em torno do centro (como o papel com fita da p.147)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        hw, hh = (x1 - x0) / 2, (y1 - y0) / 2
        a = "-1" if rot180 == "180" else "1"
        geo, tr = caminho(-hw, -hh, hw, hh), f"{a} 0 0 -1 {f(cx)} {f(cy)}"
        tx, ty = -gw * esc / 2, -gh * esc / 2
    else:
        geo, tr = caminho(*r), "1 0 0 1 0 0"
        tx, ty = (x0 + x1) / 2 - gw * esc / 2, (y0 + y1) / 2 - gh * esc / 2
    img = (f'<Image Self="{novo("im")}" ItemTransform="{f(esc)} 0 0 {f(esc)} {f(tx)} {f(ty)}">'
           f'<Properties><GraphicBounds Left="0" Top="0" Right="{f(gw)}" Bottom="{f(gh)}"/></Properties>'
           f'<Link Self="{novo("lk")}" LinkResourceURI="{P["links_uri"]}{nome.replace(" ", "%20")}" '
           f'LinkResourceFormat="{fmt}" StoredState="Normal" LinkClassID="35906" LinkClientID="257"/></Image>')
    return (f'<Rectangle Self="{novo("r")}" ItemLayer="{CAMADA["Conteúdo"]}" ContentType="GraphicType" '
            f'FillColor="Swatch/None" StrokeColor="Swatch/None" StrokeWeight="0" ItemTransform="{tr}">{geo}'
            f'<FrameFittingOption FittingOnEmptyFrame="{"Proportionally" if caber else "FillProportionally"}"/>{img}</Rectangle>')


# ------------------------------------------------------------------------------------------- tabelas
def planilha(spec):
    """Lê a aba com as mesclagens: devolve linhas [[(texto, rowspan, colspan)|None]] já sem colunas vazias."""
    wb = openpyxl.load_workbook(RAIZ / spec["arquivo"])
    ws = wb[spec["aba"]]
    cobre = {}
    for mr in ws.merged_cells.ranges:
        for r in range(mr.min_row, mr.max_row + 1):
            for c in range(mr.min_col, mr.max_col + 1):
                cobre[(r, c)] = (mr.min_row, mr.min_col, mr.max_row, mr.max_col)

    def txt(v):
        if v is None:
            return ""
        if isinstance(v, float) and v.is_integer():
            return str(int(v))
        return str(v).strip()

    linhas = [r for r in range(1, ws.max_row + 1)
              if any(txt(ws.cell(r, c).value) for c in range(1, ws.max_column + 1))]
    if spec.get("pular_titulo"):
        linhas = linhas[1:]   # 1ª linha = título da planilha → vira o título da página
    # colunas que iniciam algum conteúdo (início de célula/mesclagem com texto)
    cols = sorted({c for r in linhas for c in range(1, ws.max_column + 1)
                   if txt(ws.cell(r, c).value) and cobre.get((r, c), (r, c))[:2] == (r, c)})
    grade = []
    for r in linhas:
        lin = []
        for c in cols:
            m = cobre.get((r, c))
            if m and (m[0], m[1]) != (r, c):
                lin.append(None)                       # coberta por mesclagem
                continue
            rs = sum(1 for rr in linhas if m and m[0] <= rr <= m[2]) if m else 1
            cs = sum(1 for cc in cols if m and m[1] <= cc <= m[3]) if m else 1
            lin.append((txt(ws.cell(r, c).value), rs, cs))
        grade.append(lin)
    return grade


def larguras(grade, total_mm):
    n = len(grade[0])
    peso = [8.0] * n
    for lin in grade:
        for j, cel in enumerate(lin):
            if cel and cel[2] == 1:
                maior_palavra = max((len(w) for w in re.split(r"\s+", cel[0]) if w), default=0)
                peso[j] = max(peso[j], min(len(cel[0]), 38), maior_palavra * 1.3)
    s = sum(peso)
    return [total_mm * p / s for p in peso]


def tabela_xml(grade, larg_mm, cfg):
    tid = novo("tb")
    est, fio = cfg["estilo"], cfg["fio_pt"]
    ins = f(cfg["margem_celula_mm"] * PT)
    linhas, cols = len(grade), len(grade[0])
    rows = "".join(f'<Row Self="{tid}Row{i}" Name="{i}" MinimumHeight="{f(4 * PT)}" AutoGrow="true"/>' for i in range(linhas))
    colx = "".join(f'<Column Self="{tid}Column{j}" Name="{j}" SingleColumnWidth="{f(w * PT)}"/>' for j, w in enumerate(larg_mm))
    cels = []
    for i, lin in enumerate(grade):
        for j, cel in enumerate(lin):
            if cel is None:
                continue
            t, rs, cs = cel
            cels.append(
                f'<Cell Self="{tid}i{j}_{i}" Name="{j}:{i}" RowSpan="{rs}" ColumnSpan="{cs}" '
                f'AppliedCellStyle="CellStyle/$ID/[None]" AppliedCellStylePriority="0" '
                f'TopInset="{ins}" BottomInset="{ins}" LeftInset="{ins}" RightInset="{ins}" VerticalJustification="TopAlign" '
                f'TopEdgeStrokeWeight="{f(fio) if i == 0 else 0}" TopEdgeStrokeColor="Color/{cfg["cor_fio"]}" '
                f'BottomEdgeStrokeWeight="{f(fio)}" BottomEdgeStrokeColor="Color/{cfg["cor_fio"]}" '
                'LeftEdgeStrokeWeight="0" RightEdgeStrokeWeight="0">'
                f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{est}">{cr(t)}</ParagraphStyleRange></Cell>')
    return (f'<Table Self="{tid}" HeaderRowCount="1" FooterRowCount="0" BodyRowCount="{linhas - 1}" ColumnCount="{cols}" '
            'AppliedTableStyle="TableStyle/$ID/[Basic Table]" TableDirection="LeftToRightDirection" '
            'TopBorderStrokeWeight="0" BottomBorderStrokeWeight="0" LeftBorderStrokeWeight="0" RightBorderStrokeWeight="0">'
            f'{rows}{colx}{"".join(cels)}</Table>')


# ------------------------------------------------------------------------------------------- prévia: fontes e medidas
F = RAIZ / "fontes"
for nome, arq in [("Work Sans", "WorkSans-VF.ttf"), ("Work Sans Italic", "WorkSans-Italic-VF.ttf"),
                  ("Alegreya", "Alegreya-VF.ttf"), ("Alegreya Italic", "Alegreya-Italic-VF.ttf"),
                  ("Gladly Mailed", M["previa_substituta"]["Gladly Mailed/Regular"])]:
    pdfmetrics.registerFont(TTFont(nome, str(F / arq)))


def fonte(est):
    e = EST[est]
    nome = e["fonte"] + (" Italic" if "Italic" in e.get("estilo", "") else "")
    return nome if nome in pdfmetrics.getRegisteredFontNames() else e["fonte"]


def medida(est, corpo=None):
    e = EST[est]
    c = corpo or e["corpo"]
    lead = e["entrelinha"] if not corpo else e["entrelinha"]   # a entrelinha do estilo fica (só o corpo é local)
    return fonte(est), c, lead


def quebra(txt, fnt, corpo, larg_pt):
    linhas = []
    for par in txt.split("\n"):
        atual = ""
        for w in par.split():
            prova = (atual + " " + w).strip()
            if pdfmetrics.stringWidth(prova, fnt, corpo) <= larg_pt or not atual:
                atual = prova
            else:
                linhas.append(atual)
                atual = w
        linhas.append(atual)
    return linhas


# ------------------------------------------------------------------------------------------- resolver o plano
def historia(nome):
    h = P["historias"][nome]
    t = (RAIZ / h["fonte"]).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    i = t.index(h["de"])
    j = t.index(h["ate"], i)
    return [p.strip() for p in t[i:j].split("\n") if p.strip()], h["estilo"]


HIST = {k: historia(k) for k in P.get("historias", {})}


def linhas_historia(nome, larg_mm):
    paras, est = HIST[nome]
    fnt, corpo, lead = medida(est)
    out = []
    for p in paras:
        ls = quebra(p, fnt, corpo, larg_mm * PT)
        for i, ln in enumerate(ls):
            out.append((ln, i == len(ls) - 1, p))
    return out, fnt, corpo, lead
PAGS = []          # [{n, mestre, itens:[...]}]
n = PRIMEIRA


def fluxo(h):
    """Distribui o texto da história pelos quadros em ordem (ponteiro por palavra, como o InDesign encadeia).
    Devolve ({id(item): [(linha, ultima_do_paragrafo)]}, palavras_que_sobram)."""
    paras, est = HIST[h]
    fnt, corpo, lead = medida(est)
    pal = [p.split() for p in paras]
    pi, wi = 0, 0
    saida = {}
    for pg in PAGS:
        for e in pg["itens"]:
            if e["tipo"] != "historia" or e["historia"] != h:
                continue
            x0, y0, x1, y1 = e["box"]
            larg = (x1 - x0) * PT
            cap = int(((y1 - y0) * PT - corpo * 0.7) // lead) + 1
            linhas = []
            while len(linhas) < cap and pi < len(pal):
                atual = []
                while wi < len(pal[pi]):
                    prova = " ".join(atual + [pal[pi][wi]])
                    if atual and pdfmetrics.stringWidth(prova, fnt, corpo) > larg:
                        break
                    atual.append(pal[pi][wi])
                    wi += 1
                fim = wi >= len(pal[pi])
                linhas.append((" ".join(atual), fim))
                if fim:
                    pi, wi = pi + 1, 0
            saida[id(e)] = linhas
    sobra = sum(len(x) for x in pal[pi:]) - wi if pi < len(pal) else 0
    return saida, sobra


def sobra_historia(h):
    return fluxo(h)[1]


def titulo_prancha(it, x0, x1):
    m = V3["prancha"]["titulo"]
    paras = []
    if it.get("sobre"):
        paras.append((it["sobre"], m["sobre"], {}))
    paras.append((it["titulo"].replace("\r", "\n"), m["estilo"], {"corpo": m["corpo"]}))
    return {"tipo": "texto", "box": [x0, m["y"][0], x1, m["y"][1]], "paras": paras, "vertical": "base"}


for it in P["paginas"]:
    mod = it["modelo"]
    if mod == "P4_par":
        if n % 2:
            AVISOS.append(f"P4 cairia em página ímpar ({n}); o par precisa começar em página par")
        lk = link(it["imagens"][0])
        m = V3["P4_par"]
        PAGS.append({"n": n, "final": it["final"], "mestre": m["mestre"], "itens": [
            {"tipo": "imagem", "box": m["imagem"]["box"], "link": lk, "caber": False, "spread": True}]})
        PAGS.append({"n": n + 1, "final": it["final"] + 1, "mestre": m["mestre"], "itens": [],
                     "previa_extra": PAGS[-1]["itens"]})
        n += 2
        continue
    pg = {"n": n, "final": it["final"], "itens": []}
    if mod == "M10_signo":
        m = V3[mod]
        pg["mestre"] = m["mestre"]
        pg["itens"].append({"tipo": "texto", "box": espelha(m["titulo"]["box"], n), "vertical": "base",
                            "paras": [(it["titulo"], m["titulo"]["estilo"], {"corpo": m["titulo"]["corpo"], "aln": m["titulo"]["alinhamento"]})]})
        for b, src in zip(m["imagens"], it["imagens"]):
            pg["itens"].append({"tipo": "imagem", "box": espelha(b, n), "link": link(src), "caber": False})
        if it.get("anotacao"):
            a = m["anotacao"]
            pg["itens"].append({"tipo": "texto", "box": espelha(a["box"], n),
                                "paras": [(it["anotacao"].replace("\r", "\n"), a["estilo"], {"aln": a["alinhamento"]})]})
    elif mod in ("M6_divisao", "P5_equipe", "M2_divisao_texto"):
        m = V3[mod]
        pg["mestre"] = m["mestre"]
        pg["itens"].append({"tipo": "texto", "box": espelha(m["titulo"]["box"], n),
                            "paras": [(it["titulo"].replace("\r", "\n"), m["titulo"]["estilo"], {})]})
        if mod == "P5_equipe":
            fun, nom = m["texto"]["estilos"]
            paras = []
            for linha in (RAIZ / it["equipe"]["fonte"]).read_text(encoding="utf-8").splitlines():
                if ":" in linha:
                    a, b = linha.split(":", 1)
                    paras += [(a + ":", fun, {}), (b.strip(), nom, {})]
            pg["itens"].append({"tipo": "texto", "box": espelha(m["texto"]["box"], n), "paras": paras})
        if mod == "M2_divisao_texto":
            pg["itens"].append({"tipo": "historia", "box": espelha(m["texto"]["box"], n), "historia": it["historia"]})
    elif mod == "M3_texto":
        m = V3[mod]
        pg["mestre"] = m["mestre"]
        pg["itens"].append({"tipo": "historia", "box": espelha(m["texto"]["box"], n), "historia": it["historia"],
                            "continua": it.get("continua")})
    elif mod == "M5_moodboard":
        m = V3[mod]
        pg["mestre"] = m["mestre"]
        pg["itens"].append({"tipo": "imagem", "box": espelha(m["imagem"]["box"], n), "link": link(it["imagens"][0]), "caber": True})
        # p.147 (direita): papel girado 180°. Na esquerda, espelhar a página = girar 180° + espelhar → inverter só na vertical
        pg["itens"].append({"tipo": "imagem", "box": espelha(m["papel"]["box"], n), "caber": False,
                            "rot180": "180" if lado(n) == "direita" else "vertical",
                            "link": link("arq:indesign/arte/links/fundos/" + m["papel"]["arquivo"])})
        pg["itens"].append({"tipo": "texto", "box": espelha(m["titulo"]["box"], n),
                            "paras": [(it["titulo"], m["titulo"]["estilo"], {"aln": aln_lado(m["titulo"]["alinhamento"], n)})]})
    elif mod in ("P1", "P2", "P3"):
        m = V3["prancha"]
        pg["mestre"] = m["mestre"]
        if mod == "P1":
            col = espelha(m["P1_coluna"], n)
            pg["itens"].append(titulo_prancha(it, col[0], col[0] + 170))
            pg["itens"].append({"tipo": "imagem", "box": col, "link": link(it["imagens"][0]), "caber": True})
        elif mod == "P2":
            x0, y0, x1, y1 = espelha(m["P2_mancha"], n)
            pg["itens"].append(titulo_prancha(it, x0, x1))
            lks = [link(s) for s in it["imagens"]]
            if len(lks) > 2:
                AVISOS.append(f"p{n}: mais de 2 pranchas — dividir em outra página")
            alt = (y1 - y0 - m["P2_espaco"]) / 2
            for k, lk in enumerate(lks[:2]):
                yy = y0 + k * (alt + m["P2_espaco"])
                pg["itens"].append({"tipo": "imagem", "box": [x0, yy, x1, yy + alt], "link": lk, "caber": True, "topo": True})
        else:
            box = espelha(m["P3_tabela"], n)
            pg["itens"].append(titulo_prancha(it, box[0], box[2]))
            grade = planilha(it["tabela"])
            pg["itens"].append({"tipo": "tabela", "box": box, "grade": grade, "larg": larguras(grade, box[2] - box[0])})
    else:
        raise SystemExit(f"modelo desconhecido: {mod}")
    PAGS.append(pg)
    n += 1
    if it.get("continua"):   # regra 5: texto que não cabe continua em outra página do MESMO modelo
        while sobra_historia(it["historia"]) > 0:
            m = V3[mod]
            PAGS.append({"n": n, "final": None, "mestre": m["mestre"], "itens": [
                {"tipo": "historia", "box": espelha(m["texto"]["box"], n), "historia": it["historia"]}]})
            n += 1


# ------------------------------------------------------------------------------------------- prévia (e medida do texto corrido)
def leve(caminho_arq, lado_max=1400):
    im = Image.open(caminho_arq)
    im.thumbnail((lado_max, lado_max))
    if im.mode in ("RGBA", "LA", "P"):
        return ImageReader(im.convert("RGBA"))
    buf = io.BytesIO()
    im.convert("RGB").save(buf, "JPEG", quality=80)
    buf.seek(0)
    return ImageReader(buf)


def y_pdf(y_mm):
    return (H_MM - y_mm) * PT


def desenha_paras(c, box, paras, vertical="topo"):
    """Desenha parágrafos (texto, estilo, op) numa caixa; devolve altura usada (pt) e se estourou."""
    x0, y0, x1, y1 = box
    larg = (x1 - x0) * PT
    blocos = []
    for txt, est, op in paras:
        fnt, corpo, lead = medida(est, op.get("corpo"))
        for ln in quebra(txt, fnt, corpo, larg):
            blocos.append((ln, fnt, corpo, lead, op.get("aln") or EST[est].get("alinhamento")))
    if not blocos:
        return 0, False
    total = blocos[0][2] * 0.7 + sum(b[3] for b in blocos[1:]) + blocos[-1][2] * 0.25
    topo = y_pdf(y0)
    if vertical == "base":
        topo = y_pdf(y1) + total
    y = topo - blocos[0][2] * 0.7
    for k, (ln, fnt, corpo, lead, aln) in enumerate(blocos):
        if k:
            y -= lead
        c.setFont(fnt, corpo)
        c.setFillColorRGB(0, 0, 0)
        if aln in ("centro", "CenterAlign"):
            c.drawCentredString((x0 + x1) / 2 * PT, y, ln)
        elif aln in ("direita", "RightAlign"):
            c.drawRightString(x1 * PT, y, ln)
        else:
            c.drawString(x0 * PT, y, ln)
    return total, total > (y1 - y0) * PT + 0.5


def desenha_tabela(c, box, grade, larg, cfg):
    x0, y0, x1, y1 = box
    fnt, corpo, lead = medida(cfg["estilo"])
    ins = cfg["margem_celula_mm"] * PT
    xs = [x0 * PT]
    for w in larg:
        xs.append(xs[-1] + w * PT)
    # altura de cada linha (células sem mesclagem vertical)
    alt = []
    for lin in grade:
        h = 4 * PT
        for j, cel in enumerate(lin):
            if cel and cel[1] == 1:
                w = xs[j + cel[2]] - xs[j] - 2 * ins
                nl = len(quebra(cel[0], fnt, corpo, w))
                h = max(h, nl * lead + 2 * ins)
        alt.append(h)
    ys = [y_pdf(y0)]
    for h in alt:
        ys.append(ys[-1] - h)
    c.setLineWidth(cfg["fio_pt"])
    c.setStrokeColorRGB(0, 0, 0)
    for i, lin in enumerate(grade):
        for j, cel in enumerate(lin):
            if cel is None:
                continue
            t, rs, cs = cel
            topo, base = ys[i], ys[i + rs]
            if i == 0:
                c.line(xs[j], topo, xs[j + cs], topo)
            c.line(xs[j], base, xs[j + cs], base)
            yy = topo - ins - corpo * 0.75
            for ln in quebra(t, fnt, corpo, xs[j + cs] - xs[j] - 2 * ins):
                c.setFont(fnt, corpo)
                c.drawString(xs[j] + ins, yy, ln)
                yy -= lead
    usado = ys[0] - ys[-1]
    return usado > (y1 - y0) * PT + 0.5


def previa(destino):
    global FLUXO
    FLUXO = {h: fluxo(h) for h in HIST}
    c = canvas.Canvas(str(destino), pagesize=(W, H))
    cur = {}       # historia -> índice da próxima linha
    frames = {}    # historia -> [(pagina, box)]
    for pg in PAGS:
        n = pg["n"]
        c.setFillColorRGB(1, 1, 1)
        c.rect(0, 0, W, H, fill=1, stroke=0)
        for e in pg["itens"] + pg.get("previa_extra", []):
            if e["tipo"] == "imagem":
                bx = e["box"]
                if e.get("spread"):   # metade do par que cai nesta página
                    bx = [bx[0] - (0 if lado(n) == "esquerda" else W_MM), bx[1], bx[2] - (0 if lado(n) == "esquerda" else W_MM), bx[3]]
                x0, y0, x1, y1 = bx
                nome, gw, gh, fmt, arq, dpi = e["link"]
                esc = (min if e["caber"] else max)((x1 - x0) * PT / gw, (y1 - y0) * PT / gh)
                w, h = gw * esc, gh * esc
                cx = (x0 + x1) / 2 * PT
                if e.get("topo"):
                    top = y_pdf(y0)
                    ypos = top - h
                else:
                    ypos = (y_pdf(y0) + y_pdf(y1)) / 2 - h / 2
                c.saveState()
                p = c.beginPath()
                p.rect(x0 * PT, y_pdf(y1), (x1 - x0) * PT, (y1 - y0) * PT)
                c.clipPath(p, stroke=0, fill=0)
                if e.get("rot180"):
                    c.translate(cx, (y_pdf(y0) + y_pdf(y1)) / 2)
                    if e["rot180"] == "180":
                        c.rotate(180)
                    else:
                        c.scale(1, -1)
                    c.drawImage(leve(arq), -w / 2, -h / 2, w, h, mask="auto")
                else:
                    c.drawImage(leve(arq), cx - w / 2, ypos, w, h, mask="auto")
                c.restoreState()
                if not e.get("rot180"):
                    e["ppi"] = round(min(Image.open(arq).size[0] / (w / 72), Image.open(arq).size[1] / (h / 72)))
            elif e["tipo"] == "texto":
                _, est = desenha_paras(c, e["box"], e["paras"], e.get("vertical", "topo"))
                if est:
                    AVISOS.append(f"p{n}: texto não cabe na caixa ({e['paras'][0][0][:30]}…)")
            elif e["tipo"] == "tabela":
                if desenha_tabela(c, e["box"], e["grade"], e["larg"], V3["prancha"]["tabela"]):
                    AVISOS.append(f"p{n}: tabela maior que a página → continuar na página seguinte (cabeçalho repetido)")
            elif e["tipo"] == "historia":
                h = e["historia"]
                x0, y0, x1, y1 = e["box"]
                fnt, corpo, lead = medida(HIST[h][1])
                y = y_pdf(y0) - corpo * 0.7
                c.setFont(fnt, corpo)
                c.setFillColorRGB(0, 0, 0)
                for ln, ultima in FLUXO[h][0].get(id(e), []):
                    palavras = ln.split()
                    if not ultima and len(palavras) > 1:   # justificado
                        livre = (x1 - x0) * PT - pdfmetrics.stringWidth(ln.replace(" ", ""), fnt, corpo)
                        gap = livre / (len(palavras) - 1)
                        xx = x0 * PT
                        for w_ in palavras:
                            c.drawString(xx, y, w_)
                            xx += pdfmetrics.stringWidth(w_, fnt, corpo) + gap
                    else:
                        c.drawString(x0 * PT, y, ln)
                    y -= lead
                frames.setdefault(h, []).append(n)
        # folio (dos mestres dela)
        fb = V3["folio"][lado(n)]
        c.setFont("Work Sans", 14)
        c.setFillColorRGB(0, 0, 0)
        (c.drawString if lado(n) == "esquerda" else lambda x, y, s: c.drawRightString(fb[2] * PT, y, s))(
            fb[0] * PT, y_pdf(fb[1]) - 14 * 0.72, str(n))
        c.setFont("Work Sans", 7)
        c.setFillColorRGB(0.9, 0, 0.49)
        c.drawString(4 * PT, H - 4 * PT, f"PILOTO · pág. final {pg['final']} · mestre {pg['mestre']} (sem fundo na prévia)")
        c.showPage()
    c.save()
    for h in HIST:
        if FLUXO[h][1] > 0:
            AVISOS.append(f"história '{h}': sobram {FLUXO[h][1]} palavras (overset) depois da última página")
    return frames


# ------------------------------------------------------------------------------------------- IDML (cópia + páginas novas)
def idml(destino):
    novos_spreads, frames_hist = [], {}
    pares = []
    i = 0
    if PAGS[0]["n"] % 2:      # a última página dela é ímpar (159, direita): a 1ª nova abre spread na esquerda
        pass
    while i < len(PAGS):
        pares.append(PAGS[i:i + 2])
        i += 2
    for k, par in enumerate(pares):
        paginas, itens = [], []
        for pg in par:
            n = pg["n"]
            ox = -W if lado(n) == "esquerda" else 0
            paginas.append(
                f'<Page Self="{novo("pg")}" Name="{n}" AppliedAlternateLayout="{SECAO.group(1)}" AppliedMaster="{MESTRE[pg["mestre"]]}" '
                f'GeometricBounds="0 0 {f(H)} {f(W)}" ItemTransform="1 0 0 1 {f(ox)} {f(-H / 2)}" OverrideList="" '
                f'MasterPageTransform="1 0 0 1 0 0"><MarginPreference ColumnCount="1" ColumnGutter="12" '
                f'Top="{f(21.1 * PT)}" Bottom="{f(22.8 * PT)}" Left="{f(24.9 * PT)}" Right="{f(15.0 * PT)}"/></Page>')
            for e in pg["itens"]:
                r = pt_spread(e["box"], n, e.get("spread"))
                if e["tipo"] == "imagem":
                    itens.append(quadro_imagem(r, e["link"], e["caber"], e.get("rot180")))
                elif e["tipo"] == "texto":
                    sid = story(psr(e["paras"]))
                    itens.append(quadro_texto(r, sid, vertical="BottomAlign" if e.get("vertical") == "base" else "TopAlign"))
                elif e["tipo"] == "tabela":
                    sid = story(f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{V3["prancha"]["tabela"]["estilo"]}">'
                                f'<CharacterStyleRange AppliedCharacterStyle="{SEM_CS}">{tabela_xml(e["grade"], e["larg"], V3["prancha"]["tabela"])}'
                                '</CharacterStyleRange></ParagraphStyleRange>')
                    itens.append(quadro_texto(r, sid))
                elif e["tipo"] == "historia":
                    fid = novo("tf")
                    frames_hist.setdefault(e["historia"], []).append(fid)
                    itens.append(("H", e["historia"], fid, r))
        novos_spreads.append((paginas, itens))
    sid_h = {}
    for h, (paras, est) in HIST.items():
        if h in frames_hist:
            sid_h[h] = story(psr([(p, est, {}) for p in paras]))
    arquivos = {}
    y = ULT_Y
    lista = []
    for paginas, itens in novos_spreads:
        y += PASSO_Y
        xml_itens = []
        for it in itens:
            if isinstance(it, tuple):
                _, h, fid, r = it
                ids = frames_hist[h]
                j = ids.index(fid)
                xml_itens.append(quadro_texto(r, sid_h[h], prev=ids[j - 1] if j else "n",
                                              prox=ids[j + 1] if j + 1 < len(ids) else "n", fid=fid))
            else:
                xml_itens.append(it)
        sp = novo("sp")
        arquivos[f"Spreads/Spread_{sp}.xml"] = (
            CAB + f'<idPkg:Spread {NS} DOMVersion="{DOM}"><Spread Self="{sp}" PageCount="{len(paginas)}" BindingLocation="1" '
            f'ShowMasterItems="true" AllowPageShuffle="true" ItemTransform="1 0 0 1 0 {f(y)}">'
            f'{"".join(paginas)}{"".join(xml_itens)}</Spread></idPkg:Spread>\n')
        lista.append(f'<idPkg:Spread src="Spreads/Spread_{sp}.xml" />')
    for sid, xml in STORIES.items():
        arquivos[f"Stories/Story_{sid}.xml"] = xml
    dm = DESIGN
    ult = re.findall(r'<idPkg:Spread src="[^"]+" />', dm)[-1]
    dm = dm.replace(ult, ult + "\n\t" + "\n\t".join(lista), 1)
    ult_st = re.findall(r'<idPkg:Story src="[^"]+" />', dm)[-1]
    dm = dm.replace(ult_st, ult_st + "\n\t" + "\n\t".join(f'<idPkg:Story src="Stories/Story_{s}.xml" />' for s in STORIES), 1)
    tot = int(SECAO.group(2)) + len(PAGS)
    dm = re.sub(r'(<Section Self="%s" Length=")\d+(" AlternateLayoutLength=")\d+' % SECAO.group(1), rf"\g<1>{tot}\g<2>{tot}", dm)
    with zipfile.ZipFile(destino, "w") as zo:
        zo.writestr(zipfile.ZipInfo("mimetype"), zb.read("mimetype"), compress_type=zipfile.ZIP_STORED)
        for nm in zb.namelist():
            if nm == "mimetype":
                continue
            dados = dm.encode("utf-8") if nm == "designmap.xml" else zb.read(nm)
            zo.writestr(nm, dados, compress_type=zipfile.ZIP_DEFLATED)
        for nm, xml in arquivos.items():
            zo.writestr(nm, xml.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    nome = PLANO_ARQ.stem
    pdf = SAIDA / f"Melchior_Arte_{nome}_previa.pdf"
    previa(pdf)
    out = SAIDA / f"Melchior_Caderno_de_Arte_{nome}.idml"
    idml(out)
    rel = {"paginas": [{"n": p["n"], "final": p["final"], "mestre": p["mestre"],
                        "imagens": [{"arquivo": e["link"][0], "ppi_efetivo": e.get("ppi")} for e in p["itens"] if e["tipo"] == "imagem"]}
                       for p in PAGS], "avisos": AVISOS}
    (SAIDA / f"{nome}_relatorio.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(PAGS)} páginas novas ({PAGS[0]['n']}–{PAGS[-1]['n']}) → {out.relative_to(RAIZ)}")
    print(f"prévia → {pdf.relative_to(RAIZ)}")
    for a in AVISOS:
        print("AVISO:", a)

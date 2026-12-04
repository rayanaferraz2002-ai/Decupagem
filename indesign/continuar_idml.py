#!/usr/bin/env python3
"""Acrescenta páginas a uma CÓPIA do IDML da Rayana (as páginas dela ficam intactas) e gera a prévia em PDF.

Geometria: templates/modelos.yaml → modelos_v3 (medida no IDML dela; propostas P1–P5 aprovadas na Etapa 2).
Conteúdo:  cadernos/<pasta>/<plano>.yaml
Imagens:   VINCULADAS (não incorporadas), copiadas para <links_dir>; o vínculo aponta para a pasta Links dela.
Pranchas (PDF): o texto do PDF sai da imagem e volta como TEXTO VIVO no estilo Anotacao (fonte manuscrita),
           no mesmo lugar e no corpo proporcional ao original (pedido da Rayana, Etapa 3).
Tabelas:   tabela real do InDesign com a formatação ORIGINAL da planilha (cores, negrito, fontes, alinhamento,
           mesclagens, larguras) — pedido da Rayana, Etapa 3.

Uso: python3 indesign/continuar_idml.py cadernos/arte_v3/<plano>.yaml
"""
import io
import json
import math
import pathlib
import re
import shutil
import sys
import zipfile
from xml.sax.saxutils import escape

import openpyxl
import pymupdf
import yaml
from openpyxl.utils import get_column_letter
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
NOTA = V3["prancha"]["anotacao_pdf"]
for _e, _v in (M.get("ajustes_aprovacao", {}).get("estilos", {}) if P.get("ajustes") else {}).items():
    EST[_e].update(_v)    # ajuste 2 (04/12): Texto 14 pt, entrelinha proporcional
LEG = M.get("ajustes_aprovacao", {}).get("legenda_sobreposta")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fundos import Fundos  # noqa: E402
FUNDOS = Fundos(M["fundos"]) if P.get("com_fundos") else None
CUR = {}
CORRECOES = P.get("correcoes", {})   # só erros de digitação que a Rayana mandou corrigir


def CORRIGE(s):
    for a, b in CORRECOES.items():
        s = s.replace(a, b)
    return s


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
for _n in zb.namelist():
    if _n.startswith("MasterSpreads/"):
        _t = zb.read(_n).decode("utf-8")
        _m = re.search(r'<MasterSpread Self="([^"]+)"[^>]*NamePrefix="([^"]+)" BaseName="([^"]+)"', _t)
        MESTRE[f"{_m.group(2)}-{_m.group(3)}"] = _m.group(1)
SECAO = re.search(r'<Section Self="([^"]+)" Length="(\d+)"', DESIGN)
SPREADS_DELA = re.findall(r'<idPkg:Spread src="([^"]+)"', DESIGN)
ULT_Y = max(float(re.search(r'<Spread [^>]*ItemTransform="1 0 0 1 0 ([-\d.]+)"', zb.read(s).decode()).group(1))
            for s in SPREADS_DELA)
PASSO_Y = ULT_Y / (len(SPREADS_DELA) - 1)
PRIMEIRA = int(re.search(r'PageNumberStart="(\d+)"', DESIGN).group(1)) + int(SECAO.group(2))
CORES_NOVAS = {}   # "Tab RRGGBB" -> (r, g, b)  (cores das planilhas originais)

_n = [0]


PFX = P.get("prefixo_id", "cl")   # um prefixo por seção: as seções se acumulam no mesmo IDML sem repetir IDs


def novo(p="z"):
    _n[0] += 1
    return f"{p}{PFX}{_n[0]}"


# ------------------------------------------------------------------------------------------- fontes da prévia
F = RAIZ / "fontes"
for _nome, _arq in [("Work Sans", "WorkSans-VF.ttf"), ("Work Sans Italic", "WorkSans-Italic-VF.ttf"),
                    ("Alegreya", "Alegreya-VF.ttf"), ("Alegreya Italic", "Alegreya-Italic-VF.ttf"),
                    ("Gladly Mailed", M["previa_substituta"]["Gladly Mailed/Regular"])]:
    pdfmetrics.registerFont(TTFont(_nome, str(F / _arq)))


def fonte(est):
    e = EST[est]
    nome = e["fonte"] + (" Italic" if "Italic" in e.get("estilo", "") else "")
    return nome if nome in pdfmetrics.getRegisteredFontNames() else e["fonte"]


def medida(est, corpo=None):
    e = EST[est]
    return fonte(est), (corpo or e["corpo"]), e["entrelinha"]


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


# ------------------------------------------------------------------------------------------- imagens (vínculos)
def print_planilha(arq, aba, destino):
    """Print da aba como a planilha original (LibreOffice → PDF → PNG 300 dpi, margem branca aparada)."""
    import subprocess
    import tempfile
    wb = openpyxl.load_workbook(RAIZ / arq)
    for nome in list(wb.sheetnames):
        if nome != aba:
            del wb[nome]
    ws = wb[aba]
    cel = [(c.row, c.column) for r in ws.iter_rows() for c in r if c.value not in (None, "")]
    for mr in ws.merged_cells.ranges:
        if any(mr.min_row <= r_ <= mr.max_row and mr.min_col <= c_ <= mr.max_col for r_, c_ in cel):
            cel += [(mr.max_row, mr.max_col)]
    r0, r1 = min(r for r, _ in cel), max(r for r, _ in cel)
    c0, c1 = min(c for _, c in cel), max(c for _, c in cel)
    ws.print_area = f"{get_column_letter(c0)}{r0}:{get_column_letter(c1)}{r1}"   # só a área com conteúdo
    ws.page_setup.orientation = "landscape"
    if P.get("ajustes"):   # ajuste 3: tamanho REAL (100 %) em papel A2, para medir o corpo do texto na página
        ws.page_setup.paperSize = 66
        ws.page_setup.scale = 100
        ws.sheet_properties.pageSetUpPr.fitToPage = False
    else:
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.gridLines = False
    ws.page_margins.left = ws.page_margins.right = ws.page_margins.top = ws.page_margins.bottom = 0.2
    ws.oddHeader.center.text = ws.oddFooter.center.text = ""
    with tempfile.TemporaryDirectory() as d:
        x = pathlib.Path(d) / "aba.xlsx"
        wb.save(x)
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", d, str(x)],
                       check=True, capture_output=True)
        doc = pymupdf.open(pathlib.Path(d) / "aba.pdf")
        corpos = [s["size"] for pg in doc for b in pg.get_text("dict")["blocks"] if b["type"] == 0
                  for ln in b["lines"] for s in ln["spans"] if s["text"].strip()]
        (pathlib.Path(str(destino) + ".json")).write_text(json.dumps({"corpo_min": min(corpos), "paginas": len(doc)}))
        partes = []
        for pg in doc:   # planilha comprida: as páginas do print são emendadas na ordem
            pix = pg.get_pixmap(dpi=300)
            im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            g = im.convert("L").point(lambda v: 255 if v < 250 else 0)
            if g.getbbox():
                partes.append(im.crop((0, g.getbbox()[1], im.width, g.getbbox()[3])))
    im = Image.new("RGB", (partes[0].width, sum(p_.height for p_ in partes)), "white")
    y = 0
    for p_ in partes:
        im.paste(p_, (0, y))
        y += p_.height
    g = im.convert("L").point(lambda v: 255 if v < 250 else 0)
    im.crop(g.getbbox()).save(destino, "PNG", dpi=(300, 300))


def link(spec):
    """Prepara o arquivo vinculado em LINKS.
    pdf:<arq>#<p>        página inteira a 200 dpi, SEM o texto (o texto volta como Anotacao viva)
    pdf:<arq>#<p>!apara  idem, aparando a margem branca da página (o texto continua no lugar, como Anotacao)
    xls:<arq>#<aba>      print da planilha original (PNG 300 dpi)
    arq:<arquivo>        cópia do arquivo
    Devolve dict(nome, gw, gh [pt], fmt, arq, px, textos=[linhas do PDF, coordenadas em pt da imagem])."""
    tipo, resto = spec.split(":", 1)
    textos = []
    if tipo == "xls":
        arq, aba = resto.split("#")
        nome = f"{pathlib.Path(arq).stem}_{re.sub(r'[^A-Za-z0-9]+', '_', aba)}{'_100' if P.get('ajustes') else ''}.png"
        destino = LINKS / nome
        if not destino.exists():
            print_planilha(arq, aba, destino)
        dpi = 300
        meta = pathlib.Path(str(destino) + ".json")
        if meta.exists():
            textos = json.loads(meta.read_text())   # corpo_min (pt, a 100 %)
    elif tipo == "pdf":
        arq, pag = resto.split("#")
        apara = pag.endswith("!apara")
        pag = int(pag.replace("!apara", ""))
        nome = f"{pathlib.Path(arq).stem}_p{pag}{'_ap' if apara else ''}.jpg"
        destino = LINKS / nome
        doc = pymupdf.open(RAIZ / arq)
        pg = doc[pag - 1]
        for b in pg.get_text("dict")["blocks"]:
            if b["type"] != 0:
                continue
            for ln in b["lines"]:
                t = "".join(s["text"] for s in ln["spans"])
                if not t.strip() or t.strip() in P.get("remover", []):
                    continue
                s0 = max(ln["spans"], key=lambda s: len(s["text"].strip()))
                cor = s0["color"]
                rgb = ((cor >> 16) & 255, (cor >> 8) & 255, cor & 255)
                textos.append({"texto": CORRIGE(t.strip()), "origem": ln["spans"][0]["origin"], "dir": ln["dir"],
                               "corpo": s0["size"], "bbox": ln["bbox"], "claro": sum(rgb) / 3 > 170})
        corte = (0, 0)
        for b in pg.get_text("dict")["blocks"]:
            if b["type"] == 0:
                for ln in b["lines"]:
                    for s in ln["spans"]:
                        pg.add_redact_annot(pymupdf.Rect(s["bbox"]), fill=False)
        pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=0, text=0)
        pix = pg.get_pixmap(dpi=200)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        if apara:  # tira só a margem branca (conta o desenho E o texto, que volta como Anotacao)
            g = im.convert("L").point(lambda v: 255 if v < 245 else 0)
            x0, y0, x1, y1 = g.getbbox()
            k = 200 / 72
            for t in textos:
                bx = t["bbox"]
                x0, y0 = min(x0, int(bx[0] * k)), min(y0, int(bx[1] * k))
                x1, y1 = max(x1, int(bx[2] * k) + 1), max(y1, int(bx[3] * k) + 1)
            x0, y0 = max(0, x0 - 10), max(0, y0 - 10)
            x1, y1 = min(im.width, x1 + 10), min(im.height, y1 + 10)
            im = im.crop((x0, y0, x1, y1))
            corte = (x0 / k, y0 / k)
        for t in textos:
            t["origem"] = (t["origem"][0] - corte[0], t["origem"][1] - corte[1])
            b = t["bbox"]
            t["bbox"] = (b[0] - corte[0], b[1] - corte[1], b[2] - corte[0], b[3] - corte[1])
        if not destino.exists():
            im.save(destino, "JPEG", quality=92, dpi=(200, 200))
        dpi = 200
    else:
        origem = RAIZ / resto
        nome = origem.name
        destino = LINKS / nome
        if not destino.exists():
            shutil.copy2(origem, destino)
        dpi = float((Image.open(destino).info.get("dpi") or (72, 72))[0]) or 72
    im = Image.open(destino)
    fmt = "$ID/Portable Network Graphics (PNG)" if nome.lower().endswith(".png") else "$ID/JPEG"
    return {"nome": nome, "gw": im.size[0] * 72 / dpi, "gh": im.size[1] * 72 / dpi, "fmt": fmt, "arq": destino,
            "px": im.size, "textos": textos if isinstance(textos, list) else [],
            "corpo_min": textos.get("corpo_min") if isinstance(textos, dict) else None}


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


def ponto_spread(x_mm, y_mm, n):
    ox = 0 if lado(n) == "esquerda" else W_MM
    return (x_mm + ox) * PT - W, y_mm * PT - H / 2


def caminho(x0, y0, x1, y1):
    pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    a = "".join(f'<PathPointType Anchor="{f(x)} {f(y)}" LeftDirection="{f(x)} {f(y)}" RightDirection="{f(x)} {f(y)}"/>'
                for x, y in pts)
    return (f'<Properties><PathGeometry><GeometryPathType PathOpen="false"><PathPointArray>{a}'
            '</PathPointArray></GeometryPathType></PathGeometry></Properties>')


def colocar(box, lk, caber, topo=False):
    """Encaixe proporcional (caber) ou preenchimento: escala (mm por pt da imagem) e canto sup. esq. em mm."""
    x0, y0, x1, y1 = box
    esc = (min if caber else max)((x1 - x0) / lk["gw"], (y1 - y0) / lk["gh"])
    w, h = lk["gw"] * esc, lk["gh"] * esc
    return esc, (x0 + x1) / 2 - w / 2, (y0 if topo else (y0 + y1) / 2 - h / 2)


def notas_da_prancha(lk, esc, ix, iy):
    """Texto do PDF → itens 'nota' (Anotacao viva) na posição original, corpo proporcional ao original."""
    out = []
    for t in lk["textos"]:
        ox, oy = t["origem"]
        out.append({"tipo": "nota", "texto": t["texto"], "corpo": round(t["corpo"] * esc * PT, 1),
                    "base": (ix + ox * esc, iy + oy * esc), "dir": t["dir"], "claro": t["claro"],
                    "larg": max(abs(t["bbox"][2] - t["bbox"][0]), abs(t["bbox"][3] - t["bbox"][1])) * esc})
    return out


# ------------------------------------------------------------------------------------------- textos (stories)
STORIES = {}


def cr(txt, attrs="", props=""):
    partes = txt.split("\n")
    out = []
    for i, p in enumerate(partes):
        if p:
            out.append(f"<Content>{escape(p)}</Content>")
        if i < len(partes) - 1:
            out.append("<Br/>")
    pr = f"<Properties>{props}</Properties>" if props else ""
    return f'<CharacterStyleRange AppliedCharacterStyle="{SEM_CS}"{attrs}>{pr}{"".join(out)}</CharacterStyleRange>'


def psr(paras):
    """paras: [(texto, estilo, {aln, corpo, cor})] → ParagraphStyleRanges."""
    out = []
    for k, (txt, est, op) in enumerate(paras):
        a = f' Justification="{ALN[op["aln"]]}"' if op.get("aln") else ""
        c = f' PointSize="{f(op["corpo"])}"' if op.get("corpo") else ""
        if op.get("cor"):
            c += f' FillColor="{op["cor"]}"'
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


def quadro_texto(r, sid, camada="Conteúdo", vertical="TopAlign", prev="n", prox="n", fid=None, transf=None):
    return (f'<TextFrame Self="{fid or novo("tf")}" ParentStory="{sid}" PreviousTextFrame="{prev}" NextTextFrame="{prox}" '
            f'ContentType="TextType" ItemLayer="{CAMADA[camada]}" FillColor="Swatch/None" StrokeColor="Swatch/None" '
            f'StrokeWeight="0" ItemTransform="{transf or "1 0 0 1 0 0"}">{caminho(*r)}'
            f'<TextFramePreference TextColumnCount="1" FirstBaselineOffset="CapHeight" VerticalJustification="{vertical}" '
            'InsetSpacing="0 0 0 0"/></TextFrame>')


def quadro_imagem(r_frame, lk, img_tl_pt, esc_pt, rot=None, mescla=None):
    """r_frame: quadro (pt spread); img_tl_pt: canto sup. esq. da imagem (pt spread); esc_pt: escala."""
    x0, y0, x1, y1 = r_frame
    if rot:   # quadro girado em torno do centro (papel com fita da p.147)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        hw, hh = (x1 - x0) / 2, (y1 - y0) / 2
        if rot == "90":
            geo, tr = caminho(-hh, -hw, hh, hw), f"0 -1 1 0 {f(cx)} {f(cy)}"
        else:
            a = "-1" if rot == "180" else "1"
            geo, tr = caminho(-hw, -hh, hw, hh), f"{a} 0 0 -1 {f(cx)} {f(cy)}"
        tx, ty = -lk["gw"] * esc_pt / 2, -lk["gh"] * esc_pt / 2
    else:
        geo, tr = caminho(*r_frame), "1 0 0 1 0 0"
        tx, ty = img_tl_pt
    img = (f'<Image Self="{novo("im")}" ItemTransform="{f(esc_pt)} 0 0 {f(esc_pt)} {f(tx)} {f(ty)}">'
           f'<Properties><GraphicBounds Left="0" Top="0" Right="{f(lk["gw"])}" Bottom="{f(lk["gh"])}"/></Properties>'
           f'<Link Self="{novo("lk")}" LinkResourceURI="{P["links_uri"]}{lk["nome"].replace(" ", "%20")}" '
           f'LinkResourceFormat="{lk["fmt"]}" StoredState="Normal" LinkClassID="35906" LinkClientID="257"/></Image>')
    transp = f'<TransparencySetting><BlendingSetting BlendMode="{mescla}"/></TransparencySetting>' if mescla else ""
    return (f'<Rectangle Self="{novo("r")}" ItemLayer="{CAMADA["Conteúdo"]}" ContentType="GraphicType" '
            f'FillColor="Swatch/None" StrokeColor="Swatch/None" StrokeWeight="0" ItemTransform="{tr}">{geo}{transp}{img}</Rectangle>')


# ------------------------------------------------------------------------------------------- tabelas (formato original)
PADRAO_FONTE = 10.0   # corpo padrão do Planilhas Google


def cor_hex(c):
    try:
        v = c.rgb
    except Exception:
        return None
    if not isinstance(v, str) or len(v) != 8 or v[:2] == "00":
        return None
    return v[2:].upper()


def planilha(spec):
    """Lê a aba com mesclagens e formatação. Devolve (grade, larguras relativas)."""
    wb = openpyxl.load_workbook(RAIZ / spec["arquivo"], data_only=True)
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
    if spec.get("linhas"):
        a, b = spec["linhas"]
        linhas = [r for r in linhas if a <= r <= b]
    if spec.get("colunas"):
        a, b = spec["colunas"]
    else:
        a, b = 1, ws.max_column
    cols = sorted({c for r in linhas for c in range(a, b + 1)
                   if txt(ws.cell(r, c).value) and cobre.get((r, c), (r, c))[:2] == (r, c)})
    fim_col = max([cols[-1]] + [m[3] for k, m in cobre.items() if k[0] in linhas and m[1] in cols])
    largs = []
    for j, c in enumerate(cols):
        ate = cols[j + 1] - 1 if j + 1 < len(cols) else fim_col
        largs.append(sum((ws.column_dimensions[get_column_letter(k)].width or 13) for k in range(c, ate + 1)))
    grade = []
    for r in linhas:
        lin = []
        for c in cols:
            m = cobre.get((r, c))
            if m and (m[0], m[1]) != (r, c):
                lin.append(None)
                continue
            rs = sum(1 for rr in linhas if m and m[0] <= rr <= m[2]) if m else 1
            cs = sum(1 for cc in cols if m and m[1] <= cc <= m[3]) if m else 1
            cel = ws.cell(r, c)
            fundo = cor_hex(cel.fill.fgColor) if cel.fill and cel.fill.fill_type == "solid" else None
            if fundo == "FFFFFF":
                fundo = None
            b_ = cel.border
            lin.append({"t": txt(cel.value), "rs": rs, "cs": cs, "fundo": fundo,
                        "fonte": cel.font.name or "Arial", "corpo": float(cel.font.sz or PADRAO_FONTE),
                        "negrito": bool(cel.font.b), "italico": bool(cel.font.i),
                        "cor": cor_hex(cel.font.color) if cel.font.color else None,
                        "h": cel.alignment.horizontal or ("right" if isinstance(cel.value, (int, float)) else "left"),
                        "v": cel.alignment.vertical or "bottom",
                        "bordas": {k: bool(getattr(getattr(b_, k), "style", None)) for k in ("top", "bottom", "left", "right")}})
        grade.append(lin)
    return grade, largs


def cor_idml(hexa):
    if not hexa:
        return None
    nome = f"Tab {hexa}"
    CORES_NOVAS[nome] = tuple(int(hexa[i:i + 2], 16) for i in (0, 2, 4))
    return f"Color/{nome}"


H_ALN = {"center": "CenterAlign", "right": "RightAlign", "left": "LeftAlign", "general": "LeftAlign",
         "centerContinuous": "CenterAlign", "justify": "LeftJustified"}
V_ALN = {"center": "CenterAlign", "top": "TopAlign", "bottom": "BottomAlign"}


def tabela_xml(grade, larg_mm, cab):
    tid = novo("tb")
    est = V3["prancha"]["tabela"]["estilo"]
    ins = f(V3["prancha"]["tabela"]["margem_celula_mm"] * PT)
    linhas, cols = len(grade), len(grade[0])
    rows = "".join(f'<Row Self="{tid}Row{i}" Name="{i}" MinimumHeight="{f(4 * PT)}" AutoGrow="true"/>' for i in range(linhas))
    colx = "".join(f'<Column Self="{tid}Column{j}" Name="{j}" SingleColumnWidth="{f(w * PT)}"/>' for j, w in enumerate(larg_mm))
    cels = []
    for i, lin in enumerate(grade):
        for j, c in enumerate(lin):
            if c is None:
                continue
            bd = c["bordas"]
            borda = "".join(f'{k}EdgeStrokeWeight="{"0.5" if bd[k.lower()] else "0"}" {k}EdgeStrokeColor="Color/Black" '
                            for k in ("Top", "Bottom", "Left", "Right"))
            fundo = cor_idml(c["fundo"])
            fill = f'FillColor="{fundo}" FillTint="100" ' if fundo else 'FillColor="Swatch/None" '
            cor = cor_idml(c["cor"]) if c["cor"] and c["cor"] != "000000" else None
            attrs = f' PointSize="{f(c["corpo"])}" Leading="{f(round(c["corpo"] * 1.2, 1))}"'
            estilo_f = "Bold" if c["negrito"] else "Regular"
            if c["italico"]:
                estilo_f = "Bold Italic" if c["negrito"] else "Italic"
            attrs += f' FontStyle="{estilo_f}"'
            if cor:
                attrs += f' FillColor="{cor}"'
            props = f'<AppliedFont type="string">{escape(c["fonte"])}</AppliedFont>'
            cels.append(
                f'<Cell Self="{tid}i{j}_{i}" Name="{j}:{i}" RowSpan="{c["rs"]}" ColumnSpan="{c["cs"]}" '
                f'AppliedCellStyle="CellStyle/$ID/[None]" AppliedCellStylePriority="0" {fill}'
                f'TopInset="{ins}" BottomInset="{ins}" LeftInset="{ins}" RightInset="{ins}" '
                f'VerticalJustification="{V_ALN.get(c["v"], "BottomAlign")}" {borda}>'
                f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{est}" Justification="{H_ALN.get(c["h"], "LeftAlign")}">'
                f'{cr(c["t"], attrs, props)}</ParagraphStyleRange></Cell>')
    return (f'<Table Self="{tid}" HeaderRowCount="{cab}" FooterRowCount="0" BodyRowCount="{linhas - cab}" ColumnCount="{cols}" '
            'AppliedTableStyle="TableStyle/$ID/[Basic Table]" TableDirection="LeftToRightDirection" '
            'TopBorderStrokeWeight="0" BottomBorderStrokeWeight="0" LeftBorderStrokeWeight="0" RightBorderStrokeWeight="0">'
            f'{rows}{colx}{"".join(cels)}</Table>')


def pdf_fonte(c):
    """Prévia: Helvetica do reportlab no lugar de Helvetica Neue/Arial."""
    if c["negrito"] and c["italico"]:
        return "Helvetica-BoldOblique"
    if c["negrito"]:
        return "Helvetica-Bold"
    if c["italico"]:
        return "Helvetica-Oblique"
    return "Helvetica"


def alturas_linhas(grade, larg_mm):
    ins = V3["prancha"]["tabela"]["margem_celula_mm"] * PT
    xs = [0]
    for w in larg_mm:
        xs.append(xs[-1] + w * PT)
    alt = []
    for lin in grade:
        h = 4 * PT
        for j, c in enumerate(lin):
            if c and c["rs"] == 1:
                w = xs[j + c["cs"]] - xs[j] - 2 * ins
                nl = len(quebra(c["t"], pdf_fonte(c), c["corpo"], w))
                h = max(h, nl * c["corpo"] * 1.2 + 2 * ins)
        alt.append(h)
    return alt, xs


# ------------------------------------------------------------------------------------------- resolver o plano
def historia(nome):
    h = P["historias"][nome]
    t = (RAIZ / h["fonte"]).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    i = t.index(h["de"])
    j = t.index(h["ate"], i)
    return [p.strip() for p in t[i:j].split("\n") if p.strip()], h["estilo"]


HIST = {k: historia(k) for k in P.get("historias", {})}
PAGS = []
N = [PRIMEIRA]


def fluxo(h):
    """Distribui o texto da história pelos quadros em ordem (ponteiro por palavra, como o InDesign encadeia)."""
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


def titulo_prancha(it, x0, x1):
    m = V3["prancha"]["titulo"]
    paras = []
    if it.get("sobre"):
        paras.append((it["sobre"], m["sobre"], {}))
    paras.append((it["titulo"].replace("\r", "\n"), m["estilo"], {"corpo": m["corpo"]}))
    return {"tipo": "texto", "box": [x0, m["y"][0], x1, m["y"][1]], "paras": paras, "vertical": "base"}


def imagem_item_90(box, lk, mescla=None):
    """Prancha paisagem girada 90° (anti-horário: vira-se o livro no sentido horário para ler), o maior possível na caixa."""
    x0, y0, x1, y1 = box
    esc = min((x1 - x0) / lk["gh"], (y1 - y0) / lk["gw"])
    w, h = lk["gw"] * esc, lk["gh"] * esc          # medidas da imagem sem girar
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    fr = [cx - h / 2, cy - w / 2, cx + h / 2, cy + w / 2]
    out = [{"tipo": "imagem", "box": fr, "link": lk, "esc": esc, "img": (fr[0], fr[1]), "mescla": mescla, "rot": "90"}]
    for n_ in notas_da_prancha(lk, esc, 0, 0):
        u, v = n_["base"]
        dx, dy = u - w / 2, v - h / 2
        n_["base"] = (cx + dy, cy - dx)
        cs, sn = n_["dir"]
        n_["dir"] = (sn, -cs)
        out.append(n_)
    return out


def legenda_item(img, texto):
    """Ajuste 1 (04/12): legenda SOBRE a imagem — mesmo canto, recuo e respiro no projeto inteiro."""
    x0, y0, x1, y1 = img
    fnt, corpo, lead = medida(LEG["estilo"])
    rec, res = LEG["recuo_mm"], LEG["respiro_mm"]
    larg_max = (x1 - x0 - 2 * rec - 2 * res) * PT
    linhas = quebra(texto, fnt, corpo, larg_max)
    w = max(pdfmetrics.stringWidth(ln_, fnt, corpo) for ln_ in linhas) / PT + 2 * res + 0.6
    h = (corpo * 0.75 + lead * (len(linhas) - 1) + corpo * 0.3) / PT + 2 * res
    bx = [x0 + rec, y1 - rec - h, x0 + rec + w, y1 - rec]
    return {"tipo": "legenda", "box": bx, "texto": texto, "linhas": linhas}


def imagem_item(box, lk, caber, topo=False, mescla=None):
    esc, ix, iy = colocar(box, lk, caber, topo)
    e = {"tipo": "imagem", "box": box, "link": lk, "esc": esc, "img": (ix, iy), "mescla": mescla}
    return [e] + notas_da_prancha(lk, esc, ix, iy)


def nova_pagina(mestre, final):
    pg = {"n": N[0], "final": final, "mestre": mestre, "itens": []}
    if FUNDOS:   # fundos dela: por modelo (divisão, moodboard) e por "mundo" do personagem
        fx = M["fundos"]["por_modelo"].get(CUR.get("mod"))
        ciclo = M["fundos"].get("intercalar")
        ant = PAGS[-1].get("fundos") if PAGS else None
        if fx is not None and not (ciclo and fx and list(fx) == ant):
            pg["fundos"] = list(fx)
        elif ciclo:   # alterna pelo nº da página (contínuo entre as seções); nunca igual à página anterior
            k = N[0] % len(ciclo)
            if list(ciclo[k]) == ant:
                k = (k + 1) % len(ciclo)
            pg["fundos"] = list(ciclo[k])
        else:
            pg["fundos"] = list(M["fundos"]["por_mundo"].get(CUR.get("it", {}).get("mundo"), []))
    PAGS.append(pg)
    N[0] += 1
    return pg


MESCLA = M["fundos"].get("mescla_pranchas") if FUNDOS else V3["prancha"].get("mescla")
for it in P["paginas"]:
    mod = it["modelo"]
    CUR.update(mod=mod, it=it)
    final = it.get("final")
    if mod == "P4_par":
        if N[0] % 2:
            AVISOS.append(f"P4 cairia em página ímpar ({N[0]}); o par precisa começar em página par")
        lk = link(it["imagens"][0])
        m = V3["P4_par"]
        b = m["imagem"]["box"]
        esc, ix, iy = colocar(b, lk, False)
        e = {"tipo": "imagem", "box": b, "link": lk, "esc": esc, "img": (ix, iy), "spread": True}
        pg = nova_pagina(m["mestre"], final)
        pg["itens"].append(e)
        pg2 = nova_pagina(m["mestre"], final + 1 if final else None)
        pg2["previa_extra"] = [e]
    elif mod == "M10_signo":
        m = V3[mod]
        srcs = it["imagens"]
        legs = it.get("legendas") or [None] * len(srcs)
        grupos = it.get("por_pagina") or [2] * ((len(srcs) + 1) // 2)
        k = 0
        for gi, ng in enumerate(grupos):   # mais imagens que o modelo comporta → nova página do MESMO modelo
            pg = nova_pagina(m["mestre"], final if gi == 0 else None)
            if it.get("fundos") is not None:
                pg["fundos"] = list(it["fundos"])
            nn = pg["n"]
            paras = []
            sobre = (it.get("sobre_paginas") or [None] * len(grupos))[gi]
            if sobre:
                paras.append((sobre, V3["prancha"]["titulo"]["sobre"], {"aln": m["titulo"]["alinhamento"]}))
            paras.append((it["titulo"], m["titulo"]["estilo"], {"corpo": m["titulo"]["corpo"], "aln": m["titulo"]["alinhamento"]}))
            pg["itens"].append({"tipo": "texto", "box": espelha(m["titulo"]["box"], nn), "vertical": "base", "paras": paras})
            caixas = m["imagens"] if ng == 2 else [[m["imagens"][0][0], m["imagens"][0][1], m["imagens"][0][2], m["imagens"][1][3]]]
            for b in caixas:
                lk = link(srcs[k])
                itens = imagem_item(espelha(b, nn), lk, True)   # inteira: encaixe proporcional, sem recorte
                pg["itens"] += itens
                if LEG and P.get("ajustes"):
                    im0 = itens[0]
                    r = [im0["img"][0], im0["img"][1], im0["img"][0] + lk["gw"] * im0["esc"], im0["img"][1] + lk["gh"] * im0["esc"]]
                    pg["itens"].append(legenda_item(r, legs[k] or LEG["sem_legenda"]))
                k += 1
            if it.get("anotacao") and gi == 0:
                a = m["anotacao"]
                pg["itens"].append({"tipo": "texto", "box": espelha(a["box"], nn),
                                    "paras": [(it["anotacao"].replace("\r", "\n"), a["estilo"], {"aln": a["alinhamento"]})]})
    elif mod in ("M6_divisao", "P5_equipe", "M2_divisao_texto"):
        m = V3[mod]
        pg = nova_pagina(m["mestre"], final)
        nn = pg["n"]
        pg["itens"].append({"tipo": "texto", "box": espelha(m["titulo"]["box"], nn),
                            "paras": [(it["titulo"].replace("\r", "\n"), m["titulo"]["estilo"], {})]})
        if mod == "P5_equipe":
            fun, nom = m["texto"]["estilos"]
            paras = []
            for linha in (RAIZ / it["equipe"]["fonte"]).read_text(encoding="utf-8").splitlines():
                if ":" in linha:
                    a, b = linha.split(":", 1)
                    paras += [(a + ":", fun, {}), (b.strip(), nom, {})]
            pg["itens"].append({"tipo": "texto", "box": espelha(m["texto"]["box"], nn), "paras": paras})
        if mod == "M2_divisao_texto":
            pg["itens"].append({"tipo": "historia", "box": espelha(m["texto"]["box"], nn), "historia": it["historia"]})
    elif mod == "M3_texto":
        m = V3[mod]
        pg = nova_pagina(m["mestre"], final)
        pg["itens"].append({"tipo": "historia", "box": espelha(m["texto"]["box"], pg["n"]), "historia": it["historia"]})
        while it.get("continua") and fluxo(it["historia"])[1] > 0:   # regra 5: continua no MESMO modelo
            pg = nova_pagina(m["mestre"], None)
            pg["itens"].append({"tipo": "historia", "box": espelha(m["texto"]["box"], pg["n"]), "historia": it["historia"]})
    elif mod == "M5_moodboard":
        m = V3[mod]
        pg = nova_pagina(m["mestre"], final)
        nn = pg["n"]
        pg["itens"] += imagem_item(espelha(m["imagem"]["box"], nn), link(it["imagens"][0]), True, mescla=MESCLA)
        # p.147 (direita): papel girado 180°. Na esquerda, espelhar a página = girar 180° + espelhar → inverter na vertical
        lk = link("arq:indesign/arte/links/fundos/" + m["papel"]["arquivo"])
        b = espelha(m["papel"]["box"], nn)
        esc, ix, iy = colocar(b, lk, False)
        pg["itens"].append({"tipo": "imagem", "box": b, "link": lk, "esc": esc, "img": (ix, iy),
                            "rot": "180" if lado(nn) == "direita" else "vertical"})
        pg["itens"].append({"tipo": "texto", "box": espelha(m["titulo"]["box"], nn),
                            "paras": [(it["titulo"], m["titulo"]["estilo"], {"aln": aln_lado(m["titulo"]["alinhamento"], nn)})]})
    elif mod in ("P1", "P2"):
        m = V3["prancha"]
        lks = [link(s) for s in it["imagens"]]
        por_pag = 1 if mod == "P1" else 2
        for k0 in range(0, len(lks), por_pag):      # mais pranchas que o modelo comporta → nova página do MESMO modelo
            pg = nova_pagina(m["mestre"], final if k0 == 0 else None)
            nn = pg["n"]
            if mod == "P1":
                col = espelha(m["P1_coluna"], nn)
                pg["itens"].append(titulo_prancha(it, col[0], col[0] + 170))
                itens = imagem_item(col, lks[k0], True, topo=bool(it.get("anotacao")), mescla=MESCLA)
                pg["itens"] += itens
                if it.get("anotacao") and k0 == 0:   # nota do doc/capa (ex.: "*Referente à cena 2 (FMT1)") no pé da coluna
                    fim = itens[0]["img"][1] + itens[0]["link"]["gh"] * itens[0]["esc"] + 2
                    if col[3] - fim < 8:
                        AVISOS.append(f"p{nn}: pouco espaço para a anotação ({col[3] - fim:.1f} mm)")
                    pg["itens"].append({"tipo": "texto", "box": [col[0], fim, col[2], col[3]],
                                        "paras": [(it["anotacao"], NOTA["estilo"], {"aln": aln_lado("esquerda", nn)})]})
            else:
                x0, y0, x1, y1 = espelha(m["P2_mancha"], nn)
                pg["itens"].append(titulo_prancha(it, x0, x1))
                grupo = lks[k0:k0 + 2]
                if it.get("grande") and len(grupo) == 1:
                    lk = grupo[0]
                    normal = min((x1 - x0) / lk["gw"], (y1 - y0) / lk["gh"])
                    girada = min((x1 - x0) / lk["gh"], (y1 - y0) / lk["gw"])
                    if girada > normal:
                        pg["itens"] += imagem_item_90([x0, y0, x1, y1], lk, mescla=MESCLA)
                        continue
                if it.get("grande"):   # paletas: aparadas, o maior possível na mancha, bloco centralizado na altura
                    larg = x1 - x0
                    hs = [min(larg * lk["gh"] / lk["gw"], (y1 - y0 - m["P2_espaco"] * (len(grupo) - 1)) / len(grupo)) for lk in grupo]
                    yy = y0 + (y1 - y0 - sum(hs) - m["P2_espaco"] * (len(grupo) - 1)) / 2
                    for lk, h_ in zip(grupo, hs):
                        pg["itens"] += imagem_item([x0, yy, x1, yy + h_], lk, True, mescla=MESCLA)
                        yy += h_ + m["P2_espaco"]
                    continue
                alt = (y1 - y0 - m["P2_espaco"]) / 2
                for k, lk in enumerate(grupo):
                    yy = y0 + k * (alt + m["P2_espaco"])
                    pg["itens"] += imagem_item([x0, yy, x1, yy + alt], lk, True, topo=True, mescla=MESCLA)
    elif mod == "P3":   # tabela = PRINT da planilha original; ajuste 3 (04/12): corpo ≥ 8 pt, girada 90° se precisar
        m = V3["prancha"]
        tb = it["tabela"]
        lk = link(f"xls:{tb['arquivo']}#{tb['aba']}")
        pg = nova_pagina(m["mestre"], final)
        box = espelha(m["P3_tabela"], pg["n"])
        wmm, hmm = lk["gw"] / PT, lk["gh"] / PT          # tamanho real (100 %) quando ajustes=on
        if not (P.get("ajustes") and lk.get("corpo_min")):
            pg["itens"].append(titulo_prancha(it, box[0], box[2]))
            h_ = min((box[2] - box[0]) * lk["gh"] / lk["gw"], box[3] - box[1])
            pg["itens"] += imagem_item([box[0], box[1], box[2], box[1] + h_], lk, True, topo=True, mescla=MESCLA)
        else:
            A = M["ajustes_aprovacao"]["tabela"]
            cmin = lk["corpo_min"]
            s_pe = min((box[2] - box[0]) / wmm, (box[3] - box[1]) / hmm, A["escala_max"])
            if cmin * s_pe >= A["corpo_min_pt"]:
                pg["itens"].append(titulo_prancha(it, box[0], box[2]))
                h_ = hmm * s_pe
                pg["itens"] += imagem_item([box[0], box[1], box[0] + wmm * s_pe, box[1] + h_], lk, True, topo=True, mescla=MESCLA)
                pg["corpo_tabela"] = round(cmin * s_pe, 1)
            else:   # página deitada: título e tabela girados 90° (lê-se virando o livro no sentido horário)
                X0, Y0, X1, Y1 = espelha(V3["M3_texto"]["texto"]["box"][:2] + [195.0, 274.2], pg["n"])
                L, V = Y1 - Y0, X1 - X0
                tv, ti = A["deitada_titulo_mm"], A["deitada_tabela_y_mm"]
                s_dt = min(L / wmm, (V - ti) / hmm, A["escala_max"])
                if cmin * s_dt < A["corpo_min_pt"]:
                    AVISOS.append(f"p{pg['n']}: {tb['aba']}: mesmo deitada fica {cmin * s_dt:.1f} pt — precisa dividir")
                paras = ([(it["sobre"], m["titulo"]["sobre"], {})] if it.get("sobre") else []) + \
                    [(it["titulo"].replace("\r", "\n"), m["titulo"]["estilo"], {"corpo": m["titulo"]["corpo"]})]
                pg["itens"].append({"tipo": "texto", "rot90": (X0, Y1, L, tv), "paras": paras, "vertical": "base",
                                    "box": [0, 0, L, tv]})
                w_, h_ = wmm * s_dt, hmm * s_dt
                fr = [X0 + ti, Y1 - w_, X0 + ti + h_, Y1]
                pg["itens"].append({"tipo": "imagem", "box": fr, "link": lk, "esc": s_dt / PT, "img": (fr[0], fr[1]),
                                    "mescla": MESCLA, "rot": "90"})
                pg["corpo_tabela"] = round(cmin * s_dt, 1)
    else:
        raise SystemExit(f"modelo desconhecido: {mod}")


# ------------------------------------------------------------------------------------------- prévia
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
    x0, y0, x1, y1 = box
    larg = (x1 - x0) * PT
    blocos = []
    for txt, est, op in paras:
        fnt, corpo, lead = medida(est, op.get("corpo"))
        for ln in quebra(txt, fnt, corpo, larg):
            blocos.append((ln, fnt, corpo, lead, op.get("aln") or EST[est].get("alinhamento")))
    if not blocos:
        return False
    total = blocos[0][2] * 0.7 + sum(b[3] for b in blocos[1:]) + blocos[-1][2] * 0.25
    topo = y_pdf(y0) if vertical != "base" else y_pdf(y1) + total
    y = topo - blocos[0][2] * 0.7
    c.setFillColorRGB(0, 0, 0)
    for k, (ln, fnt, corpo, lead, aln) in enumerate(blocos):
        if k:
            y -= lead
        c.setFont(fnt, corpo)
        if aln in ("centro", "CenterAlign"):
            c.drawCentredString((x0 + x1) / 2 * PT, y, ln)
        elif aln in ("direita", "RightAlign"):
            c.drawRightString(x1 * PT, y, ln)
        else:
            c.drawString(x0 * PT, y, ln)
    return total > (y1 - y0) * PT + 0.5


def desenha_tabela(c, box, grade, larg_mm):
    x0, y0, x1, y1 = box
    ins = V3["prancha"]["tabela"]["margem_celula_mm"] * PT
    alt, xs = alturas_linhas(grade, larg_mm)
    xs = [x0 * PT + v for v in xs]
    ys = [y_pdf(y0)]
    for h in alt:
        ys.append(ys[-1] - h)
    for i, lin in enumerate(grade):
        for j, cel in enumerate(lin):
            if cel is None:
                continue
            topo, base = ys[i], ys[i + cel["rs"]]
            esq, dir_ = xs[j], xs[j + cel["cs"]]
            if cel["fundo"]:
                c.setFillColorRGB(*[int(cel["fundo"][k:k + 2], 16) / 255 for k in (0, 2, 4)])
                c.rect(esq, base, dir_ - esq, topo - base, fill=1, stroke=0)
            c.setLineWidth(0.5)
            c.setStrokeColorRGB(0, 0, 0)
            bd = cel["bordas"]
            if bd["top"]:
                c.line(esq, topo, dir_, topo)
            if bd["bottom"]:
                c.line(esq, base, dir_, base)
            if bd["left"]:
                c.line(esq, base, esq, topo)
            if bd["right"]:
                c.line(dir_, base, dir_, topo)
            fnt = pdf_fonte(cel)
            ls = quebra(cel["t"], fnt, cel["corpo"], dir_ - esq - 2 * ins)
            lead = cel["corpo"] * 1.2
            bloco = len(ls) * lead
            if cel["v"] == "center":
                yy = (topo + base) / 2 + bloco / 2 - cel["corpo"] * 0.95
            elif cel["v"] == "top":
                yy = topo - ins - cel["corpo"] * 0.85
            else:
                yy = base + ins + bloco - cel["corpo"] * 0.95
            cor = cel["cor"] or "000000"
            c.setFillColorRGB(*[int(cor[k:k + 2], 16) / 255 for k in (0, 2, 4)])
            c.setFont(fnt, cel["corpo"])
            for ln in ls:
                if cel["h"] in ("center", "centerContinuous"):
                    c.drawCentredString((esq + dir_) / 2, yy, ln)
                elif cel["h"] == "right":
                    c.drawRightString(dir_ - ins, yy, ln)
                else:
                    c.drawString(esq + ins, yy, ln)
                yy -= lead
    return (ys[0] - ys[-1]) > (y1 - y0) * PT + 0.5


def nota_geom(e):
    """Quadro da anotação: (largura_mm, altura_mm, canto sup. esq. em mm, cos, sin)."""
    fnt = fonte(NOTA["estilo"])
    larg = max(e["larg"], pdfmetrics.stringWidth(e["texto"], fnt, e["corpo"]) / PT) * NOTA["folga_largura"] + 1
    alt = e["corpo"] * 1.35 / PT
    cs, sn = e["dir"]
    cap = e["corpo"] * 0.72 / PT
    bx, by = e["base"]
    return larg, alt, (bx + sn * cap, by - cs * cap), cs, sn


def previa(destino):
    fl = {h: fluxo(h) for h in HIST}
    c = canvas.Canvas(str(destino), pagesize=(W, H))
    graf = zb.read("Resources/Graphic.xml").decode("utf-8")
    cores = {f"Color/{m.group(1)}": tuple(int(float(v)) for v in m.group(2).split())
             for m in re.finditer(r'<Color Self="Color/([^"]+)" Model="Process" Space="RGB" ColorValue="([^"]+)"', graf)}
    for pg in PAGS:
        n_ = pg["n"]
        if FUNDOS:
            bg, falta = FUNDOS.raster(lado(n_), pg["mestre"], pg.get("fundos", []), 1.6, cores)
            buf = io.BytesIO()
            bg.save(buf, "JPEG", quality=85)
            buf.seek(0)
            c.drawImage(ImageReader(buf), 0, 0, W, H)
            pg["fundos_ausentes_previa"] = falta
        for e in pg["itens"] + pg.get("previa_extra", []):
            if e["tipo"] == "imagem":
                desloc = W_MM if (e.get("spread") and lado(n_) == "direita") else 0
                bx = [e["box"][0] - desloc, e["box"][1], e["box"][2] - desloc, e["box"][3]]
                esc = e["esc"]
                w, h = e["link"]["gw"] * esc, e["link"]["gh"] * esc
                ix, iy = e["img"][0] - desloc, e["img"][1]
                c.saveState()
                if e.get("mescla"):
                    c.setBlendMode(e["mescla"])
                pth = c.beginPath()
                pth.rect(bx[0] * PT, y_pdf(bx[3]), (bx[2] - bx[0]) * PT, (bx[3] - bx[1]) * PT)
                c.clipPath(pth, stroke=0, fill=0)
                if e.get("rot"):
                    c.translate((bx[0] + bx[2]) / 2 * PT, (y_pdf(bx[1]) + y_pdf(bx[3])) / 2)
                    if e["rot"] == "90":
                        c.rotate(90)
                    elif e["rot"] == "180":
                        c.rotate(180)
                    else:
                        c.scale(1, -1)
                    c.drawImage(leve(e["link"]["arq"]), -w * PT / 2, -h * PT / 2, w * PT, h * PT, mask="auto")
                else:
                    c.drawImage(leve(e["link"]["arq"]), ix * PT, y_pdf(iy + h), w * PT, h * PT, mask="auto")
                c.restoreState()
                if e.get("rot") in (None, "90"):
                    e["ppi"] = round(e["link"]["px"][0] / (w / 25.4))
            elif e["tipo"] == "nota":
                larg, alt, (ox, oy), cs, sn = nota_geom(e)
                c.saveState()
                c.translate(ox * PT, y_pdf(oy))
                c.rotate(-math.degrees(math.atan2(sn, cs)))
                c.setFont(fonte(NOTA["estilo"]), e["corpo"])
                c.setFillColorRGB(*((1, 1, 1) if e["claro"] else (0, 0, 0)))
                c.drawString(0, -e["corpo"] * 0.72, e["texto"])
                c.restoreState()
            elif e["tipo"] == "legenda":
                x0, y0, x1, y1 = e["box"]
                c.saveState()
                c.setFillColorRGB(*[v / 255 for v in cores[LEG["fundo"]]])
                c.rect(x0 * PT, y_pdf(y1), (x1 - x0) * PT, (y1 - y0) * PT, fill=1, stroke=0)
                fnt, corpo, lead = medida(LEG["estilo"])
                c.setFillColorRGB(0, 0, 0)
                c.setFont(fnt, corpo)
                yy = y_pdf(y0) - LEG["respiro_mm"] * PT - corpo * 0.75
                for ln_ in e["linhas"]:
                    c.drawString((x0 + LEG["respiro_mm"]) * PT, yy, ln_)
                    yy -= lead
                c.restoreState()
            elif e["tipo"] == "texto" and e.get("rot90"):
                X0, Y1, L, V = e["rot90"]
                c.saveState()
                c.translate(X0 * PT, y_pdf(Y1))
                c.rotate(90)
                desenha_paras(c, [0, H_MM, L, H_MM + V], e["paras"], e.get("vertical", "topo"))
                c.restoreState()
            elif e["tipo"] == "texto":
                if desenha_paras(c, e["box"], e["paras"], e.get("vertical", "topo")):
                    AVISOS.append(f"p{n_}: texto não cabe na caixa ({e['paras'][-1][0][:30]}…)")
            elif e["tipo"] == "tabela":
                if desenha_tabela(c, e["box"], e["grade"], e["larg"]):
                    AVISOS.append(f"p{n_}: tabela passou da margem inferior")
            elif e["tipo"] == "historia":
                h = e["historia"]
                x0, y0, x1, y1 = e["box"]
                fnt, corpo, lead = medida(HIST[h][1])
                y = y_pdf(y0) - corpo * 0.7
                c.setFont(fnt, corpo)
                c.setFillColorRGB(0, 0, 0)
                for ln, ultima in fl[h][0].get(id(e), []):
                    palavras = ln.split()
                    if not ultima and len(palavras) > 1:
                        livre = (x1 - x0) * PT - pdfmetrics.stringWidth(ln.replace(" ", ""), fnt, corpo)
                        gap = livre / (len(palavras) - 1)
                        xx = x0 * PT
                        for w_ in palavras:
                            c.drawString(xx, y, w_)
                            xx += pdfmetrics.stringWidth(w_, fnt, corpo) + gap
                    else:
                        c.drawString(x0 * PT, y, ln)
                    y -= lead
        fb = V3["folio"][lado(n_)]
        c.setFont("Work Sans", 14)
        c.setFillColorRGB(0, 0, 0)
        if lado(n_) == "esquerda":
            c.drawString(fb[0] * PT, y_pdf(fb[1]) - 10, str(n_))
        else:
            c.drawRightString(fb[2] * PT, y_pdf(fb[1]) - 10, str(n_))
        c.setFont("Work Sans", 7)
        c.setFillColorRGB(0.9, 0, 0.49)
        if FUNDOS:
            aus = pg.get("fundos_ausentes_previa")
            c.drawString(4 * PT, H - 4 * PT, f"PRÉVIA · pág. {n_} · mestre {pg['mestre']}" +
                         (f" · fundo sem cópia aqui (está no IDML): {', '.join(aus)}" if aus else ""))
        else:
            c.drawString(4 * PT, H - 4 * PT, f"PRÉVIA · pág. {n_} · mestre {pg['mestre']} (fundos e mestres não aparecem)")
        c.showPage()
    c.save()
    for h in HIST:
        if fl[h][1] > 0:
            AVISOS.append(f"história '{h}': sobram {fl[h][1]} palavras (overset)")


# ------------------------------------------------------------------------------------------- IDML (cópia + páginas novas)
def nota_xml(e, n_):
    larg, alt, (ox, oy), cs, sn = nota_geom(e)
    sx, sy = ponto_spread(ox, oy, n_)
    est = NOTA["estilo_claro"] if e["claro"] else NOTA["estilo"]
    op = {"corpo": e["corpo"]}
    if e["claro"]:
        op["cor"] = "Color/Paper"
    sid = story(psr([(e["texto"], est, op)]))
    tr = f"{f(cs)} {f(sn)} {f(-sn)} {f(cs)} {f(sx)} {f(sy)}"
    return quadro_texto((0, 0, larg * PT, alt * PT), sid, transf=tr)


def idml(destino):
    novos, frames_hist = [], {}
    for i in range(0, len(PAGS), 2):
        par = PAGS[i:i + 2]
        paginas, itens = [], []
        for pg in par:
            n_ = pg["n"]
            ox = -W if lado(n_) == "esquerda" else 0
            paginas.append(
                f'<Page Self="{novo("pg")}" Name="{n_}" AppliedAlternateLayout="{SECAO.group(1)}" AppliedMaster="{MESTRE[pg["mestre"]]}" '
                f'GeometricBounds="0 0 {f(H)} {f(W)}" ItemTransform="1 0 0 1 {f(ox)} {f(-H / 2)}" OverrideList="" '
                f'MasterPageTransform="1 0 0 1 0 0"><MarginPreference ColumnCount="1" ColumnGutter="12" '
                f'Top="{f(21.1 * PT)}" Bottom="{f(22.8 * PT)}" Left="{f(24.9 * PT)}" Right="{f(15.0 * PT)}"/></Page>')
            for nome in pg.get("fundos", []):
                itens.append(FUNDOS.xml(nome, lado(n_), lambda: novo("fu")))
            for e in pg["itens"]:
                if e["tipo"] == "imagem":
                    r = pt_spread(e["box"], n_, e.get("spread"))
                    tl = pt_spread([e["img"][0], e["img"][1], 0, 0], n_, e.get("spread"))[:2]
                    itens.append(quadro_imagem(r, e["link"], tl, e["esc"] * PT, e.get("rot"), e.get("mescla")))
                elif e["tipo"] == "nota":
                    itens.append(nota_xml(e, n_))
                elif e["tipo"] == "legenda":
                    sid = story(psr([(e["texto"], LEG["estilo"], {})]))
                    r = pt_spread(e["box"], n_)
                    ins = f(LEG["respiro_mm"] * PT)
                    itens.append(quadro_texto(r, sid).replace('FillColor="Swatch/None"', f'FillColor="{LEG["fundo"]}"', 1)
                                 .replace('InsetSpacing="0 0 0 0"', f'InsetSpacing="{ins} {ins} {ins} {ins}"', 1))
                elif e["tipo"] == "texto" and e.get("rot90"):
                    X0, Y1, L, V = e["rot90"]
                    sx, sy = ponto_spread(X0, Y1, n_)
                    sid = story(psr(e["paras"]))
                    itens.append(quadro_texto((0, 0, L * PT, V * PT), sid, transf=f"0 -1 1 0 {f(sx)} {f(sy)}",
                                              vertical="BottomAlign" if e.get("vertical") == "base" else "TopAlign"))
                elif e["tipo"] == "texto":
                    sid = story(psr(e["paras"]))
                    itens.append(quadro_texto(pt_spread(e["box"], n_), sid,
                                              vertical="BottomAlign" if e.get("vertical") == "base" else "TopAlign"))
                elif e["tipo"] == "tabela":
                    est = V3["prancha"]["tabela"]["estilo"]
                    sid = story(f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{est}">'
                                f'<CharacterStyleRange AppliedCharacterStyle="{SEM_CS}">{tabela_xml(e["grade"], e["larg"], e["cab"])}'
                                '</CharacterStyleRange></ParagraphStyleRange>')
                    itens.append(quadro_texto(pt_spread(e["box"], n_), sid))
                elif e["tipo"] == "historia":
                    fid = novo("tf")
                    frames_hist.setdefault(e["historia"], []).append(fid)
                    itens.append(("H", e["historia"], fid, pt_spread(e["box"], n_)))
        novos.append((paginas, itens))
    sid_h = {h: story(psr([(p, est, {}) for p in paras])) for h, (paras, est) in HIST.items() if h in frames_hist}
    arquivos, lista = {}, []
    y = ULT_Y
    for paginas, itens in novos:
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
    graf = zb.read("Resources/Graphic.xml").decode("utf-8")
    estilos_xml = zb.read("Resources/Styles.xml").decode("utf-8")
    for nome_e, v in (M.get("ajustes_aprovacao", {}).get("estilos", {}) if P.get("ajustes") else {}).items():
        i0 = estilos_xml.index(f'<ParagraphStyle Self="ParagraphStyle/{nome_e}"')
        i1 = estilos_xml.index("</ParagraphStyle>", i0)
        bloco = re.sub(r'PointSize="[^"]+"', f'PointSize="{v["corpo"]}"', estilos_xml[i0:i1], count=1)
        bloco = re.sub(r'<Leading type="unit">[^<]+</Leading>', f'<Leading type="unit">{v["entrelinha"]}</Leading>', bloco, count=1)
        estilos_xml = estilos_xml[:i0] + bloco + estilos_xml[i1:]
    if CORES_NOVAS:   # cores das planilhas originais viram amostras "Tab RRGGBB"
        novas = "".join(f'<Color Self="Color/{k}" Model="Process" Space="RGB" ColorValue="{r} {g} {b}" ColorOverride="Normal" '
                        f'AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="{k}" ColorEditable="true" '
                        f'ColorRemovable="true" Visible="true" SwatchCreatorID="7937" SwatchColorGroupReference="n"/>'
                        for k, (r, g, b) in CORES_NOVAS.items())
        i = graf.index("<Color ")
        graf = graf[:i] + novas + graf[i:]
    with zipfile.ZipFile(destino, "w") as zo:
        zo.writestr(zipfile.ZipInfo("mimetype"), zb.read("mimetype"), compress_type=zipfile.ZIP_STORED)
        for nm in zb.namelist():
            if nm == "mimetype":
                continue
            dados = {"designmap.xml": dm, "Resources/Graphic.xml": graf, "Resources/Styles.xml": estilos_xml}.get(nm)
            zo.writestr(nm, dados.encode("utf-8") if dados is not None else zb.read(nm), compress_type=zipfile.ZIP_DEFLATED)
        for nm, xml in arquivos.items():
            zo.writestr(nm, xml.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    nome = PLANO_ARQ.stem
    pdf = SAIDA / f"Melchior_Arte_{nome}_previa.pdf"
    previa(pdf)
    out = SAIDA / f"Melchior_Caderno_de_Arte_{nome}.idml"
    idml(out)
    rel = {"paginas": [{"n": p["n"], "final": p.get("final"), "mestre": p["mestre"],
                        "imagens": [{"arquivo": e["link"]["nome"], "ppi_efetivo": e.get("ppi")} for e in p["itens"] if e["tipo"] == "imagem"],
                        "anotacoes_do_pdf": [e["texto"] for e in p["itens"] if e["tipo"] == "nota"],
                        "fundos": p.get("fundos", []), "corpo_tabela_pt": p.get("corpo_tabela"),
                        "legendas": [e["texto"] for e in p["itens"] if e["tipo"] == "legenda"]}
                       for p in PAGS], "avisos": AVISOS, "cores_novas": list(CORES_NOVAS)}
    (SAIDA / f"{nome}_relatorio.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(PAGS)} páginas novas ({PAGS[0]['n']}–{PAGS[-1]['n']}) → {out.relative_to(RAIZ)}")
    print(f"prévia → {pdf.relative_to(RAIZ)}")
    for a in AVISOS:
        print("AVISO:", a)

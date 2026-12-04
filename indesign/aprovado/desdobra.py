"""Desdobramento do Caderno de Arte aprovado nos outros cadernos (docs/padrao.md §6 e §12, 04/12).

O que se copia DELA (IDML/PDF aprovados, pp. 142–224), sem inventar nada:
  * mestre da página (A-Claro = papel.jpg, B-Mundo = concreto, C-Livre = sem base), como ela aplicou;
  * fundos sobrepostos (Fundo 4/5/6, destaque, verde, bolinhas, concreto…), com a rotação, as pilhas de dois fundos
    e as páginas sem fundo extra, NA SEQUÊNCIA dela (página E recebe uma página E dela, D recebe D);
  * papel amassado + fita (Papel 3.png + fita.png) sob imagens: cada receita é uma página dela (91°, fita no canto
    de baixo, no centro de baixo, no canto de cima…); o papel é levado para envolver o conteúdo novo e a fita vai
    junto, no mesmo ponto do papel e sem mudar de tamanho;
  * título na fita ciano (papel_fita_ciano.png, pp. 167/168/195 dela): elemento e quadro do título como os dela.
Prévia: as camadas são rasterizadas do PDF dela (só as imagens daquele tipo) e compostas por página.
"""
import copy
import io
import math
import re
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import pymupdf
from PIL import Image

import livro as L

MM = L.MM
DPI = 100
PX = DPI / 25.4                       # px por mm na prévia
WPX, HPX = round(210 * PX), round(297 * PX)

FUNDO = {"Fundo 1.png", "Fundo 4.png", "Fundo 5.png", "Fundo 6.png", "Fundo - destaque.png", "Fundo - verde.png",
         "concreto_liso.jpg", "papel_bolinhas.jpg"}
PINCEL = {"Fundo - destaque.png", "Fundo 1.png"}   # pinceladas/arte de canto: só em página de imagem
TIPO = {"Papel 3.png": "papel", "fita.png": "fita", "papel_fita_ciano.png": "ciano"}

# receitas de papel + fita (páginas dela, papel a 91°, inteiro dentro da página); a ordem alterna a posição da fita
RECEITAS_PAPEL = [173, 191, 200, 213, 205, 186, 202, 179, 211]   # (218: papel achatado no PDF dela, fica fora da prévia)
# título na fita ciano: página dela -> quadro do título (Titulo-Fino-50 65 pt), por lado
CIANO = {"D": (167, [45.0, -10.5, 215.0, 40.1]), "E": (168, [36.8, -8.6, 206.7, 42.0])}
CIANO_LARG = 72.0                     # largura útil da tira de papel da fita (mm): título maior não entra nela


# ---------------------------------------------------------------- leitura do IDML dela
def _mat(t, x, y):
    return t[0] * x + t[2] * y + t[4], t[1] * x + t[3] * y + t[5]


def _ler():
    z = zipfile.ZipFile(L.APROV_IDML)
    dm = z.read("designmap.xml").decode("utf-8")
    mestres = {}
    for nm in z.namelist():
        if nm.startswith("MasterSpreads/"):
            m = re.search(r'<MasterSpread Self="([^"]+)"[^>]*NamePrefix="([^"]+)" BaseName="([^"]+)"', z.read(nm).decode("utf-8"))
            mestres[m.group(1)] = f"{m.group(2)}-{m.group(3)}"
    camadas = [m.group(1) for m in re.finditer(r'<Layer Self="([^"]+)"', dm)]   # de baixo para cima
    pags = {}
    ordem = 0
    for src in re.findall(r'<idPkg:Spread src="([^"]+)"', dm):
        raiz = ET.fromstring(z.read(src))[0]
        locais = []
        for pe in raiz.findall("Page"):
            t = [float(v) for v in pe.get("ItemTransform").split()]
            n = int(pe.get("Name"))
            pags[n] = {"mestre": mestres.get(pe.get("AppliedMaster")), "els": [], "ox": t[4], "oy": t[5]}
            locais.append(n)
        for el in raiz:
            if el.tag != "Rectangle":
                continue
            lk = el.find(".//Link")
            if lk is None:
                continue
            nome = lk.get("LinkResourceURI").split("/")[-1].replace("%20", " ").replace("file:", "")
            t = [float(v) for v in el.get("ItemTransform").split()]
            pts = [_mat(t, *map(float, a.get("Anchor").split())) for a in el.iter("PathPointType")]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            cx = (min(xs) + max(xs)) / 2
            n = next((k for k in locais if pags[k]["ox"] <= cx < pags[k]["ox"] + L.W), locais[0])
            ox, oy = pags[n]["ox"], pags[n]["oy"]
            bb = [(min(xs) - ox) / MM, (min(ys) - oy) / MM, (max(xs) - ox) / MM, (max(ys) - oy) / MM]
            tipo = TIPO.get(nome) or ("fundo" if nome in FUNDO else "outro")
            ordem += 1
            pags[n]["els"].append({"nome": nome, "el": el, "bbox": bb, "tipo": tipo,
                                   "z": (camadas.index(el.get("ItemLayer")), ordem),
                                   "rot": round(math.degrees(math.atan2(t[1], t[0])))})
    for p in pags.values():
        p["els"].sort(key=lambda e: e["z"])
    return pags


DELA = _ler()


def lado(n):
    return "E" if n % 2 == 0 else "D"


def assinatura(n):
    """O que torna duas páginas iguais à vista: mestre + fundos (nome, rotação)."""
    return (DELA[n]["mestre"], tuple(sorted((e["nome"], e["rot"]) for e in DELA[n]["els"] if e["tipo"] == "fundo")))


# sequência dela por lado (páginas A e B; capas/moodboards C ficam de fora; divisões e Equipe também)
SEQ = {s: [n for n in sorted(DELA) if lado(n) == s and DELA[n]["mestre"] in ("A-Claro", "B-Mundo")
           and n not in (148, 161, 189, 144, 224, 162)] for s in "ED"}   # 162: Fundo 1 (mão) feito para a tabela dela


class Fundos:
    """Distribui mestre + fundos dela pelas páginas novas, na ordem dela, sem repetir a página vizinha."""

    def __init__(self, inicio=0):
        self.pos = {"E": inicio, "D": inicio}
        self.ult = None

    def proxima(self, n, texto=True):
        """texto=True: pula as páginas dela com pinceladas de canto (destaque, Fundo 1), que cobririam o texto."""
        s = lado(n)
        seq = SEQ[s]
        for _ in range(len(seq)):
            d = seq[self.pos[s] % len(seq)]
            self.pos[s] += 1
            if texto and any(e["nome"] in PINCEL for e in DELA[d]["els"] if e["tipo"] == "fundo"):
                continue
            if assinatura(d) != self.ult:
                self.ult = assinatura(d)
                return d
        return d


# ---------------------------------------------------------------- IDML
def _copia(el, idml, transf=None):
    e = copy.deepcopy(el)
    for sub in e.iter():
        if sub.get("Self"):
            sub.set("Self", idml.novo("fu"))
    if transf:
        e.set("ItemTransform", " ".join(L.fx(v) for v in transf))
    return ET.tostring(e, encoding="unicode")


def _limpo(el, idml, A, so_desloca=False):
    """Recria papel/fita como Rectangle mínimo (caminho + Image + Link), sem os atributos copiados do arquivo dela
    (rótulos GenAI, recortes negativos, opções de exportação) e sem cisalhamento: a escala vai para o caminho e
    para a imagem; o quadro fica só com a rotação dela. (A cópia integral travava a abertura do IDML.)"""
    sx, sy, ex, ey = A
    t = [float(v) for v in el.get("ItemTransform").split()]
    pts = [[float(v) for v in p.get("Anchor").split()] for p in el.iter("PathPointType")]
    cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
    cy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    if so_desloca:
        kx = ky = 1.0
    else:
        kx = math.hypot(sx * t[0], sy * t[1]) / math.hypot(t[0], t[1])
        ky = math.hypot(sx * t[2], sy * t[3]) / math.hypot(t[2], t[3])
    # destino do centro do quadro
    X = t[0] * cx + t[2] * cy + t[4]
    Y = t[1] * cx + t[3] * cy + t[5]
    X, Y = sx * X + ex, sy * Y + ey
    lin = t[:4]
    tr = [X - (lin[0] * cx + lin[2] * cy), Y - (lin[1] * cx + lin[3] * cy)]
    fx = L.fx

    def esc(x, y):
        return f"{fx(cx + kx * (x - cx))} {fx(cy + ky * (y - cy))}"
    pp = "".join(f'<PathPointType Anchor="{esc(*p)}" LeftDirection="{esc(*p)}" RightDirection="{esc(*p)}"/>' for p in pts)
    im = el.find("Image")
    ti = [float(v) for v in im.get("ItemTransform").split()]
    ti = [kx * ti[0], ky * ti[1], kx * ti[2], ky * ti[3], cx + kx * (ti[4] - cx), cy + ky * (ti[5] - cy)]
    gb = im.find("Properties/GraphicBounds")
    lk = im.find("Link")
    return (f'<Rectangle Self="{idml.novo("fu")}" ItemLayer="{el.get("ItemLayer")}" ContentType="GraphicType" '
            f'FillColor="Swatch/None" StrokeColor="Swatch/None" StrokeWeight="0" '
            f'ItemTransform="{" ".join(fx(v) for v in lin + tr)}"><Properties><PathGeometry>'
            f'<GeometryPathType PathOpen="false"><PathPointArray>{pp}</PathPointArray></GeometryPathType>'
            f'</PathGeometry></Properties>'
            f'<Image Self="{idml.novo("fu")}" ItemTransform="{" ".join(fx(v) for v in ti)}"><Properties>'
            f'<GraphicBounds Left="{gb.get("Left")}" Top="{gb.get("Top")}" Right="{gb.get("Right")}" Bottom="{gb.get("Bottom")}"/>'
            f'</Properties><Link Self="{idml.novo("fu")}" LinkResourceURI="{lk.get("LinkResourceURI")}" '
            f'LinkResourceFormat="{lk.get("LinkResourceFormat")}" StoredState="Normal" LinkClassID="35906" '
            f'LinkClientID="257"/></Image></Rectangle>')


def fundos_xml(doadora, idml):
    return [_copia(e["el"], idml) for e in DELA[doadora]["els"] if e["tipo"] == "fundo"]


def ciano_xml(doadora, idml):
    return [_copia(e["el"], idml) for e in DELA[doadora]["els"] if e["tipo"] == "ciano"]


def _afim_pt(A, n_dela, n_novo):
    """A em mm de página (x' = a x + c, y' = b y + d) → matriz no spread (pt) da página nova."""
    sx, tx, sy, ty = A
    ox0, oy0 = DELA[n_dela]["ox"], DELA[n_dela]["oy"]
    ox1 = -L.W if lado(n_novo) == "E" else 0.0
    oy1 = -L.H / 2
    # spread_dela → mm: (X-ox0)/MM ; mm → mm': s*m + t ; mm' → spread_novo: m'*MM + ox1
    return sx, sy, ox1 + MM * tx - sx * ox0, oy1 + MM * ty - sy * oy0


def _compoe(t, sx, sy, ex, ey):
    return [sx * t[0], sy * t[1], sx * t[2], sy * t[3], sx * t[4] + ex, sy * t[5] + ey]


# ---------------------------------------------------------------- prévia: camadas rasterizadas do PDF dela
_PDF = None
_RAST = {}


def _iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0


def _cheia(b):
    ix = max(0, min(b[2], 210) - max(b[0], 0))
    iy = max(0, min(b[3], 297) - max(b[1], 0))
    return ix * iy >= 0.93 * 210 * 297


def raster(n, tipos):
    """Página n dela só com as imagens dos tipos pedidos ('mestre', 'fundo', 'papel', 'fita', 'ciano'), RGBA."""
    global _PDF
    chave = (n, frozenset(tipos))
    if chave in _RAST:
        return _RAST[chave]
    if _PDF is None:
        _PDF = pymupdf.open(L.APROV_PDF)
    d = pymupdf.open()
    d.insert_pdf(_PDF, from_page=n - L.PRIMEIRA_DELA, to_page=n - L.PRIMEIRA_DELA)
    p = d[0]
    # imagens de página inteira: saem na ordem de desenho (1º a da mestre A/B, depois os quadros dela na ordem z);
    # as menores (papel girado, fita…) se reconhecem pela posição
    imgs = [i for i in p.get_image_info(xrefs=True) if i["xref"]]
    bb = lambda i: [v / MM for v in i["bbox"]]
    cheias = [i for i in imgs if _cheia(bb(i))]
    k_m = 1 if DELA[n]["mestre"] in ("A-Claro", "B-Mundo") else 0
    els_c = [e for e in DELA[n]["els"] if _cheia(e["bbox"])]
    els_m = [e for e in DELA[n]["els"] if not _cheia(e["bbox"])]
    tipo_x = {}
    for i, tp in zip(cheias, ["mestre"] * k_m + [e["tipo"] for e in els_c]):
        tipo_x[i["xref"]] = tp
    for i in imgs:
        if i["xref"] in tipo_x:
            continue
        cands = [(_iou(bb(i), e["bbox"]), e["tipo"]) for e in els_m]
        io_, tp = max(cands) if cands else (0, "outro")
        tipo_x[i["xref"]] = tp if io_ >= 0.3 else "outro"
    apagar = {x for x, tp in tipo_x.items() if tp not in tipos}
    for x in apagar:
        p.delete_image(x)
    p.add_redact_annot(p.rect)
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,
                       text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    pm = p.get_pixmap(dpi=DPI, alpha=True)
    im = Image.frombytes("RGBA", (pm.width, pm.height), pm.samples).resize((WPX, HPX))
    _RAST[chave] = im
    return im


def _ref_mestre(mestre, s):
    return next(n for n in sorted(DELA) if DELA[n]["mestre"] == mestre and lado(n) == s)




# ---------------------------------------------------------------- papel + fita sob o conteúdo
_TINTA = {}


def _tinta_papel(n):
    """Contorno visível do papel (mm) na página dela."""
    if n not in _TINTA:
        a = np.array(raster(n, {"papel"}))[..., 3]
        ys, xs = np.nonzero(a > 40)
        _TINTA[n] = [xs.min() / PX, ys.min() / PX, (xs.max() + 1) / PX, (ys.max() + 1) / PX]
    return _TINTA[n]


MARGEM_PAPEL = (11.0, 13.0, 11.0, 15.0)   # esq, topo, dir, base: do conteúdo à borda do papel (medido na p.173 dela)


class Papeis:
    def __init__(self):
        self.k = 0

    def sob(self, pg, caixa, idml, receita=None):
        """Põe papel + fita (receita dela) envolvendo a caixa do conteúdo; devolve a receita usada."""
        n_dela = receita or RECEITAS_PAPEL[self.k % len(RECEITAS_PAPEL)]
        self.k += 1
        t = _tinta_papel(n_dela)
        alvo = [caixa[0] - MARGEM_PAPEL[0], caixa[1] - MARGEM_PAPEL[1], caixa[2] + MARGEM_PAPEL[2], caixa[3] + MARGEM_PAPEL[3]]
        sx = (alvo[2] - alvo[0]) / (t[2] - t[0])
        sy = (alvo[3] - alvo[1]) / (t[3] - t[1])
        tx, ty = alvo[0] - sx * t[0], alvo[1] - sy * t[1]
        # papel: escala para envolver o conteúdo; fita: só desloca (mesmo tamanho), presa no mesmo ponto do papel
        a, b, e, f = _afim_pt((sx, tx, sy, ty), n_dela, pg["n"])
        for el in DELA[n_dela]["els"]:
            if el["tipo"] == "papel":
                pg["xml"].append(_limpo(el["el"], idml, (a, b, e, f)))
        fitas = [el for el in DELA[n_dela]["els"] if el["tipo"] == "fita"]
        for el in fitas:
            bb = el["bbox"]
            cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
            dx, dy = (sx * cx + tx) - cx, (sy * cy + ty) - cy
            a2, b2, e2, f2 = _afim_pt((1, dx, 1, dy), n_dela, pg["n"])
            pg["xml"].append(_limpo(el["el"], idml, (a2, b2, e2, f2), so_desloca=True))
        # prévia: papel escalado e fita só deslocada
        pg["papeis_prev"] = pg.get("papeis_prev", []) + [(n_dela, (sx, tx, sy, ty), [(((b0 := el["bbox"])[0] + b0[2]) / 2,
                                                                                       (b0[1] + b0[3]) / 2) for el in fitas])]
        return n_dela


def fundo_png(pg):
    """Fundo composto da prévia (JPEG): mestre → fundos → papel (escalado) + fita (deslocada) → fita ciano."""
    can = Image.new("RGBA", (WPX, HPX), (255, 255, 255, 255))
    s = lado(pg["n"])
    if pg.get("mestre") in ("A-Claro", "B-Mundo"):
        can.alpha_composite(raster(_ref_mestre(pg["mestre"], s), {"mestre"}))
    if pg.get("dela"):
        can.alpha_composite(raster(pg["dela"], {"fundo"}))
    for n_dela, (sx, tx, sy, ty), centros in pg.get("papeis_prev", []):
        im = raster(n_dela, {"papel"})
        inv = (1 / sx, 0, -tx * PX / sx, 0, 1 / sy, -ty * PX / sy)
        can.alpha_composite(im.transform((WPX, HPX), Image.AFFINE, inv, Image.BICUBIC))
        if centros:
            fi = raster(n_dela, {"fita"})
            for cx, cy in centros:
                dx, dy = (sx * cx + tx) - cx, (sy * cy + ty) - cy
                can.alpha_composite(fi.transform((WPX, HPX), Image.AFFINE, (1, 0, -dx * PX, 0, 1, -dy * PX), Image.BICUBIC))
    if pg.get("ciano"):
        can.alpha_composite(raster(pg["ciano"], {"ciano"}))
    b = io.BytesIO()
    can.convert("RGB").save(b, "JPEG", quality=82)
    return b.getvalue()


L.FUNDO_PG = fundo_png

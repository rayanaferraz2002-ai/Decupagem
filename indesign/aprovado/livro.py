"""Motor de diagramação do livro Melchior a partir do sistema APROVADO (docs/padrao.md).

Uma lista de páginas (itens em mm, coordenadas da página) gera DUAS saídas com a mesma geometria:
  - prévia em PDF: fundos tirados do PDF aprovado (página "doadora" dela, sem o conteúdo), textos com as
    fontes dela (Gladly Mailed = subconjunto do PDF aprovado, só para a prévia; Alegreya; Work Sans);
  - IDML: cópia do IDML aprovado (estilos, cores, mestres, camadas DELA) sem as páginas dela, com as novas.
    Os fundos são os quadros DELA copiados tal como estão (mesmo vínculo, mesma transformação).

Nada de estilo novo: só os estilos de parágrafo dela, com as trocas locais que ela mesma usa
(Titulo-Fino-50 a 65 pt, Equipe/Subtitulo em Alegreya Italic, Titulo-Capa 129/90) e o ajuste 2 (Texto 14/16,33 Regular).
"""
import copy
import functools
import io
import pathlib
import re
import xml.etree.ElementTree as ET
import zipfile
from xml.sax.saxutils import escape

import pymupdf
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parents[2]
MM = 72 / 25.4
W, H = 595.2756, 841.8898
APROV_PDF = RAIZ / "patterns/aprovado/Melchior_Caderno_de_Arte_final_fundos_APROVADO.pdf"
APROV_IDML = RAIZ / "patterns/aprovado/Melchior_Caderno_de_Arte_final_fundos_APROVADO.idml"
PRIMEIRA_DELA = 142

# ---------------------------------------------------------------- geometria (docs/padrao.md §1, §7)
MANCHA = {"E": (15.0, 185.1), "D": (24.9, 195.0)}
TOPO, PE = 21.1, 274.2
BASE_TITULO = 64.7          # base do título de prancha / S1
INICIO_CONTEUDO = 73.5      # texto/imagem abaixo do título
PE_M3 = 253.0               # caixa do M3 dela (p.190)
COL_S2 = 126.5              # coluna do M2, centrada na mancha
FUNDOS_DELA = {"Fundo 1.png", "Fundo 4.png", "Fundo 5.png", "Fundo 6.png", "Fundo - destaque.png", "Fundo - verde.png",
               "Divisao 1.png", "Divisao 2.png", "Divisao 3.png", "concreto_mao.jpg", "concreto_liso.jpg", "papel_bolinhas.jpg",
               "papel_fita_ciano.png"}   # papel + fita do título "Moodboard" (p.206 dela); só vem com a doadora 206

# ---------------------------------------------------------------- fontes (prévia)
F = RAIZ / "fontes"
ARQ = {"rg": F / "Alegreya-VF.ttf", "it": F / "Alegreya-Italic-VF.ttf", "ws": F / "WorkSans-VF.ttf",
       "gm": F / "_pdf/GladlyMailed-Regular.cff"}
FNT = {k: pymupdf.Font(fontfile=str(v)) for k, v in ARQ.items()}
CAP = {"rg": 0.645, "it": 0.645, "ws": 0.66, "gm": 0.597}

# estilo -> (fonte, corpo, entrelinha, alinhamento)  [corpos/entrelinhas USADOS no caderno aprovado]
EST = {
    "Texto": ("rg", 14, 16.33, "just"),
    "Subtitulo": ("it", 20, 24, "esq"),
    "Equipe-Funcao": ("it", 20, 24, "centro"),
    "Equipe-Nome": ("it", 12, 20, "centro"),
    "Titulo-Fino-50": ("gm", 65, 65, "esq"),
    "Titulo-Fino-Sobre": ("gm", 65, 49, "esq"),
    "Titulo-Divisao": ("gm", 94, 65, "centro"),
    "Titulo-Capa": ("gm", 129, 90, "esq"),
    "Titulo-Caixa": ("gm", 60, 60, "esq"),          # "Moodboard" no papel (p.206 dela: estilo sem override)
    "Anotacao": ("gm", 20, 22, "esq"),              # anotações manuscritas; nas pranchas o corpo segue o original
    "Titulo-Capa-Credito": ("gm", 25, 28, "dir"),
    "Direcional": ("ws", 10, 12, "centro"),
}
ALN_IDML = {"esq": "LeftAlign", "centro": "CenterAlign", "dir": "RightAlign", "just": "LeftJustified"}


def lado(n):
    return "E" if n % 2 == 0 else "D"


def mancha(n):
    return MANCHA[lado(n)]


@functools.lru_cache(maxsize=None)
def _larg1(txt, fonte):
    return FNT[fonte].text_length(txt, 1.0)


def largura(txt, fonte, corpo):
    return _larg1(txt, fonte) * corpo


# ---------------------------------------------------------------- parágrafos e linhas
def estilo_local(base, corpo, lead):
    """Corpo/entrelinha local sobre um estilo dela (override só naquela página): nome "base|corpo/lead"."""
    nome = f"{base}|{corpo}/{lead}"
    EST[nome] = (EST[base][0], corpo, lead, EST[base][3])
    return nome


def P(est, txt=None, runs=None, aln=None, quebra=False):
    """Parágrafo: estilo, runs [[texto, itálico]], alinhamento local, começa no próximo quadro."""
    return {"est": est, "runs": runs if runs is not None else [[txt, False]], "aln": aln, "quebra": quebra}


def _fonte_run(est, it):
    f = EST[est][0]
    return "it" if (it and f == "rg") else f


def _palavras(par):
    pals, cur = [], []
    for t, it in par["runs"]:
        for ch in t:
            if ch in " \n\t":
                if cur:
                    pals.append(cur)
                    cur = []
            elif cur and cur[-1][1] == it:
                cur[-1][0] += ch
            else:
                cur.append([ch, it])
    if cur:
        pals.append(cur)
    return pals


def _larg_pal(pal, est, corpo):
    return sum(largura(s, _fonte_run(est, it), corpo) for s, it in pal)


_QL = {}


def quebra_linhas(par, larg_pt):
    chave = (par["est"], repr(par["runs"]), round(larg_pt, 3))
    if chave not in _QL:
        _QL[chave] = _quebra(par, larg_pt)
    return _QL[chave]


def _quebra(par, larg_pt):
    return _quebra_pals(_palavras(par), par["est"], larg_pt)


def _quebra_pals(pals, est, larg_pt):
    corpo = EST[est][1]
    esp = largura(" ", EST[est][0], corpo)
    linhas, cur, w = [], [], 0
    for pal in pals:
        lw = _larg_pal(pal, est, corpo)
        if cur and w + esp + lw > larg_pt + 0.01:
            linhas.append(cur)
            cur, w = [pal], lw
        else:
            w = (w + esp + lw) if cur else lw
            cur.append(pal)
    if cur or not linhas:
        linhas.append(cur)
    return linhas


def fluxo(paras, caixas, vertical="topo"):
    """Distribui os parágrafos pelas caixas (mm) encadeadas. Devolve por caixa a lista de linhas
    {est, pal, base_mm, ultima, aln} e o que sobrou (None se coube tudo)."""
    out = [[] for _ in caixas]
    pi, li, ci = 0, 0, 0
    cache = {}
    while pi < len(paras) and ci < len(caixas):
        x0, y0, x1, y1 = caixas[ci]
        par = paras[pi]
        if par["quebra"] and li == 0 and out[ci]:
            ci += 1
            continue
        larg = (x1 - x0) * MM
        if pi not in cache:
            cache[pi] = (quebra_linhas(par, larg), larg)
        elif abs(cache[pi][1] - larg) > 0.01:                # parágrafo continua em caixa de outra largura: requebra o resto
            feitas, resto = cache[pi][0][:li], [p for l in cache[pi][0][li:] for p in l]
            cache[pi] = (feitas + _quebra_pals(resto, par["est"], larg), larg)
        lns = cache[pi][0]
        fnt, corpo, lead, _ = EST[par["est"]]
        if out[ci]:
            base = out[ci][-1]["base"] + lead / MM
        else:
            base = y0 + CAP[fnt] * corpo / MM
        if base + 0.22 * corpo / MM > y1 + 0.01:     # linha inteira (com descendente) precisa caber
            if not out[ci]:
                return out, (pi, li)                  # caixa vazia e nem uma linha cabe
            ci += 1
            continue
        out[ci].append({"est": par["est"], "pal": lns[li], "base": base, "ultima": li == len(lns) - 1,
                        "aln": par["aln"] or EST[par["est"]][3], "pi": pi})
        li += 1
        if li == len(lns):
            pi, li = pi + 1, 0
    sobra = None if pi >= len(paras) else (pi, li)
    if vertical == "base" and sobra is None:        # BottomAlign: a última linha de base encosta no pé da caixa
        for c, lin in zip(caixas, out):
            if lin:
                d = c[3] - lin[-1]["base"]
                for l in lin:
                    l["base"] += d
    return out, sobra


def altura_bloco(paras, larg_mm):
    """Da linha de base da 1ª linha até a da última (mm) e nº de linhas."""
    lin, _ = fluxo(paras, [[0, 0, larg_mm, 10000]])
    l = lin[0]
    return (l[-1]["base"] - l[0]["base"]) if l else 0, len(l)


# ---------------------------------------------------------------- prévia (PDF)
PDF_DELA = None
FUNDO_PG = None     # desdobra.fundo_png, registrado ao importar desdobra


def _pdf_dela():
    global PDF_DELA
    if PDF_DELA is None:
        PDF_DELA = pymupdf.open(APROV_PDF)
    return PDF_DELA


def pagina_base(doadora):
    """Página dela sem conteúdo (só os fundos sangrados), ou página branca."""
    d = pymupdf.open()
    if doadora is None:
        d.new_page(width=W, height=H)
        return d
    d.insert_pdf(_pdf_dela(), from_page=doadora - PRIMEIRA_DELA, to_page=doadora - PRIMEIRA_DELA)
    p = d[0]
    for i in p.get_image_info(xrefs=True):
        if i["xref"] and (i["bbox"][2] - i["bbox"][0]) / MM < 205:
            p.delete_image(i["xref"])
    p.add_redact_annot(p.rect)
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                       text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    return d


def _escreve(pg, x, y, txt, fonte, corpo, cor=(0, 0, 0)):
    if txt:
        pg.insert_text((x * MM, y * MM), txt, fontsize=corpo, fontname=fonte, fontfile=str(ARQ[fonte]), color=cor)


def _desenha_pal(pg, x, y, pal, est, corpo, cor):
    for s, it in pal:
        f = _fonte_run(est, it)
        if f == "gm" and "Í" in s:      # o subconjunto da Gladly no PDF dela não tem "Í": I + acento (só na prévia)
            partes = s.split("Í")
            for k, pt in enumerate(partes):
                _escreve(pg, x, y, pt, f, corpo, cor)
                x += largura(pt, f, corpo) / MM
                if k < len(partes) - 1:
                    _escreve(pg, x, y, "I", f, corpo, cor)
                    wi = largura("I", f, corpo) / MM
                    _escreve(pg, x + wi * 0.05, y - corpo * 0.16 / MM, "´", "rg", corpo * 0.8, cor)
                    x += wi
            continue
        _escreve(pg, x, y, s, f, corpo, cor)
        x += largura(s, f, corpo) / MM
    return x


def desenha_linhas(pg, caixa, linhas, cor=(0, 0, 0)):
    x0, _, x1, _ = caixa
    for l in linhas:
        fnt, corpo, _, _ = EST[l["est"]]
        esp = largura(" ", fnt, corpo) / MM
        ws = [_larg_pal(p, l["est"], corpo) / MM for p in l["pal"]]
        tot = sum(ws) + esp * max(0, len(ws) - 1)
        aln = l["aln"]
        if aln == "just" and not l["ultima"] and len(ws) > 1:
            e = (x1 - x0 - sum(ws)) / (len(ws) - 1)
            x = x0
        else:
            e = esp
            x = {"esq": x0, "just": x0, "centro": (x0 + x1) / 2 - tot / 2, "dir": x1 - tot}[aln]
        for p, w in zip(l["pal"], ws):
            _desenha_pal(pg, x, l["base"], p, l["est"], corpo, cor)
            x += w + e


def folio(pg, n):
    txt = str(n)
    x = (195.0 - largura(txt, "ws", 14) / MM) if n % 2 else 15.0
    _escreve(pg, x, 285.1, txt, "ws", 14)


# ---------------------------------------------------------------- imagens
def encaixe(px_w, px_h, caixa, alinha="centro"):
    """Encaixe proporcional (inteira, sem recorte) na caixa mm; topo ou centro."""
    x0, y0, x1, y1 = caixa
    s = min((x1 - x0) / px_w, (y1 - y0) / px_h)
    w, h = px_w * s, px_h * s
    x = (x0 + x1) / 2 - w / 2
    y = y0 if alinha == "topo" else (y0 + y1) / 2 - h / 2
    return [x, y, x + w, y + h]


def ppi(px_w, larg_mm):
    return px_w / (larg_mm / 25.4)


def _previa_png(arq, lado_max_px):
    im = Image.open(arq)
    im = im.convert("RGB") if im.mode not in ("RGB", "L") else im
    if max(im.size) > lado_max_px:
        im.thumbnail((lado_max_px, lado_max_px))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=85)
    return b.getvalue()


# ---------------------------------------------------------------- render da prévia
def previa(paginas, destino, avisos):
    out = pymupdf.open()
    for pg in paginas:
        n = pg["n"]
        if "dela" in pg and FUNDO_PG:          # desdobramento (desdobra.py): mestre + fundos + papel/fita compostos
            d = pymupdf.open()
            p = d.new_page(width=W, height=H)
            p.insert_image(p.rect, stream=FUNDO_PG(pg))
        else:
            d = pagina_base(pg.get("doadora"))
            p = d[0]
        for it in pg["itens"]:
            if it["t"] == "img":
                r = it["r"]
                larg_mm = (r[2] - r[0]) if not it.get("rot") else (r[3] - r[1])
                dados = _previa_png(it["arq"], int(larg_mm / 25.4 * 150 * 1.42))
                p.insert_image(pymupdf.Rect(*[v * MM for v in r]), stream=dados, rotate=90 if it.get("rot") else 0,
                               keep_proportion=False)
            elif it["t"] == "texto":
                desenha_linhas(p, it["caixa"], it["linhas"])
            elif it["t"] == "texto90":     # caixa girada 90° anti-horário: desenha em página auxiliar e gira
                L, V = it["L"], it["V"]
                aux = pymupdf.open()
                ap = aux.new_page(width=L * MM, height=V * MM)
                desenha_linhas(ap, [0, 0, L, V], it["linhas"])
                p.show_pdf_page(pymupdf.Rect(it["x"] * MM, (it["y"] - L) * MM, (it["x"] + V) * MM, it["y"] * MM), aux, 0, rotate=90)
            elif it["t"] == "dir":         # marcação Direcional (não imprime no InDesign; aparece na prévia)
                x0, y0, x1, y1 = it["caixa"]
                p.draw_rect(pymupdf.Rect(x0 * MM, y0 * MM, x1 * MM, y1 * MM), color=(0.9, 0, 0.494), width=0.8, dashes="[3 2] 0")
                linhas, _ = fluxo([P("Direcional", it["texto"])], [[x0 + 3, y0 + 3, x1 - 3, y1 - 3]])
                desenha_linhas(p, [x0 + 3, 0, x1 - 3, 0], linhas[0], cor=(0.9, 0, 0.494))
        if pg.get("mestre") is not None:
            folio(p, n)
        out.insert_pdf(d)
    out.save(destino, garbage=3, deflate=True)


# ---------------------------------------------------------------- IDML
PT = MM
SEM_CS = "CharacterStyle/$ID/[No character style]"
CAB = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
NS = 'xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging"'


def fx(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


class Idml:
    def __init__(self, links_uri):
        self.z = zipfile.ZipFile(APROV_IDML)
        self.dm = self.z.read("designmap.xml").decode("utf-8")
        self.dom = re.search(r'DOMVersion="([^"]+)"', self.dm).group(1)
        self.camada = {m.group(2): m.group(1) for m in re.finditer(r'<Layer Self="([^"]+)" Name="([^"]+)"', self.dm)}
        self.mestre = {}
        self.stories_mestre = set()
        for nm in self.z.namelist():
            if nm.startswith("MasterSpreads/"):
                t = self.z.read(nm).decode("utf-8")
                m = re.search(r'<MasterSpread Self="([^"]+)"[^>]*NamePrefix="([^"]+)" BaseName="([^"]+)"', t)
                self.mestre[f"{m.group(2)}-{m.group(3)}"] = m.group(1)
                self.stories_mestre |= set(re.findall(r'ParentStory="([^"]+)"', t))
        self.secao = re.search(r'<Section Self="([^"]+)"', self.dm).group(1)
        self.links_uri = links_uri
        self.k = 0
        self.stories = {}
        self._fundos = self._ler_fundos()

    def novo(self, p):
        self.k += 1
        return f"{p}mz{self.k}"

    # -- fundos: quadros dela por página (nome da página -> [Element])
    def _ler_fundos(self):
        res = {}
        for src in re.findall(r'<idPkg:Spread src="([^"]+)"', self.dm):
            raiz = ET.fromstring(self.z.read(src))[0]
            paginas = [(pgel.get("Name"), float(pgel.get("ItemTransform").split()[4])) for pgel in raiz.findall("Page")]
            for el in raiz:
                if el.tag != "Rectangle":
                    continue
                lk = el.find(".//Link")
                if lk is None:
                    continue
                nome = lk.get("LinkResourceURI").split("/")[-1].replace("%20", " ").replace("file:", "")
                if nome not in FUNDOS_DELA:
                    continue
                t = [float(v) for v in el.get("ItemTransform").split()]
                xs = [t[0] * float(a.get("Anchor").split()[0]) + t[2] * float(a.get("Anchor").split()[1]) + t[4]
                      for a in el.iter("PathPointType")]
                cx = (min(xs) + max(xs)) / 2
                nome_pg = next((nm for nm, ox in paginas if ox <= cx < ox + W), paginas[0][0])
                res.setdefault(int(nome_pg), []).append(el)
        return res

    def fundos_xml(self, doadora):
        out = []
        for el in self._fundos.get(doadora, []):
            e = copy.deepcopy(el)
            for sub in e.iter():
                if sub.get("Self"):
                    sub.set("Self", self.novo("fu"))
            out.append(ET.tostring(e, encoding="unicode"))
        return out

    # -- textos
    def _csr(self, txt, est, it):
        attrs, props = "", ""
        if "|" in est:                                   # override local de corpo/entrelinha
            c, l = est.split("|")[1].split("/")
            return (f'<CharacterStyleRange AppliedCharacterStyle="{SEM_CS}" PointSize="{c}"><Properties><Leading type="unit">{l}'
                    f'</Leading></Properties><Content>{escape(txt)}</Content></CharacterStyleRange>')
        if est in ("Titulo-Fino-50", "Titulo-Fino-Sobre"):
            attrs = ' PointSize="65"'
            if est == "Titulo-Fino-Sobre":
                props = '<Properties><Leading type="unit">49</Leading></Properties>'
        elif est == "Titulo-Capa":
            attrs = ' PointSize="129"'
            props = '<Properties><Leading type="unit">90</Leading></Properties>'
        elif est in ("Subtitulo", "Equipe-Funcao", "Equipe-Nome"):
            attrs = ' FontStyle="Italic"'
            props = '<Properties><AppliedFont type="string">Alegreya</AppliedFont></Properties>'
        elif est == "Texto" and it:
            attrs = ' FontStyle="Italic"'
        return f'<CharacterStyleRange AppliedCharacterStyle="{SEM_CS}"{attrs}>{props}<Content>{escape(txt)}</Content></CharacterStyleRange>'

    def story(self, paras):
        miolo = []
        for k, p in enumerate(paras):
            a = f' Justification="{ALN_IDML[p["aln"]]}"' if p.get("aln") else ""
            pe = p["est"].split("|")[0]
            if pe == "Titulo-Capa" and not p.get("aln"):
                a = ' Justification="LeftAlign"'     # como na capa dela (p.142)
            if p.get("quebra"):
                a += ' StartParagraph="NextFrame"'
            corpo = "".join(self._csr(t, p["est"], it) for t, it in p["runs"] if t)
            br = f'<CharacterStyleRange AppliedCharacterStyle="{SEM_CS}"><Br/></CharacterStyleRange>' if k < len(paras) - 1 else ""
            miolo.append(f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{pe}"{a}>{corpo}{br}</ParagraphStyleRange>')
        sid = self.novo("st")
        self.stories[sid] = (CAB + f'<idPkg:Story {NS} DOMVersion="{self.dom}"><Story Self="{sid}" AppliedTOCStyle="n" '
                             'TrackChanges="false" StoryTitle="$ID/" AppliedNamedGrid="n"><StoryPreference OpticalMarginAlignment="false" '
                             'OpticalMarginSize="12" FrameType="TextFrameType" StoryOrientation="Horizontal" '
                             f'StoryDirection="LeftToRightDirection"/>{"".join(miolo)}</Story></idPkg:Story>\n')
        return sid

    @staticmethod
    def caminho(x0, y0, x1, y1):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
        a = "".join(f'<PathPointType Anchor="{fx(x)} {fx(y)}" LeftDirection="{fx(x)} {fx(y)}" RightDirection="{fx(x)} {fx(y)}"/>'
                    for x, y in pts)
        return (f'<Properties><PathGeometry><GeometryPathType PathOpen="false"><PathPointArray>{a}'
                '</PathPointArray></GeometryPathType></PathGeometry></Properties>')

    @staticmethod
    def spread_pt(n, x, y):
        """mm da página n → pt do spread (origem na lombada, meio da altura)."""
        ox = -W if lado(n) == "E" else 0
        return x * PT + ox, y * PT - H / 2

    def caixa_pt(self, n, r):
        a = self.spread_pt(n, r[0], r[1])
        b = self.spread_pt(n, r[2], r[3])
        return a[0], a[1], b[0], b[1]

    def quadro_texto(self, r_pt, sid, camada="Conteúdo", vertical="TopAlign", prev="n", prox="n", fid=None, transf="1 0 0 1 0 0"):
        return (f'<TextFrame Self="{fid or self.novo("tf")}" ParentStory="{sid}" PreviousTextFrame="{prev}" NextTextFrame="{prox}" '
                f'ContentType="TextType" ItemLayer="{self.camada[camada]}" FillColor="Swatch/None" StrokeColor="Swatch/None" '
                f'StrokeWeight="0" ItemTransform="{transf}">{self.caminho(*r_pt)}'
                f'<TextFramePreference TextColumnCount="1" FirstBaselineOffset="CapHeight" VerticalJustification="{vertical}" '
                'InsetSpacing="0 0 0 0"/></TextFrame>')

    def quadro_imagem(self, r_pt, nome, gw, gh, img_tl_pt, esc, transf="1 0 0 1 0 0", vazio=False):
        img = "" if vazio else (
            f'<Image Self="{self.novo("im")}" ItemTransform="{fx(esc)} 0 0 {fx(esc)} {fx(img_tl_pt[0])} {fx(img_tl_pt[1])}">'
            f'<Properties><GraphicBounds Left="0" Top="0" Right="{fx(gw)}" Bottom="{fx(gh)}"/></Properties>'
            f'<Link Self="{self.novo("lk")}" LinkResourceURI="{self.links_uri}{nome.replace(" ", "%20")}" '
            f'LinkResourceFormat="$ID/{"Portable Network Graphics (PNG)" if nome.lower().endswith("png") else "JPEG"}" '
            'StoredState="Normal" LinkClassID="35906" LinkClientID="257"/></Image>')
        return (f'<Rectangle Self="{self.novo("r")}" ItemLayer="{self.camada["Conteúdo"]}" ContentType="GraphicType" '
                f'FillColor="Swatch/None" StrokeColor="Swatch/None" StrokeWeight="0" ItemTransform="{transf}">'
                f'{self.caminho(*r_pt)}{img}</Rectangle>')

    def gravar(self, paginas, destino, estilos_patch):
        """paginas: [{n, mestre, doadora, xml:[...]}] em ordem; a 1ª é ímpar (página 1, sozinha no 1º spread)."""
        spreads, y = [], 0.0
        grupos, i = [], 0
        while i < len(paginas):
            if paginas[i]["n"] % 2 == 1 and (not grupos and True):
                grupos.append([paginas[i]])
                i += 1
                continue
            grupos.append(paginas[i:i + 2])
            i += 2
        arquivos, lista = {}, []
        primeira_pg = None
        for gi, par in enumerate(grupos):
            pags, itens = [], []
            for pg in par:
                n = pg["n"]
                pid = self.novo("pg")
                primeira_pg = primeira_pg or pid
                ox = -W if lado(n) == "E" else 0
                mestre = self.mestre[pg["mestre"]] if pg.get("mestre") else "n"
                pags.append(f'<Page Self="{pid}" Name="{n}" AppliedAlternateLayout="{self.secao}" AppliedMaster="{mestre}" '
                            f'GeometricBounds="0 0 {fx(H)} {fx(W)}" ItemTransform="1 0 0 1 {fx(ox)} {fx(-H / 2)}" OverrideList="" '
                            f'MasterPageTransform="1 0 0 1 0 0"><MarginPreference ColumnCount="1" ColumnGutter="12" '
                            f'Top="{fx(21.1 * PT)}" Bottom="{fx(22.8 * PT)}" Left="{fx(24.9 * PT)}" Right="{fx(15.0 * PT)}"/></Page>')
                if pg.get("doadora"):
                    itens += self.fundos_xml(pg["doadora"])
                itens += pg["xml"]
            sp = self.novo("sp")
            arquivos[f"Spreads/Spread_{sp}.xml"] = (
                CAB + f'<idPkg:Spread {NS} DOMVersion="{self.dom}"><Spread Self="{sp}" PageCount="{len(pags)}" BindingLocation="{0 if len(pags) == 1 else 1}" '
                f'ShowMasterItems="true" AllowPageShuffle="true" ItemTransform="1 0 0 1 0 {fx(y)}">'
                f'{"".join(pags)}{"".join(itens)}</Spread></idPkg:Spread>\n')
            lista.append(f'<idPkg:Spread src="Spreads/Spread_{sp}.xml" />')
            y += H + 50
        for sid, xml in self.stories.items():
            arquivos[f"Stories/Story_{sid}.xml"] = xml
        dm = self.dm
        dm = re.sub(r'\s*<idPkg:Spread src="[^"]+" />', "", dm)
        dm = re.sub(r'\s*<idPkg:Story src="Stories/Story_([^"]+)\.xml" />',
                    lambda m: m.group(0) if m.group(1) in self.stories_mestre else "", dm)
        ultimo_mestre = re.findall(r'<idPkg:MasterSpread src="[^"]+" />', dm)[-1]
        dm = dm.replace(ultimo_mestre, ultimo_mestre + "\n\t" + "\n\t".join(lista), 1)
        sts = list(self.stories_mestre) + list(self.stories)
        ult_st = re.findall(r'<idPkg:Story src="[^"]+" />', dm)[-1]
        dm = dm.replace(ult_st, ult_st + "\n\t" + "\n\t".join(f'<idPkg:Story src="Stories/Story_{s}.xml" />' for s in self.stories), 1)
        BACKING = re.findall(r'<XmlStory Self="([^"]+)"', self.z.read("XML/BackingStory.xml").decode("utf-8"))   # obrigatório na StoryList
        dm = re.sub(r'StoryList="[^"]*"', f'StoryList="{" ".join(sts + BACKING)}"', dm, count=1)
        tot = len(paginas)
        dm = re.sub(r'(<Section Self="[^"]+" Length=")\d+(" AlternateLayoutLength=")\d+', rf"\g<1>{tot}\g<2>{tot}", dm)
        dm = re.sub(r'PageNumberStart="\d+"', f'PageNumberStart="{paginas[0]["n"]}"', dm)
        dm = re.sub(r'PageStart="[^"]+"', f'PageStart="{primeira_pg}"', dm)
        dm = re.sub(r'Name="[^"]*\.indd"', 'Name="Melchior_livro.indd"', dm, count=1)
        estilos = self.z.read("Resources/Styles.xml").decode("utf-8")
        for nome, attrs in estilos_patch.items():
            i0 = estilos.index(f'<ParagraphStyle Self="ParagraphStyle/{nome}"')
            i1 = estilos.index("</ParagraphStyle>", i0)
            bloco = estilos[i0:i1]
            for k, v in attrs.items():
                if k == "Leading":
                    bloco = re.sub(r'<Leading type="unit">[^<]+</Leading>', f'<Leading type="unit">{v}</Leading>', bloco, count=1)
                else:
                    bloco = re.sub(rf'{k}="[^"]+"', f'{k}="{v}"', bloco, count=1)
            estilos = estilos[:i0] + bloco + estilos[i1:]
        with zipfile.ZipFile(destino, "w") as zo:
            zo.writestr(zipfile.ZipInfo("mimetype"), self.z.read("mimetype"), compress_type=zipfile.ZIP_STORED)
            for nm in self.z.namelist():
                if nm == "mimetype" or nm.startswith("Spreads/"):
                    continue
                if nm.startswith("Stories/") and nm[len("Stories/Story_"):-4] not in self.stories_mestre:
                    continue
                dados = {"designmap.xml": dm, "Resources/Styles.xml": estilos}.get(nm)
                zo.writestr(nm, dados.encode("utf-8") if dados is not None else self.z.read(nm), compress_type=zipfile.ZIP_DEFLATED)
            for nm, xml in arquivos.items():
                zo.writestr(nm, xml.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)

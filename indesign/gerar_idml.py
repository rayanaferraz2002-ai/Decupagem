#!/usr/bin/env python3
"""Gera indesign/<caderno>/Melchior_<caderno>_rascunho.idml — abre direto no InDesign (Arquivo > Abrir),
sem script. Mesmos dados do montar-caderno.jsx (templates/modelos.yaml + cadernos/<caderno>/plano.yaml).

Uso: python3 indesign/gerar_idml.py arte
"""
import pathlib
import re
import sys
import zipfile
from xml.sax.saxutils import escape

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gerar_caderno as G  # noqa: E402  (resolve páginas e textos)

M, PAGS, HIST, CAD = G.M, G.PAGS, G.HIST, G.CAD
PT = 72 / 25.4
W, H, S = G.W * PT, G.H * PT, M["pagina"]["sangria"] * PT
NS = 'xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging"'
CAB = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
DOM = 'DOMVersion="8.0"'
ALN = {"esquerda": "LeftAlign", "centro": "CenterAlign", "direita": "RightAlign", "justificado": "LeftJustified"}
CAMADA = {"fundo": "uLf", "conteudo": "uLc", "direcional": "uLd"}
SEM_EST_CAR = "CharacterStyle/$ID/[No character style]"

_id = [0]


def novo(p):
    _id[0] += 1
    return f"{p}{_id[0]}"


def f(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


_mg = M["margens"]  # facing pages: Left = interna, Right = externa (convenção do InDesign)
MARG = (f'Top="{f(_mg["topo"] * PT)}" Bottom="{f(_mg["base"] * PT)}" '
        f'Left="{f(_mg["interna"] * PT)}" Right="{f(_mg["externa"] * PT)}"')


# ---------------------------------------------------------------- geometria
def caminho(x0, y0, x1, y1):
    """Retângulo em coordenadas do spread (pt). Origem do spread: lombada, meio da altura."""
    pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    a = "".join(f'<PathPointType Anchor="{f(x)} {f(y)}" LeftDirection="{f(x)} {f(y)}" RightDirection="{f(x)} {f(y)}"/>'
                for x, y in pts)
    return (f'<Properties><PathGeometry><GeometryPathType PathOpen="false"><PathPointArray>{a}'
            '</PathPointArray></GeometryPathType></PathGeometry></Properties>')


def caixa_spread(box_mm, ox_mm):
    """box em mm (origem: canto sup. esq. da página esquerda do spread) -> pt no spread."""
    x0, y0, x1, y1 = box_mm
    return ((x0 + ox_mm) * PT - W, y0 * PT - H / 2, (x1 + ox_mm) * PT - W, y1 * PT - H / 2)


# ---------------------------------------------------------------- textos
STORIES = {}  # id -> xml


def runs(txt):
    """'a *b* c' -> [(a, None), (b, 'Italic'), (c, None)] — *itálico* do original vira Italic, sem asteriscos."""
    out = []
    for i, parte in enumerate(re.split(r"\*([^*\r]+)\*", txt)):
        if parte:
            out.append((parte, "Italic" if i % 2 else None))
    return out


def story(paragrafos, aln=None, pagina_auto=False):
    sid = novo("st")
    corpo = []
    for k, (txt, est) in enumerate(paragrafos):
        attr = f' Justification="{ALN[aln]}"' if aln else ""
        crs = []
        for parte, fs in (runs(txt) if not pagina_auto else [("", None)]):
            fsa = f' FontStyle="{fs}"' if fs else ""
            conteudo = "<Content><?ACE 18?></Content>" if pagina_auto else f"<Content>{escape(parte)}</Content>"
            crs.append(f'<CharacterStyleRange AppliedCharacterStyle="{SEM_EST_CAR}"{fsa}>{conteudo}</CharacterStyleRange>')
        br = f'<CharacterStyleRange AppliedCharacterStyle="{SEM_EST_CAR}"><Br/></CharacterStyleRange>' if k < len(paragrafos) - 1 else ""
        corpo.append(f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{est}"{attr}>{"".join(crs)}{br}</ParagraphStyleRange>')
    STORIES[sid] = (CAB + f'<idPkg:Story {NS} {DOM}><Story Self="{sid}" AppliedTOCStyle="n" TrackChanges="false" '
                    'StoryTitle="$ID/" AppliedNamedGrid="n"><StoryPreference OpticalMarginAlignment="false" '
                    'OpticalMarginSize="12" FrameType="TextFrameType" StoryOrientation="Horizontal" '
                    f'StoryDirection="LeftToRightDirection"/>{"".join(corpo)}</Story></idPkg:Story>\n')
    return sid


# ---------------------------------------------------------------- itens de página
def retangulo(r, camada, fill="Swatch/None", stroke="Swatch/None", peso=0, grafico=False, filho=""):
    tipo = ' ContentType="GraphicType"' if grafico else ' ContentType="Unassigned"'
    return (f'<Rectangle Self="{novo("r")}" ItemLayer="{CAMADA[camada]}"{tipo} FillColor="{fill}" StrokeColor="{stroke}" '
            f'StrokeWeight="{f(peso)}" ItemTransform="1 0 0 1 0 0">{caminho(*r)}{filho}</Rectangle>')


def quadro_texto(r, camada, sid, vertical="TopAlign", primeira="CapHeight", prev="n", prox="n", self_id=None):
    return (f'<TextFrame Self="{self_id or novo("t")}" ParentStory="{sid}" PreviousTextFrame="{prev}" NextTextFrame="{prox}" '
            f'ContentType="TextType" ItemLayer="{CAMADA[camada]}" FillColor="Swatch/None" StrokeColor="Swatch/None" '
            f'StrokeWeight="0" ItemTransform="1 0 0 1 0 0">{caminho(*r)}'
            f'<TextFramePreference TextColumnCount="1" FirstBaselineOffset="{primeira}" VerticalJustification="{vertical}" '
            'InsetSpacing="0 0 0 0"/></TextFrame>')


def jpg_72(caminho_arq):
    """Bytes JPEG (RGB, 72 ppi declarados: 1 px = 1 pt) + tamanho — para EMBUTIR no IDML (vínculo relativo não resolve)."""
    import io
    from PIL import Image
    im = Image.open(caminho_arq).convert("RGB")
    if max(im.size) > 1400:   # rascunho: reduzido para o IDML não pesar (os originais ficam em links/)
        k = 1400 / max(im.size)
        im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=85, dpi=(72, 72))
    return buf.getvalue(), im.size


def png_72(caminho_arq, lado_max=1400):
    """PNG transparente (papel com fita) reduzido p/ rascunho, 72 ppi declarados — EMBUTIDO, mantém a transparência."""
    import io
    from PIL import Image
    im = Image.open(caminho_arq).convert("RGBA")
    if max(im.size) > lado_max:
        k = lado_max / max(im.size)
        im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", dpi=(72, 72), optimize=True)
    return buf.getvalue(), im.size


_CACHE = {}


def imagem_no_quadro(r, arq, camada="fundo", mesclagem=None, caber=False):
    """Quadro com imagem EMBUTIDA (links/<arq>), preenchendo proporcionalmente e centrada."""
    import base64
    origem = G.RAIZ / "indesign" / CAD / "links" / arq
    if arq in _CACHE:
        dados, (gw, gh), formato = _CACHE[arq]
    elif arq.lower().endswith(".png"):
        dados, (gw, gh) = png_72(origem)
        formato = "$ID/Portable Network Graphics (PNG)"
    else:
        dados, (gw, gh) = jpg_72(origem)
        formato = "$ID/JPEG"
    _CACHE[arq] = (dados, (gw, gh), formato)
    x0, y0, x1, y1 = r
    esc = (min if caber else max)((x1 - x0) / gw, (y1 - y0) / gh)
    tx = (x0 + x1) / 2 - gw * esc / 2
    ty = (y0 + y1) / 2 - gh * esc / 2
    nome = arq.split("/")[-1]
    img = (f'<Image Self="{novo("im")}" ItemTransform="{f(esc)} 0 0 {f(esc)} {f(tx)} {f(ty)}">'
           f'<Properties><GraphicBounds Left="0" Top="0" Right="{f(gw)}" Bottom="{f(gh)}"/>'
           f'<Contents><![CDATA[{base64.b64encode(dados).decode()}]]></Contents></Properties>'
           f'<Link Self="{novo("lk")}" LinkResourceURI="file:{nome}" LinkResourceFormat="{formato}" '
           'StoredState="Embedded" LinkClassID="35906" LinkClientID="257"/></Image>')
    if mesclagem:
        img = (f'<TransparencySetting><BlendingSetting BlendMode="{mesclagem}"/></TransparencySetting>') + img
    return retangulo(r, camada, grafico=True, filho=img)


# ---------------------------------------------------------------- mestres
MESTRE_ID = {}


def mestres():
    arquivos = []
    for nome, fundo in M["paginas_mestre"].items():
        mid = novo("m")
        MESTRE_ID[nome] = mid
        pre, base = nome.split("-", 1)
        itens, paginas = [], []
        for lado, ox in (("esquerda", 0), ("direita", G.W)):
            paginas.append(f'<Page Self="{novo("mp")}" Name="{pre}" GeometricBounds="0 0 {f(H)} {f(W)}" '
                           f'ItemTransform="1 0 0 1 {f(ox * PT - W)} {f(-H / 2)}"><MarginPreference ColumnCount="1" '
                           f'ColumnGutter="12" {MARG}/></Page>')
            sang = [-M["pagina"]["sangria"], -M["pagina"]["sangria"], G.W + M["pagina"]["sangria"], G.H + M["pagina"]["sangria"]]
            if lado == "esquerda":
                sang[2] = G.W  # não invade a outra página
            else:
                sang[0] = 0
            r = caixa_spread(sang, ox)
            if fundo:
                itens.append(retangulo(r, "fundo", fill=f"Color/{fundo}"))
            tx = M.get("texturas_mestre", {}).get(nome)
            if tx:
                itens.append(imagem_no_quadro(r, tx, "fundo", M.get("texturas_mesclagem", {}).get(nome)))
            fo = M["folio"]
            fb = [fo["x_externo"], fo["y_topo_maiuscula"], fo["x_externo"] + fo["largura"], fo["y_topo_maiuscula"] + 8]
            if lado == "direita":
                fb = G.espelhar(fb)
            sid = story([["", fo["estilo"]]], aln="esquerda" if lado == "esquerda" else "direita", pagina_auto=True)
            itens.append(quadro_texto(caixa_spread(fb, ox), "conteudo", sid))
        xml = (CAB + f'<idPkg:MasterSpread {NS} {DOM}><MasterSpread Self="{mid}" Name="{nome}" NamePrefix="{pre}" '
               f'BaseName="{base}" ShowMasterItems="true" PageCount="2" OverriddenPageItemProps="" '
               f'ItemTransform="1 0 0 1 0 0">{"".join(paginas)}{"".join(itens)}</MasterSpread></idPkg:MasterSpread>\n')
        arquivos.append((f"MasterSpreads/MasterSpread_{mid}.xml", xml))
    return arquivos


# ---------------------------------------------------------------- spreads
def spreads():
    quadros_hist = {}  # historia -> [(spread_idx, frame_id)]
    corpo_spreads = []
    for si in range(0, len(PAGS), 2):
        par = PAGS[si:si + 2]
        paginas, itens = [], []
        for pg in par:
            ox = 0 if pg["lado"] == "esquerda" else G.W
            paginas.append(f'<Page Self="{novo("p")}" Name="{pg["numero"]}" AppliedMaster="{MESTRE_ID[pg["mestre"]]}" '
                           f'GeometricBounds="0 0 {f(H)} {f(W)}" ItemTransform="1 0 0 1 {f(ox * PT - W)} {f(-H / 2)}">'
                           f'<MarginPreference ColumnCount="1" ColumnGutter="12" {MARG}/></Page>')
            for e in pg["elementos"]:
                o = 0 if e.get("spread") else ox
                r = caixa_spread(e["box"], o)
                if e["tipo"] == "imagem" and e.get("arquivo"):
                    itens.append(imagem_no_quadro(r, e["arquivo"], e.get("camada", "conteudo"), caber=e.get("caber", False)))
                elif e["tipo"] == "imagem":
                    itens.append(retangulo(r, "conteudo", grafico=True))
                    sid = story([["[IMAGEM] " + e["d"], "Direcional"]], aln="centro")
                    itens.append(quadro_texto(r, "direcional", sid, vertical="CenterAlign", primeira="AscentOffset"))
                elif e["tipo"] == "tabela":
                    itens.append(retangulo(r, "direcional", stroke="Color/Mundo-Cor", peso=0.5))
                    sid = story([[e["d"], "Direcional"]], aln="centro")
                    itens.append(quadro_texto(r, "direcional", sid, vertical="CenterAlign", primeira="AscentOffset"))
                elif e["tipo"] == "texto" and e.get("historia"):
                    fid = novo("t")
                    quadros_hist.setdefault(e["historia"], []).append(fid)
                    itens.append(("HIST", e["historia"], fid, r))
                elif e["tipo"] == "texto":
                    if e.get("fundo"):
                        itens.append(retangulo(caixa_spread(e["fundo_box"], o), "conteudo", fill=f"Color/{e['fundo']}"))
                    if e["paragrafos"]:
                        sid = story(e["paragrafos"], aln=e.get("alinhamento"))
                        itens.append(quadro_texto(r, e.get("camada", "conteudo"), sid,
                                                  vertical="BottomAlign" if e.get("vertical") == "base" else "TopAlign"))
        corpo_spreads.append((paginas, itens))
    # histórias encadeadas: um Story, quadros ligados em ordem
    sid_hist = {h: story([[p, HIST[h]["estilo"]] for p in HIST[h]["paras"]]) for h in quadros_hist}
    arquivos = []
    for k, (paginas, itens) in enumerate(corpo_spreads):
        xml_itens = []
        for it in itens:
            if isinstance(it, tuple):
                _, h, fid, r = it
                ids = quadros_hist[h]
                i = ids.index(fid)
                xml_itens.append(quadro_texto(r, "conteudo", sid_hist[h], prev=ids[i - 1] if i else "n",
                                              prox=ids[i + 1] if i + 1 < len(ids) else "n", self_id=fid))
            else:
                xml_itens.append(it)
        sp = f"sp{k + 1}"
        xml = (CAB + f'<idPkg:Spread {NS} {DOM}><Spread Self="{sp}" PageCount="{len(paginas)}" BindingLocation="1" '
               f'ShowMasterItems="true" AllowPageShuffle="true" ItemTransform="1 0 0 1 0 0">'
               f'{"".join(paginas)}{"".join(xml_itens)}</Spread></idPkg:Spread>\n')
        arquivos.append((f"Spreads/Spread_{sp}.xml", xml))
    return arquivos


# ---------------------------------------------------------------- recursos
def graphic():
    cores = "".join(
        f'<Color Self="Color/{n}" Model="Process" Space="RGB" ColorValue="{" ".join(map(str, v["rgb"]))}" '
        f'ColorOverride="Normal" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="{n}" '
        'ColorEditable="true" ColorRemovable="true" Visible="true" SwatchCreatorID="7937"/>'
        for n, v in M["cores"].items())
    return (CAB + f'<idPkg:Graphic {NS} {DOM}>'
            '<Color Self="Color/Black" Model="Process" Space="CMYK" ColorValue="0 0 0 100" ColorOverride="Specialblack" '
            'AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Black" ColorEditable="false" '
            'ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>'
            '<Color Self="Color/Paper" Model="Process" Space="CMYK" ColorValue="0 0 0 0" ColorOverride="Specialpaper" '
            'AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Paper" ColorEditable="true" '
            'ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>'
            '<Color Self="Color/Registration" Model="Registration" Space="CMYK" ColorValue="100 100 100 100" '
            'ColorOverride="Specialregistration" AlternateSpace="NoAlternateColor" AlternateColorValue="" '
            'Name="Registration" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>'
            f'{cores}<Swatch Self="Swatch/None" Name="None" ColorEditable="false" ColorRemovable="false" '
            'Visible="true" SwatchCreatorID="7937"/>'
            '<StrokeStyle Self="StrokeStyle/$ID/Solid" Name="$ID/Solid"/></idPkg:Graphic>\n')


def styles():
    ps = []
    for n, e in M["estilos"].items():
        cor = "Color/Paper" if e["cor"] == "Paper" else f"Color/{e['cor']}"
        aln = f' Justification="{ALN[e["alinhamento"]]}"' if e.get("alinhamento") else ""
        ps.append(f'<ParagraphStyle Self="ParagraphStyle/{n}" Name="{n}" Imported="false" NextStyle="ParagraphStyle/{n}" '
                  f'KeyboardShortcut="0 0" PointSize="{f(e["corpo"])}" FillColor="{cor}" FontStyle="{e["estilo"]}" '
                  f'Hyphenation="false"{aln}><Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn>'
                  f'<PreviewColor type="enumeration">Nothing</PreviewColor><AppliedFont type="string">{escape(e["fonte"])}'
                  f'</AppliedFont><Leading type="unit">{f(e["entrelinha"])}</Leading></Properties></ParagraphStyle>')
    return (CAB + f'<idPkg:Styles {NS} {DOM}>'
            '<RootCharacterStyleGroup Self="rcs"><CharacterStyle Self="CharacterStyle/$ID/[No character style]" '
            'Imported="false" Name="$ID/[No character style]"/></RootCharacterStyleGroup>'
            '<RootParagraphStyleGroup Self="rps"><ParagraphStyle Self="ParagraphStyle/$ID/[No paragraph style]" '
            'Name="$ID/[No paragraph style]" Imported="false" FillColor="Color/Black" FontStyle="Regular" PointSize="12">'
            '<Properties><AppliedFont type="string">Minion Pro</AppliedFont><Leading type="enumeration">Auto</Leading>'
            '</Properties></ParagraphStyle>'
            '<ParagraphStyle Self="ParagraphStyle/$ID/NormalParagraphStyle" Name="$ID/NormalParagraphStyle" '
            'Imported="false" NextStyle="ParagraphStyle/$ID/NormalParagraphStyle" KeyboardShortcut="0 0">'
            '<Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn></Properties></ParagraphStyle>'
            f'{"".join(ps)}</RootParagraphStyleGroup>'
            '<RootCellStyleGroup Self="rcls"><CellStyle Self="CellStyle/$ID/[None]" Name="$ID/[None]"/></RootCellStyleGroup>'
            '<RootTableStyleGroup Self="rts"><TableStyle Self="TableStyle/$ID/[No table style]" '
            'Name="$ID/[No table style]"/></RootTableStyleGroup>'
            '<RootObjectStyleGroup Self="ros"><ObjectStyle Self="ObjectStyle/$ID/[None]" Name="$ID/[None]"/>'
            '<ObjectStyle Self="ObjectStyle/$ID/[Normal Graphics Frame]" Name="$ID/[Normal Graphics Frame]"/>'
            '<ObjectStyle Self="ObjectStyle/$ID/[Normal Text Frame]" Name="$ID/[Normal Text Frame]"/>'
            '</RootObjectStyleGroup></idPkg:Styles>\n')


def preferences():
    return (CAB + f'<idPkg:Preferences {NS} {DOM}>'
            f'<DocumentPreference PageHeight="{f(H)}" PageWidth="{f(W)}" PagesPerDocument="{len(PAGS)}" FacingPages="true" '
            f'DocumentBleedTopOffset="{f(S)}" DocumentBleedBottomOffset="{f(S)}" DocumentBleedInsideOrLeftOffset="{f(S)}" '
            f'DocumentBleedOutsideOrRightOffset="{f(S)}" DocumentBleedUniformSize="true" SlugTopOffset="0" '
            'SlugBottomOffset="0" SlugInsideOrLeftOffset="0" SlugRightOrOutsideOffset="0" DocumentSlugUniformSize="true" '
            'PageBinding="LeftToRight" Intent="PrintIntent" ColumnDirection="Horizontal" AllowPageShuffle="true"/>'
            f'<MarginPreference ColumnCount="1" ColumnGutter="12" {MARG} '
            'ColumnDirection="Horizontal"/>'
            '<ViewPreference HorizontalMeasurementUnits="Millimeters" VerticalMeasurementUnits="Millimeters" '
            'TypographicMeasurementUnits="Points" TextSizeMeasurementUnits="Points" RulerOrigin="SpreadOrigin"/>'
            '</idPkg:Preferences>\n')


def designmap(mestres_arq, spreads_arq, n_pag):
    # no IDML a 1ª camada listada é a de BAIXO (confirmado no InDesign da Rayana, 02/12)
    camadas = [("uLf", "Fundo", "true", "LightBlue"), ("uLc", "Conteúdo", "true", "Red"),
               ("uLd", "Direcionais", "false", "Magenta")]
    lay = "".join(f'<Layer Self="{i}" Name="{n}" Visible="true" Locked="false" IgnoreWrap="false" ShowGuides="true" '
                  f'LockGuides="false" UI="true" Expendable="true" Printable="{p}"><Properties>'
                  f'<LayerColor type="enumeration">{c}</LayerColor></Properties></Layer>' for i, n, p, c in camadas)
    primeira_pag = re.search(r'<Page Self="(p\d+)"', spreads_arq[0][1]).group(1)
    return (CAB + '<?aid style="50" type="document" readerVersion="6.0" featureSet="257" product="8.0(370)" ?>\n'
            f'<Document {NS} {DOM} Self="d" StoryList="{" ".join(STORIES)}" ZeroPoint="0 0" ActiveLayer="uLc" '
            'CMYKProfile="Coated FOGRA39 (ISO 12647-2:2004)" RGBProfile="sRGB IEC61966-2.1" '
            'SolidColorIntent="UseColorSettings" AfterBlendingIntent="UseColorSettings" '
            'DefaultImageIntent="UseColorSettings" RGBPolicy="PreserveEmbeddedProfiles" '
            'CMYKPolicy="CombinationOfPreserveAndSafeCmyk" AccurateLABSpots="false">'
            '<idPkg:Graphic src="Resources/Graphic.xml"/><idPkg:Styles src="Resources/Styles.xml"/>'
            '<idPkg:Preferences src="Resources/Preferences.xml"/>'
            f'{lay}'
            + "".join(f'<idPkg:MasterSpread src="{a}"/>' for a, _ in mestres_arq)
            + "".join(f'<idPkg:Spread src="{a}"/>' for a, _ in spreads_arq)
            + f'<Section Self="sec1" Length="{n_pag}" Name="" PageNumberStyle="Arabic" ContinueNumbering="false" '
            f'IncludeSectionPrefix="false" PageNumberStart="{PAGS[0]["numero"]}" Marker="" PageStart="{primeira_pag}" '
            'SectionPrefix=""/>'
            + "".join(f'<idPkg:Story src="Stories/Story_{s}.xml"/>' for s in STORIES)
            + "</Document>\n")


def main():
    m = mestres()
    s = spreads()
    destino = G.RAIZ / "indesign" / CAD / f"Melchior_{CAD}_rascunho.idml"
    with zipfile.ZipFile(destino, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.adobe.indesign-idml-package",
                   compress_type=zipfile.ZIP_STORED)
        arquivos = [("META-INF/container.xml", CAB + '<container version="1.0" '
                     'xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles>'
                     '<rootfile full-path="designmap.xml" media-type="text/xml"/></rootfiles></container>\n'),
                    ("designmap.xml", designmap(m, s, len(PAGS))),
                    ("Resources/Graphic.xml", graphic()), ("Resources/Styles.xml", styles()),
                    ("Resources/Preferences.xml", preferences())] + m + s + \
                   [(f"Stories/Story_{k}.xml", v) for k, v in STORIES.items()]
        for nome, xml in arquivos:
            z.writestr(nome, xml, compress_type=zipfile.ZIP_DEFLATED)
    print(destino, f"({len(PAGS)} pp, {len(STORIES)} textos)")
    return destino


if __name__ == "__main__":
    main()

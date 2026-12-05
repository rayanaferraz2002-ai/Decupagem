"""Capa do Melchior: arquivo separado (capa aberta = quarta capa + lombada + capa, numa página só de cada).

Estrutura MEDIDA na referência da Rayana (patterns/capa/CAPAS_ECO_FINAL.pdf): foto sangrada em cada painel,
faixa chapada na lombada, ano no topo e título no pé da lombada (girados), elemento gráfico e título na capa.
Nada de estilo novo: as áreas de texto/arte são marcadas na camada Direcionais (não imprime) para a Rayana.
Geometria em templates/modelos.yaml (capa). A lombada é PROVISÓRIA até a gráfica informar.
Uso: python3 indesign/aprovado/capa.py  →  saida/Melchior_Capa.idml + saida/Melchior_Capa_previa.pdf
"""
import pathlib
import re
import sys
import zipfile

import pymupdf
import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import livro as L  # noqa: E402

RAIZ = L.RAIZ
C = yaml.safe_load((RAIZ / "templates/modelos.yaml").read_text(encoding="utf-8"))["capa"]
MM = L.MM
A, P, LB, S = C["altura"], C["largura_painel"], C["lombada"], C["sangria"]
fx = L.fx
BASE = zipfile.ZipFile(RAIZ / "saida/Melchior_Direcao.idml")
DM = BASE.read("designmap.xml").decode("utf-8")
DOM = re.search(r'DOMVersion="([^"]+)"', DM).group(1)
SECAO = re.search(r'<Section Self="([^"]+)"', DM).group(1)
CAM = {m.group(2): m.group(1) for m in re.finditer(r'<Layer Self="([^"]+)" Name="([^"]+)"', DM)}
_m = "".join(BASE.read(n).decode("utf-8") for n in BASE.namelist() if n.startswith("MasterSpreads/"))
STORIES_MESTRE = set(re.findall(r'ParentStory="([^"]+)"', _m))
BACKING = re.findall(r'<XmlStory Self="([^"]+)"', BASE.read("XML/BackingStory.xml").decode("utf-8"))

# x do spread (pt): a lombada começa em 0 (BindingLocation 1 = depois da 1ª página)
X0 = {"quarta": -P, "lombada": 0.0, "capa": LB}
LARG = {"quarta": P, "lombada": LB, "capa": P}
Y0 = -A / 2                                     # topo do refile, em mm do spread


class Ids:
    k = 0

    def __call__(self, p):
        self.k += 1
        return f"{p}cz{self.k}"


novo = Ids()
stories = {}


def caminho(x0, y0, x1, y1):
    pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    a = "".join(f'<PathPointType Anchor="{fx(x)} {fx(y)}" LeftDirection="{fx(x)} {fx(y)}" RightDirection="{fx(x)} {fx(y)}"/>'
                for x, y in pts)
    return f'<Properties><PathGeometry><GeometryPathType PathOpen="false"><PathPointArray>{a}</PathPointArray></GeometryPathType></PathGeometry></Properties>'


def pt(painel, x, y):
    return (X0[painel] + x) * MM, (Y0 + y) * MM


def retangulo(painel, x0, y0, x1, y1, cor="Swatch/None", camada="Fundo", nome="$ID/"):
    a, b = pt(painel, x0, y0), pt(painel, x1, y1)
    return (f'<Rectangle Self="{novo("re")}" Name="{nome}" ItemLayer="{CAM[camada]}" ContentType="GraphicType" FillColor="{cor}" '
            f'StrokeColor="Swatch/None" StrokeWeight="0" ItemTransform="1 0 0 1 0 0">{caminho(a[0], a[1], b[0], b[1])}</Rectangle>')


def direcional(painel, caixa, msg, girado=False):
    sid = novo("st")
    stories[sid] = (L.CAB + f'<idPkg:Story {L.NS} DOMVersion="{DOM}"><Story Self="{sid}" AppliedTOCStyle="n" TrackChanges="false" '
                    'StoryTitle="$ID/" AppliedNamedGrid="n"><StoryPreference OpticalMarginAlignment="false" OpticalMarginSize="12" '
                    'FrameType="TextFrameType" StoryOrientation="Horizontal" StoryDirection="LeftToRightDirection"/>'
                    '<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/Direcional"><CharacterStyleRange '
                    f'AppliedCharacterStyle="{L.SEM_CS}"><Content>{L.escape(msg)}</Content></CharacterStyleRange>'
                    '</ParagraphStyleRange></Story></idPkg:Story>\n')
    x0, y0, x1, y1 = caixa
    if girado:   # lê de baixo para cima (como "ECO" e "2024" na lombada da referência)
        e, f = pt(painel, x0, y1)
        geo, tr = caminho(0, 0, (y1 - y0) * MM, (x1 - x0) * MM), f"0 -1 1 0 {fx(e)} {fx(f)}"
    else:
        a, b = pt(painel, x0, y0), pt(painel, x1, y1)
        geo, tr = caminho(a[0], a[1], b[0], b[1]), "1 0 0 1 0 0"
    return (f'<TextFrame Self="{novo("tf")}" ParentStory="{sid}" PreviousTextFrame="n" NextTextFrame="n" ContentType="TextType" '
            f'ItemLayer="{CAM["Direcionais"]}" FillColor="Swatch/None" StrokeColor="Swatch/None" StrokeWeight="0" ItemTransform="{tr}">'
            f'{geo}<TextFramePreference TextColumnCount="1" FirstBaselineOffset="CapHeight" VerticalJustification="CenterAlign" '
            'InsetSpacing="0 0 0 0"/></TextFrame>')


def itens():
    it = []
    # fotos sangradas (quadros vazios, nomeados): entram 5 mm sob a faixa da lombada, como na ECO
    it.append(retangulo("quarta", -S, -S, P + S, A + S, nome="Imagem quarta capa"))
    it.append(retangulo("capa", -S, -S, P + S, A + S, nome="Imagem capa"))
    it.append(retangulo("lombada", 0, -S, LB, A + S, cor=f'Color/{C["lombada_faixa"]}', camada="Conteúdo", nome="Faixa lombada"))
    m = "espaço reservado para a Rayana (modelo capa ECO)"
    it.append(direcional("quarta", [20, 120, P - 20, 160], f"[IMAGEM DA QUARTA CAPA (sangrada) — {m}]"))
    it.append(direcional("capa", [20, 20, P - 20, 60], f"[IMAGEM DA CAPA (sangrada) — {m}]"))
    lx0, lx1 = C["lombada_texto_largura"]
    k = LB / 23.1                                      # mantém a faixa centrada se a lombada mudar
    lx0, lx1 = LB / 2 - (23.1 / 2 - lx0) * k, LB / 2 + (lx1 - 23.1 / 2) * k
    y0, y1 = C["lombada_texto_topo"]
    it.append(direcional("lombada", [lx0, y0, lx1, y1], "[ANO / TEXTO]", girado=True))
    y0, y1 = C["lombada_texto_pe"]
    it.append(direcional("lombada", [lx0, y0, lx1, y1], "[TÍTULO]", girado=True))
    it.append(direcional("capa", C["frente_grafico"], f"[ELEMENTO GRÁFICO DA CAPA — {m}]"))
    it.append(direcional("capa", C["frente_titulo"], "[TÍTULO DA CAPA]"))
    return it


def pagina(painel, nome):
    x = X0[painel] * MM
    return (f'<Page Self="{novo("pg")}" Name="{nome}" AppliedAlternateLayout="{SECAO}" AppliedMaster="n" '
            f'GeometricBounds="0 0 {fx(A * MM)} {fx(LARG[painel] * MM)}" ItemTransform="1 0 0 1 {fx(x)} {fx(Y0 * MM)}" '
            'OverrideList="" MasterPageTransform="1 0 0 1 0 0"><MarginPreference ColumnCount="1" ColumnGutter="12" '
            'Top="0" Bottom="0" Left="0" Right="0"/></Page>')


def gravar(destino):
    sp = novo("sp")
    pags = [pagina("quarta", "1"), pagina("lombada", "2"), pagina("capa", "3")]
    primeira = re.search(r'Self="([^"]+)"', pags[0]).group(1)
    xml = (L.CAB + f'<idPkg:Spread {L.NS} DOMVersion="{DOM}"><Spread Self="{sp}" PageCount="3" BindingLocation="1" '
           'ShowMasterItems="false" AllowPageShuffle="false" ItemTransform="1 0 0 1 0 0">' + "".join(pags) + "".join(itens())
           + "</Spread></idPkg:Spread>\n")
    dm = re.sub(r'\s*<idPkg:Spread src="[^"]+" />', "", DM)
    dm = re.sub(r'\s*<idPkg:Story src="Stories/Story_([^"]+)\.xml" />', lambda m: m.group(0) if m.group(1) in STORIES_MESTRE else "", dm)
    ult_m = re.findall(r'<idPkg:MasterSpread src="[^"]+" />', dm)[-1]
    dm = dm.replace(ult_m, ult_m + f'\n\t<idPkg:Spread src="Spreads/Spread_{sp}.xml" />', 1)
    ult_s = re.findall(r'<idPkg:Story src="[^"]+" />', dm)[-1]
    dm = dm.replace(ult_s, ult_s + "\n\t" + "\n\t".join(f'<idPkg:Story src="Stories/Story_{s}.xml" />' for s in stories), 1)
    dm = re.sub(r'StoryList="[^"]*"', f'StoryList="{" ".join(sorted(STORIES_MESTRE) + list(stories) + BACKING)}"', dm, count=1)
    dm = re.sub(r'(<Section Self="[^"]+" Length=")\d+(" AlternateLayoutLength=")\d+', r"\g<1>3\g<2>3", dm)
    dm = re.sub(r'PageNumberStart="\d+"', 'PageNumberStart="1"', dm)
    dm = re.sub(r'PageStart="[^"]+"', f'PageStart="{primeira}"', dm)
    with zipfile.ZipFile(destino, "w") as zo:
        zo.writestr(zipfile.ZipInfo("mimetype"), BASE.read("mimetype"), compress_type=zipfile.ZIP_STORED)
        for nm in BASE.namelist():
            if nm == "mimetype" or nm.startswith("Spreads/") or (nm.startswith("Stories/") and nm[14:-4] not in STORIES_MESTRE):
                continue
            zo.writestr(nm, dm.encode("utf-8") if nm == "designmap.xml" else BASE.read(nm), compress_type=zipfile.ZIP_DEFLATED)
        zo.writestr(f"Spreads/Spread_{sp}.xml", xml.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for s, x in stories.items():
            zo.writestr(f"Stories/Story_{s}.xml", x.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)


def previa(destino):
    """Esquema da capa aberta (não é arte): painéis, dobras, sangria, faixa da lombada e áreas reservadas."""
    M = 12
    W, H = (2 * P + LB + 2 * S + 2 * M) * MM, (A + 2 * S + 2 * M) * MM
    d = pymupdf.open()
    pg = d.new_page(width=W, height=H)
    ox, oy = (M + S) * MM, (M + S) * MM
    r = lambda x0, y0, x1, y1: pymupdf.Rect(ox + x0 * MM, oy + y0 * MM, ox + x1 * MM, oy + y1 * MM)
    pg.draw_rect(r(-S, -S, 2 * P + LB + S, A + S), color=None, fill=(0.85, 0.85, 0.85))
    pg.draw_rect(r(P, -S, P + LB, A + S), color=None, fill=(0, 0, 0))
    rosa = (0.98, 0.6, 0.8)
    zonas = [(P + LB + 20, 20, 2 * P + LB - 20, 60, "IMAGEM DA CAPA"), (20, 120, P - 20, 160, "IMAGEM DA QUARTA CAPA")]
    fg, ft = C["frente_grafico"], C["frente_titulo"]
    zonas += [(P + LB + fg[0], fg[1], P + LB + fg[2], fg[3], "ELEMENTO GRÁFICO"), (P + LB + ft[0], ft[1], P + LB + ft[2], ft[3], "TÍTULO")]
    lx0, lx1 = C["lombada_texto_largura"]
    k = LB / 23.1
    lx0, lx1 = LB / 2 - (23.1 / 2 - lx0) * k, LB / 2 + (lx1 - 23.1 / 2) * k
    for y0, y1, t in [(*C["lombada_texto_topo"], "ANO"), (*C["lombada_texto_pe"], "TÍTULO")]:
        zonas.append((P + lx0, y0, P + lx1, y1, t))
    for x0, y0, x1, y1, t in zonas:
        pg.draw_rect(r(x0, y0, x1, y1), color=rosa, fill=rosa, fill_opacity=0.5, width=0.5)
        rr = r(x0, y0, x1, y1)
        if rr.width > rr.height:
            pg.insert_textbox(rr, t, fontsize=9, align=1, color=(0.5, 0, 0.25))
        else:
            pg.insert_text((rr.x0 + rr.width / 2 + 3, rr.y1 - 4), t, fontsize=8, rotate=90, color=(1, 0.75, 0.9))
    for x in (0, P, P + LB, 2 * P + LB):            # refile e dobras
        pg.draw_line((ox + x * MM, oy - (S + M) * MM), (ox + x * MM, oy - S * MM), color=(0, 0, 0), width=0.4)
        pg.draw_line((ox + x * MM, oy + (A + S) * MM), (ox + x * MM, oy + (A + S + M) * MM), color=(0, 0, 0), width=0.4)
    for y in (0, A):
        for x in (-S - M, 2 * P + LB + S):
            pg.draw_line((ox + x * MM, oy + y * MM), (ox + (x + M) * MM, oy + y * MM), color=(0, 0, 0), width=0.4)
    pg.insert_text((ox, oy + (A + S + 8) * MM), f"Capa aberta {fx(2 * P + LB)} × {A} mm · painéis {P} mm · lombada {LB} mm "
                   "(PROVISÓRIA: medida da ECO — confirmar com a gráfica) · sangria 5 mm", fontsize=8)
    for x, t in [(P / 2, "QUARTA CAPA"), (P + LB + P / 2, "CAPA")]:
        pg.insert_text((ox + x * MM - 25, oy - (S + 4) * MM), t, fontsize=9)
    d.save(destino)


if __name__ == "__main__":
    gravar(RAIZ / "saida/Melchior_Capa.idml")
    previa(RAIZ / "saida/Melchior_Capa_previa.pdf")
    print("ok", f"{2 * P + LB} x {A} mm, lombada {LB}")

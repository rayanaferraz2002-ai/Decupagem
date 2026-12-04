"""Inventário da versão APROVADA (IDML da Rayana): por página, quadros de texto/imagem em mm na página."""
import json, re, sys, zipfile
import xml.etree.ElementTree as ET

PT = 72 / 25.4
IDML = sys.argv[1] if len(sys.argv) > 1 else "patterns/aprovado/Melchior_Caderno_de_Arte_final_fundos_APROVADO.idml"
z = zipfile.ZipFile(IDML)
dm = z.read("designmap.xml").decode()
spreads = re.findall(r'<idPkg:Spread src="([^"]+)"', dm)
camadas = dict(re.findall(r'<Layer Self="([^"]+)" Name="([^"]+)"', dm))


def mat(s):
    return [float(v) for v in (s or "1 0 0 1 0 0").split()]


def mul(a, b):  # a depois de b
    return [a[0]*b[0]+a[2]*b[1], a[1]*b[0]+a[3]*b[1], a[0]*b[2]+a[2]*b[3], a[1]*b[2]+a[3]*b[3],
            a[0]*b[4]+a[2]*b[5]+a[4], a[1]*b[4]+a[3]*b[5]+a[5]]


def ap(m, x, y):
    return m[0]*x+m[2]*y+m[4], m[1]*x+m[3]*y+m[5]


def caixa(el, m):
    pts = [tuple(map(float, p.get("Anchor").split())) for p in el.iter("PathPointType")]
    if not pts:
        return None
    q = [ap(m, x, y) for x, y in pts]
    xs, ys = [a for a, _ in q], [b for _, b in q]
    return [min(xs), min(ys), max(xs), max(ys)]


def story_info(sid):
    try:
        x = z.read(f"Stories/Story_{sid}.xml").decode()
    except KeyError:
        return None
    root = ET.fromstring(x)
    paras = []
    for psr in root.iter("ParagraphStyleRange"):
        est = psr.get("AppliedParagraphStyle", "").split("/")[-1]
        txt = "".join((c.text or "") if c.tag == "Content" else ("\n" if c.tag == "Br" else "") for c in psr.iter() if c.tag in ("Content", "Br"))
        loc = sorted({k for csr in psr.iter("CharacterStyleRange") for k in ("PointSize", "Leading") if csr.get(k) or csr.find(f"Properties/{k}") is not None} |
                     {k for k in ("PointSize",) if psr.get(k)})
        paras.append({"estilo": est, "texto": txt, "local": loc})
    return paras


paginas = []
for sp in spreads:
    root = ET.fromstring(z.read(sp))
    s = root.find("Spread")
    pgs = []
    for p in s.findall("Page"):
        m = mat(p.get("ItemTransform"))
        gb = [float(v) for v in p.get("GeometricBounds").split()]  # y0 x0 y1 x1
        x0, y0 = ap(m, gb[1], gb[0])
        x1, y1 = ap(m, gb[3], gb[2])
        pgs.append({"nome": p.get("Name"), "self": p.get("Self"), "spread": sp, "bx": [x0, y0, x1, y1], "itens": []})
    def visita(el, m):
        for ch in el:
            if ch.tag in ("Rectangle", "TextFrame", "Polygon", "Oval", "Group", "GraphicLine"):
                mm_ = mul(m, mat(ch.get("ItemTransform")))
                if ch.tag == "Group":
                    visita(ch, mm_)
                    continue
                b = caixa(ch, mm_)
                if not b:
                    continue
                cx = (b[0] + b[2]) / 2
                pg = min(pgs, key=lambda P: 0 if P["bx"][0] <= cx <= P["bx"][2] else min(abs(cx - P["bx"][0]), abs(cx - P["bx"][2])))
                ox, oy = pg["bx"][0], pg["bx"][1]
                it = {"tipo": ch.tag, "self": ch.get("Self"), "camada": camadas.get(ch.get("ItemLayer")),
                      "mm": [round((b[0]-ox)/PT, 1), round((b[1]-oy)/PT, 1), round((b[2]-ox)/PT, 1), round((b[3]-oy)/PT, 1)],
                      "rot": [round(v, 3) for v in mm_[:4]]}
                if ch.tag == "TextFrame":
                    it["story"] = ch.get("ParentStory")
                    it["prev"], it["prox"] = ch.get("PreviousTextFrame"), ch.get("NextTextFrame")
                    it["paras"] = story_info(ch.get("ParentStory"))
                    it["fill"] = ch.get("FillColor")
                lk = ch.find(".//Link")
                if lk is not None:
                    it["link"] = lk.get("LinkResourceURI").split("/")[-1].replace("%20", " ")
                    img = next((g for g in ch if g.tag in ("Image", "PDF", "EPS")), None)
                    if img is not None:
                        im_m = mul(mm_, mat(img.get("ItemTransform")))
                        gbn = img.find("Properties/GraphicBounds")
                        if gbn is not None:
                            gw = float(gbn.get("Right")) - float(gbn.get("Left")); gh = float(gbn.get("Bottom")) - float(gbn.get("Top"))
                            q = [ap(im_m, float(gbn.get("Left")) + a * gw, float(gbn.get("Top")) + b_ * gh) for a in (0, 1) for b_ in (0, 1)]
                            it["img_mm"] = [round((min(x for x, _ in q)-ox)/PT, 1), round((min(y for _, y in q)-oy)/PT, 1),
                                            round((max(x for x, _ in q)-ox)/PT, 1), round((max(y for _, y in q)-oy)/PT, 1)]
                pg["itens"].append(it)
            else:
                visita(ch, m) if ch.tag in ("Spread",) else None
    visita(s, [1, 0, 0, 1, 0, 0])
    paginas += pgs
json.dump(paginas, open(sys.argv[2] if len(sys.argv) > 2 else "indesign/aprovado/inventario.json", "w"), ensure_ascii=False, indent=1)
print(len(paginas), "páginas")

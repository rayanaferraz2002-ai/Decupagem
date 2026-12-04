"""Fundos da Rayana: os quadros de fundo das páginas e mestres DELA (camada Fundo), copiados tal como estão
(mesmo arquivo, mesmo vínculo, mesma transformação), e o desenho deles na prévia.
Lado que ela não usou → espelhado na lombada (como ela fez com papel_bolinhas nas pp. 154–155)."""
import pathlib
import re
import xml.etree.ElementTree as ET
import zipfile

from PIL import Image, ImageChops

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def _mat(s):
    return [float(v) for v in s.split()]


def _mul(m, n):   # m ∘ n (aplica n, depois m)
    a, b, c, d, e, f = m
    A, B, C, D, E, F = n
    return [a * A + c * B, b * A + d * B, a * C + c * D, b * C + d * D, a * E + c * F + e, b * E + d * F + f]


def _ap(m, x, y):
    return m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]


ESPELHO = [-1, 0, 0, 1, 0, 0]


class Fundos:
    def __init__(self, cfg):
        self.cfg = cfg
        z = zipfile.ZipFile(RAIZ / cfg["idml"])
        dm = z.read("designmap.xml").decode()
        lay = {m.group(2): m.group(1) for m in re.finditer(r'<Layer Self="([^"]+)" Name="([^"]+)"', dm)}
        self.camada = lay["Fundo"]
        self.lib = {}       # nome do arquivo -> {lado: Element}
        self.mestres = {}   # "A-Claro" -> {lado: [Element...]}
        for s in re.findall(r'<idPkg:(?:Master)?Spread src="([^"]+)"', dm):
            raiz = ET.fromstring(z.read(s))[0]
            mestre = None
            if raiz.tag == "MasterSpread":
                mestre = f'{raiz.get("NamePrefix")}-{raiz.get("BaseName")}'
            for el in raiz:
                if el.tag != "Rectangle":
                    continue
                lk0 = el.find(".//Link")
                nome0 = lk0.get("LinkResourceURI").split("/")[-1].replace("%20", " ").replace("file:", "") if lk0 is not None else ""
                if el.get("ItemLayer") != self.camada and nome0 not in cfg.get("tambem_na_camada_conteudo", []):
                    continue
                lado = "direita" if self._centro(el) > 0 else "esquerda"
                if mestre:
                    self.mestres.setdefault(mestre, {}).setdefault(lado, []).append(el)
                    continue
                lk = el.find(".//Link")
                if lk is None:
                    continue
                nome = lk.get("LinkResourceURI").split("/")[-1].replace("%20", " ").replace("file:", "")
                self.lib.setdefault(nome, {}).setdefault(lado, el)

    @staticmethod
    def _centro(el):
        t = _mat(el.get("ItemTransform"))
        xs = [_ap(t, *map(float, a.get("Anchor").split()))[0] for a in el.iter("PathPointType")]
        return (min(xs) + max(xs)) / 2

    def elemento(self, nome, lado):
        """(Element, espelhado?) para a página do lado pedido."""
        lados = self.lib[nome]
        if lado in lados:
            return lados[lado], False
        return next(iter(lados.values())), True

    def xml(self, nome, lado, novo_id):
        el, esp = self.elemento(nome, lado)
        el = ET.fromstring(ET.tostring(el))
        if esp:
            el.set("ItemTransform", " ".join(f"{v:.6g}" for v in _mul(ESPELHO, _mat(el.get("ItemTransform")))))
        for sub in el.iter():
            if sub.get("Self"):
                sub.set("Self", novo_id())
        return ET.tostring(el, encoding="unicode")

    # ---------------------------------------------------------------- prévia
    def _local(self, nome):
        return self.cfg["arquivos_previa"].get(nome)

    def _desenha(self, tela, el, esp, ppt, ox, oy, cor_swatch):
        tr = _mat(el.get("ItemTransform"))
        if esp:
            tr = _mul(ESPELHO, tr)
        pts = [_ap(tr, *map(float, a.get("Anchor").split())) for a in el.iter("PathPointType")]
        x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
        y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
        caixa = [int((x0 - ox) * ppt), int((y0 - oy) * ppt), int((x1 - ox) * ppt), int((y1 - oy) * ppt)]
        cor = el.get("FillColor")
        if cor and cor in cor_swatch:
            tela.paste(cor_swatch[cor], caixa)
        im_el = el.find("Image")
        if im_el is None:
            return []
        lk = im_el.find("Link")
        nome = lk.get("LinkResourceURI").split("/")[-1].replace("%20", " ").replace("file:", "")
        arq = self._local(nome)
        if not arq or not (RAIZ / arq).exists():
            return [nome]
        img = Image.open(RAIZ / arq).convert("RGB")
        gb = im_el.find("Properties/GraphicBounds")
        gw, gh = float(gb.get("Right")) - float(gb.get("Left")), float(gb.get("Bottom")) - float(gb.get("Top"))
        s = [gw / img.width, 0, 0, gh / img.height, float(gb.get("Left")), float(gb.get("Top"))]
        tot = _mul(tr, _mul(_mat(im_el.get("ItemTransform")), s))     # pixel → pt do spread
        tela_px = [ppt, 0, 0, ppt, -ox * ppt, -oy * ppt]
        m = _mul(tela_px, tot)                                        # pixel → pixel da tela
        a, b, c, d, e, f = m
        det = a * d - b * c                                           # inversa para o PIL
        inv = [d / det, -c / det, (c * f - d * e) / det, -b / det, a / det, (b * e - a * f) / det]
        cam = img.transform(tela.size, Image.AFFINE, inv, resample=Image.BILINEAR, fillcolor=(255, 255, 255))
        masc = Image.new("L", tela.size, 0)
        masc.paste(255, caixa)
        borda = img.transform(tela.size, Image.AFFINE, inv, fillcolor=0) if False else None
        cobre = Image.new("L", img.size, 255).transform(tela.size, Image.AFFINE, inv, fillcolor=0)
        masc = ImageChops.multiply(masc, cobre)
        bl = el.find(".//BlendingSetting")
        if bl is not None and bl.get("BlendMode") == "Multiply":
            cam = ImageChops.multiply(cam, tela)
        tela.paste(cam, (0, 0), masc)
        return []

    def raster(self, lado, mestre, nomes, ppt, cores):
        """Imagem da página (sem sangria) com mestre + fundos. Devolve (PIL.Image, [arquivos que faltam])."""
        W, H = 595.2756, 841.8898
        ox = -W if lado == "esquerda" else 0
        oy = -H / 2
        tela = Image.new("RGB", (int(W * ppt), int(H * ppt)), "white")
        falta = []
        for el in self.mestres.get(mestre, {}).get(lado, []):
            falta += self._desenha(tela, el, False, ppt, ox, oy, cores)
        for nome in nomes:
            el, esp = self.elemento(nome, lado)
            falta += self._desenha(tela, el, esp, ppt, ox, oy, cores)
        return tela, falta

#!/usr/bin/env python3
"""Gera, a partir de templates/modelos.yaml + cadernos/<caderno>/plano.yaml:
  indesign/<caderno>/montar-caderno.jsx   monta o .indd no InDesign (mestres, estilos, cores, camadas, páginas)
  indesign/<caderno>/dados/<caderno>.json  páginas resolvidas (mesmos dados do .jsx)
  saida/<caderno>_rascunho.pdf             prévia do rascunho (não é o PDF de gráfica)

Uso: python3 indesign/gerar_caderno.py arte
"""
import json
import pathlib
import re
import sys

import yaml
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CAD = sys.argv[1] if len(sys.argv) > 1 else "arte"
M = yaml.safe_load((RAIZ / "templates/modelos.yaml").read_text(encoding="utf-8"))
P = yaml.safe_load((RAIZ / f"cadernos/{CAD}/plano.yaml").read_text(encoding="utf-8"))
W, H = M["pagina"]["largura"], M["pagina"]["altura"]
SEM_FUNDOS = bool(P.get("sem_fundos"))   # Rayana 03/12: "não vamos focar nos fundos" — ela faz os fundos; aqui só textos e fotos
if SEM_FUNDOS:
    M["paginas_mestre"] = {k: None for k in M["paginas_mestre"]}
    M["texturas_mestre"], M["texturas_mesclagem"] = {}, {}
SO_TEXTO = bool(P.get("so_texto"))   # arquivo só com os textos dos modelos: sem cores, fundos, texturas nem imagens
if SO_TEXTO:
    for _e in M["estilos"].values():
        if _e.get("cor") != "Direcional":
            _e["cor"] = "Black"
    M["cores"] = {k: v for k, v in M["cores"].items() if k == "Direcional"}
    M["paginas_mestre"] = {k: None for k in M["paginas_mestre"]}
    M["texturas_mestre"], M["texturas_mesclagem"] = {}, {}


# ---------------------------------------------------------------- páginas resolvidas
def preencher(s, params):
    # {nome} ou {nome|padrão}: o padrão entra quando o plano não traz o parâmetro
    return re.sub(r"\{(\w+)(?:\|([^}]*))?\}", lambda m: str(params.get(m.group(1), m.group(2) or "")), s)


def espelhar(box):
    x0, y0, x1, y1 = box
    return [W - x1, y0, W - x0, y1]


HIST = {}  # chave -> {"paras": [...], "estilo": ...}  (texto original, intocado)


def paragrafos_do_texto(nome, faixa):
    ps = [p.strip() for p in (RAIZ / f"cadernos/{CAD}/textos/{nome}.md").read_text(encoding="utf-8").split("\n\n") if p.strip()]
    a, _, b = str(faixa).partition("-")
    ini = int(a) - 1
    fim = (int(b) if b else len(ps)) if "-" in str(faixa) else ini + 1
    return ps[ini:fim]


def espelhado(arq):
    """Cópia espelhada na horizontal de links/fundos/<arq> (como a Rayana faz no par: frame -1 0 0 1)."""
    if arq is None or arq == "nenhum":
        return arq
    from PIL import Image, ImageOps
    base = RAIZ / "indesign" / CAD / "links" / "fundos"
    nome = "espelhado/" + arq
    destino = base / nome
    if not destino.exists():
        destino.parent.mkdir(exist_ok=True)
        ImageOps.mirror(Image.open(base / arq)).save(destino, quality=92)
    return nome


def papel_quadro(e, esquerda):
    """mancha: [x0, y0, x1] em mm = onde fica o PAPEL (sem a transparência em volta); altura segue a proporção.
    Devolve o quadro da imagem inteira (PNG do tamanho de uma A4) que põe a mancha ali."""
    pp = M["papeis"][e["arquivo"]]
    x0, y0, x1 = e["mancha"]
    if esquerda:
        x0, x1 = W - x1, W - x0
    mx0, my0, mx1, _ = pp["mancha_px"]
    pw, ph = pp["px"]
    s = (x1 - x0) / (mx1 - mx0)
    return {"tipo": "imagem", "fixo": True, "arquivo": "fundos/" + e["arquivo"], "d": "papel com fita",
            "box": [round(x0 - mx0 * s, 2), round(y0 - my0 * s, 2), round(x0 + (pw - mx0) * s, 2), round(y0 + (ph - my0) * s, 2)]}


def resolver():
    paginas, n = [], P["primeira_pagina"]
    for item in P["paginas"]:
        mod = M["modelos"][item["modelo"]] if item["modelo"] != "branco" else \
            {"mestre": item.get("mestre", "C-Livre"), "elementos": [] if not item.get("texto") else
             [{"tipo": "texto", "estilo": "Texto", "conteudo": "", "corpo": True,   # caixa de texto = margens
               "box": [M["margens"]["interna"], M["margens"]["topo"],
                       M["pagina"]["largura"] - M["margens"]["externa"], M["pagina"]["altura"] - M["margens"]["base"]]}]}
        qtd = mod.get("paginas", 1)
        if qtd == 2 and n % 2:
            raise SystemExit(f"{item['modelo']} é par de páginas e cairia na p. {n} (ímpar). Ajuste o plano.")
        mestres = mod["mestre"] if isinstance(mod["mestre"], list) else [mod["mestre"]]
        for k in range(qtd):
            esquerda = n % 2 == 0
            els = []
            for e in mod.get("elementos", []):
                e = dict(e)
                if esquerda:
                    if "box" in e:
                        e["box"] = espelhar(e["box"])
                    if "fundo_box" in e:
                        e["fundo_box"] = espelhar(e["fundo_box"])
                els.append(e)
            if k == 0:  # elementos do par de páginas: coordenadas do spread, presos à página esquerda
                els += [dict(e, spread=True) for e in mod.get("elementos_spread", [])]
            fundo = item.get("fundo", mod.get("fundo"))   # imagem sangrada da página (links/fundos/), por baixo de tudo
            rod = P.get("fundos_rodizio")   # plano: fundos em rodízio, página a página (exceto modelos com fundo fixo)
            if rod and "fundo" not in item and item["modelo"] not in P.get("fundo_do_modelo", []):
                fundo = rod[(n - P["primeira_pagina"]) % len(rod)]
            par = P.get("fundos_por_par")   # Rayana 03/12 (v2): o MESMO fundo nas duas páginas do par, espelhado na página esquerda
            if par and "fundo" not in item and item["modelo"] not in P.get("fundo_do_modelo", []):
                fundo = par[((n - n % 2) - (P["primeira_pagina"] - P["primeira_pagina"] % 2)) // 2 % len(par)]
                if fundo and esquerda:
                    fundo = espelhado(fundo)
            if isinstance(fundo, list):
                fundo = fundo[k]
            if fundo and fundo != "nenhum" and not SEM_FUNDOS:
                sg = M["pagina"]["sangria"]
                els.insert(0, {"tipo": "imagem", "box": [-sg, -sg, W, H + sg] if esquerda else [0, -sg, W + sg, H + sg],
                               "arquivo": "fundos/" + fundo, "d": "fundo", "camada": "fundo", "fixo": True})
            for e in els:
                if e["tipo"] == "papel":   # papel com fita (PNG transparente): quadro calculado pela mancha de papel
                    e.update(papel_quadro(e, esquerda and not e.get("spread")))
            imgs = list(item.get("imagens") or [])   # arquivos em indesign/<caderno>/links/, na ordem dos quadros
            for e in els:
                if e["tipo"] == "imagem" and not e.get("fixo") and item.get("caber"):
                    e["caber"] = True   # prancha inteira no quadro (sem cortar), centrada
                if e["tipo"] == "imagem" and imgs and not e.get("fixo"):
                    e["arquivo"] = imgs.pop(0) or None
                for c in ("conteudo", "d", "estilo"):
                    if c in e:
                        e[c] = preencher(e[c], item)
                if "estilos" in e:
                    e["estilos"] = [preencher(s, item) for s in e["estilos"]]
                if e["tipo"] == "texto" and e.get("corpo") and item.get("texto"):
                    chave = f"{item['texto']}:{item.get('paragrafos', '1-')}"
                    e["historia"] = chave
                    HIST.setdefault(chave, {"paras": paragrafos_do_texto(item["texto"], item.get("paragrafos", "1-")),
                                            "estilo": e["estilo"]})
                    e["conteudo"] = ""
                if e.get("alinhamento") == "externa":
                    e["alinhamento"] = "esquerda" if esquerda else "direita"
                if e["tipo"] == "texto":  # parágrafos (texto, estilo); parâmetro vazio = parágrafo some
                    alt = e.pop("estilos_alternados", None)
                    n_par = len(e["conteudo"].split("\r"))
                    ests = e.pop("estilos", None) or ([alt[i % len(alt)] for i in range(n_par)] if alt else [e.get("estilo")] * n_par)
                    e["paragrafos"] = [[t, s] for t, s in zip(e["conteudo"].split("\r"), ests) if t.strip()]
            if SO_TEXTO:
                els = [e for e in els if e["tipo"] == "texto"]
                for e in els:
                    e.pop("fundo", None)
            if SO_TEXTO or item.get("rotulo"):   # rótulo do modelo na camada Direcionais (não imprime)
                rot = item.get("rotulo", item["modelo"]) + (f" ({k + 1}/{qtd})" if qtd > 1 else "")
                els.append({"tipo": "texto", "estilo": "Direcional", "camada": "direcional", "alinhamento": "esquerda",
                            "box": [15, 8, 195, 14], "paragrafos": [[rot, "Direcional"]], "conteudo": rot})
            paginas.append({"numero": n, "lado": "esquerda" if esquerda else "direita",
                            "modelo": item["modelo"], "mestre": mestres[k], "elementos": els})
            n += 1
    return paginas


PAGS = resolver()


# ---------------------------------------------------------------- InDesign (.jsx)
def jsx():
    estilos = M["estilos"]
    cores = {k: v["rgb"] for k, v in M["cores"].items()}
    dados = {"paginas": PAGS, "estilos": estilos, "cores": cores, "mestres": M["paginas_mestre"], "texturas": M.get("texturas_mestre", {}), "mesclagem": M.get("texturas_mesclagem", {}),
             "folio": M["folio"], "traco": M["caixa_traco_pt"], "W": W, "H": H,
             "sangria": M["pagina"]["sangria"], "primeira": P["primeira_pagina"], "caderno": CAD, "historias": HIST}
    return "// Gerado por indesign/gerar_caderno.py — NÃO editar à mão; edite modelos.yaml / plano.yaml.\n" \
        "// Uso: InDesign > Janela > Utilitários > Scripts > clique duplo. Salva o .indd ao lado deste arquivo.\n" \
        "#target indesign\n" \
        f"var D = {json.dumps(dados, ensure_ascii=False)};\n" + JSX_CORPO


JSX_CORPO = r'''
(function () {
  app.scriptPreferences.measurementUnit = MeasurementUnits.MILLIMETERS;
  app.scriptPreferences.userInteractionLevel = UserInteractionLevels.NEVER_INTERACT;
  var doc = app.documents.add(false);
  with (doc.documentPreferences) {
    pageWidth = D.W; pageHeight = D.H; facingPages = true;
    intent = DocumentIntentOptions.PRINT_INTENT;
    documentBleedUniformSize = true; documentBleedTopOffset = D.sangria;
  }
  doc.viewPreferences.horizontalMeasurementUnits = MeasurementUnits.MILLIMETERS;
  doc.viewPreferences.verticalMeasurementUnits = MeasurementUnits.MILLIMETERS;
  doc.viewPreferences.rulerOrigin = RulerOrigin.SPREAD_ORIGIN;
  doc.zeroPoint = [0, 0];
  try { doc.cmykProfile = "Coated FOGRA39 (ISO 12647-2:2004)"; } catch (e) {}
  doc.sections[0].continueNumbering = false;
  doc.sections[0].pageNumberStart = D.primeira;   // par -> 1a página é esquerda
  with (doc.marginPreferences) { top = 0; bottom = 0; left = 0; right = 0; }

  // camadas
  var lFundo = doc.layers[0]; lFundo.name = "Fundo";
  var lCont = doc.layers.add({name: "Conteúdo"});
  var lDir = doc.layers.add({name: "Direcionais", printable: false, layerColor: UIColors.MAGENTA});
  lDir.move(LocationOptions.AT_BEGINNING);

  // cores
  for (var c in D.cores) {
    var v = D.cores[c];
    doc.colors.add({name: c, model: ColorModel.PROCESS, space: ColorSpace.RGB, colorValue: v});
  }
  function cor(n) { return doc.swatches.itemByName(n); }

  // estilos de parágrafo
  var ALN = {esquerda: Justification.LEFT_ALIGN, centro: Justification.CENTER_ALIGN,
             direita: Justification.RIGHT_ALIGN, justificado: Justification.LEFT_JUSTIFIED};
  for (var s in D.estilos) {
    var e = D.estilos[s];
    var ps = doc.paragraphStyles.add({name: s});
    try { ps.appliedFont = e.fonte + "\t" + e.estilo; } catch (err) { try { ps.appliedFont = e.fonte; ps.fontStyle = e.estilo; } catch (err2) {} }
    ps.pointSize = e.corpo; ps.leading = e.entrelinha; ps.fillColor = cor(e.cor);
    ps.hyphenation = false;
    if (e.alinhamento) ps.justification = ALN[e.alinhamento];
  }

  // mestres: A-Claro, B-Mundo, C-Livre — fundo sangrado + folio
  var base = doc.masterSpreads[0];
  var nomes = []; for (var m in D.mestres) nomes.push(m);
  for (var i = 0; i < nomes.length; i++) {
    var ms = (i == 0) ? base : doc.masterSpreads.add();
    ms.namePrefix = nomes[i].split("-")[0]; ms.baseName = nomes[i].split("-")[1];
    var fundo = D.mestres[nomes[i]];
    for (var p = 0; p < 2; p++) {
      var pg = ms.pages[p], ox = p * D.W, esq = (p == 0);
      if (fundo) {
        var b = esq ? [-D.sangria, -D.sangria, D.H + D.sangria, D.W] : [-D.sangria, ox, D.H + D.sangria, ox + D.W + D.sangria];
        pg.rectangles.add({geometricBounds: b, fillColor: cor(fundo), strokeWeight: 0, itemLayer: lFundo});
      }
      var tx = D.texturas[nomes[i]];
      if (tx) {
        var bt = esq ? [-D.sangria, -D.sangria, D.H + D.sangria, D.W] : [-D.sangria, ox, D.H + D.sangria, ox + D.W + D.sangria];
        var arq = File(File($.fileName).parent + "/links/" + tx);
        var rt = pg.rectangles.add({geometricBounds: bt, strokeWeight: 0, itemLayer: lFundo});
        if (arq.exists) { rt.place(arq); rt.fit(FitOptions.FILL_PROPORTIONALLY); rt.fit(FitOptions.CENTER_CONTENT);
          if (D.mesclagem[nomes[i]] == "Multiply") rt.transparencySettings.blendingSettings.blendMode = BlendMode.MULTIPLY; }
        else alert("Textura não encontrada: " + arq.fsName);
      }
      var fx = esq ? [D.folio.x_externo, D.folio.x_externo + D.folio.largura]
                   : [D.W - D.folio.x_externo - D.folio.largura, D.W - D.folio.x_externo];
      var tf = pg.textFrames.add({itemLayer: lCont,
        geometricBounds: [D.folio.y_topo_maiuscula, ox + fx[0], D.folio.y_topo_maiuscula + 8, ox + fx[1]]});
      tf.textFramePreferences.firstBaselineOffset = FirstBaseline.CAP_HEIGHT;
      tf.textFramePreferences.insetSpacing = [0, 0, 0, 0];
      tf.insertionPoints[0].contents = SpecialCharacters.AUTO_PAGE_NUMBER;
      tf.paragraphs[0].appliedParagraphStyle = doc.paragraphStyles.itemByName(D.folio.estilo);
      tf.paragraphs[0].justification = esq ? Justification.LEFT_ALIGN : Justification.RIGHT_ALIGN;
    }
  }

  // páginas
  while (doc.pages.length < D.paginas.length) doc.pages.add();
  function gb(box, ox) { return [box[1], box[0] + ox, box[3], box[2] + ox]; }
  function texto(pg, box, ox, conteudo, estilo, aln, camada) {
    var t = pg.textFrames.add({geometricBounds: gb(box, ox), itemLayer: camada});
    t.textFramePreferences.insetSpacing = [0, 0, 0, 0];
    t.textFramePreferences.firstBaselineOffset = FirstBaseline.CAP_HEIGHT;
    t.contents = conteudo;
    t.parentStory.paragraphs.everyItem().appliedParagraphStyle = doc.paragraphStyles.itemByName(estilo);
    if (aln) t.parentStory.paragraphs.everyItem().justification = ALN[aln];
    return t;
  }
  function direcional(pg, box, ox, txt) {
    var t = texto(pg, box, ox, txt, "Direcional", "centro", lDir);
    t.textFramePreferences.verticalJustification = VerticalJustification.CENTER_ALIGN;
    t.textFramePreferences.firstBaselineOffset = FirstBaseline.ASCENT_OFFSET;
  }
  var QUADROS = {};
  for (var i = 0; i < D.paginas.length; i++) {
    var P = D.paginas[i], pg = doc.pages[i];
    pg.appliedMaster = doc.masterSpreads.itemByName(P.mestre);
    var ox = (pg.side == PageSideOptions.RIGHT_HAND) ? D.W : 0;
    for (var k = 0; k < P.elementos.length; k++) {
      var E = P.elementos[k];
      if (E.tipo == "caixa") {
        pg.rectangles.add({geometricBounds: gb(E.box, ox), itemLayer: lCont, fillColor: "None",
                           strokeColor: cor("Paper"), strokeWeight: D.traco + "pt"});
      } else if (E.tipo == "imagem") {
        var r = pg.rectangles.add({geometricBounds: gb(E.box, ox), itemLayer: E.camada == "fundo" ? lFundo : lCont,
                                   contentType: ContentType.GRAPHIC_TYPE, strokeWeight: 0, fillColor: "None"});
        r.label = E.d;
        var fi = E.arquivo ? File(File($.fileName).parent + "/links/" + E.arquivo) : null;
        if (fi && fi.exists) { r.place(fi); r.fit(E.caber ? FitOptions.PROPORTIONALLY : FitOptions.FILL_PROPORTIONALLY); r.fit(FitOptions.CENTER_CONTENT); }
        else direcional(pg, E.box, ox, "[IMAGEM] " + E.d);
      } else if (E.tipo == "tabela") {
        var r2 = pg.rectangles.add({geometricBounds: gb(E.box, ox), itemLayer: lDir, fillColor: "None",  // só marca a área; não imprime
                                    strokeColor: cor("Mundo-Cor"), strokeWeight: "0.5pt"});
        r2.label = E.d;
        direcional(pg, E.box, ox, E.d);
      } else if (E.tipo == "texto" && E.historia) {
        var th = pg.textFrames.add({geometricBounds: gb(E.box, ox), itemLayer: lCont});
        th.textFramePreferences.insetSpacing = [0, 0, 0, 0];
        th.textFramePreferences.firstBaselineOffset = FirstBaseline.CAP_HEIGHT;
        if (!QUADROS[E.historia]) QUADROS[E.historia] = [];
        QUADROS[E.historia].push(th);
      } else if (E.tipo == "texto") {
        if (E.fundo) pg.rectangles.add({geometricBounds: gb(E.fundo_box, ox), itemLayer: lCont,
                                        fillColor: cor(E.fundo), strokeWeight: 0});
        if (E.paragrafos.length) {
          var txts = []; for (var q = 0; q < E.paragrafos.length; q++) txts.push(E.paragrafos[q][0]);
          var tt = texto(pg, E.box, ox, txts.join("\r"), E.paragrafos[0][1], E.alinhamento, lCont);
          for (var q = 1; q < E.paragrafos.length; q++) {
            tt.parentStory.paragraphs[q].appliedParagraphStyle = doc.paragraphStyles.itemByName(E.paragrafos[q][1]);
            if (E.alinhamento) tt.parentStory.paragraphs[q].justification = ALN[E.alinhamento];
          }
          if (E.vertical == "base") tt.textFramePreferences.verticalJustification = VerticalJustification.BOTTOM_ALIGN;
        }
      }
    }
  }
  // textos originais: encadeia os quadros de cada história e aplica o estilo
  var estouro = [];
  for (var h in QUADROS) {
    var qs = QUADROS[h];
    for (var q = 1; q < qs.length; q++) qs[q - 1].nextTextFrame = qs[q];
    qs[0].parentStory.contents = D.historias[h].paras.join("\r");
    qs[0].parentStory.paragraphs.everyItem().appliedParagraphStyle = doc.paragraphStyles.itemByName(D.historias[h].estilo);
    if (qs[qs.length - 1].overflows) estouro.push(h);
  }
  // *itálico* do original (títulos de obras) -> Italic, sem os asteriscos
  app.findGrepPreferences = app.changeGrepPreferences = NothingEnum.NOTHING;
  app.findGrepPreferences.findWhat = "\\*([^*\\r]+)\\*";
  app.changeGrepPreferences.changeTo = "$1";
  app.changeGrepPreferences.fontStyle = "Italic";
  doc.changeGrep();
  app.findGrepPreferences = app.changeGrepPreferences = NothingEnum.NOTHING;
  app.scriptPreferences.userInteractionLevel = UserInteractionLevels.INTERACT_WITH_ALL;
  if (estouro.length) alert("ATENÇÃO: texto sobrando (overset) em: " + estouro.join(", "));
  var f = File(File($.fileName).parent + "/Melchior_" + D.caderno + "_rascunho.indd");
  doc.save(f);
  doc.close(SaveOptions.NO);   // fecha a versão invisível...
  app.open(f);                 // ...e abre o .indd salvo, visível
  alert("Pronto: " + f.fsName + "\n" + D.paginas.length + " páginas. Camada 'Direcionais' não imprime.");
})();
'''


# ---------------------------------------------------------------- prévia (PDF)
F = RAIZ / "fontes"
for nome, arq in [("Bebas Neue/Regular", "BebasNeue-Regular.ttf"), ("Poiret One/Regular", "PoiretOne-Regular.ttf"),
                  ("Work Sans/Regular", "WorkSans-VF.ttf"), ("Work Sans/Italic", "WorkSans-Italic-VF.ttf"),
                  ("Alegreya/Regular", "Alegreya-VF.ttf"), ("Alegreya/Italic", "Alegreya-Italic-VF.ttf")]:
    pdfmetrics.registerFont(TTFont(nome, str(F / arq)))
for nome, arq in M.get("previa_substituta", {}).items():
    pdfmetrics.registerFont(TTFont(nome, str(F / arq)))
RGB = {k: tuple(c / 255 for c in v["rgb"]) for k, v in M["cores"].items()}
RGB.update({"Paper": (1, 1, 1), "Black": (0, 0, 0)})


_TX = {}


def textura_previa(tx, fundo, modo):
    """Prévia: aplica a mesclagem (Multiply) sobre a cor do mestre, como no InDesign."""
    arq = str(RAIZ / "indesign" / CAD / "links" / tx)
    if modo != "Multiply" or not fundo:
        return arq
    if (tx, fundo) not in _TX:
        from PIL import Image, ImageChops
        from reportlab.lib.utils import ImageReader
        im = Image.open(arq).convert("RGB")
        cor = Image.new("RGB", im.size, tuple(int(round(v * 255)) for v in RGB[fundo]))
        _TX[(tx, fundo)] = ImageReader(ImageChops.multiply(im, cor))
    return _TX[(tx, fundo)]


_LEVE = {}


def leve(arq, lado=1000):
    """Prévia: imagem reduzida (a prévia não é o PDF de gráfica) — o PDF fica leve. Reaproveitada entre páginas."""
    if arq not in _LEVE:
        from PIL import Image
        from reportlab.lib.utils import ImageReader
        im = Image.open(arq)
        im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
        im.thumbnail((lado, lado))
        if im.mode == "RGB":   # JPEG entra no PDF sem recodificar (flate deixaria a prévia enorme)
            import tempfile
            tmp = pathlib.Path(tempfile.gettempdir()) / f"previa_{abs(hash(str(arq)))}.jpg"
            im.save(tmp, "JPEG", quality=80)
            _LEVE[arq] = str(tmp)
        else:
            _LEVE[arq] = ImageReader(im)
    return _LEVE[arq]


def imagem_previa(c, b, arq, caber=False):
    """Prévia: imagem preenchendo o quadro proporcionalmente, recortada no quadro."""
    from PIL import Image
    iw, ih = Image.open(arq).size
    x0, y0, x1, y1 = b
    esc = (min if caber else max)((x1 - x0) / iw, (y1 - y0) / ih)
    w, h = iw * esc, ih * esc
    c.saveState()
    p = c.beginPath(); p.rect(x0 * mm, (H - y1) * mm, (x1 - x0) * mm, (y1 - y0) * mm)
    c.clipPath(p, stroke=0, fill=0)
    c.drawImage(leve(arq), ((x0 + x1) / 2 - w / 2) * mm, (H - (y0 + y1) / 2 - h / 2) * mm, w * mm, h * mm, mask="auto")
    c.restoreState()


def quebra(txt, fonte, corpo, larg):
    linhas = []
    for par in txt.split("\r"):
        atual = ""
        for w in par.split():
            t = (atual + " " + w).strip()
            if pdfmetrics.stringWidth(t, fonte, corpo) <= larg or not atual:
                atual = t
            else:
                linhas.append(atual)
                atual = w
        linhas.append(atual)
    return linhas


def desenha_texto(c, box, txt, est, aln=None, centro_v=False, base=False, paragrafos=None):
    """Primeira linha: topo da maiúscula no topo do quadro (como no InDesign, CAP_HEIGHT)."""
    x0, y0, x1, y1 = box
    linhas = []  # (texto, estilo)
    for t, st in (paragrafos if paragrafos is not None else [[txt, est]]):
        e = M["estilos"][st]
        linhas += [(li, st) for li in quebra(t, f"{e['fonte']}/{e['estilo']}", e["corpo"], (x1 - x0) * mm)]
    if not linhas:
        return
    def cap(st):
        e = M["estilos"][st]; face = pdfmetrics.getFont(f"{e['fonte']}/{e['estilo']}").face
        return (face.capHeight or face.ascent * 0.7) / 1000 * e["corpo"]
    alt = cap(linhas[0][1]) + sum(M["estilos"][st]["entrelinha"] for _, st in linhas[1:])
    folga = (y1 - y0) * mm - alt
    y = (H - y0) * mm - (folga / 2 if centro_v else folga if base else 0) - cap(linhas[0][1])
    for i, (li, st) in enumerate(linhas):
        e = M["estilos"][st]
        if i:
            y -= e["entrelinha"]
        a = aln or e.get("alinhamento", "esquerda")
        c.setFillColorRGB(*RGB[e["cor"]])
        c.setFont(f"{e['fonte']}/{e['estilo']}", e["corpo"])
        if a == "centro":
            c.drawCentredString((x0 + x1) / 2 * mm, y, li)
        elif a == "direita":
            c.drawRightString(x1 * mm, y, li)
        else:
            c.drawString(x0 * mm, y, li)


def rect(c, box, fill=None, stroke=None, lw=0.5, dash=None):
    x0, y0, x1, y1 = box
    if fill:
        c.setFillColorRGB(*fill)
    if stroke:
        c.setStrokeColorRGB(*stroke)
    c.setLineWidth(lw)
    c.setDash(*(dash or []))
    c.rect(x0 * mm, (H - y1) * mm, (x1 - x0) * mm, (y1 - y0) * mm, fill=bool(fill), stroke=bool(stroke))
    c.setDash()


def fluxo():
    """Distribui cada história pelos quadros encadeados (ordem das páginas). Devolve {(pág, idx): linhas}, sobras."""
    quadros = {}
    for pi, pg in enumerate(PAGS):
        for ei, e in enumerate(pg["elementos"]):
            if e.get("historia"):
                quadros.setdefault(e["historia"], []).append((pi, ei, e["box"]))
    saida, sobra = {}, {}
    for h, qs in quadros.items():
        st = M["estilos"][HIST[h]["estilo"]]
        fonte, corpo, lead = f"{st['fonte']}/{st['estilo']}", st["corpo"], st["entrelinha"]
        fila = []  # palavras com marca de fim de parágrafo
        for p in HIST[h]["paras"]:
            ws = p.replace("*", "").split()
            fila += [(w, i == len(ws) - 1) for i, w in enumerate(ws)]
        face = pdfmetrics.getFont(fonte).face
        cap = (face.capHeight or face.ascent * 0.7) / 1000 * corpo
        for pi, ei, (x0, y0, x1, y1) in qs:
            cabe = int(((y1 - y0) * mm - cap) // lead) + 1
            larg, linhas = (x1 - x0) * mm, []
            while fila and len(linhas) < cabe:
                atual = ""
                while fila:
                    w, fimp = fila[0]
                    t = (atual + " " + w).strip()
                    if atual and pdfmetrics.stringWidth(t, fonte, corpo) > larg:
                        break
                    atual = t
                    fila.pop(0)
                    if fimp:
                        break
                linhas.append(atual)
            saida[(pi, ei)] = linhas
        sobra[h] = len(fila)
    return saida, sobra


def previa(destino):
    FLUXO, SOBRA = fluxo()
    c = canvas.Canvas(str(destino), pagesize=(W * mm, H * mm))
    c.setTitle(f"Melchior — Caderno de {CAD.title()} — RASCUNHO")
    spread_els = {}
    for i, pg in enumerate(PAGS):
        if pg["lado"] == "esquerda":
            spread_els = {"els": [e for e in pg["elementos"] if e.get("spread")], "n": pg["numero"]}
        dx = 0 if pg["lado"] == "esquerda" else -W
        els = [e for e in pg["elementos"] if not e.get("spread")]
        if spread_els and spread_els["n"] in (pg["numero"], pg["numero"] - 1):
            els = [dict(e, box=[e["box"][0] + dx, e["box"][1], e["box"][2] + dx, e["box"][3]],
                        **({"fundo_box": [e["fundo_box"][0] + dx, e["fundo_box"][1], e["fundo_box"][2] + dx,
                                          e["fundo_box"][3]]} if "fundo_box" in e else {}))
                   for e in spread_els["els"]] + els
        tem_fundo = any(e.get("camada") == "fundo" for e in els)   # imagem de fundo cobre o mestre
        fundo = None if tem_fundo else M["paginas_mestre"][pg["mestre"]]
        if fundo:
            rect(c, [0, 0, W, H], fill=RGB[fundo])
        tx = None if tem_fundo else M.get("texturas_mestre", {}).get(pg["mestre"])
        if tx:
            c.drawImage(textura_previa(tx, fundo, M.get("texturas_mesclagem", {}).get(pg["mestre"])), 0, 0, W * mm, H * mm,
                        preserveAspectRatio=False)
        for e in [e for e in els if e["tipo"] == "imagem"] + [e for e in els if e["tipo"] != "imagem"]:
            b = e["box"]
            if e["tipo"] == "imagem" and e.get("arquivo"):
                imagem_previa(c, b, RAIZ / "indesign" / CAD / "links" / e["arquivo"], e.get("caber"))
            elif e["tipo"] == "imagem":
                rect(c, b, fill=(0.80, 0.80, 0.80))
                c.setStrokeColorRGB(0.6, 0.6, 0.6)
                c.line(b[0] * mm, (H - b[1]) * mm, b[2] * mm, (H - b[3]) * mm)
                c.line(b[0] * mm, (H - b[3]) * mm, b[2] * mm, (H - b[1]) * mm)
                bb = [max(b[0], 3), max(b[1], 3), min(b[2], W - 3), min(b[3], H - 3)]
                desenha_texto(c, bb, "[IMAGEM] " + e["d"], "Direcional", centro_v=True)
            elif e["tipo"] == "caixa":
                rect(c, b, stroke=(1, 1, 1), lw=M["caixa_traco_pt"])
            elif e["tipo"] == "tabela":
                rect(c, b, stroke=RGB["Mundo-Cor"], lw=0.5, dash=[3, 2])
                desenha_texto(c, b, e["d"], "Direcional", centro_v=True)
            elif e["tipo"] == "texto" and e.get("historia"):
                ei = pg["elementos"].index(next(x for x in pg["elementos"] if x.get("historia") == e["historia"] and x["box"] == e["box"]))
                desenha_texto(c, b, None, None, paragrafos=[[li, HIST[e["historia"]]["estilo"]] for li in FLUXO.get((i, ei), [])])
            elif e["tipo"] == "texto":
                if e.get("fundo"):
                    rect(c, e["fundo_box"], fill=RGB[e["fundo"]])
                desenha_texto(c, b, None, None, e.get("alinhamento"), base=e.get("vertical") == "base",
                              paragrafos=e["paragrafos"])
        fo = M["folio"]
        fb = [fo["x_externo"], fo["y_topo_maiuscula"], fo["x_externo"] + fo["largura"], fo["y_topo_maiuscula"] + 8]
        if pg["lado"] == "direita":
            fb = espelhar(fb)
        desenha_texto(c, fb, str(pg["numero"]), "Folio", "esquerda" if pg["lado"] == "esquerda" else "direita")
        c.setFillColorRGB(*RGB["Direcional"])
        c.setFont("Work Sans/Regular", 7)
        c.drawString(4 * mm, (H - 4) * mm, f"RASCUNHO · {pg['modelo']} · mestre {pg['mestre']}")
        c.showPage()
    c.save()
    return SOBRA


if __name__ == "__main__":
    out = RAIZ / "indesign" / CAD
    (out / "dados").mkdir(parents=True, exist_ok=True)
    (out / "montar-caderno.jsx").write_text(jsx(), encoding="utf-8")
    (out / "dados" / f"{CAD}.json").write_text(json.dumps(PAGS, ensure_ascii=False, indent=1), encoding="utf-8")
    (RAIZ / "saida").mkdir(exist_ok=True)
    sobra = previa(RAIZ / "saida" / f"{CAD}_rascunho.pdf")
    for h, n in sobra.items():
        print(f"texto {h}: " + ("cabe" if not n else f"SOBRAM {n} palavras"))
    print(f"{len(PAGS)} páginas ({PAGS[0]['numero']}–{PAGS[-1]['numero']})")

#!/usr/bin/env python3
"""Gera o documento-base do InDesign a partir de templates/modelos.yaml.

Saídas (em indesign/base/):
  Melchior_base.idml      abre direto no InDesign (Arquivo > Abrir)
  criar-documento-base.jsx alternativa: cria o .indd por script e o preset PDF/X-4

Só usa valores do modelos.yaml. Margens sem medição (null) saem como 0,
para ficar visível que ainda não foram definidas.
"""
import pathlib
import zipfile

import yaml

RAIZ = pathlib.Path(__file__).resolve().parent.parent
MM = 72 / 25.4

cfg = yaml.safe_load((RAIZ / "templates/modelos.yaml").read_text(encoding="utf-8"))
pg = cfg["pagina"]
W, H, B = pg["largura"] * MM, pg["altura"] * MM, pg["sangria"] * MM
FACING = "true" if pg["margens_espelhadas"] else "false"
m = {k: (v or 0) * MM for k, v in cfg["margens"].items()}
PERFIL_CMYK = "Coated FOGRA39 (ISO 12647-2:2004)"

NS = 'xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging"'
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
AID = '<?aid style="50" type="document" readerVersion="6.0" featureSet="257" product="8.0(370)" ?>\n'


def margem(lado_esq_interna: bool) -> str:
    # Em página ímpar (direita) a esquerda é a interna; em página par, a direita.
    esq, dir_ = (m["interna"], m["externa"]) if lado_esq_interna else (m["externa"], m["interna"])
    return (f'<MarginPreference ColumnCount="1" ColumnGutter="{4.233 * MM:.4f}" '
            f'Top="{m["topo"]:.4f}" Bottom="{m["base"]:.4f}" Left="{esq:.4f}" Right="{dir_:.4f}" '
            'ColumnDirection="Horizontal" ColumnsPositions="0 0"/>')


def page(self_id, nome, master, x):
    master_attr = f' AppliedMaster="{master}"' if master else ""
    direita = x >= 0
    return (f'<Page Self="{self_id}" Name="{nome}"{master_attr} '
            f'GeometricBounds="0 0 {H:.4f} {W:.4f}" ItemTransform="1 0 0 1 {x:.4f} {-H / 2:.4f}">'
            f'{margem(direita)}</Page>')


designmap = HEAD + AID + f'''<Document {NS} DOMVersion="8.0" Self="d" Name="Melchior_base" CMYKProfile="{PERFIL_CMYK}">
<idPkg:Preferences src="Resources/Preferences.xml"/>
<idPkg:MasterSpread src="MasterSpreads/MasterSpread_uA.xml"/>
<idPkg:Spread src="Spreads/Spread_u1.xml"/>
</Document>
'''

preferences = HEAD + f'''<idPkg:Preferences {NS} DOMVersion="8.0">
<DocumentPreference PageHeight="{H:.4f}" PageWidth="{W:.4f}" PagesPerDocument="1" FacingPages="{FACING}"
 DocumentBleedTopOffset="{B:.4f}" DocumentBleedBottomOffset="{B:.4f}"
 DocumentBleedInsideOrLeftOffset="{B:.4f}" DocumentBleedOutsideOrRightOffset="{B:.4f}"
 DocumentBleedUniformSize="true" DocumentSlugUniformSize="true"
 SlugTopOffset="0" SlugBottomOffset="0" SlugInsideOrLeftOffset="0" SlugRightOrOutsideOffset="0"
 PageBinding="LeftToRight" Intent="PrintIntent" ColumnDirection="Horizontal"/>
<ViewPreference HorizontalMeasurementUnits="Millimeters" VerticalMeasurementUnits="Millimeters"
 TypographicMeasurementUnits="Points" TextSizeMeasurementUnits="Points"/>
</idPkg:Preferences>
'''

master = HEAD + f'''<idPkg:MasterSpread {NS} DOMVersion="8.0">
<MasterSpread Self="uA" Name="A-Base" NamePrefix="A" BaseName="Base" PageCount="2" ItemTransform="1 0 0 1 0 0" ShowMasterItems="true">
{page("uA_p1", "A", None, -W)}
{page("uA_p2", "A", None, 0)}
</MasterSpread>
</idPkg:MasterSpread>
'''

spread = HEAD + f'''<idPkg:Spread {NS} DOMVersion="8.0">
<Spread Self="u1" PageCount="1" BindingLocation="0" ShowMasterItems="true" ItemTransform="1 0 0 1 0 0">
{page("u1_p1", "1", "uA", 0)}
</Spread>
</idPkg:Spread>
'''

container = HEAD + '''<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="designmap.xml" media-type="text/xml"/></rootfiles>
</container>
'''

jsx = f'''// Cria o documento-base do Melchior (gerado de templates/modelos.yaml por gerar_base.py).
// Uso: InDesign > Janela > Utilitários > Scripts > clique duplo neste arquivo.
#target indesign
(function () {{
  app.scriptPreferences.measurementUnit = MeasurementUnits.MILLIMETERS;
  var doc = app.documents.add();
  with (doc.documentPreferences) {{
    pageWidth = {pg["largura"]}; pageHeight = {pg["altura"]};
    facingPages = {FACING}; pagesPerDocument = 1; intent = DocumentIntentOptions.PRINT_INTENT;
    documentBleedUniformSize = true; documentBleedTopOffset = {pg["sangria"]};
  }}
  with (doc.marginPreferences) {{
    top = {cfg["margens"]["topo"] or 0}; bottom = {cfg["margens"]["base"] or 0};
    left = {cfg["margens"]["interna"] or 0}; right = {cfg["margens"]["externa"] or 0}; // 0 = ainda não medido
  }}
  doc.viewPreferences.horizontalMeasurementUnits = MeasurementUnits.MILLIMETERS;
  doc.viewPreferences.verticalMeasurementUnits = MeasurementUnits.MILLIMETERS;
  try {{ doc.cmykProfile = "{PERFIL_CMYK}"; }} catch (e) {{ alert("Perfil {PERFIL_CMYK} não encontrado neste computador."); }}

  // Preset de exportação PDF/X-4 com marcas de corte e sangria.
  var nome = "Melchior PDF-X-4";
  var p = app.pdfExportPresets.itemByName(nome);
  if (!p.isValid) p = app.pdfExportPresets.add({{name: nome}});
  p.standardsCompliance = PDFXStandards.PDFX42010_STANDARD;
  p.pdfDestinationProfile = "{PERFIL_CMYK}";
  p.cropMarks = true; p.useDocumentBleedWithPDF = true;
  p.exportReaderSpreads = false; // páginas simples
  p.colorBitmapSampling = Sampling.NONE; p.grayscaleBitmapSampling = Sampling.NONE;

  var f = File.saveDialog("Salvar documento-base", "InDesign:*.indd");
  if (f) doc.save(f);
}})();
'''

saida = RAIZ / "indesign/base"
saida.mkdir(parents=True, exist_ok=True)
idml = saida / "Melchior_base.idml"
with zipfile.ZipFile(idml, "w") as z:
    z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.adobe.indesign-idml-package",
               compress_type=zipfile.ZIP_STORED)
    for nome, conteudo in [("META-INF/container.xml", container), ("designmap.xml", designmap),
                           ("Resources/Preferences.xml", preferences),
                           ("MasterSpreads/MasterSpread_uA.xml", master), ("Spreads/Spread_u1.xml", spread)]:
        z.writestr(nome, conteudo, compress_type=zipfile.ZIP_DEFLATED)
(saida / "criar-documento-base.jsx").write_text(jsx, encoding="utf-8")
print(idml)

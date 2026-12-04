// exportar-pdfx4.jsx — exporta o documento ABERTO em PDF/X-4 para a gráfica e empacota.
// Specs (templates/modelos.yaml, medidas no Todos os Sons): páginas simples, sangria 5 mm,
// marcas de corte, Coated FOGRA39, imagens sem reamostragem. A camada "Direcionais" não sai (não imprime).
#target indesign
(function () {
  if (!app.documents.length) { alert("Abra o .indd do caderno primeiro."); return; }
  var doc = app.activeDocument;
  if (!doc.saved) { alert("Salve o documento antes de exportar."); return; }

  var nome = "Melchior PDF-X-4";
  var p = app.pdfExportPresets.itemByName(nome);
  if (!p.isValid) p = app.pdfExportPresets.add({name: nome});
  p.standardsCompliance = PDFXStandards.PDFX42010_STANDARD;
  p.pdfDestinationProfile = "Coated FOGRA39 (ISO 12647-2:2004)";
  p.pdfMarkType = MarkTypes.DEFAULT_VALUE;
  p.cropMarks = true; p.bleedMarks = false; p.registrationMarks = false; p.colorBars = false; p.pageInformationMarks = false;
  p.useDocumentBleedWithPDF = true;
  p.exportReaderSpreads = false;                  // páginas simples
  p.colorBitmapSampling = Sampling.NONE; p.grayscaleBitmapSampling = Sampling.NONE;
  p.colorBitmapCompression = BitmapCompression.ZIP; p.grayscaleBitmapCompression = BitmapCompression.ZIP;
  p.includeICCProfiles = ICCProfiles.INCLUDE_ALL;

  // aviso de imagens abaixo de 300 ppi efetivos
  var baixas = [];
  for (var i = 0; i < doc.allGraphics.length; i++) {
    var g = doc.allGraphics[i];
    try { var ppi = g.effectivePpi[0]; if (ppi < 300) baixas.push(g.itemLink.name + " (" + Math.round(ppi) + " ppi)"); } catch (e) {}
  }
  if (baixas.length && !confirm("Imagens abaixo de 300 ppi:\n" + baixas.join("\n") + "\n\nExportar mesmo assim?")) return;

  var base = doc.fullName.parent + "/" + doc.name.replace(/\.indd$/i, "");
  doc.exportFile(ExportFormat.PDF_TYPE, File(base + "_PDFX4.pdf"), false, p);

  var pacote = Folder(base + "_pacote"); pacote.create();
  // fontes do Adobe Fonts não são copiadas (licença); as OFL sim
  doc.packageForPrint(pacote, true, true, true, true, false, true, true, true, false, nome);
  alert("Exportado:\n" + base + "_PDFX4.pdf\nPacote: " + pacote.fsName);
})();

// Cria o documento-base do Melchior (gerado de templates/modelos.yaml por gerar_base.py).
// Uso: InDesign > Janela > Utilitários > Scripts > clique duplo neste arquivo.
#target indesign
(function () {
  app.scriptPreferences.measurementUnit = MeasurementUnits.MILLIMETERS;
  var doc = app.documents.add();
  with (doc.documentPreferences) {
    pageWidth = 210; pageHeight = 297;
    facingPages = true; pagesPerDocument = 1; intent = DocumentIntentOptions.PRINT_INTENT;
    documentBleedUniformSize = true; documentBleedTopOffset = 5;
  }
  with (doc.marginPreferences) {
    top = 0; bottom = 0;
    left = 0; right = 0; // 0 = ainda não medido
  }
  doc.viewPreferences.horizontalMeasurementUnits = MeasurementUnits.MILLIMETERS;
  doc.viewPreferences.verticalMeasurementUnits = MeasurementUnits.MILLIMETERS;
  try { doc.cmykProfile = "Coated FOGRA39 (ISO 12647-2:2004)"; } catch (e) { alert("Perfil Coated FOGRA39 (ISO 12647-2:2004) não encontrado neste computador."); }

  // Preset de exportação PDF/X-4 com marcas de corte e sangria.
  var nome = "Melchior PDF-X-4";
  var p = app.pdfExportPresets.itemByName(nome);
  if (!p.isValid) p = app.pdfExportPresets.add({name: nome});
  p.standardsCompliance = PDFXStandards.PDFX42010_STANDARD;
  p.pdfDestinationProfile = "Coated FOGRA39 (ISO 12647-2:2004)";
  p.cropMarks = true; p.useDocumentBleedWithPDF = true;
  p.exportReaderSpreads = false; // páginas simples
  p.colorBitmapSampling = Sampling.NONE; p.grayscaleBitmapSampling = Sampling.NONE;

  var f = File.saveDialog("Salvar documento-base", "InDesign:*.indd");
  if (f) doc.save(f);
})();

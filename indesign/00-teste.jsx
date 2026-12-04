// 00-teste.jsx — confere se este computador está pronto para montar o Melchior.
// Uso: rode ANTES do montar-caderno.jsx (painel Scripts, clique duplo). Não altera nada.
#target indesign
(function () {
  var ok = [], falta = [];
  function checa(cond, msg) { (cond ? ok : falta).push(msg); }

  checa(parseFloat(app.version) >= 15, "InDesign " + app.version + " (precisa 2020+ para fontes variáveis)");

  var fontes = ["Gladly Mailed\tRegular", "Alegreya\tRegular", "Alegreya\tItalic",
                "Work Sans\tRegular", "Work Sans\tItalic"];
  for (var i = 0; i < fontes.length; i++) {
    var f = app.fonts.itemByName(fontes[i]);
    var instalada = f.isValid && f.status == FontStatus.INSTALLED;
    checa(instalada, "Fonte " + fontes[i].replace("\t", " ") + (instalada ? "" : " — instalar (Gladly Mailed: ativar no Adobe Fonts)"));
  }

  var perfis = app.cmykProfileList.join("|");
  checa(perfis.indexOf("Coated FOGRA39") >= 0, "Perfil Coated FOGRA39 (ISO 12647-2:2004)");

  var pasta = File($.fileName).parent;
  checa(File(pasta + "/arte/montar-caderno.jsx").exists || File(pasta + "/montar-caderno.jsx").exists,
        "montar-caderno.jsx ao lado (pasta indesign/arte/)");
  checa(File(pasta + "/arte/links/papel.jpg").exists || File(pasta + "/links/papel.jpg").exists,
        "Textura links/papel.jpg");

  alert("TESTE MELCHIOR\n\nOK:\n• " + ok.join("\n• ") +
        (falta.length ? "\n\nFALTA:\n• " + falta.join("\n• ") : "\n\nTudo pronto."));
})();

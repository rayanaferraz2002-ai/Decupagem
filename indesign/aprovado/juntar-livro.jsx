// Melchior — junta o livro inteiro num ÚNICO arquivo: Melchior_Livro.indd (236 pp., numeração contínua).
// Rode pelo painel Scripts do InDesign (Janela > Utilitários > Scripts > Usuário > clique duplo).
// Pede: (1) a pasta "Pasta Melchior_Livro" (com as partes .idml) e (2) o seu .indd do Caderno de Arte.
// Copia os spreads do Arte e da parte2 para o fim da parte1, nessa ordem. Seu .indd do Arte não é alterado.
#target indesign
(function () {
    var pasta = File($.fileName).parent;
    if (!File(pasta + "/Melchior_Livro_parte1.idml").exists) {
        pasta = Folder.selectDialog("Selecione a pasta 'Pasta Melchior_Livro' (onde estão as partes .idml)");
        if (!pasta) { return; }
    }
    var arqArte = File.openDialog("Selecione o seu Caderno de Arte (.indd aprovado)", "*.indd", false);
    if (!arqArte) { return; }

    var livro = app.open(File(pasta + "/Melchior_Livro_parte1.idml"));
    var arte = app.open(arqArte, false);
    var p2 = app.open(File(pasta + "/Melchior_Livro_parte2.idml"), false);

    function anexa(origem) {
        var n = origem.spreads.length;
        for (var i = 0; i < n; i++) {
            origem.spreads[i].duplicate(LocationOptions.AT_END, livro);
        }
    }
    anexa(arte);
    anexa(p2);
    arte.close(SaveOptions.NO);       // o original do Arte fica intacto
    p2.close(SaveOptions.NO);

    // numeração contínua: só a 1ª seção começa em 1; as outras continuam
    for (var s = 1; s < livro.sections.length; s++) {
        try { livro.sections[s].continueNumbering = true; } catch (e) {}
    }
    livro.save(File(pasta + "/Melchior_Livro.indd"));
    alert("Pronto: Melchior_Livro.indd com " + livro.pages.length + " páginas.\n\n"
        + "Confira: Arte nas pp. 138–220, Som começa na 222. Se aparecer aviso de vínculos ausentes, "
        + "use Janela > Vínculos > Revincular (pasta Links do pacote / pasta Links do Arte).");
})();

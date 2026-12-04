// Melchior — monta o LIVRO (.indb) do InDesign com 3 documentos, numeração contínua.
// Gerado com indesign/aprovado/livro_idml.py. Coloque este arquivo na pasta do pacote (ao lado dos .idml)
// ou na pasta de scripts do InDesign; ele pergunta onde está o pacote se não achar as partes ao lado.
//   1. Melchior_Livro_parte1.idml  → .indd   (pp. 1–137)
//   2. cópia do seu Caderno de Arte  → Melchior_Livro_Arte.indd (seu arquivo original não é alterado)
//   3. Melchior_Livro_parte2.idml  → .indd   (pp. 221–236)
#target indesign
(function () {
    var pasta = File($.fileName).parent;
    if (!File(pasta + "/Melchior_Livro_parte1.idml").exists) {
        pasta = Folder.selectDialog("Selecione a pasta 'Pasta Melchior_Livro' (onde estão as partes .idml)");
        if (!pasta) { return; }
    }
    var arte = File.openDialog("Selecione o seu Caderno de Arte (.indd aprovado)", "*.indd", false);
    if (!arte) { return; }

    // numeração contínua: cada documento continua do anterior (sem número de início fixo)
    function continua(doc) {
        try { doc.sections[0].continueNumbering = true; } catch (e) {}
    }
    function converte(nome) {
        var indd = File(pasta + "/" + nome + ".indd");
        if (!indd.exists) {
            var d = app.open(File(pasta + "/" + nome + ".idml"), false);
            continua(d);
            d.save(indd);
            d.close(SaveOptions.NO);
        }
        return indd;
    }
    var p1 = converte("Melchior_Livro_parte1");
    var p2 = converte("Melchior_Livro_parte2");
    var copiaArte = File(pasta + "/Melchior_Livro_Arte.indd");
    if (!copiaArte.exists) {
        var a = app.open(arte, false);
        continua(a);
        a.save(copiaArte);          // "salvar como": o original fica intacto
        a.close(SaveOptions.NO);
    }

    var arqLivro = File(pasta + "/Melchior_Livro.indb");
    var livro = arqLivro.exists ? app.open(arqLivro) : app.books.add(arqLivro);
    if (livro.bookContents.length === 0) {
        livro.bookContents.add(p1);
        livro.bookContents.add(copiaArte);
        livro.bookContents.add(p2);
    }
    try { livro.automaticPagination = true; } catch (e1) {}
    try { livro.insertBlankPage = false; } catch (e2) {}
    try { livro.repaginate(); } catch (e3) {}
    livro.save();
    alert("Livro montado: Melchior_Livro.indb\n\n1. parte1 (pp. 1–137)\n2. Caderno de Arte (pp. 138–220)\n3. parte2 (pp. 221–236)\n\n"
        + "Para editar, abra cada documento pelo painel do Livro. Para o PDF da gráfica: menu do painel > Exportar livro para PDF.");
})();

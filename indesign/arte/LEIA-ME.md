# Caderno de Arte: rascunho no InDesign

## Abrir (jeito fácil — IDML)
1. Instale as fontes (abaixo) e mantenha a pasta `links/` ao lado do `.idml`.
2. Dê dois cliques em **`Melchior_arte_rascunho.idml`** (ou InDesign > Arquivo > Abrir).
3. Salve como `.indd` (Arquivo > Salvar como) e edite à vontade.
Se a textura aparecer como vínculo perdido: painel Vínculos > Revincular > `links/papel.jpg`.

## Abrir (alternativa — script)
0. Rode `indesign/00-teste.jsx`: ele confere fontes, perfil FOGRA39 e a textura, sem alterar nada.
1. Fontes: ative a **Gladly Mailed** (títulos) no Adobe Fonts. Instale a **Alegreya** (texto) e a **Work Sans** (legendas e folio); os arquivos estão em `fontes/`.
2. No InDesign, abra o painel Scripts (Janela > Utilitários > Scripts). Clique com o botão direito em "Usuário" e escolha "Mostrar no Finder/Explorer".
3. Copie `montar-caderno.jsx` **e a pasta `links/`** para essa pasta e dê clique duplo nele no painel.
4. O script cria e salva `Melchior_arte_rascunho.indd` na mesma pasta: 42 pp, da 142 à 183.

## O que vem pronto
- **Mestres:** A-Claro (fundo claro), B-Mundo (cor do caderno) e C-Livre (foto ou desenho sangrado). Todos têm folio automático.
- **Cores (swatches):** `Mundo-Cor` e `Mundo-Texto`. Trocar o swatch troca a cor do caderno inteiro. Por enquanto estão com os valores do Todos os Sons.
- **Estilos de parágrafo** com os corpos medidos no Todos os Sons: Titulo-Caixa, Titulo-Fino, Texto, Legenda, Folio etc.
- **Camadas:** Fundo, Conteúdo e Direcionais. A camada Direcionais **não imprime**; apague ou esconda no fim.
- **Imagens:** quadros vazios (com X) já no lugar. Arraste a imagem para dentro do quadro (Cmd/Ctrl+D).
- **Textos:** quadros com o estilo já aplicado e uma instrução entre colchetes. Substitua pelo texto original.
- **Tabelas:** área tracejada, porque a tabela vem da planilha (HTML).

## Refazer
Não edite o `.jsx` à mão. Para refazer: edite `templates/modelos.yaml` ou `cadernos/arte/plano.yaml` e rode
`python3 indesign/gerar_caderno.py arte`. Isso gera o `.jsx`, o `dados/arte.json` e a prévia `saida/arte_rascunho.pdf`.

## Exportar para a gráfica
Com o .indd completo e salvo, rode `indesign/exportar-pdfx4.jsx`. Ele gera o PDF/X-4 (FOGRA39, páginas simples,
sangria de 5 mm, marcas de corte), avisa se alguma imagem estiver abaixo de 300 ppi e empacota o documento.
A camada Direcionais não sai no PDF.

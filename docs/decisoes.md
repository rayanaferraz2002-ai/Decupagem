# Decisões de projeto

## 2026-12-02 — Estética: diário
- Rayana: a estética do Melchior é de **diário**, como se fosse o diário do próprio Melchior.
- Todos os Sons continua referência de **estrutura e specs** (ordem, folio, gráfica); o visual vem das referências de diário.
- Fontes do Melchior virão da Rayana → substituem Bebas Neue / Poiret One / Work Sans nos estilos de `modelos.yaml`.

## 2026-12-02 — Moodboard geral (`patterns/referencias/moodboard-geral.webp`)
Leitura do moodboard (referência visual; não são valores de modelo, nada entra no `modelos.yaml` até a Rayana aprovar):
- **Suporte:** papel envelhecido, creme e kraft, com dobras, manchas, aquarela e textura de impressão.
- **Escrita:** letra cursiva fina feita à mão, letra de forma desenhada e texto datilografado em máquina de escrever, às vezes na vertical. Títulos escritos à mão por cima das fotos.
- **Imagem:** fotos com aparência de cópia ou de foto antiga, desbotadas e granuladas, coladas como recorte com moldura. Muitos rabiscos, estrelas e ornamentos desenhados por cima.
- **Cor:** verdes oliva e musgo, creme e um tom terroso, com pontos de vermelho e laranja.
  Cores predominantes extraídas: #e0dbc6 · #cdc5ae · #fbf9f2 (papéis) · #7b8270 · #9b9763 · #a9ac77 (verdes) · #716556 · #363533.
- **Para o sistema:** troca a dupla "vermelho e moldura" do Todos os Sons por "papel e colagem". O fundo claro vira uma textura de papel, e a moldura vira um recorte ou uma fita.

## 2026-12-02 — Fonte de títulos: Gladly Mailed Regular (Adobe Fonts)
- Aplicada em todos os estilos de título (Titulo-Caixa*, Titulo-Fino*, Titulo-Abertura). Corpos ainda os do TdS (60/55/50/40/30).
- Adobe Fonts não pode ser baixada aqui → prévia usa Caveat (OFL) como substituta; larguras reais podem diferir.
- Na prévia alguns títulos quebram/estouram ("Conceito de Arte", "Moodboard"): definir corpo real com a fonte ativada.

## 2026-12-02 — Fonte de texto corrido: Alegreya (escolhida por mim, a pedido)
- Pedido: serifa leve, bem legível. Escolha: **Alegreya** (Huerta Tipográfica, OFL — livre para impressão e embutir no PDF).
  Motivo: serifa suave de traço caligráfico (combina com o diário e com a Gladly Mailed), feita para texto longo, família completa (pesos + itálico, acentuação PT completa).
- Aplicada em Texto e Texto-Branco; corpo/entrelinha mantidos do TdS (12/25). Amostra comparativa 12/25 × 12/18 em `saida/amostra-texto-alegreya.png`.
- Legendas, folio e equipe seguem em Work Sans até decisão.

## 2026-12-02 — Legendas em Alegreya
- Rayana: legendas também em Alegreya (Italic), mantendo o tamanho 9/10,8 pt.

## 2026-12-02 — Sem molduras
- Rayana: retirar os retângulos em volta dos textos e das imagens. Removidas as molduras brancas (`tipo: caixa`) de todos
  os modelos (caixa_texto, moodboard, personagem, elemento, equipe). Quadros de imagem já eram sem contorno.
- Área das tabelas: contorno passou para a camada Direcionais (não imprime).
- Mantido: fundo branco atrás do título do desenho de produção (do TdS) — confirmar se também sai.

- 02/12 — Capas de subcapítulo sempre verdes, no modelo caixa_texto (mockup da Rayana). Texto corrido 12/14 (antes 12/25, "muito distante").
- 02/12 — Títulos em caixa baixa com iniciais maiúsculas (preposições/artigos minúsculos), pedido da Rayana; subtítulos seguem minúsculos.
- 03/12 — O verde dos subcapítulos saiu nos layouts dela (L02 usa fundo de concreto claro): sigo os layouts dela; mestres B-Mundo
  ficam cobertos pelos fundos. Confirmar com a Rayana se o verde volta em algum lugar.

## 03/12 — respostas da Rayana ("ok, pula, troco, aprovado")
- Desenho de produção: um único par de páginas antes dos ambientes (não repetir por ambiente).
- Ambiente sem material (planta do Túmulo desconhecido e do Jardim; cartela/memorial da Cruz Alta): **pular** a página.
- Imagens compactadas < 300 ppi: ela troca pelos originais na arte final.
- Etapa 0 aprovada.

## 03/12
- Tabelas = print da planilha original (imagem vinculada 300 dpi), não tabela do InDesign (pedido da Rayana; substitui a regra 4 do CLAUDE.md para este caderno).
- Cartelas de cor maiores: aparadas; uma só por página → girada 90° anti-horário (lê-se virando o livro) ocupando a mancha.
- Erros de digitação dentro das pranchas são corrigidos (lista em `correcoes:` de cada plano).
- Seções se acumulam: cada plano usa como base o IDML da seção anterior (prefixo de ID próprio).

# Registro de recebimentos

## 2026-12-02 — Mensagem 1 (contexto)
- Contexto do projeto, regras e specs preliminares → `CLAUDE.md`, `templates/modelos.yaml` (só specs dadas; resto `null`).
- Nada baixado do Drive.

## 2026-12-02 — Pedido: documento-base InDesign
- Rayana: modelos virão em .idml.
- Gerado `indesign/base/Melchior_base.idml` + `criar-documento-base.jsx` via `indesign/gerar_base.py` (lê `modelos.yaml`).
- Valores usados: A4 210×297, sangria 5 mm, páginas espelhadas (para margens espelhadas), FOGRA39, preset PDF/X-4 (só no .jsx). Margens = 0 (não medidas).
- IDML não testado em InDesign (não há InDesign aqui); .jsx é o caminho garantido.

## 2026-12-02 — Todos os Sons (miolo final de impressão)
- Recebido por upload: `Todos_Os_Sons_MIOLO_FINAL_IMPRESSÃO (1).pdf` (323 pp, 221 MB). Atalho em `refs/` (fora do git).
- Medido: PDF/X-4; OutputIntent Coated FOGRA39 (ISO 12647-2:2004); 323 páginas simples, todas iguais;
  TrimBox 595,28×841,89 pt = 210×297 mm; sangria 5 mm; área de marcas ~7,4 mm além da sangria. Gerado no InDesign 20.1.
- Conclusão: **páginas simples confirmado** (não spreads).
- Drive: pasta "Capa livro" com `1.png` e `2.png` (~47 MB cada), não baixados (grandes demais para o conector).
- Pasta do material de Arte: só `Moodboards figurino - Melchior.pdf` visível; demais pastas vazias.

## 2026-12-02 — Rascunho do Caderno de Arte
- Medido no TdS (Caderno de Arte, pp. 154–307): estrutura página a página; fontes Bebas Neue / Poiret One / Work Sans;
  corpos (títulos 60/55/50/30, texto 12/25 justificado, legenda 9/10,8, folio 14); moldura branca 1,08 pt; folio a 15 mm da externa;
  cores (vermelho RGB 173/26/23, azul do texto 13/71/107) → swatches PROVISÓRIOS `Mundo-Cor`/`Mundo-Texto`.
- Fundo claro do TdS é imagem ("areia"); no rascunho `Fundo-Claro` é só marcação.
- Gerado: `cadernos/arte/plano.yaml` (42 pp, 142–183), `indesign/arte/montar-caderno.jsx`, `dados/arte.json`, `saida/arte_rascunho.pdf`.
- Fontes OFL (Google Fonts) em `fontes/` para a prévia.
- Pedido da Rayana: doc com espaços em branco e direcionais; ela completa no InDesign.

## 2026-12-02 — Print da capa do Caderno de Arte
- Guardado: `patterns/arte-capa-print.webp` (print de tela, baixa resolução — serve para leitura, não para medir).
- Leitura: par de páginas; foto (rosto) na metade de baixo, papel amassado na de cima; fita crepe, cogumelo desenhado
  atravessando a lombada, bilhete manuscrito recortado na página direita. Título manuscrito branco "Caderno / DE ARTE"
  embaixo à esquerda; crédito manuscrito "por Mariana Pastore e Rosa Albergaria" embaixo à direita.
- Arquivo em alta: Drive "Capa livro" 1.png / 2.png (~47 MB cada) — falta upload aqui para medir.

## 2026-12-02 — Texturas
- `patterns/texturas/textura-papel-amassado.jpg` → fundo do mestre A-Claro (`links/papel.jpg`, girada para retrato).
- `patterns/texturas/textura-imagem-concreto.jpg` → "textura na imagem toda": uso a confirmar (sobreposição nas fotos? modo de mesclagem?).
- Ambas 2000×1333 px → ~155–165 ppi em A4+sangria: **abaixo dos 300 ppi** da gráfica. Pedir versões maiores.

## 2026-12-02 — Textos do Caderno de Arte (Google Doc "CONCEITO DE FIGURINO")
- Exportado verbatim → `cadernos/arte/textos/_original_doc.md`; separado em `conceito_arte.md` (6 parágrafos, 725 palavras)
  e `figurino.md` (10 parágrafos, 835 palavras). Conferido: texto idêntico ao original (só quebras de bloco).
- `*itálico*` do Doc (títulos de obras) vira Italic no InDesign (GREP), sem alterar o texto.
- Diagramação: 1º parágrafo na caixa de cor; demais correm em quadros encadeados. Conceito de Arte pp. 144–147,
  Figurino pp. 170–173. Páginas ajustadas para caber (plano: 44 pp, 142–185). Gerador avisa se sobrar texto.
- Pastas do Drive "melchior" (personagem), "produção de arte" (ambiente) e "cartela de cores": vazias para o conector.
- Textura de concreto: Rayana pediu para deixar sem por enquanto.

## 2026-12-02 — IDML (abre sem script)
- Rayana não conseguiu usar o script → `indesign/gerar_idml.py` gera `Melchior_arte_rascunho.idml` com os mesmos dados
  (mestres, cores, estilos, camadas, quadros de imagem, textos encadeados, folio automático, textura vinculada).
- Verificado aqui: 179 XML bem formados; geometria redesenhada a partir do próprio IDML confere com a prévia.
  NÃO testado em InDesign (não disponível aqui).
- IDML: ordem das camadas estava CERTA (1ª listada = de baixo; confirmado pela Rayana); mudança desfeita. Conteúdo não aparece: em diagnóstico. Textura precisou ser revinculada à mão (link relativo não resolve).
- IDML abriu e funciona no InDesign da Rayana (conteúdo aparece). Ela está montando a capa no arquivo.
- Abertura: 2 quadros (um por página, até a lombada), pois a capa vem em 1.png + 2.png.

## 02/12 — direcional de design (capa do caderno + mockup "Conceito de Arte")
- Recebido: print da capa (já no arquivo) e mockup da capa de subcapítulo verde.
- Medido no mockup (print baixa res.): verde RGB 78/88/54 → Mundo-Cor; entrelinha do texto ≈ 14 pt → Texto/Texto-Branco 12/14; título centrado em 2 linhas, texto em coluna 56,4–147,1 mm a partir de 150 mm → modelo caixa_texto.
- Plano: capas Produção de Arte e Figurino passam a caixa_texto verde; títulos em caixa alta/baixa; páginas de texto reacomodadas (43 pp, 142–184).

## 02/12 — textura do verde + equipe
- Recebido: textura de concreto/líquen (1500×1019 px) → `indesign/arte/links/concreto.jpg` (girada 90° p/ retrato). Mestre B-Mundo, modo **Multiply** (pedido da Rayana). ~120 ppi: pedir versão em alta.
- Drive: "equipe de arte/Documento sem título" → página Equipe de Arte (texto literal). Moodboards figurino PDF (11,7 MB) não baixa pelo conector (limite 10 MB). Pastas melchior / ambiente / produção de arte seguem vazias para o conector.

## 02/12 — textura não aparecia no IDML
- Causa: vínculo relativo `file:links/…` não resolve no InDesign. Correção: imagens (texturas e as que a Rayana mandar) passam a ir EMBUTIDAS no IDML (base64). Plano aceita `imagens: [arquivo, …]` por página, na ordem dos quadros (arquivos em `indesign/arte/links/`).

## 02/12 — moodboard geral
- Recebido: colagem pronta do moodboard (1414×2000 px, A4 → ~171 ppi) → `indesign/arte/links/imagens/148_moodboard.jpg`. Rayana: "só vamos ter um".
- Plano: 2 moodboards → 1 página inteira (modelo abertura_pagina, sem título), p. 147; uma página texto_imagem do Conceito saiu para manter a paridade. Caderno: 41 pp (142–182).
- 02/12 — Conceito de Arte sem imagens (Rayana). Concept dos Personagens vira capa verde de 1 p. Caderno: 39 pp (142–180).

## 02/12 — prancha do Melchior (Drive: melchior/Melchior.pdf, 5 pp, 8,4 MB) → refs/drive/melchior/
- Imagens extraídas (pdfimages; ~115–290 ppi nativos) → `indesign/arte/links/imagens/148–151_*.jpg`; Body language recortado como na prancha (render 300 dpi).
- Créditos copiados literalmente da prancha para as legendas. Frases da prancha ("Rosto de criança, atividades de adulto", "Doçura e dureza que coexistem", "Introspecção contemplativa", "Dinâmicas de amizade adolescente", "Corpo aflito, um pouco deprimido", "Se movimenta de forma ansiosa e jovial") ainda SEM lugar nos modelos.
- Sobraram (modelos têm menos quadros): biotipo 4, lifestyle 2, body language 4, signo plástico/aplicação 6 (5 recortes com transparência).
- Modelo titulo_imagens: legenda ganhou altura até a base da imagem 4 (créditos longos). Legendas viraram parâmetro `{legenda|padrão}`.

## 02/12 — personagens Moritz e Mascarada (Drive: Moritz.pdf 7,6 MB, Mascarada.pdf 5,4 MB → refs/drive/)
- Rayana: ok deixar fotos de fora; frases das pranchas entram "como rascunho"; Elemento Específico sai do livro.
- Bloco do personagem = 4 pp (biotipo · life style · body language · signo plástico) × Melchior, Moritz, Mascarada (pp. 148–159).
- Imagens recortadas como nas pranchas (render 300 dpi) ou extraídas cruas → `links/imagens/moritz_*`, `mascarada_*`. Créditos e frases copiados literalmente (inclusive grafias do original).
- Novo estilo Anotacao/Anotacao-Branca (Gladly Mailed 20/22) — SEM MEDIDA, pendência. Campo `{notas}` em personagem, titulo_imagens, titulo_imagens_topo.
- Caderno: 45 pp (142–186).

## 03/12 — recomeço estratégico
- Rayana fez um doc com todo o material e links das imagens; vai desenhar os LAYOUTS no InDesign (fundos no Photoshop, 220×307 mm, 300 ppi).
- Gerado arquivo de layouts: `cadernos/layouts/plano.yaml` (um exemplar de cada modelo, conteúdo real do Melchior) → `indesign/layouts/Melchior_layouts_rascunho.idml` → `saida/Melchior_Layouts.zip` (IDML + Links + Fontes + LEIA-ME).
- Próximo: receber o IDML de layouts dela → medir e reescrever `templates/modelos.yaml` → montar o caderno a partir do doc.

## 03/12 — arquivo em branco
- Pedido: arquivo vazio com as especificações da ref. → `cadernos/branco/plano.yaml` (20 pp vazias, mestre C-Livre) → `saida/Melchior_Arte_em_branco.zip`.
- Margens no modelos.yaml: topo 21,1 / base 22,8 / interna 24,9 — medidas da caixa de texto da página de texto do TdS (p. 157); externa 15. Agora entram como guias de margem no IDML.
- 03/12 — Arquivo em branco passa a levar SÓ O TEXTO corrido (conceito_arte pp.142–143, figurino 144–145, quadros = margens, encadeados) + 4 pp livres.
- 03/12 — Arquivo novo só com os TEXTOS dos modelos (so_texto: sem cores/fundos/imagens; textos em Black; rótulo L01–L14 na camada Direcionais) → saida/Melchior_Modelos_Texto.zip.

## 03/12 — doc "TODOS OS TEXTOS" (Google Doc 1X4Z…, renomeado) → cadernos/arte/textos/_todos_os_textos_doc.md (export intocado)
- Estrutura: Ficha catalográfica · Capa (2 folhas) · Conceito Arte Geral (divisão + texto) · Moodboard · Concept dos Personagens (divisão; Melchior, Moritz, Mascarada) ·
  Produção de Arte (divisão; tabela Espaço e Ambiente; 6 ambientes: Túmulo de Moritz, Túmulo Desconhecido, 13 Almas, Cruz Alta, Capela das 13 Almas, Jardim do Cemitério —
  cada um: desenho de produção, ref. arquitetônicas, ref. locação, planta baixa, props, dressing, cartela, memorial) · Figurino (divisão; Conceito de Figurino e Maquiagem; moodboard;
  por personagem: desenho, cartela, acessórios, props, maquiagem, kit, memorial) · Mapa de Arte · Orçamento · Equipe.
- Os links de cada ambiente/personagem são OS MESMOS (um PDF por categoria). Acima de 10 MB (não baixa pelo conector): Desenho de produção 19 MB, Desenhos de figurino 13 MB,
  Cartela cenografia 12 MB, Moodboards figurino 11,7 MB.
- 03/12 — Rascunhos (SUGESTÃO, não medida) dos 12 layouts → saida/layouts_rascunhos.png (ferramentas/rascunhos_layouts.py).

## 03/12 — layouts da Rayana v1 (Drive: pasta 1Gowv…) → patterns/layouts_rayana_v1/
- Recebido: Melchior_Modelos_Texto.idml (31 pp; pp. 2–16 vazias; layouts nas pp. 17–32), Papel.png e Papel 2.png (2554×3625 px, 300 ppi, PNG transparente: papel rasgado com fita; Papel.png com manchas ciano/magenta).
- Feitos por ela: L01 capa (imagem no par, título 113/82 com "DE ARTE" em caixa-alta, crédito 25/28 à direita); L02 divisão (Fundo.png, título 94/65, texto 54,5–145,2 × 175,2–295,2);
  L03 NOVO "texto corrido com imagem" (texto 24,9–195 × 21,1–189; imagem sangrada no pé 210–302); L04 imagem inteira (Fundo 4.png + imagem + Papel.png com o título).
- Não mexidos: personagem, life style, body language, desenho de produção, moodboard, referências, cartela, tabela, texto+imagem, equipe (→ desdobrar seguindo o rascunho).
- Estilos: nenhum estilo alterado; corpos são substituições locais (113, 94, 25). Cores dos títulos nesse arquivo eram Black (arquivo só-texto) → cor real a confirmar.
- FALTAM os vínculos: Fundo.png, Fundo 4.png, Fundo 5.png, CADERNO DE ARTE.png, Moodboard 2 arte - Melchior_.png.
- modelos.yaml: estilos Titulo-Capa, Titulo-Capa-Credito, Titulo-Divisao; modelos abertura, caixa_texto, abertura_pagina atualizados; novo texto_base_imagem (dela).

## 03/12 — vínculos dos layouts v1 + PDF exportado → patterns/layouts_rayana_v1/
- Recebido (chat): 10 imagens (webp ~1409×2000 px ≈ 170 ppi, comprimidas pelo chat) → Links/: CADERNO DE ARTE.png, Fundo.png (concreto + mão),
  Fundo 4.png (concreto liso), Fundo 5.png (concreto + tinta amarela/rosa + fita), Moodboard 2 arte - Melchior_.png; extras sem uso no IDML:
  papel bolinhas, papel Trident "tirar lixo", concreto mão (variante); cópias do chat de Papel/Papel_2 (já tínhamos em 300 ppi).
  Identificação feita comparando com as páginas do PDF (diferença de pixels).
- Recebido: Melchior_Modelos_Texto.pdf (31 pp, exportado do InDesign) e o IDML de novo (idêntico ao anterior).
- Medido no PDF: títulos e texto em Black (CMYK 0/0/0/100); corpo dos textos em Alegreya Italic 12; folio Work Sans 14 Black.
- modelos.yaml: Titulo-Capa, Titulo-Capa-Credito, Titulo-Divisao → cor Black; Texto → Italic e Black; caixa_texto usa Texto (escuro), não Texto-Branco.
- O PDF mostra também, sem fundo, os layouts 21–31: Melchior (personagem), Life Style, Body Language, Ambiente 1/Desenho de produção,
  Acessórios, Referências, Cartela de Cores, Memorial Descritivo, texto, Equipe de Arte.

## 03/12 — Layouts v2: desdobrados L05–L14 no estilo dela → saida/Melchior_Layouts_v2.zip
- Achado: no IDML dela as páginas ÍMPARES ficam à ESQUERDA (folio a 15 mm da borda esquerda). L02 e L04 foram medidos em
  página esquerda → corrigidos no modelos.yaml (espelhados para a convenção "página direita"). L03 (pág. direita) estava certo.
- Geradores: `fundo:` por modelo/página (imagem sangrada, camada Fundo); elemento `papel` (PNG transparente com fita,
  posicionado pela mancha de papel — medida em px no PNG dela); PNG embutido mantendo transparência; alinhamento `externa`.
- DELA: L01 capa (CADERNO DE ARTE.png), L02 (Fundo.png), L03 (Fundo 5.png), L04 (Fundo 4.png + Moodboard 2 + Papel.png).
- COMPLETADO (minha proposta, a aprovar): L05 personagem (papel bolinhas + papel sob o nome), L06 Life Style (concreto liso + papel),
  L07 Body Language (concreto tinta), L08 desenho de produção (papel com fita no lugar da caixa branca), L09 6 imagens (papel Trident + papel),
  L10 referências (concreto mão 2 + papel), L11 cartela (concreto liso + papel), L12 tabela, L13 texto+imagem (concreto tinta), L14 equipe (papel bolinhas).
- Todos os estilos em Black (medido no PDF dela). Arquivos: indesign/arte/links/fundos/.

## 03/12 — Caderno de Arte completo (rascunho 92 pp, 142–233) — pedido: "papel só no moodboard; diagramar tudo com variação de fundo"
- Papel com fita retirado de todos os modelos, menos abertura_pagina (moodboard). Desenho de produção volta com caixa branca (título alargado 20–180 mm).
- Plano refeito pelo doc "TODOS OS TEXTOS": capa · Conceito (divisão + texto) · Moodboard · Concept dos Personagens (Melchior, Moritz,
  Mascarada: biotipo, life style, body language, signo plástico) · Produção de Arte (tabela; ref. arquitetônicas; ref. locação; props ×4; dressing;
  6 ambientes: desenho de produção + planta + cartela + memorial) · Figurino (divisão; conceito; moodboard; por personagem: desenho, cartela,
  acessórios, props, maquiagem, kit, memorial) · Mapa de Arte · Orçamento · Equipe.
- Baixados do Drive (refs/drive/arte/, < 10 MB): acessórios, cartelas de figurino, kit, maquiagem (MAKE), props cenografia, props figurino,
  ref. arquitetônicas, ref. locação → ferramentas/pranchas.py → 26 pranchas PNG (200 dpi, branco transparente) em links/imagens/pranchas/.
- Espaço reservado (Rayana preenche, 03/12): desenho de produção (19 MB), plantas baixas (14 MB), dressing (33 MB), cartela cenografia (12 MB),
  desenhos de figurino (13 MB), moodboard figurino (11,7 MB); tabelas (planilhas).
- Fundos em rodízio por página (plano: fundos_rodizio); divisões e moodboards mantêm os fundos dos layouts dela.
- Modelo cartela: título virou parâmetro {titulo|Cartela de Cores} → usado para todas as pranchas (título + 1 imagem inteira, `caber: true`).
- Prévia e IDML com imagens reduzidas (rascunho): PDF 24 MB, IDML 41 MB. Entrega: saida/Melchior_Caderno_de_Arte.zip (não versionado, 61 MB).

## 03/12 — Produção de Arte separada por ambiente (Rayana: "as imagens dos ambientes estão no mesmo PDF")
- 6 blocos (Túmulo de Moritz, Túmulo Desconhecido, 13 Almas, Cruz Alta, Capela das 13 Almas, Jardim do Cemitério), cada um:
  desenho de produção (par) · ref. arquitetônicas · ref. locação · planta baixa · props · dressing · cartela · memorial → espaços reservados.
- Caderno: 115 pp (142–256). Blocos têm 9 pp: nos que começariam em página ímpar, a ref. arquitetônicas vem ANTES do par do desenho.
- Pranchas gerais já baixadas (ref. arquitetônicas, ref. locação, props ×4) não dizem o ambiente → ficaram antes dos blocos.

## 03/12 — v2 da Rayana (Drive 10Aa10…): Melchior_Caderno_de_Arte (.indd/.idml/.pdf + Links) → patterns/layouts_rayana_v2/
- Ela diagramou as pp. 142–159 (capa → Body Language da Mascarada). Pede para continuar dali, APROVANDO ETAPA POR ETAPA.
- Baixado: IDML (6,8 MB), latinha.png, "A beautiful old abandoned grave.jpg". > 10 MB (não baixa): PDF 20 MB, Divisao 1.png, Fundo - destaque.png,
  Fundo 6.png, Fundo 4/5.png (estes já temos).
- Medido: Titulo-Capa 129 pt; divisão (p.148) título [15–183,7 × 118,3–180,3] pág. esq.; Conceito (p.144) texto [36,6–163,1 × 182,7–302,7];
  personagem (Melchior p.149) título 85 pt [34,4–55,6], imagens descem 7,4 mm, anotações a 24,9 mm; Life Style 61 pt; Body Language 65 pt (2 linhas);
  Signo Plástico 78 pt [10–190 × 15,6–66,2] pág. esq. → estilos Titulo-Capa/Signo/Body/LifeStyle/Personagem no modelos.yaml.
- Fundos v2: personagem = "Fundo - destaque"; divisão = "Divisao 1"; moodboard = "Fundo 6"; demais: o MESMO fundo nas 2 páginas do par,
  uma cópia espelhada (Fundo 4, papel bolinhas, Fundo 5) ou página lisa. latinha.png = adereço (p.151).
- Gerador: fundos_por_par (espelhado na pág. esquerda), fundo "nenhum", estilo/estilos com parâmetro ({estilo_titulo|…}).
- ETAPA 1 (pp. 160–168) → saida/Melchior_Arte_etapa1_160-168.(idml|pdf), saida/etapa1_160-168.png. Aguarda aprovação.

## 03/12 — "não vamos focar nos fundos, só na diagramação dos textos e fotos"
- `sem_fundos: true` no plano → sem fundo por página, sem cor/textura de mestre (fundos ficam com a Rayana).
- Etapa 1 (pp. 160–168) refeita sem fundos → `saida/Melchior_Arte_etapa1_160-168.(idml|pdf)`, `saida/etapa1_160-168.png`.
- Etapa 2 (pp. 169–178) = 1º ambiente, Túmulo de Moritz: abertura + desenho de produção (par) + ref. arquitetônicas + ref. locação
  + planta + props + dressing + cartela + memorial (10 pp; todo ambiente abre em ímpar). Imagens > 10 MB no Drive → quadros reservados.
  → `saida/Melchior_Arte_etapa2_169-178.(idml|pdf)`, `saida/etapa2_169-178.png`. Aguardando aprovação.

## 03/12 — Novo briefing em etapas (0–5). Etapa 0 = acesso → `docs/etapa0_acesso.md`.
- 03/12: recebidos 6 PDFs compactados (desenho de produção, plantas, dressing, cartela cenografia, moodboard e desenhos de figurino) → materiais/compactados/ (mapa em docs/etapa0_acesso.md).
- 03/12: Etapa 0 aprovada; Etapa 1 (padrão) → docs/etapa1_padrao.md.
- 03/12: Etapa 1 aprovada (corpos locais, 1ª ocorrência como medida, RGB só aviso). Etapa 2 → docs/etapa2_espelho.md; planilhas em materiais/planilhas/.
- 03/12: Etapa 2 aprovada (P1–P5 ok; Capela-memorial e Mascarada-maquiagem pulados; nota da maquiagem como Anotacao).
  Etapa 3 (piloto) → `indesign/continuar_idml.py` acrescenta páginas a uma CÓPIA do IDML dela (DOM 22.0), imagens VINCULADAS
  (URI = pasta Links dela). Geometria nova em `modelos_v3`. Saída: `cadernos/arte_v3/`, `saida/Melchior_Arte_piloto.zip`.

## 03/12 — Etapa 3 ajustada + Etapa 4 (seção Produção de Arte)
- Pedido: "mantenha as tabelas originais, os textos dos pdfs devem entrar com a fonte manuscrita como anotacao".
- Tabelas: formatação da planilha original (fundos, cor e corpo da fonte, negrito, alinhamento, mesclagens, larguras, título da planilha mantido, cabeçalho de 2 linhas repetido). Cores viram amostras "Tab RRGGBB".
- Pranchas PDF: texto retirado da imagem e recolocado como texto vivo em Anotacao (Anotacao-Branca quando o original é claro), mesma posição/rotação, corpo proporcional.
- Produção de Arte gerada: pp. 160–191 (32 pp.), `cadernos/arte_v3/producao_arte.yaml` → `Melchior_Caderno_de_Arte_producao_arte.idml` + prévia. Memorial da Capela pulado → tudo depois de 188 sobe 1 página (Figurino passa a começar em 192, página par).

## 03/12 — Produção de Arte aprovada com ajustes + seção 2 (Figurino)
- Respostas: título "Túmulo Moritz" na aba Memorial 13 almas = mantém; caixa do orçamento no memorial geral = mantém; erros das pranchas = corrigir; títulos = ok.
- Correções aplicadas no texto das pranchas (Anotacao): Iorqure→Iorque, públiva→pública, hitória→história, Línquen→Líquen, Máscarada→Mascarada, "Imagem retiradas"→"Imagens retiradas", Protótiipo→Protótipo. Retirado o texto-modelo "Title" esquecido na cartela da Capela.
- Tabelas: agora são PRINTS das planilhas originais (LibreOffice → PNG 300 dpi, vinculados), não tabelas novas ("as tabelas são os prints mesmo").
- Cartelas de cor: página aparada; cartela única girada 90° ocupando a mancha (≈1,2× maior); duas cartelas empilhadas e centralizadas.
- Figurino: pp. 192–224 (33 pp.) acrescentadas ao IDML da Produção → `Melchior_Caderno_de_Arte_figurino.idml` (142–224). Plano `cadernos/arte_v3/figurino.yaml`.

## 03/12 — Figurino aprovado + seção 3 (Mapa, Orçamento, Equipe)
- "ignore isso, ok, aprovado": p. 198 fica como está; cartelas giradas ok.
- Seção 3: pp. 225–228 (Mapa de Arte; Orçamento real; Orçamento de produção de arte; Equipe de Arte), prints das planilhas (planilha comprida = páginas do print emendadas). IDML acumulado `Melchior_Caderno_de_Arte_final.idml` = pp. 142–228 (87 pp.).

## 03/12 — Versão COM FUNDOS / identidade (PDF dela 142–159)
- Recebido: `Melchior_Caderno_de_Arte.pdf` (18 pp., 142–159) → `patterns/layouts_rayana_v2/pdf/`. Pasta Links do Drive (Fundo 4/5/6, Divisao 1, Fundo - destaque: 10–12 MB, o conector não baixa) → as mesmas imagens foram extraídas do PDF para a prévia (`patterns/layouts_rayana_v2/fundos_do_pdf/`).
- Regra (templates/modelos.yaml → fundos): quadros de fundo copiados das páginas dela. M2 = concreto_mao (p.144); M6 = Divisao 1 (p.148); M5 = concreto_liso + Fundo 6 (p.147); pranchas de Melchior = Fundo 4 (150–151), Moritz = papel_bolinhas (154–155), Mascarada = Fundo 5 (158); demais = mestre A (papel). Pranchas e prints em Multiply (o branco some no papel).
- Saída: `Melchior_Caderno_de_Arte_final_fundos.idml` (142–228) + prévia 160–228.

## 03/12 — "intercale os fundos"
- Páginas sem fundo de modelo alternam pelo nº da página entre os fundos dela: Fundo 4 → papel (mestre) → papel_bolinhas → Fundo - destaque → Fundo 5; nunca dois iguais seguidos (moodboards alternam concreto_liso+Fundo 6 com o ciclo). Divisões mantêm Divisao 1 / concreto_mao; desenho de produção sem fundo. Substitui os fundos por "mundo" de personagem.

## 04/12 — Ajustes pós-aprovação da arte (amostra para aprovação)
- Pedido: legendas sobre a imagem; Texto 14/16,33; tabelas ≥ 8 pt (girar 90°); signo com TODAS as imagens.
- Regras em `templates/modelos.yaml → ajustes_aprovacao`. Amostra: `cadernos/arte_v3/ajustes_amostra.yaml` → `saida/Melchior_Arte_ajustes_amostra.pdf`.
- Signo: faltavam Melchior 5 (mel_1–5), Moritz 6 (mor_3–8), Mascarada 2 (mas_3–4) → `indesign/arte/links/imagens/signo_completo/`.
- Aguardando "aprovado".

## 04/12 — Recebido: versão APROVADA pela cliente (PDF)
- `patterns/aprovado/Melchior_Caderno_de_Arte_final_fundos_APROVADO.pdf` — 83 pp. (142–224), InDesign 22, editada à mão pela Rayana.
- Difere da saída do gerador (87 pp.): diagramação própria (papéis com fita, colagens, tabelas pequenas). É a BASE dos 4 ajustes.
- A amostra de 04/12 (`saida/Melchior_Arte_ajustes_amostra.pdf`) foi feita sobre o gerador → refazer sobre a versão aprovada.
- Bloqueio: precisa do .idml (ou pacote .indd + Links) desta versão para editar sem mudar o design.

## 04/12 — Recebido: IDML da versão APROVADA
- `patterns/aprovado/Melchior_Caderno_de_Arte_final_fundos_APROVADO.idml` (83 pp., 42 spreads, páginas espelhadas; par = esquerda).
- Inventário por página: `indesign/aprovado/inventario.py` → `inventario.json`.
- Medido: Texto 144–146 com 14 pt LOCAL e entrelinha 14 (estilo 12/14); Figurino 189–190 em 12/14. Tabelas = prints a 170 mm (Moritz: 6,3 pt).
- Nova amostra dos 4 ajustes sobre a versão aprovada: `indesign/aprovado/amostra.py` → `saida/Melchior_Arte_ajustes_sobre_aprovado.pdf` (substitui a de antes).
- Pendente: paridade (página inserida em número ímpar troca o lado das seguintes).

## 04/12 — Padrão do sistema + testes (Direção)
- Main: criado commit limpo (sem imagens originais nem .zip; .gitignore) a partir deste branch.
- `docs/padrao.md`: sistema medido no IDML aprovado. CLAUDE.md, regra 0: consultar antes de diagramar.
- Drive (pasta do livro): índice "Texto livro" (Google Doc, só títulos); pastas por caderno; Direção = Google Doc "Cópia de Caderno de Direção" + roteiro decupado (PDF, 9 pp., texto de roteiro, não é tabela).
- Testes: `indesign/aprovado/teste_direcao.py` → `saida/Melchior_Direcao_teste_padrao.pdf` (M2 Justificativa, M3 continuação, Equipe).
- Gladly Mailed: só o subconjunto do PDF aprovado (prévia); a fonte é Adobe Fonts, não está no Drive.

## 04/12 — Correções da Rayana nos testes
- Legenda no modelo dela; texto corrido sem itálico; sem cor de fundo; Equipe sem fundo (ela coloca); "EQUIPE" do doc = Equipe Técnica; Gladly ativa no InDesign.
- Seções curtas: lógica do Todos os Sons → modelos S1 Seção / S2 Seção curta (propostos) em docs/padrao.md.
- Testes refeitos: S1 Justificativa + M3 continuação + S2 Logline + Equipe Técnica.
- 04/12: Arte também com texto corrido Regular; Equipe e Subtitulo mantêm itálico.

## 04/12 — Etapa 2 (pré-textuais + Direção), após "aprovado" da Etapa 1
- Respostas: roteiros como imagem; nomes do doc da Direção; formandos com números; baixar o necessário.
- Baixados (materiais/direcao/dl, fora do git): docx da Direção, Perfil, Ficha, Formandos; PDF do roteiro decupado;
  PDF da planilha Storyboard; 6 scans da análise; gráfico emocional.
- Gerador: indesign/aprovado/livro.py (motor) + direcao.py (plano) + extrair_direcao.py (texto → cadernos/direcao/conteudo.json).

## 04/12 — Etapa 2: pré-textuais + Caderno de Direção (entregue p/ aprovação)
- `saida/Melchior_Direcao_previa.pdf` + `saida/Melchior_Direcao.idml` (46 pp.: 1–5 pré-textuais, 6–46 Direção). Links: `saida/Links_Direcao.zip` (fora do git).
- Pendências: capa do livro, imagem de capa do caderno, roteiro dramático, moodboard (só Canva); "de Direção" não cabe no Titulo-Capa 129 pt (176,8 mm > 148,6 mm); Direção com 41 pp. (ímpar); 4 scans da análise e o gráfico abaixo de 300 ppi.

## 04/12 — Direção aprovada
- Rayana aprovou; capa "Caderno de Direção" reduzida para 108/75 (padrao.md §12). Storyboard recortado por linha da tabela (pp. 43–50, sem linha cortada). Livro com 51 pp.; Direção 6–51 (46 pp., par). Ppi baixo (análise/gráfico) segue como pendência.

## 04/12 — Etapa 2: Caderno de Assistente de Direção (entregue p/ aprovação)
- Recebido: 5 planilhas (links no doc da Direção) → `materiais/assistencia/dl/` (fora do git). Texto: Conceito (5 parágrafos) do doc da Direção.
- `saida/Melchior_Assistencia_previa.pdf` + `.idml` (pp. 52–71, 20 pp.). Links: `saida/Links_Assistencia.zip`.
- Tabelas = print da planilha (LibreOffice, 1 pág. de largura). Plano de filmagem em pé (8,8 pt); as outras deitadas (ajuste 3).
- Capa "Caderno / de Assistente / de Direção" com corpo reduzido (§12). Pendências: crédito "por …", imagem de capa.

## 04/12 — Etapa 2: Caderno de Fotografia (entregue p/ aprovação)
- Recebido: 2 arquivos de mood board linkados no doc ("Moodboard de fotografia v2" jpg; "Mood Board HighQuality.pdf", 11 slides) → `materiais/fotografia/dl/` (fora do git).
- `saida/Melchior_Fotografia_previa.pdf` + `.idml` (pp. 72–91, 20 pp.). Links: `saida/Links_Fotografia.zip`.
- Pendências: imagem de capa, crédito, Plantas de câmera e mapa de luz, Equipe de fotografia; mood board HQ com 39–239 ppi.
- 04/12 (Rayana: "melhore a diagramação, use o Todos os Sons"): mood board da Fotografia refeito em grade (TdS pp. 159–160) → caderno com 10 pp. (72–81), sem páginas de uma imagem só.
- 04/12 (Rayana: "moodboards como os de Arte, colagens, sem fundo branco, texto manuscrito"): mood board da Fotografia refeito em colagem de 2 pp. (76–77, doadoras 206/207); nomes dos filmes em Anotacao. Caderno: 8 pp. (72–79).

## 04/12 — Fotografia aprovada (no main) · Produção bloqueada
- Produção: o doc da Direção (baixado de novo; sem mudança) só traz os títulos (Conceito de prod, agenda da equipe, cronograma, orçamento, equipe de prod); pasta do Drive vazia; busca no Drive sem arquivos de produção. Aguardando material.
- 04/12 (Rayana: "use o livro de referência e as infos do Drive [pasta caderno de produção]"): a pasta só tem 2 subpastas vazias ("conceito de prod", "cronograma"); nada mais de produção no Drive. Montado o esqueleto (pp. 80–87) na ordem do doc, nomes como no TdS; tudo pendente (ver cadernos/producao/relatorio.json).
- 04/12 Produção: recebidos 5 links (conceito, equipe, agenda, cronograma, orçamento) → `materiais/producao/dl/` (fora do git). Caderno pp. 80–93 (14 pp.).
  Prévia/IDML da Produção **fora do git** (a agenda traz telefones e contatos de emergência). Agenda sem CPF/saúde/alimentação/endereço/data (colunas do TdS p.147; a confirmar).
  Abertos: cronograma (aba MELCHIOR, 70 semanas) sai a 1,6 pt deitado; orçamento (aba Melchior) a 5,7–6,8 pt deitado (6 pp.).
- 04/12 (Rayana: "planilhas como as originais, não mude nada; pode ser 8 pt"): agenda com todas as colunas; cronograma e orçamento em 8 pt com blocos de colunas. Produção: pp. 80–133 (54 pp.). Assistência conferida: sem mudança.

## 04/12 — Produção aprovada (no main, sem prévia) · Som entregue p/ aprovação
- Recebidos (Drive): Equipe_de_Som.pdf, Conceito_de_Som_-_MELCHIOR.pdf → `materiais/som/dl/`; Conceito de montagem (doc) e Formulário de Montagem (xlsx) → `materiais/montagem/dl/` (fora do git).
- Som: pp. 134–139 (6 pp.): capa, crédito (espaço), Conceito de som (S1 + cont.), Equipe de Som (linhas do PDF como estão), página de paridade.

## 04/12 — Desdobramento do Arte + Direção no modelo Todos os Sons
- Rayana: "aplique melhor o desdobramento do livro de arte… papel com a fitinha embaixo de algumas imagens"; "siga o layout da direção do Todos os Sons… espaço para elementos artísticos junto ao texto"; textos corridos sem papel; latinha só no Arte.
- Estudo do IDML/PDF aprovado (pp. 142–224): mestres A/B/C por página, 15 tipos de fundo, rotações, pilhas, páginas só com a mestre; Papel 3 + fita em 15 páginas (posições da fita medidas). Regras em padrao.md §12; código `indesign/aprovado/desdobra.py`.
- Achado: os cadernos estavam todos na mestre C-Livre (sem a base papel.jpg da A-Claro); agora cada página leva a mestre e os fundos de uma página dela.
- Direção refeita: pp. 6–53 (48 pp.); prévia `saida/Melchior_Direcao_previa.pdf`, IDML `saida/Melchior_Direcao.idml`. Aguardando aprovação; os outros cadernos só depois.
- Rayana: "já está aprovado, pode seguir" (Direção → main) e "faça isso em todos e está aprovado. crie o arquivo".
- Regra nova: página de texto não recebe Fundo - destaque/Fundo 1 (pincelada sobre o texto, p.57).
- Refeitos com o desdobramento: Direção 6–53, Assistência 54–73, Fotografia 74–81, Produção 82–137 (+2 pp.: zonas de elemento no Conceito).
- Arte (PDF aprovado dela, inteiro) entra em 138–220 (no InDesign: iniciar numeração em 138); 221 = paridade.
- Som 222–227. Montagem montada (doc + formulário): 228–233; crédito "por Miguel Oliveira" (autor do doc).
- Livro: `saida/Melchior_Livro_previa.pdf`, 236 pp. (múltiplo de 4; 234–236 em branco), mapa em `cadernos/livro.json`. Fora do git (agenda da Produção; e-mail no formulário da Montagem).
- Rayana: "preciso do arquivo editável no InDesign" → `indesign/aprovado/livro_idml.py` gera UM IDML do livro (236 pp., uma seção, Arte = spreads dela intactos em 138–220, paridade 221 no último spread dela, 234–236 em branco) + pasta Links única (116 vínculos novos) → `saida/Melchior_Livro_InDesign.zip` (fora do git). Conferido: XML válido, IDs únicos, todos os quadros/stories ligados. Não aberto em InDesign aqui.
- 04/12 "o arquivo não abre no InDesign": corrigido (1) StoryList sem a story do XML (u9b) — afetava todos os IDMLs gerados; (2) ordem do designmap do livro (Stories depois de Section/BackingStory, como no IDML dela). Cadernos e livro regerados.
- 04/12 Testes da Rayana: o IDML do Arte reempacotado NÃO abre (trava); Som com e sem fundos abre. → livro editável passa a ser um Livro do InDesign: parte1.idml (1–137) + .indd do Arte dela (138–220) + parte2.idml (221–236), montado por `montar-livro.jsx` (salva as partes como .indd, cópia do Arte com numeração contínua, cria Melchior_Livro.indb).

## 2026-12-04 — IDML travando na abertura (papel + fita)
- Diagnóstico (testes da Rayana): só a Direção com papel + fita travava; sem papel/fita abria.
- Causa: o papel/fita eram cópias integrais do quadro dela (rótulos Adobe_GenAI, recortes negativos
  do FrameFitting, opções de exportação) + escala não uniforme aplicada sobre o giro de 91° → matriz com cisalhamento.
- Correção (`desdobra._limpo`): papel/fita recriados como quadro mínimo (caminho + imagem + vínculo para
  Papel 3.png / fita.png), só com o giro dela; a escala foi para o caminho e a imagem. Posição: diferença ≤ 1 pt.
- Regenerados todos os cadernos, parte1/parte2 e `saida/Melchior_Livro_InDesign.zip`. Teste: `saida/teste_7_direcao_papel_corrigido.idml`.

## 2026-12-04 — Arquivo único do livro
- Pedido: "um único arquivo com tudo dentro". `livro_idml.py` agora gera também `Melchior_Livro.idml` (pp. 1–236,
  uma seção, numeração contínua): Direção, Assistência, Fotografia, Produção, Arte (IDML aprovado dela), paridade, Som,
  Montagem, 3 brancas.
- No Arte dela só os 26 quadros de papel + fita foram recriados limpos (mesma posição, giro e imagem; `desdobra._limpo`
  sem escala). Nada mais do Arte foi alterado. Vínculos do Arte seguem para a pasta Links do Arte dela.
- Verificado: XML válido, IDs sem repetição, páginas 1–236 em ordem, spreads pares começando em página par.
- Partes 1/2 + scripts continuam no pacote como plano B.

## 2026-12-05 — vínculos do Arte (Rayana: "perdi os links do caderno de arte")
- Arquivo único: todos os vínculos (Arte incluído) apontam para `Pasta Melchior_Livro/Links`; imagens copiadas para o pacote.
- Das 124 imagens do Arte: 74 cópias exatas + 30 mesma imagem/mesmos pixels (recebidas antes, fora do git);
  9 em outra resolução (≥ a dela), quadro ajustado para o mesmo tamanho na página (diferença ≤ 0,44 pt).
  Imagens extraídas do PDF não foram usadas (não são o original).
- Faltam 12 (lista no LEIA-ME e em `cadernos/livro_vinculos.json`). No Drive: Fundo 4/5/6, Fundo - destaque,
  Divisao 1 (pasta Links do v2) e Fundo 1 (pasta do v1), todas > 10 MB (o conector não baixa). Fora do Drive:
  Papel 3, fita, Fundo - verde, Divisao 2, Divisao 3, equipe (só no computador dela).

## 2026-12-05 — capa (referência ECO)
- Recebido: `CAPAS_ECO_FINAL.pdf` (Illustrator, 1 p.) → `patterns/capa/` (fora do git). Livro terminado pela Rayana; falta a capa, em arquivo separado.
- Medido: refile 445,4 × 297 mm; painéis ≈ 211,2 mm; lombada 23,1 mm (retângulo chapado sangrado); foto sangrada em cada
  painel; lombada com ano no topo e título no pé, girados (leitura de baixo para cima); capa com elemento gráfico
  (x 40,6–175 / y 77,3–211,7 mm) e título (x 69,1–146,3 / y 238,1–257,4 mm). Valores em `modelos.yaml` → `capa`.
- Gerado: `indesign/aprovado/capa.py` → `saida/Melchior_Capa.idml` (1 spread de 3 páginas: quarta 210 · lombada · capa 210,
  sangria 5) + `saida/Melchior_Capa_previa.pdf` (esquema). Áreas de texto/arte só na camada Direcionais.

## 2026-12-05 — total de páginas final
- Rayana: "o nosso livro tem no total 190 pg" (o arquivo gerado tinha 236; ela finalizou o livro no InDesign).
- Lombada da capa segue PROVISÓRIA (23,1 mm da ECO) até a gráfica informar com base em 190 pp. + papel do miolo.
- Rayana não sabe o papel: "crie um arquivo com o miolo que seja bom para todos". Capa refeita com lombada 11 mm
  (190 pp. = 95 folhas; meio da faixa ~9,5–14 mm dos papéis comuns) e textos da lombada a 2 mm de cada dobra.
  Capa aberta 431 × 297 mm. Continua PROVISÓRIA até a gráfica.

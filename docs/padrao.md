# Padrão Melchior: sistema de diagramação (consultar ANTES de diagramar qualquer página)

**Fonte da verdade:** `patterns/aprovado/Melchior_Caderno_de_Arte_final_fundos_APROVADO.idml`
(Caderno de Arte aprovado pela cliente, 83 pp., 142–224) e o PDF dele.
Todas as medidas abaixo foram medidas nesse IDML (inventário: `indesign/aprovado/inventario.py`,
que gera `inventario.json`). Medidas em mm, origem no canto superior esquerdo da página, e corpos em pt.
**E** = página par/esquerda; **D** = página ímpar/direita.

Toda correção da Rayana entra aqui (seção 12) e vale para as próximas páginas.

---

## 1. Formato, margens, sangria, grid

| Item | Valor |
|---|---|
| Formato | A4, 210 × 297 mm (595,28 × 841,89 pt), páginas **espelhadas** (FacingPages), encadernação à esquerda |
| Sangria | 5 mm nos 4 lados (14,17 pt) |
| Margens | sup. **21,1** · inf. **22,8** · **interna 24,9** · **externa 15,0** |
| Mancha E (par) | x 15,0–185,1 · y 21,1–274,2 (170,1 × 253,1) |
| Mancha D (ímpar) | x 24,9–195,0 · y 21,1–274,2 |
| Colunas | 1 coluna (calha 12 pt, sem uso) |
| Grade de linha de base | não usada (padrão do InDesign, oculta) |
| Camadas | `Fundo` (texturas) · `Conteúdo` (tudo o mais; alguns fundos também ficam aqui) · `Direcionais` (marcações que não imprimem, cor Direcional) |
| Paridade | Página nova entra **sempre em pares**: nenhuma página existente troca de lado (decisão de 04/12) |

## 2. Páginas-mestre

| Mestre | Fundo | Uso |
|---|---|---|
| **A-Claro** | (Fundo-Claro: **não usar como cor de fundo**, 04/12) + folio | padrão: pranchas, texto corrido, tabelas, personagens |
| **B-Mundo** | (Mundo-Cor: **não usar como cor de fundo**, 04/12) + folio | aberturas de seção (Titulo-Divisao) e páginas de biotipo |
| **C-Livre** | sem fundo; só o folio | capa do caderno, crédito, moodboards de página inteira |

**Sem cor de fundo (04/12).** O fundo das páginas é o do último livro: as texturas da seção 6. Página sem textura fica branca.

## 3. Numeração (folio)

- Estilo **Folio**: Work Sans Regular 14/14, preto. Fica na página-mestre e é automático.
- Linha de base a **285,1 mm**. Na E, encostado em x 15,0 (externa); na D, alinhado à direita em x 195,0.
- Aparece em todas as páginas, inclusive na capa do caderno e nas divisões.

## 4. Tipografia

Famílias usadas: **Gladly Mailed** (títulos e anotações manuscritas), **Gladly Mailed Two** (variação dos
títulos "Signo Plástico" e "Moritz"), **Alegreya Regular** (texto corrido), **Alegreya Italic** (legendas,
subtítulo, equipe) e **Work Sans Regular** (folio). Todo o texto vai em **Black** (K100). A Gladly Mailed é
Adobe Fonts: está ativa no InDesign da Rayana; nas prévias daqui usa-se o subconjunto do PDF aprovado.

| Estilo | Fonte | Corpo/entrelinha **usado** | Alinhamento | Uso |
|---|---|---|---|---|
| Titulo-Capa | Gladly Mailed | **129/90** | centro | capa do caderno ("Caderno / de Arte") |
| Titulo-Capa-Credito | Gladly Mailed | 25/28 | direita | página de crédito ("por … / e …") |
| Titulo-Divisao | Gladly Mailed | 94/65 | centro | abertura de seção (M2, M6) e Equipe |
| Titulo-Caixa | Gladly Mailed | **85/61** | esquerda | nome de personagem (biotipo, figurino, maquiagem); "Moodboard" 60/60 |
| Titulo-Fino-50 | Gladly Mailed | **65** (78 no Signo Plástico) | esquerda, pé da caixa | título de prancha (todas as pranchas e tabelas) |
| Titulo-Fino | Gladly Mailed | 61/74 | esquerda | "Life Style" |
| Titulo-Fino-Sobre | Gladly Mailed | **65/49** | esquerda | título de local/ambiente com 2 linhas ("Túmulo / de Moritz") |
| Subtitulo | **Alegreya Italic** 20/24 (o estilo diz Work Sans; foi trocado localmente em todas as ocorrências) | — | esquerda | rótulo ao lado do título: "biotipo", "Planta Baixa", "Dressing", "Desenho de figurino", "Maquiagem" |
| Texto | **Alegreya Regular** (sem itálico, 04/12) | **14/16,33** (ajuste 04/12) | justificado, última linha à esquerda, sem hifenização | texto corrido |
| Legenda / Legenda-Branca | Alegreya Italic | 9/10,8 | esquerda | legendas numeradas e crédito de imagem |
| Anotacao | Gladly Mailed | **20/22 na base**; nas pranchas o corpo acompanha o original (9–27) | esquerda | anotações manuscritas, rótulos sobre imagens, frases-chave |
| Anotacao (crédito) | **Alegreya** (troca local) | 9–12 | esquerda | "Imagens retiradas do Pinterest" dentro das pranchas |
| Equipe-Funcao | Alegreya Italic | 20/24 | centro | função ("Direção de arte:") |
| Equipe-Nome | Alegreya Italic | 12/20 | centro | nome(s) |
| Direcional | Work Sans 10/12, cor Direcional | — | centro | só na camada Direcionais, não imprime |

**Hierarquia:** Titulo-Capa > Titulo-Divisao > Titulo-Caixa / Titulo-Fino-50 / Titulo-Fino-Sobre >
Subtitulo / Anotacao > Texto > Legenda.

**Caixas de texto:** 1ª linha de base = altura de versal (CapHeight), sem recuo interno. Títulos de prancha
ficam alinhados pela **base** da caixa (BottomAlign). Os demais ficam alinhados pelo topo.

## 5. Cores (swatches)

| Swatch | Valor | Onde |
|---|---|---|
| Black | CMYK 0/0/0/100 | todo texto e folio |
| Fundo-Claro | RGB 236/234/230 | fundo do mestre A-Claro |
| Mundo-Cor | RGB 78/88/54 | fundo do mestre B-Mundo |
| Mundo-Texto | RGB 13/71/107 | definido, **sem uso** no caderno aprovado |
| Paper | branco | 1 legenda (Bold Italic) e anotações sobre imagem escura |
| Direcional | RGB 230/0/126 | só marcações (não imprime) |
| ud6 | RGB 245/89/136 | não nomeada, sem uso identificado |

As cores reais das páginas vêm das **texturas** (seção 6), não de swatches.

## 6. Fundos e elementos gráficos

Texturas sangradas (−5 a 215 mm), na camada Fundo ou Conteúdo:
`Fundo 1`, `Fundo 4`, `Fundo 5`, `Fundo 6`, `Fundo - destaque`, `Fundo - verde`, `Divisao 1/2/3`,
`concreto_mao`, `concreto_liso`, `papel_bolinhas`, `equipe.png` (só na página Equipe).

- O mesmo fundo aparece **espelhado** (horizontal ou vertical) em páginas seguidas, para variar. Nunca se
  repete igual em duas páginas vizinhas.
- Aberturas de seção usam `Divisao 1/2/3` ou `concreto_mao` (B-Mundo).
- Biotipo de personagem usa `Fundo - destaque` (B-Mundo).

Elementos colados por cima:
- **Papel 3.png**: papel rasgado girado ~90°, atrás da imagem principal.
- **fita.png**: fita adesiva girada (−36° a −48° ou ~170°) num canto da imagem ou do papel.
- **papel_fita_ciano.png**: papel com fita, em página de Moodboard/Props.
- **latinha.png**: latinha sangrando pelo topo (pp. 151, 165).

Esses elementos ficam a critério da composição dela. **Regras do desdobramento (04/12): ver §12** (fundos na
sequência dela, papel + fita sob imagens, título na fita ciano, latinha só no Arte).

## 7. Tipos de página (modelos) e quando usar

Coordenadas na página **D**. Na E, subtrai-se 9,9 mm em x. Os modelos são os do caderno aprovado.

| Modelo | Exemplo | Quando | Composição (medida) |
|---|---|---|---|
| **Capa do caderno** | 142 (C) | 1ª página do caderno | imagem sangrada que avança na página seguinte; Titulo-Capa em [18,0 198,0 166,6 263,0] |
| **Crédito** | 143 (C) | logo após a capa | Titulo-Capa-Credito em [110,0 238,8 179,0 262,8] |
| **M2 Divisão + texto** | 144 (E, B), 189 (D, B) | abertura de seção que tem texto | fundo sangrado; Titulo-Divisao em [25,6 106,5 174,1 168,5]; Texto em [36,6 182,7 163,1 até a margem inf. 274,2] (coluna de 126,5 mm, centrada) |
| **M3 Texto corrido** | 145, 146, 190 | continuação do texto | Texto na mancha inteira [24,9 21,1 195,0 253,0] |
| **M6 Divisão** | 148, 161 (B) | abertura sem texto | Titulo-Divisao centrado em y ≈ 106–180 |
| **M5 Moodboard** | 147, 193, 206, 207, 214, 215 (C) | prancha de moodboard de página inteira | imagem quase sangrada; Titulo-Caixa "Moodboard" no alto; anotações manuscritas sobre a imagem |
| **Biotipo** | 149, 153, 157 (D, B) | perfil visual de personagem | Titulo-Caixa (nome) + Subtitulo "biotipo"; 3 imagens em coluna [63,7–190,1] com 3,4 mm entre elas; Anotacao-Branca à esquerda [24,9–67,9]; legendas sobre as imagens |
| **Life Style** | 150, 154, 158 (E) | 4 imagens em 2 colunas | colunas [15,0–98,0] e [102,1–185,0], 4 mm de calha; Titulo-Fino + Anotacao no alto à esquerda |
| **Body Language** | 151, 155, 159 (D) | 2 imagens empilhadas | coluna [42,1–178,1] (136 mm); imagens 73,5–152,1 e 155,6–230,4; Titulo-Fino-50 no alto; Anotacao embaixo [247,0–278,0] |
| **Signo Plástico** | 152, 156, 160 (E) | 2 imagens + frase | coluna [31,9–167,9]; mesmas alturas do Body Language; título 78 pt centrado em [10,0 15,6 190,0 66,2]; Anotacao [247,0–278,0] |
| **Prancha** | 163–170, 172–187, 191–203, 205–219 | material visual com anotações | Titulo-Fino-50 65 pt, caixa de 170 mm com base em y ≈ 62–68; imagem em coluna de 136 mm ou na mancha; anotações extraídas do original; papel/fita opcionais |
| **Personagem (figurino/maquiagem)** | 191, 202, 205, 211, 213 | abre bloco de um personagem | Titulo-Caixa 85/61 + Subtitulo ao lado |
| **Tabela** | 162, 171, 175, 178, 181, 188, 204, 212, 220–223 | planilha | Titulo-Fino-50 (ou Titulo-Fino-Sobre) + **print da planilha** na largura da mancha (170,1 mm). Com o ajuste 3, gira 90° se ficar abaixo de 8 pt |
| **Equipe** | 224 (E) | fecha o caderno; também Equipe Técnica (abertura do livro) | **sem fundo**: a Rayana cria e coloca a imagem (04/12); Titulo-Divisao "Equipe / de Arte" em [12,2 87,7 180,8 149,7]; função/nome centrados em [33,7 145,8 160,2 237,3] |

### Modelos S1/S2 a partir do Todos os Sons (aprovados 04/12)

Lógica do TdS (pp. 7–24): **cada seção começa em página nova**, com o título no alto e o texto logo abaixo.
Seções muito curtas (Logline, Storyline) ficam sozinhas na página, num bloco centrado.

| Modelo | Quando | Composição |
|---|---|---|
| **S1 Seção** | seção com texto (Apresentação, Justificativa, Objetivos, Público-alvo, Sinopse, Argumento, Conceito…) | Titulo-Fino-50 65 pt alinhado à esquerda na mancha, base em y 64,7 (mesma base dos títulos de prancha 151/197/213); Texto 14/16,33 na mancha de y 73,5 até 274,2 (73,5 = início da imagem nas pranchas). Se sobrar texto, continua em M3 |
| **S2 Seção curta** | texto de até ~10 linhas (Logline, Storyline, Características) | Titulo-Fino-50 65 pt centrado (como no Signo Plástico) + Texto na coluna de 126,5 mm do M2, centrada; título e texto formam um bloco centrado na altura da mancha, com 8,8 mm entre a base do título e o texto |

## 8. Imagens e legendas

- As imagens ficam dentro de quadros com medidas fixas (coluna 136 mm, mancha 170,1 mm, meia coluna 83 mm).
  No caderno aprovado o encaixe é **preencher** (com recorte). Pelo ajuste 4 (04/12), as imagens de Signo
  Plástico entram **inteiras** (encaixe proporcional, sem recorte).
- Espaço entre imagens empilhadas: 3,4–3,5 mm. Entre colunas: 4,0 mm.
- Resolução mínima para a gráfica: 300 ppi. Abaixo disso, avisar.
- **Legenda (ajuste 1, 04/12): sempre sobre a imagem**, no modelo que ela já usa nas pp. 149, 153 e 157:
  - Alegreya Italic 9/10,8, **sem fundo**, preto (modelo dela, confirmado em 04/12);
  - 4,2 mm para dentro da borda esquerda da imagem, com a linha de base ≈ 4,4 mm acima da borda inferior;
  - uma legenda por imagem, com o número "(n)" do original e o texto sem alteração;
  - imagem sem legenda: "Imagem retirada do Pinterest".
- Crédito em prancha ("Imagens retiradas do Pinterest") continua como está no original (Anotacao em Alegreya).

## 9. Espaçamentos e respiros

- Título de prancha: base da caixa em y ≈ 62–68; a imagem começa 8–12 mm abaixo (73,5 é o padrão).
- Título de tabela: base em y ≈ 106–136; a tabela começa 15–25 mm abaixo. As duas ficam centradas na altura.
- Texto corrido: sem espaço entre parágrafos, sem recuo de 1ª linha (os parágrafos se separam só pela quebra).
- Equipe: função → nome 7,1 mm; nome → próxima função 8,4 mm.

## 10. Ajustes da cliente (04/12, valem para todos os cadernos)

1. **Legendas** sobre a imagem, com a mesma regra no livro inteiro (seção 8).
2. **Texto corrido** em 14/16,33. Se não couber, continua em página do mesmo modelo, inserindo páginas em pares.
3. **Tabelas**: texto com no mínimo 8 pt. Se não chegar a 8 pt em pé, a página inteira (título + tabela)
   gira 90° anti-horário: lê-se virando o livro no sentido horário.
4. **Signo Plástico**: todas as imagens, inteiras, cada uma com legenda.
5. **Não alterar, resumir nem remover textos e dados.**

## 11. O que nunca fazer

- Inventar estilo, cor, fonte, textura ou modelo de página; "melhorar" o design.
- Alterar, resumir, corrigir por conta própria ou remover texto. Erros de digitação só se corrigem com
  pedido explícito; ficam na lista de correções do plano.
- Recortar imagem de Signo Plástico, ou qualquer imagem que a cliente pediu inteira.
- Pôr legenda fora da imagem, ou com outro corpo, recuo ou fonte.
- Usar o mesmo fundo, no mesmo sentido, em duas páginas vizinhas.
- Inserir número ímpar de páginas no meio do caderno (troca o lado das seguintes).
- Pôr texto fora da mancha. A caixa da p.144 vai até 302,7 mm, mas o texto não pode passar de 274,2.
- Usar Mundo-Texto, ud6 ou Direcional em elemento que imprime; usar Fundo-Claro ou Mundo-Cor como fundo de página.
- Texto corrido em itálico.
- Salvar imagens originais no GitHub (regra de 04/12: elas ficam no Drive e na pasta Links local).
- Rodar cadernos em paralelo, ou passar de etapa sem o "aprovado" escrito.

## 12. Correções da Rayana (vão sendo acrescentadas)

| Data | Correção | Onde vale |
|---|---|---|
| 04/12 | Os 4 ajustes da seção 10 valem como regra | livro inteiro |
| 04/12 | Páginas novas sempre em pares | livro inteiro |
| 04/12 | Legenda no modelo dela (pp. 149/153/157): texto direto sobre a imagem, sem etiqueta | livro inteiro |
| 04/12 | Texto corrido **sem itálico** (Alegreya Regular); só as legendas em itálico | livro inteiro |
| 04/12 | **Sem cor de fundo** (Fundo-Claro e Mundo-Cor fora); o padrão é o último livro (texturas) | livro inteiro |
| 04/12 | Página Equipe **sem fundo**: a Rayana cria e coloca a imagem | Equipe de cada caderno e Equipe Técnica |
| 04/12 | A lista "EQUIPE" do documento da Direção é a **Equipe Técnica** do livro (abertura) | abertura do livro |
| 04/12 | Seções seguem a lógica do Todos os Sons: modelos S1 Seção e S2 Seção curta **aprovados** | todos os cadernos |
| 04/12 | Gladly Mailed ativa no InDesign | — |
| 04/12 | Caderno de Arte também passa o texto corrido para **Regular** (livro uniforme) | Arte (pp. 144–146, 189–190…) |
| 04/12 | Equipe (função/nome) e Subtitulo **continuam em itálico** | livro inteiro |
| 04/12 | Roteiros entram no livro **como imagem** (página do PDF/scan inteira, sem recorte do conteúdo) | todos os cadernos |
| 04/12 | Divergência de nomes entre docs: vale o **doc do caderno** (1ª opção do inventário: doc da Direção) | livro inteiro |
| 04/12 | Formandos saem **com os números** (como no TdS) | pré-textuais |
| 04/12 | Pode baixar do Drive o que for necessário (fora do git) | — |
| 04/12 | Capa de caderno cujo título não cabe a 129 pt: **reduzir o corpo** só nessa capa (Direção: 108/75, override local sobre Titulo-Capa) | capas de caderno |
| 04/12 | "Melhore a diagramação, use o Todos os Sons como referência": **mood board em grade** (TdS pp. 159–160), com a geometria do Life Style (2 colunas de 83 mm, calha 4,1, 3,4 mm entre imagens, imagens inteiras). 1ª página: título + colagem na mancha + grade; as demais imagens se dividem por igual entre as páginas seguintes, com o bloco centrado na altura | mood boards de todos os cadernos |
| 04/12 | **Substitui a grade acima**: todo moodboard sai **como os de Arte (pp. 206–207): colagem**, imagens sobrepostas e **sem fundo branco** (sem prints de slide/colagem com fundo branco); papel + fita com "Moodboard" (Titulo-Caixa) na página E como a 206; **todo texto do moodboard em fonte manuscrita** (Anotacao, Gladly Mailed; rótulos 29,2 pt como "Tênis / desgastado") | moodboards de todos os cadernos |
| 04/12 | **Planilhas como as originais, sem mudar nada** (todas as colunas e linhas); **8 pt é o mínimo**: se nem deitada chega a 8 pt, sai em 8 pt e continua em blocos de colunas (cortes entre colunas), como impressão de planilha larga | todas as tabelas |
| 04/12 | Material que falta (capa, crédito etc.): **deixar o espaço** com a nota Direcional (camada que não imprime); a Rayana completa depois | livro inteiro |
| 04/12 | **Desdobramento do Arte** (estudo do IDML aprovado): cada página nova recebe a **mestre + fundos de uma página dela do mesmo lado (E/D), na sequência dela** — A-Claro (papel.jpg) na maioria, B-Mundo (concreto) em parte, fundos sobrepostos com as rotações dela, pilhas de dois fundos e páginas só com a mestre, como ela fez; nunca igual à vizinha. Capa/crédito/moodboard: C-Livre. Tabelas: A-Claro sem fundo extra (como 171/175/178…). Código: `indesign/aprovado/desdobra.py` | todos os cadernos |
| 04/12 | **Papel + fita (Papel 3 + fita.png) sob as imagens**, "para não deixar a imagem direto no fundo" (Rayana). Receitas = páginas dela (173, 191, 200, 213, 205, 186, 202, 179, 211; fita no canto de baixo, centro de baixo, canto de cima ou sem fita), em rodízio; o papel envolve o conteúdo (margens ~11–15 mm) e a fita vai presa no mesmo ponto do papel, sem mudar de tamanho. **Texto corrido nunca vai sobre papel** | imagens/pranchas de todos os cadernos |
| 04/12 | **Título na fita ciano** (papel_fita_ciano, pp. 167/168 dela: elemento e quadro dela, Titulo-Fino-50 65 pt) quando o título cabe na tira (≤ 72 mm) e para quebrar a repetição (S2 alternados) | títulos curtos |
| 04/12 | **Texto no modelo Todos os Sons (Direção, pp. 39–47)**: a cada duas páginas de texto a coluna estreita no pé (zona de 78 mm no lado externo, a partir de y 150) e abre **espaço para elemento artístico**; na última página, o espaço livre (≥ 70 mm) vira área de elemento (TdS p. 43). Áreas marcadas na camada Direcionais: **a Rayana coloca a arte**. Sem linha viúva: a última página tem ≥ 6 linhas. Perfil: cada personagem abre página | textos corridos de todos os cadernos |
| 04/12 | Latinha **só no Arte** | outros cadernos |
| 04/12 | Página de **texto corrido não recebe fundo de pincelada de canto** (Fundo - destaque, Fundo 1): eles cobririam o texto (p.57); ficam para as pranchas de imagem | textos de todos os cadernos |
| 04/12 | "Faça isso em todos e está aprovado": desdobramento aplicado em Direção, Assistência, Fotografia, Produção, Som e Montagem; livro montado (prévia única, 236 pp.) | livro inteiro |

# Etapa 1 — Padrão do IDML da Rayana (pp. 142–159, 9 spreads)

Fonte: `patterns/layouts_rayana_v2/Melchior_Caderno_de_Arte.idml` (InDesign DOM 22.0). O PDF de 20 MB não foi baixado; leitura feita só do IDML.

## Documento e grid
- A4 210 × 297 mm, páginas espelhadas (par = esquerda), sangria 5 mm em todos os lados.
- Margens (iguais nos 3 mestres): superior 21,1 · inferior 22,8 · **interna 24,9 · externa 15,0** mm. 1 coluna, sem grid de colunas.
- Grade de linha de base 12 pt a partir de 36 pt, **desligada** (o texto não está preso a ela).
- Camadas: **Fundo** (texturas, só dela) · **Conteúdo** · **Direcionais** (marcações [IMAGEM]).

## Páginas-mestre
| Mestre | Conteúdo |
|---|---|
| A-Claro | retângulo Fundo-Claro + folio |
| B-Mundo | retângulo Mundo-Cor + folio |
| C-Livre | só folio (capa, moodboard) |

## Cores (amostras)
Black (CMYK 0/0/0/100) · Paper · Fundo-Claro RGB 236/234/230 · Mundo-Cor RGB 78/88/54 · Mundo-Texto RGB 13/71/107 · Direcional RGB 230/0/126 (só marcações, não imprime).
⚠️ Fundo-Claro, Mundo-Cor e Mundo-Texto estão em **RGB**; a gráfica pede CMYK FOGRA39. O InDesign converte na exportação PDF/X-4. Não alterei; só aviso.

## Estilos de parágrafo (todos em preto)
| Estilo | Fonte | Corpo/entrelinha | Uso |
|---|---|---|---|
| Titulo-Capa | Gladly Mailed | 113/82 central (local 129) | capa do caderno |
| Titulo-Capa-Credito | Gladly Mailed | 25/28 à direita | crédito da capa |
| Titulo-Divisao | Gladly Mailed | 94/65 central | divisões |
| Titulo-Caixa | Gladly Mailed | 60/60 (local 85–86) | nome do personagem, "Moodboard" |
| Titulo-Fino | Gladly Mailed | 55/55 (local 61) | "Life Style" |
| Titulo-Fino-50 | Gladly Mailed | 50/50 (local 65 e 78) | "Body Language", "Signo Plástico" |
| Titulo-Caixa-40 · Titulo-Caixa-Cor · Titulo-Fino-Sobre · Titulo-Abertura | Gladly Mailed | 40 · 60 · 30 · 60 | definidos, **sem uso** |
| Subtitulo | Work Sans | 20/24 | "biotipo" |
| Texto | Alegreya Italic | 12/14 justificado | texto corrido |
| Texto-Branco | Alegreya Regular | 12/14 | sem uso |
| Anotacao / Anotacao-Branca | Gladly Mailed | 20/22 | notas manuscritas |
| Legenda / Legenda-Branca | Alegreya Italic | 9/10,8 | créditos "(1) … (2) …" |
| Equipe-Funcao / Equipe-Nome | Work Sans | 20/24 · 12/20 central | definidos, sem página ainda |
| Folio | Work Sans | 14/14 | número de página (mestres) |
| Direcional | Work Sans | 10/12 magenta | marcação de espaço reservado |
Observação: os títulos têm **corpo alterado localmente** (ex.: Titulo-Caixa 85 em vez de 60). Vou repetir exatamente o corpo local de cada modelo, sem criar estilo novo.

## Tipos de página (modelos)
| # | Modelo | Exemplo | Elementos |
|---|---|---|---|
| M1 | Capa do caderno | 142–143 | imagem sangrando no spread + Titulo-Capa + crédito |
| M2 | Divisão com texto | 144 | Titulo-Divisao [25,6–174,1 × 106,5–168,5] + Texto [36,6–163,1 × 182,7–…] |
| M3 | Texto corrido + imagem no pé | 145 | Texto em toda a mancha + imagem sangrando embaixo |
| M4 | Texto + imagem de referência + legenda | 146 | Texto + quadro de imagem + Legenda |
| M5 | Moodboard | 147 | imagem grande + papel com fita + Titulo-Caixa |
| M6 | Divisão só título | 148 | Titulo-Divisao centralizado |
| M7 | Personagem/biotipo | 149, 153, 157 | Titulo-Caixa + Subtitulo + 3 imagens empilhadas (126 mm) + Legenda + Anotacao na lateral |
| M8 | Life Style | 150, 154, 158 | Titulo-Fino + Anotacao + 4 imagens em 2 colunas (83 mm) + Legenda |
| M9 | Body Language | 151, 155, 159 | Titulo-Fino-50 no topo + 2 imagens (136 mm) + Legenda + Anotacao |
| M10 | Signo Plástico | 152, 156 | Titulo-Fino-50 + 2 imagens (136 mm) + Anotacao |

## Regras de texto e imagem observadas
- Legendas numeradas "(1) … (2) …" em um único bloco sob as imagens; anotações em Gladly Mailed, sem pontuação final.
- Imagens: retângulos com enquadramento (cortadas para preencher), sem fio nem sombra; espaço de ~3,5 mm entre imagens empilhadas.
- Fundos/texturas ficam na camada Fundo → **com a Rayana** (combinado em 03/12).
- As 3 repetições de M7 e M9 variam 2–8 mm de posição entre si; vou usar a **primeira ocorrência** como medida oficial.

## Conteúdos sem modelo correspondente (regra 6, proposta na Etapa 2)
Pranchas horizontais 16:9 (ref., planta, props, dressing, cartela, desenhos de figurino, acessórios, maquiagem, kit) · desenho de produção em par de páginas · tabelas (ambientes, memoriais, mapa, orçamento) · equipe · ficha catalográfica.

## Onde a prévia difere do InDesign
Sem Gladly Mailed e Work Sans aqui, a prévia usa outra fonte: quebras e alturas de título podem mudar. Fundos/mestres não aparecem na prévia.

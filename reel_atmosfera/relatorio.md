# Relatório — Reel de atmosfera (Só Luiz Gastronomia)

## Material e como interpretei
| Origem no Drive | Arquivo | Interpretação |
|---|---|---|
| pasta de vídeos | 8 × `MVI_9471, 9478, 9479, 9488, 9489, 9490, 9550, 9551` (1920×1080, 23,976 fps) | **clipes/**: 6 horizontais e 2 gravados em pé (9550 e 9551, girados 90° anti-horário; conferido) |
| pasta "Trilha sonora e Referência" | `Corinthian Leather (Instrumental).mp4` (só áudio, 3:33) | **musica/**. No XML vai como `Corinthian_Leather_Instrumental.mp4`, porque o Premiere recusa "&"/parênteses. |
| — | — | **referencia/**: **não veio vídeo de referência** |
| — | — | **direcional/**: veio no texto · **locucao/**: não há |

- **Download:** baixei tudo direto do Drive e os originais ficaram somente leitura.
- **Áudio:** o áudio de câmera não tem fala, então não entra.

## Passo 1 — Direcional
| Cena | Direção de imagem | Direção de edição | Duração | Áudio |
|---|---|---|---|---|
| 1 | detalhe de marca: **selo "A" e close do logo** (confirmado: "os dois") | cortes secos de 1 compasso | 3,3 s | música (trecho mais contido) |
| 2 | restaurante por fora e o logo (beiral → letreiro "Só Luiz" aceso) | 1 plano de 6 batidas | 2,5 s | música |
| 3 | luminárias e arquitetura | entra com fusão, junto da subida da música | 3,3 s | música sobe |
| 4 | revelar o salão (através da moldura do bar) | fusão de entrada, plano longo (6 batidas) | 2,5 s | música |
| 5 | atendimento (garçom na mesa) | corte seco | 1,7 s | música |
| 6 | pessoas ocupando o espaço | plano de 6 batidas e fade | 2,5 s | fade-out |

**Duração total:** 15.8 s, dentro dos 12–18 s pedidos.

**Formato:** você disse que **o Reel é horizontal** e escolheu 720×1280/30 fps; usei **1280×720 a 30 fps** (a mesma resolução, deitada).
- Os 6 clipes horizontais entram inteiros.
- Os 2 gravados em pé (9550, 9551) entram girados e recortados numa faixa 16:9 na altura do assunto: 52% da altura no 9551 e 55% no 9550.

## Passo 2 — Referência
Não houve. O ritmo seguiu o direcional ("atmosfera") e a música: cortes a cada 1 compasso (4 batidas, 1,67 s) e respiros de 6 batidas (2,5 s) na fachada, no salão e no final. Há duas fusões curtas (10 quadros) nas viradas para dentro do restaurante.

## Passo 3 — Música (`dados/mapa_batidas_musica.json`)
- **Andamento:** 144 BPM (batida a cada 0,417 s; compasso de 1,67 s).
- **Seções:** alto 0:02–0:46 · **baixo 0:45,9–0:52,6** · subida 0:52,6–1:17 · clímax 1:17,6–1:22,6.
- **Trecho usado:** 0:46,765 → 1:02,57. Abre no trecho mais contido (detalhes de marca e fachada), e a **subida de 0:52,59 cai exatamente na entrada das luminárias** (5,83 s da edição), quando o vídeo entra no restaurante.
- **Cortes:** todos caem numa batida (erro máximo de 16 ms).

## Passo 4 — Escolha dos trechos
Dentro da janela de cada plano, o script escolhe o trecho mais nítido, estável e bem exposto (`scripts/montar_plano.py`).
- **9551:** usado em dois momentos diferentes (salão com cliente à mesa, 13,4 s; garçom atendendo, 23,1 s). É o único plano de salão e de atendimento.
- **9490:** o trecho foi escolhido para terminar no letreiro aceso ("o logo").

## Cena → clipe escolhido
| # | Cena | Timeline | Dur. | Batidas | Arquivo original | Entrada → saída no original | Enquadramento | Transição | Motivo |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 detalhe de marca | 00:00:00:00 | 1.67s | 4 | MVI_9479.MP4 | 0.10s → 1.77s (00:00:02 → 00:01:18) | horizontal, inteiro | corte | selo 'A' pendurado, luzes do salão desfocadas ao fundo |
| 2 | 1 detalhe de marca | 00:00:01:20 | 1.67s | 4 | MVI_9471.MP4 | 0.10s → 1.77s (00:00:02 → 00:01:18) | horizontal, inteiro | corte | logo 'Só Luiz Gastronomia' com a bicicleta, gravado no vidro |
| 3 | 2 restaurante por fora + logo | 00:00:03:10 | 2.50s | 6 | MVI_9490.MP4 | 1.15s → 3.65s (00:01:04 → 00:03:16) | horizontal, inteiro | corte | beiral e árvores por fora, terminando no letreiro 'Só Luiz' aceso |
| 4 | 3 luminárias e arquitetura | 00:00:05:25 | 1.67s | 4 | MVI_9488.MP4 | 0.17s → 1.84s (00:00:04 → 00:01:20) | horizontal, inteiro | dissolve | luminária de palha no teto de bambu (entra com a subida da música) |
| 5 | 3 luminárias e arquitetura | 00:00:07:15 | 1.63s | 4 | MVI_9489.MP4 | 0.10s → 1.73s (00:00:02 → 00:01:18) | horizontal, inteiro | corte | parede com arandela e a janela da cozinha |
| 6 | 4 revelar o salão | 00:00:09:04 | 2.53s | 6 | MVI_9551.MP4 | 13.38s → 15.91s (00:13:09 → 00:15:21) | gravado em pé, girado; faixa 16:9 em 52% da altura | dissolve | salão revelado através da moldura do bar, cliente à mesa |
| 7 | 5 atendimento | 00:00:11:20 | 1.67s | 4 | MVI_9551.MP4 | 23.12s → 24.79s (00:23:02 → 00:24:18) | gravado em pé, girado; faixa 16:9 em 52% da altura | corte | garçom atendendo a mesa |
| 8 | 6 pessoas ocupando o espaço | 00:00:13:10 | 2.47s | 6 | MVI_9550.MP4 | 0.23s → 2.69s (00:00:05 → 00:02:17) | gravado em pé, girado; faixa 16:9 em 55% da altura | corte + fade | duas clientes conversando à mesa; fecha com fade |

(Entrada/saída em segundos do original; entre parênteses, mm:ss:qq a 23,976 fps.)

## Descartados
- **MVI_9478:** o 9479 mostra o mesmo selo "A", com enquadramento mais estável e mais tempo útil.
- **Trechos de 9551 com o cliente no balcão (~9 s):** ficaram de fora para não alongar o salão, mas são uma alternativa para "pessoas no espaço".
- **Começo do 9490 (beiral sem letreiro):** o plano foi escolhido para terminar no letreiro.

## Premissas
1. Formato horizontal 1280×720@30, porque não houve referência e você disse que o Reel é horizontal.
2. Duração de 15,8 s, dentro dos 12–18 s.
3. Duas fusões curtas, nas passagens exterior→interior e arquitetura→salão.
4. Sem texto e sem velocidade (o direcional não pede). Fade no fim.

## Validação do XML
- **Checagem estrutural** (`scripts/validar_xml.py`): XML bem formado (xmllint), 1280×720@30, V1 contígua com 8 clipes, in/out dentro de cada mídia, folga de mídia para as 2 fusões, originais existem pelo nome, música cobre tudo e nenhum nome com & ou parênteses.
- **Leitura independente** (OpenTimelineIO): OK.
- **Já incorporado do projeto do mosaico:** posição (Center) em fração do original e nome da música seguro.
- **Não testei no Premiere.** O ponto a conferir é a rotação/posição dos 3 planos em pé (ver checklist).

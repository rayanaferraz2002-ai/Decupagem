# Relatório — Reel sensorial Boteco Adonias

## Material e como interpretei
| Local no Drive | Arquivo | Interpretação |
|---|---|---|
| raiz | `MVI_1547, 1549, 1550, 1552, 1554, 1555, 1558, 1562, 1565, 1566` + `Cópia de MVI_1412.MP4` (1920×1080, 23,976 fps) | **clipes/**: salão, garçons, comida, clientes. O **MVI_1565 é um take de DJ**, mesmo estando na raiz, e o tratei como DJ. |
| `dj/` | `MVI_1541, 1543, 1544, 1545, 1546` | **DJ**. O pedido citava "MVI_1541 a MVI_1546", mas **não existe MVI_1542**: são 5 arquivos. |
| raiz | `LOGO 1.png` (515×307, fundo transparente, logo **creme/clara**) | logo "Boteco Adonias" |
| raiz | `Wiloso Y Leslita.mp4` (só áudio AAC, **194 s**, ou seja, mais de 30 s) | **música**: extraí o áudio com ffmpeg, sem recompressão, para `Wiloso_Y_Leslita_audio.m4a` |
| raiz | `.DS_Store` | ignorado (arquivo de sistema) |
| — | `referencia/` | **não existe**; usei o link do Pinterest do pedido (ver Passo 2) |

**Orientação:** todos foram gravados em pé e estão salvos deitados. Conferi um a um: 1550, 1552, 1555, 1558 e 1566 giram 90° no sentido horário; os outros, no anti-horário.

**Nomes:** para o XML, usei nomes seguros: `Copia_de_MVI_1412.MP4` e `LOGO_1.png`. O Premiere já recusou importar XML com "&"/parênteses (projeto do mosaico). Os originais não foram alterados; criei links com esses nomes.

## Passo 1 — Direcional
| # | Direção de imagem | Edição | Duração | Áudio |
|---|---|---|---|---|
| 1 | moça com o cardápio (abre) | corte na batida | 5 batidas (2,9 s) | música |
| 2 | DJ: no máx. 2–3 takes | 2 takes | 3 + 3 b | música |
| 3 | pessoal conversando | 3 takes | 3 + 3 + 3 b | música |
| 4 | garçons entregando os pedidos | 2 takes | 3 + 3 b | música |
| 5 | comidas no prato, pessoal comendo e petiscando | 2 takes | 3 + 3 b | música |
| 6 | o cara tomando uma cerveja | 1 take | 4 b | música |
| 7 | resto dos takes do DJ | 4 takes; entra no **clímax** da música | 3 + 2 + 3 + 4 b | música (clímax) |
| 8 | último take escurece para preto e a **LOGO** aparece centralizada nos **últimos 3 s**, com fade in | V2, 27–30 s | 3 s | música com fade-out |

**Formato:** Reel vertical **1080×1920, 30 fps, 30,0 s**. Sem texto na tela; você aplica no Premiere.

**Futebol:** o material não tem TV com jogo nem torcida. A única referência é um cliente com **camisa listrada vermelho e preto** no salão (MVI_1547), e ela entrou na etapa 3. Não inventei nada além disso.

**Logo:** é clara (luminância média 236/255) com fundo transparente. Aparece bem sobre o preto, então **não foi preciso fundo claro**.

## Passo 2 — Referência
O link `https://pin.it/qmtzq4cfv` **não abriu**: o domínio `pin.it` não resolve nesta sessão (rede restrita). Por isso não analisei duração, ritmo nem transições da referência. Como o direcional já define ordem, formato, duração e final, o ritmo seguiu a música: cortes a cada 3 batidas (~1,7 s), planos de 4–5 batidas na abertura, no cara da cerveja e no último DJ.

## Passo 3 — Música (`dados/mapa_batidas_musica.json`)
- **Andamento:** 106,5 BPM (batida a cada 0,563 s; o librosa estimou 107,7 no global).
- **Seções:** baixo 0:01–0:17 · alto 0:17–0:30 · baixo 0:30–0:44 · subida 0:44–1:07 · **clímax 1:06,6–1:15,8** · …
- **Trecho usado:** 0:46,16 → 1:16,16 (30 s). O **clímax (1:06,57) cai na volta do DJ** (etapa 7, 20,4 s da edição).
- **Cortes:** todos caem na batida (erro máximo de 16 ms).
- **Fim do último take:** fica em 27,0 s, 0,19 s antes da batida, para a logo durar exatamente 3 s (é um fade, não um corte).

## Passo 4 — Escolha dos trechos
- **Janelas:** escolhi a janela de cada plano olhando quadros com tempo exato. Dentro dela, o script pega o trecho mais nítido, estável e bem exposto.
- **Cara da cerveja (MVI_1554):** antecipei a janela para 9,2–11,8 s, porque depois disso um rapaz de branco entra na frente.
- **MVI_1555:** usado em dois momentos distintos: garçom pondo o prato (0,6 s) e clientes comendo (6,9 s).

## Cena → clipe escolhido
| # | Etapa do direcional | Timeline | Dur. | Batidas | Arquivo original | Entrada → saída no original | Rotação | Motivo |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 moça com o cardápio | 00:00:00:00 | 2.87s | 5 | MVI_1552.MP4 | 5.17s → 8.04s (00:05:04 → 00:08:01) | 90° horário | abre com a cliente lendo o cardápio |
| 2 | 2 DJ (1ª parte) | 00:00:02:26 | 1.67s | 3 | MVI_1543.MP4 | 0.95s → 2.62s (00:00:23 → 00:02:15) | 90° anti-horário | DJ de fone, sorrindo atrás das pick-ups |
| 3 | 2 DJ (1ª parte) | 00:00:04:16 | 1.70s | 3 | MVI_1544.MP4 | 4.33s → 6.03s (00:04:08 → 00:06:00) | 90° anti-horário | mão no vinil (close) |
| 4 | 3 pessoal conversando | 00:00:06:07 | 1.70s | 3 | MVI_1547.MP4 | 4.67s → 6.38s (00:04:16 → 00:06:09) | 90° anti-horário | salão cheio; cliente com camisa listrada vermelho e preto (única referência de futebol no material) |
| 5 | 3 pessoal conversando | 00:00:07:28 | 1.70s | 3 | MVI_1566.MP4 | 6.12s → 7.83s (00:06:03 → 00:07:20) | 90° horário | mesa comprida cheia, conversa |
| 6 | 3 pessoal conversando | 00:00:09:19 | 1.67s | 3 | MVI_1562.MP4 | 8.12s → 9.79s (00:08:03 → 00:09:19) | 90° anti-horário | clientes conversando à mesa |
| 7 | 4 garçons entregando | 00:00:11:09 | 1.90s | 3 | MVI_1555.MP4 | 0.62s → 2.52s (00:00:15 → 00:02:13) | 90° horário | garçom colocando o prato na mesa |
| 8 | 4 garçons entregando | 00:00:13:06 | 1.70s | 3 | Cópia de MVI_1412.MP4 | 6.60s → 8.30s (00:06:14 → 00:08:07) | 90° anti-horário | garçom atendendo a mesa |
| 9 | 5 comida e petisco | 00:00:14:27 | 1.67s | 3 | MVI_1558.MP4 | 0.00s → 1.67s (00:00:00 → 00:01:16) | 90° horário | mãos pegando os petiscos no prato |
| 10 | 5 comida e petisco | 00:00:16:17 | 1.57s | 3 | MVI_1555.MP4 | 6.92s → 8.49s (00:06:22 → 00:08:12) | 90° horário | clientes comendo e petiscando |
| 11 | 6 cara tomando cerveja | 00:00:18:04 | 2.27s | 4 | MVI_1554.MP4 | 9.20s → 11.47s (00:09:05 → 00:11:11) | 90° anti-horário | cliente tomando cerveja, rosto visível (antes de o rapaz de branco entrar na frente) |
| 12 | 7 resto do DJ | 00:00:20:12 | 1.70s | 3 | MVI_1546.MP4 | 2.08s → 3.77s (00:02:02 → 00:03:19) | 90° anti-horário | DJ mixando (entra com o clímax da música) |
| 13 | 7 resto do DJ | 00:00:22:03 | 1.13s | 2 | MVI_1541.MP4 | 5.12s → 6.26s (00:05:03 → 00:06:06) | 90° anti-horário | DJ na cabine |
| 14 | 7 resto do DJ | 00:00:23:07 | 1.70s | 3 | MVI_1545.MP4 | 2.45s → 4.15s (00:02:11 → 00:04:04) | 90° anti-horário | toca-discos e mãos (vista de cima) |
| 15 | 7 resto do DJ + fim | 00:00:24:28 | 2.07s | 4 | MVI_1565.MP4 | 4.83s → 6.89s (00:04:20 → 00:06:21) | 90° anti-horário | mãos do DJ no vinil; último take, escurece para preto (fade para preto) |
| — | 8 logo | 00:00:27:00 | 3.00s | — | LOGO 1.png | imagem | — | logo centralizada sobre o preto, fade in de 0.8 s |

(Entrada/saída em segundos do original; entre parênteses, mm:ss:qq a 23,976 fps.)

## Descartados (motivo)
- **MVI_1549 e MVI_1550 (salão cheio, vista ampla):** são parecidos com o MVI_1547, que foi escolhido por ter a camisa listrada. São alternativas para "pessoal conversando".
- **Começo do Cópia de MVI_1412 (0–3 s), letreiro "Boteco Adonias" iluminado na parede:** não está na ordem do direcional, mas é uma ótima alternativa se quiser mostrar a marca antes do final.
- **Os outros trechos de 1552, 1554 e 1562:** foram cortados para caber em 27 s.

## Premissas
1. **DJ:** 2 takes na etapa 2 (o direcional pede no máximo 2 ou 3) e os 4 restantes na etapa 7, incluindo o MVI_1565 da raiz.
2. **Áudio:** só música (−4 dB). O áudio de câmera não entra.
3. **Logo:** Scale 100% (tamanho original, 515 px de largura, ~48% da tela), sem reescalar para não perder nitidez.
4. **Último take:** escurece em 0,6 s; a logo entra em 0,8 s.

## Validação do XML
- **Checagem estrutural** (`scripts/validar_xml.py`): XML bem formado (xmllint), 1080×1920@30, V1 contígua de 0 a 27 s com 15 takes, logo na V2 de 27 a 30 s, música cobrindo os 30 s, in/out dentro de cada mídia, arquivos existem pelo nome e nenhum nome com & ou parênteses.
- **Leitura independente** (OpenTimelineIO): 16 clipes de vídeo, 1 de áudio, 900 quadros.
- **Não testei no Premiere.** Os pontos a conferir são o sinal da rotação e a importação da imagem PNG com o fade (ver checklist).

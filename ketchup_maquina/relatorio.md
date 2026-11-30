# Relatório — Ketchup T.T.: máquina e lanche

## Material e como interpretei
| Origem no Drive | Arquivo | Interpretação |
|---|---|---|
| pasta de vídeos | 11 arquivos, sendo **8 clipes únicos** (`MVI_0327, 0614, 0671, 0702, 0703, 0722, 0723, 0725`; 1920×1080, 23,976 fps) | **clipes/**. 0722, 0723 e 0327 vieram duplicados; confirmei por MD5 que as cópias são idênticas e usei uma de cada. Também são os mesmos arquivos do projeto do evento 19/11. |
| pasta de trilha | `Grateful (Instrumental).mp4` (só áudio, 3:28) | **musica/** |
| — | — | **referencia/**: **não veio**. Formato e duração foram definidos com você. |
| — | — | **direcional/**: veio no texto do pedido |
| — | — | **locucao/**: não há |

- **Download:** baixei tudo direto do Drive e os originais ficaram somente leitura.
- **Orientação:** os clipes foram gravados em pé e salvos deitados. 0327, 0703, 0722 e 0723 giram 90° no sentido horário; 0614, 0671, 0702 e 0725 no anti-horário. Conferi pela posição do frasco despejando e dos rostos.
- **Áudio dos clipes:** só tem ruído do salão. Transcrevi para conferir, e o Whisper só "inventou" textos ("Música", "Inscreva-se no canal!"). Por isso a edição usa só a música.

## Passo 1 — Direcional
| Cena | Direção de imagem | Direção de edição | Duração | Áudio |
|---|---|---|---|---|
| 1 | ketchup em cima da mesa | cena **rápida** | 2 batidas (1,33 s) | música (trecho calmo) |
| 2 | frasco sendo aberto | **zoom-in** (100→120%, linear) | 5 batidas (3,47 s), termina no drop | música |
| 3 | ketchup sendo colocado no lanche **intercalado** com pessoas pegando o frasco na máquina | cortes secos a cada 2 batidas (1,33 s), alternando lanche/máquina | 18 batidas (12,07 s) | música (drop) |
| 4 | expressões, olhares para a câmera, aprovação, risadas e reações espontâneas | planos mais longos para as reações | 11 batidas (7,5 s), fade no fim | música + fade-out |

**Confirmado por você:** 1080×1920 a 30 fps e ~25 s (ficou com 24.367 s).

**Ambiguidade registrada:** nenhum clipe mostra alguém **tirando** o frasco da máquina pela saída. O que existe são a garra levando o frasco, clientes jogando e apertando o botão, e uma cliente reagindo/gesticulando na máquina. Usei esses momentos como "pessoas pegando o frasco na máquina".

## Passo 2 — Referência
Não houve vídeo de referência. O estilo seguiu o direcional e o ritmo da música: cortes secos na batida, 2 batidas por plano na sequência intercalada e planos mais longos nas reações.

## Passo 3 — Música (`dados/mapa_batidas_musica.json`)
- **Andamento:** 89 BPM (batida a cada 0,674 s).
- **Seções:** intro baixa até 0:18 · ondas baixo/alto até 1:12 · **drop em 1:15,0**, alta até 2:49 · final baixo.
- **Trecho usado:** 1:10,19 → 1:34,56.
  - **O drop cai no corte para a sequência intercalada** (4,8 s da edição), logo depois do frasco aberto.
  - O compasso mais forte (1:25,7–1:28,4) cai em 15,5–18,2 s da edição, onde entra a reação/risada da cliente na máquina. É a cena de maior impacto, seguida da mordida aprovando.
- **Cortes:** todos caem numa batida (erro máximo de 16 ms, meio quadro).

## Passo 4 — Escolha dos trechos
- **Janelas:** escolhi a janela de cada plano olhando os quadros (com tempo exato).
- **Trecho dentro da janela:** o script pega o mais nítido, com menos tremor e boa exposição (`scripts/montar_plano.py`).
- **Momentos-chave:**
  - **0723, 13,9–17,3 s:** a cliente comemora e ri olhando para a câmera.
  - **0725, 6,8–10,9 s:** a mordida no lanche com ketchup (aprovação).
  - **0722, 0,1–1,4 s:** a garra levando um frasco.
- **Repetições (falta material diferente):**
  - 0614: dois momentos diferentes do despejo (planos 3 e 11).
  - 0722 e 0723: só há 2 clipes de máquina, então cada um aparece em momentos diferentes (garra, cliente jogando, reação).

## Cena → clipe escolhido
| # | Cena | Timeline | Dur. | Arquivo original | Entrada → saída no original | Rotação | Zoom | Áudio da câmera | Conteúdo | Motivo |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 00:00:00:00 | 1.33s | MVI_0327.MP4 | 2.55s → 3.88s (00:02:13 → 00:03:21) | 90° horário | — | mudo |  | direcional: cena rápida do ketchup em cima da mesa |
| 2 | 2 | 00:00:01:10 | 3.47s | MVI_0702.MP4 | 0.05s → 3.52s (00:00:01 → 00:03:12) | 90° anti-horário | 100→120% | mudo |  | direcional: frasco sendo aberto, com zoom-in; termina no drop da música |
| 3 | 3 | 00:00:04:24 | 1.27s | MVI_0614.MP4 | 2.88s → 4.14s (00:02:21 → 00:04:03) | 90° anti-horário | — | mudo |  | ketchup no lanche (entra no drop) |
| 4 | 3 | 00:00:06:02 | 1.33s | MVI_0722.MP4 | 0.10s → 1.43s (00:00:02 → 00:01:10) | 90° horário | — | mudo |  | máquina: garra levando um frasco |
| 5 | 3 | 00:00:07:12 | 1.37s | MVI_0671.MP4 | 4.80s → 6.17s (00:04:19 → 00:06:04) | 90° anti-horário | — | mudo |  | ketchup no lanche |
| 6 | 3 | 00:00:08:23 | 1.37s | MVI_0723.MP4 | 0.00s → 1.37s (00:00:00 → 00:01:09) | 90° horário | — | mudo |  | máquina: cliente jogando, apertando o botão |
| 7 | 3 | 00:00:10:04 | 1.33s | MVI_0703.MP4 | 5.75s → 7.08s (00:05:18 → 00:07:02) | 90° horário | — | mudo |  | ketchup no lanche |
| 8 | 3 | 00:00:11:14 | 1.37s | MVI_0723.MP4 | 7.88s → 9.24s (00:07:21 → 00:09:06) | 90° horário | — | mudo |  | máquina: garra descendo sobre os frascos |
| 9 | 3 | 00:00:12:25 | 1.33s | MVI_0725.MP4 | 2.58s → 3.91s (00:02:14 → 00:03:22) | 90° anti-horário | — | mudo |  | ketchup no lanche |
| 10 | 3 | 00:00:14:05 | 1.33s | MVI_0722.MP4 | 3.98s → 5.31s (00:03:23 → 00:05:07) | 90° horário | — | mudo |  | máquina: cliente reagindo, gesticulando |
| 11 | 3 | 00:00:15:15 | 1.37s | MVI_0614.MP4 | 5.50s → 6.87s (00:05:12 → 00:06:21) | 90° anti-horário | — | mudo |  | ketchup no lanche (outro momento do 0614: falta material diferente) |
| 12 | 4 | 00:00:16:26 | 3.37s | MVI_0723.MP4 | 13.90s → 17.27s (00:13:21 → 00:17:06) | 90° horário | — | mudo |  | reação espontânea: cliente comemora e ri olhando para a câmera |
| 13 | 4 | 00:00:20:07 | 4.13s | MVI_0725.MP4 | 6.78s → 10.91s (00:06:18 → 00:10:22) | 90° anti-horário | — | mudo |  | aprovação: a mordida no lanche com ketchup, fecha com fade |

(Entrada/saída em segundos do original; entre parênteses, mm:ss:qq a 23,976 fps.)

## Descartados
- **Duplicatas idênticas** do Drive: 2ª cópia de 0722, 0723 e 0327.
- **Trechos não usados:**
  - 0723: 9–13,9 s (garra parada / mão no botão, repetitivo) e o fim (17,3 s+, ela se afasta);
  - 0722: 5,4 s+ (pessoas saindo);
  - 0725: o trecho em que o frasco sai do quadro (5–6,5 s).

## Premissas
1. **Formato:** 1080×1920 a 30 fps, sem reescala (Scale 100%; os originais em pé já são 1080×1920).
2. **Áudio:** só música, a −3 dB, com fade-out de 1,5 s, e fade para preto no fim do vídeo.
3. **Zoom:** apenas no frasco abrindo (pedido do direcional).
4. **Sem texto na tela:** o direcional não pede e não há referência.

## Validação do XML
- **Checagem estrutural** (`scripts/validar_xml.py`): XML bem formado (xmllint), 1080×1920@30, V1 contígua com 13 clipes, in/out dentro de cada mídia, originais existem pelo nome, zoom com 2 keyframes só no plano 2 e música cobrindo a sequência.
- **Leitura independente** (OpenTimelineIO): 13 clipes de vídeo, 1 de áudio (música), 731 quadros @ 30.
- **Não testei no Premiere.** Os pontos sensíveis são o sinal da rotação e o keyframe do zoom (ver checklist).

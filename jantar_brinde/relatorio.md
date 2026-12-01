# Relatório — Jantar e brindes (Terral Gastrobar)

## Material e como interpretei
| Origem no Drive | Arquivo | Interpretação |
|---|---|---|
| pasta única | 15 × `C0839…C2910.MP4` (**3840×2160, 29,97 fps**, câmera Sony) | **clipes/**: todos gravados em pé e salvos deitados (giro 90° horário; conferido) |
| pasta única | `Dog Days (Instrumental) (1).mp4` (só áudio, 2:46) | **musica/**. No XML vai como `Dog_Days_Instrumental_1.mp4`, porque o Premiere recusa parênteses no nome. |
| — | — | **referencia/**: **não veio** · **direcional/**: no texto do pedido · **locucao/**: não há |

- **Download:** baixei tudo direto do Drive e os originais ficaram somente leitura.
- **Proxies:** gerei versões 720p só para medir nitidez e tremor. A prévia e o XML usam os originais 4K.
- **Falas:** transcrevi o áudio de todos os clipes. Só duas falas servem ao direcional e entram na edição: o garçom dizendo **"Bolinho de bacalhau"** (C2835) e a contagem **"3, 2, 1, vai!"** do brinde (C1069). O resto é conversa de bastidor e fica mudo.

## Passo 1 — Direcional
| # | Direção de imagem | Edição | Duração | Áudio |
|---|---|---|---|---|
| 1 | garçom preparando os pratos na mesa | corte seco | 3 batidas | música |
| 2 | taças sendo arrumadas | corte | 3 b | música |
| 3 | mulher olhando o cardápio | corte | 3 b | música |
| 4 | garçom servindo a taça da mulher loira | corte | 3 b | música |
| 5 | mulher loira dando risada | corte | 3 b | música |
| 6 | prato de camarão | corte | 2 b | música |
| 7 | garçom chega perguntando do bolinho de bacalhau | corte | 4 b | **fala real** + música baixa |
| 8 | bolinho: pessoa comendo (o close foi **dispensado por você**) | corte | 2 b | música |
| 9 | família reunida comendo (2 takes) | corte | 2 + 2 b | música |
| 10 | amigos sorrindo | corte | 2 b | música |
| 11 | brindando | plano longo | 7 b | **fala real "3, 2, 1, vai!"** + **clímax da música** |
| 12 | mais takes de brinde e final | corte, fade | 3 + 3 b | música + fade-out |

**Confirmado por você:** 1080×1920 a 29,97 fps, **25 s**, falas reais sim, sem close recortado.

**Ajustes ao material:**
- **"Close no bolinho":** não há close gravado. Você preferiu não criar um por recorte, então a cena do bolinho tem só a pessoa comendo.
- **"Mulher loira":** nos planos 4 e 5 usei a mesma mesa e a cliente de cabelo claro (C0845 e C0851).

## Passo 2 — Referência
Não houve. Ritmo: 1 corte a cada 2–4 batidas (1,2–2,4 s) e um plano longo no brinde principal.

## Passo 3 — Música (`dados/mapa_batidas_musica.json`)
- **Andamento:** 100 BPM (batida a cada 0,6 s).
- **Seções:** subidas até 0:52 · **clímax 0:57,1–1:11,5** · final.
- **Trecho usado:** 0:39,68 → 1:04,91. O **clímax começa exatamente na entrada do brinde** (17,42 s da edição), com o "3, 2, 1, vai!" logo depois.
- **Volume:** a música fica em −6 dB e desce para −20 dB enquanto alguém fala.
- **Cortes:** todos caem numa batida (erro máximo de 16 ms).

## Passo 4 — Escolha dos trechos
- **Trecho dentro da janela:** o script pega o mais nítido, estável e bem exposto (medido nos proxies).
- **Planos de fala:** têm entrada fixa no silêncio antes da 1ª palavra: C2835 em 11,45 s, C1069 em 4,58 s.
- **Conferência:** transcrevi a prévia, e as duas falas saem completas.

## Cena → clipe escolhido
| # | Cena | Timeline | Dur. | Arquivo original | Entrada → saída no original | Rotação | Zoom | Áudio da câmera | Conteúdo | Motivo |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 garçom preparando os pratos | 00:00:00:00 | 1.80s | C2829.MP4 | 4.50s → 6.30s (00:04:12 → 00:06:07) | 90° horário | — | mudo |  | garçom arrumando os pratos na mesa |
| 2 | 2 taças sendo arrumadas | 00:00:01:24 | 1.84s | C2910.MP4 | 9.57s → 11.41s (00:09:14 → 00:11:10) | 90° horário | — | mudo |  | taças alinhadas na mesa recebendo o vinho |
| 3 | 3 mulher olhando o cardápio | 00:00:03:19 | 1.77s | C2831.MP4 | 11.12s → 12.89s (00:11:03 → 00:12:21) | 90° horário | — | mudo |  | cliente lendo o cardápio |
| 4 | 4 garçom servindo a taça da mulher loira | 00:00:05:12 | 1.80s | C0845.MP4 | 12.62s → 14.43s (00:12:15 → 00:14:10) | 90° horário | — | mudo |  | garçom servindo vinho branco na taça (close) |
| 5 | 5 mulher loira dando risada | 00:00:07:06 | 1.80s | C0851.MP4 | 2.62s → 4.43s (00:02:15 → 00:04:10) | 90° horário | — | mudo |  | cliente rindo |
| 6 | 6 prato de camarão | 00:00:09:00 | 1.17s | C0839.MP4 | 1.35s → 2.52s (00:01:08 → 00:02:12) | 90° horário | — | mudo |  | close do prato com camarão |
| 7 | 7 garçom chega: bolinho de bacalhau | 00:00:10:05 | 2.44s | C2835.MP4 | 11.45s → 13.89s (00:11:11 → 00:13:21) | 90° horário | — | +2.5 dB | Bolinho de bacalhau. | garçom chega à mesa e anuncia 'Bolinho de bacalhau' (fala real) |
| 8 | 8 pessoa comendo o bolinho | 00:00:12:18 | 1.20s | C2840.MP4 | 1.68s → 2.88s (00:01:16 → 00:02:21) | 90° horário | — | mudo |  | cliente comendo os bolinhos (sem close: decisão sua) |
| 9 | 9 família reunida comendo | 00:00:13:24 | 1.20s | C0848.MP4 | 4.55s → 5.75s (00:04:13 → 00:05:18) | 90° horário | — | mudo |  | família na mesa redonda |
| 10 | 9 família reunida comendo | 00:00:15:00 | 1.20s | C2838.MP4 | 6.30s → 7.50s (00:06:07 → 00:07:12) | 90° horário | — | mudo |  | família com criança comendo |
| 11 | 10 amigos sorrindo | 00:00:16:06 | 1.20s | C0853.MP4 | 1.07s → 2.28s (00:01:02 → 00:02:07) | 90° horário | — | mudo |  | amigo sorrindo para a câmera |
| 12 | 11 brindando | 00:00:17:13 | 4.20s | C1069.MP4 | 4.58s → 8.78s (00:04:14 → 00:08:19) | 90° horário | — | +8.7 dB | 3, 2, 1, vai! | brinde coletivo com contagem '3, 2, 1, vai!' (fala real), no início do clímax da música |
| 13 | 12 takes de brinde e final | 00:00:21:19 | 1.77s | C1070.MP4 | 2.00s → 3.77s (00:02:00 → 00:03:18) | 90° horário | — | mudo |  | clientes brindando com chopp |
| 14 | 12 takes de brinde e final | 00:00:23:12 | 1.84s | C1070.MP4 | 9.25s → 11.09s (00:09:06 → 00:11:02) | 90° horário | — | mudo |  | equipe e clientes brindando; fecha com fade |

(Entrada/saída em segundos do original; entre parênteses, mm:ss:qq a 23,976 fps, convenção da tabela; os originais são 29,97.)

## Descartados (motivo)
- **C0890:** cliente comendo carne. É uma boa alternativa para "família/comida", mas ficou fora pela duração de 25 s.
- **C2850:** mesa grande e cliente com garrafa. É alternativa para "família reunida" ou "amigos".
- **C1070 em outros momentos (13–17 s, mais brindes):** é alternativa para estender o final.
- **C2835 em outros momentos:** garçom com "Fish & Chips" (2–5 s), "Ceviche" (24,6 s), "Hum, que gostoso!" (30–41 s).

## Premissas
1. **Formato:** 1080×1920 a 29,97 fps, a mesma taxa da câmera (sem conversão). Os originais 4K entram com Scale 50% e Rotation 90.
2. **Falas:** numa trilha própria (A1), com ganho para igualar o volume. A música fica na A2.
3. **Sem texto:** o direcional não pede, então não há .srt.
4. **Transições:** cortes secos e fade no fim.

## Validação do XML
- **Checagem estrutural** (`scripts/validar_xml.py`): XML bem formado (xmllint), 1080×1920, base 30 com NTSC (29,97), V1 contígua com 14 clipes, falas alinhadas aos seus planos, in/out dentro da mídia, originais existem pelo nome e nenhum nome com & ou parênteses.
- **Leitura independente** (OpenTimelineIO): 14 clipes de vídeo, 3 de áudio.
- **Não testei no Premiere.** O ponto a conferir é o sinal da rotação (90 ↔ −90, ver checklist).

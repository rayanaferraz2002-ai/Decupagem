# Relatório — Mosaico dos embaixadores mordendo o hambúrguer (versão 2)

## Alterações pedidas na versão 2
1. **Mais tempo de vídeo**, com um pouco do que fazem antes da mordida. Cada quadro agora entra ~1 s antes de o burger subir. A duração passou de 7,0 s para **10.04 s** (26 batidas), com **câmera lenta leve** (escolhida por você) nos clipes que não cobriam esse tempo: MVI_0334 87%, MVI_0672 94%, MVI_0724 98%, MVI_0670 78%. Os outros 4 seguem em velocidade natural.
2. **Som de comer e "hmm, gostoso", como na referência.** Os clipes não captaram mastigação nem "hmm": a transcrição não acha nada e, pelo arquivo que te mandei para ouvir, você confirmou ("nenhum, quero que crie esse efeito"). Por isso os efeitos foram **sintetizados** por `scripts/gerar_sfx.py`, não gravados:
   - **mordida crocante** no instante exato de cada uma das 8 mordidas (0,3–1,9 s);
   - **mastigação** em 4 quadros, para não embolar;
   - **3 "hmm"** nas reações: 0616 (feminino), 0669 (masculino, voz mais grave) e 0724 (no "ok" com a mão).
   
   Para checar se o "hmm" soa como voz humana, passei cada um pelo reconhecedor de fala (Whisper): os 3 foram transcritos como "Hmm/Hummm". A variante e a semente aleatória foram escolhidas por esse teste. Ainda assim é síntese, e um "hmm" gravado soará mais natural; as posições estão no checklist.
3. **Som ambiente:** o som real do salão de dois clipes (0616 e 0613), baixo (−20 dB), nas trilhas A2/A3.

## Material e como interpretei
| Origem no Drive | Arquivo | Interpretação |
|---|---|---|
| pasta de vídeos | 10 × `MVI_0334, 0612, 0613, 0615, 0616, 0617, 0669, 0670, 0672, 0724` (1920×1080, 23,976 fps) | **clipes/**: embaixadores comendo |
| pasta referência e música | `grupolocale_pindown.io_1796125857.mp4` (720×1280, 25 fps, 11,8 s) | **referencia/** |
| pasta referência e música | `Chic & Sweet (Instrumental).mp4` | **musica/**. No XML ela vai como `Chic_Sweet_Instrumental.mp4`, porque o Premiere recusou importar com "&" e parênteses no nome (teste t5 × t5b). |
| — | — | **direcional/**: veio no texto · **locucao/**: não há |

Os clipes foram gravados na horizontal (16:9) e não precisam de rotação. Os originais ficaram somente leitura.

## Passo 1 — Direcional
| Cena | Direção de imagem | Direção de edição | Duração | Áudio |
|---|---|---|---|---|
| 1 (única) | mosaico dos embaixadores dando mordida no hambúrguer | grade 2×4, todos juntos; entra pouco antes da ação; câmera lenta leve onde falta material | 10.04 s (26 batidas) | música + ambiente do salão + efeitos de mordida/mastigação/"hmm" |

## Passo 2 — Referência
- **Formato:** 11,8 s, 720×1280, 25 fps.
- **Grade:** 3×3 de quadros verticais colados, sem cortes, todos rodando juntos.
- **Áudio:** música com som de ambiente/comida.

## Passo 3 — Música
- **Andamento:** ~156 BPM (batida a cada 0,384 s).
- **Trecho usado:** 0:32,763 → 0:42,80. Começa na entrada da energia alta e termina numa batida, com fade-out de 1,5 s.
- **Volume:** a música fica em −8 dB, para os efeitos aparecerem.

## Passo 4 — Escolha dos trechos
| Clipe | Entrada (s) | Mordida (s) |
|---|---|---|
| 0334 | 0,3 | 1,5 |
| 0669 | 3,7 | 5,0 |
| 0616 | 0,0 | já mordendo |
| 0672 | 0,0 | 1,0 |
| 0613 | 7,6 | 9,0 |
| 0724 | 1,0 | 2,25 |
| 0670 | 0,0 | 1,5 |
| 0617 | 3,8 | 5,5 |

- **Início:** ~1 s antes de cada mordida, como você pediu.
- **Velocidade:** quando um clipe não cobre os 10 s, a velocidade é calculada sozinha (disponível ÷ duração, mínimo 75%).

## Quadro → clipe
| # | Trilha | Posição na grade | Arquivo original | Entrada → saída no original | Motivo |
|---|---|---|---|---|---|
| 1 | V1 | topo-esq. | MVI_0334.MP4 | 0.30s → 9.08s (00:00:07 → 00:09:02) | mordida aos 1,5 s, depois mastiga sorrindo |
| 2 | V2 | topo-dir. | MVI_0669.MP4 | 3.70s → 13.74s (00:03:17 → 00:13:17) | mordida aos 5,0 s (sem o ketchup de antes), depois aprova com gestos |
| 3 | V3 | linha 2-esq. | MVI_0616.MP4 | 0.00s → 10.04s (00:00:00 → 00:10:01) | já começa mordendo; mastiga e reage |
| 4 | V4 | linha 2-dir. | MVI_0672.MP4 | 0.00s → 9.46s (00:00:00 → 00:09:11) | mordida grande aos 1,0 s |
| 5 | V5 | linha 3-esq. | MVI_0613.MP4 | 7.60s → 17.64s (00:07:14 → 00:17:15) | mordida aos 9,0 s (sem o ketchup de antes) |
| 6 | V6 | linha 3-dir. | MVI_0724.MP4 | 1.00s → 10.79s (00:01:00 → 00:10:19) | mordida aos 2,25 s e 'ok' com a mão no fim |
| 7 | V7 | base-esq. | MVI_0670.MP4 | 0.00s → 7.87s (00:00:00 → 00:07:21) | mordida aos 1,5 s |
| 8 | V8 | base-dir. | MVI_0617.MP4 | 3.80s → 13.84s (00:03:19 → 00:13:20) | mordida aos 5,5 s |

(Entrada/saída em segundos do original. Nos clipes com câmera lenta, a saída é o fim do trecho do original usado.)

## Descartados
- **MVI_0612:** só toma milkshake.
- **MVI_0615:** não morde, e um braço passa na frente.

## Premissas
1. **Formato:** 720×1280 a 25 fps, grade 2×4 (confirmada).
2. **Câmera lenta:** só nos 4 clipes que precisavam (escolha "~10 s, câmera lenta leve").
3. **Efeitos:** sintetizados, num arquivo próprio (`sfx_mordidas.wav`, trilha A4), fáceis de trocar ou remover.

## XML e validação
- **Posição (Center):** em fração do tamanho do **original**, que é como o Premiere lê (medido no seu print da 1ª importação).
- **Câmera lenta:** filtro *Time Remap* do FCP7.
- **Validação** (`scripts/validar_xml.py`): XML bem formado, 720×1280@25, 8 trilhas de vídeo, velocidade conferida, tamanho visível de cada quadro = 360×320, grade completa, 4 trilhas de áudio cobrindo a sequência e nenhum nome com & ou parênteses.
- **OpenTimelineIO:** lê as 12 trilhas.
- **Reservas** (caso o Premiere recuse algo novo): `sequencia_sem_camera_lenta.xml` e `sequencia_so_musica.xml`.
- **Não testei no Premiere.** A câmera lenta (Time Remap) e as trilhas de áudio extras são novidade nesta versão.

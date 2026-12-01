# Relatório — Mosaico dos embaixadores mordendo o hambúrguer

## Material e como interpretei
| Origem no Drive | Arquivo | Interpretação |
|---|---|---|
| pasta de vídeos | 10 × `MVI_0334, 0612, 0613, 0615, 0616, 0617, 0669, 0670, 0672, 0724` (1920×1080, 23,976 fps) | **clipes/**: embaixadores comendo |
| pasta referência e música | `grupolocale_pindown.io_1796125857.mp4` (720×1280, **25 fps**, 11,8 s) | **referencia/** |
| pasta referência e música | `Chic & Sweet (Instrumental).mp4` (só áudio, 2:16) | **musica/** (a lista do pedido não tem `musica/`, mas o arquivo veio junto da referência) |
| — | — | **direcional/**: veio no texto · **locucao/**: não há |

- **Download:** baixei tudo direto do Drive e os originais ficaram somente leitura.
- **Orientação:** diferente dos projetos anteriores, **estes clipes foram gravados na horizontal (16:9)** e não precisam de rotação. Conferi nas duas rotações e na original.

## Passo 1 — Direcional
| Cena | Direção de imagem | Direção de edição | Duração | Áudio |
|---|---|---|---|---|
| 1 (única) | **mosaico** dos embaixadores dando **mordida** no hambúrguer | grade com todos ao mesmo tempo; cada quadro começa **direto na ação** (sem o "antes") | 7.0 s (18 batidas) | música + fade-out |

**Perguntei e você respondeu:**
- **Grade 2×4 com as 8 mordidas.** A referência é 3×3, mas só há 8 pessoas mordendo, e assim ninguém se repete.
- **"Foque na ação de cada pessoa, não os momentos antes".** Cada quadro entra quando o burger sobe para a boca, e cortei o ketchup e a preparação de 0613 e 0669. A duração saiu da própria ação: 7,0 s, o máximo que todos os 8 clipes cobrem a partir da mordida (o 0670 tem só 7,1 s depois da entrada). Isso inclui a mordida, a mastigação e as reações (o "ok" do 0724, o gesto do 0669).

## Passo 2 — Referência (só estilo)
- **Formato:** 11,8 s, 9:16, 720×1280, **25 fps**.
- **Grade:** **3×3** de quadros verticais 240×427, colados, sem bordas.
- **Ritmo:** **sem cortes** (PySceneDetect achou 1 cena só). Os 9 vídeos rodam juntos do começo ao fim, em plano de cima de pratos. O ritmo vem do movimento dentro dos quadros, não de cortes.
- **Transições:** nenhuma.

## Passo 3 — Música (`dados/mapa_batidas_musica.json`)
- **Andamento:** ~156 BPM (batida a cada 0,384 s; o librosa estimou 161,5 no global). A 1ª batida detectada é em 22,7 s (intro sem pulso).
- **Seções:** baixo/subidas de 0:23 a 0:34 · **energia alta a partir do compasso de 0:32,76** (clímax 0:34–1:03).
- **Trecho usado:** 0:32,763 → 0:39,76. O mosaico abre já na entrada da energia, com as 8 mordidas juntas (0,3–0,7 s da edição). Termina na 18ª batida, com fade da música (1 s) e do vídeo (0,4 s).
- **Cortes:** não há, por estilo da referência. A duração total fecha exatamente numa batida.

## Passo 4 — Escolha dos trechos
- **Mordidas:** vi cada clipe a 1 e a 4 quadros/s para achar o início da mordida.
- **Recorte:** cada quadro é o centro do clipe (1215×1080 do original → 360×320). Todas as pessoas estão centralizadas, então não foi preciso deslocar o recorte (`x_centro` = 0,5).
- **Ordem na grade:** alternei fundos e pessoas (interno/externo, rosa/escuro), com o único homem (0669) no topo para quebrar a sequência.

## Cena → clipe escolhido
| # | Trilha | Posição na grade | Arquivo original | Entrada → saída no original | Motivo |
|---|---|---|---|---|---|
| 1 | V1 | topo-esq. | MVI_0334.MP4 | 1.00s → 8.00s (00:01:00 → 00:08:00) | mordida aos 1,5 s, depois mastiga sorrindo |
| 2 | V2 | topo-dir. | MVI_0669.MP4 | 4.50s → 11.50s (00:04:12 → 00:11:12) | mordida aos 5,0 s (sem o ketchup de antes), depois aprova com gestos |
| 3 | V3 | linha 2-esq. | MVI_0616.MP4 | 0.00s → 7.00s (00:00:00 → 00:07:00) | já começa mordendo; mastiga e reage |
| 4 | V4 | linha 2-dir. | MVI_0672.MP4 | 0.70s → 7.70s (00:00:17 → 00:07:17) | mordida grande aos 1,0 s |
| 5 | V5 | linha 3-esq. | MVI_0613.MP4 | 8.60s → 15.60s (00:08:14 → 00:15:14) | mordida aos 9,0 s (sem o ketchup de antes) |
| 6 | V6 | linha 3-dir. | MVI_0724.MP4 | 1.90s → 8.90s (00:01:22 → 00:08:21) | mordida aos 2,25 s e 'ok' com a mão no fim |
| 7 | V7 | base-esq. | MVI_0670.MP4 | 0.80s → 7.80s (00:00:19 → 00:07:19) | mordida aos 1,5 s |
| 8 | V8 | base-dir. | MVI_0617.MP4 | 4.90s → 11.90s (00:04:21 → 00:11:21) | mordida aos 5,5 s |

(Entrada/saída em segundos do original; entre parênteses, mm:ss:qq a 23,976 fps.)

## Descartados
- **MVI_0612:** só toma milkshake, não morde o hambúrguer.
- **MVI_0615:** não morde: fala, e um braço passa na frente (é a mesma moça do 0616, que morde).
- **Trechos não usados:** o ketchup antes da mordida em 0613 (3–6 s) e 0669 (0–3 s), e o "antes" de todos os clipes.

## Premissas
1. **Formato:** 720×1280 a 25 fps, como a referência. Grade 2×4 (confirmada), quadros de 360×320 sem bordas.
2. **Áudio:** só música (−3 dB). O som de câmera não entra (8 clipes simultâneos, só ruído de salão).
3. **Sem velocidade, zoom ou texto:** o direcional não pede.

## Validação do XML
- **Checagem estrutural** (`scripts/validar_xml.py`): XML bem formado (xmllint), 720×1280@25, 8 trilhas de vídeo de 0 a 175 quadros, in/out dentro de cada mídia, originais existem pelo nome, tamanho visível de cada quadro (Scale × Crop) igual ao da grade (360×320), grade cobrindo a tela inteira sem sobreposição e música cobrindo a sequência.
- **Leitura independente** (OpenTimelineIO): 8 clipes de vídeo, 175 quadros @ 25.
- **Não testei no Premiere.** O ponto sensível é a **posição** (parâmetro Center do FCP7 XML), porque a escala desse valor não é bem documentada. O checklist traz a Position em pixels de cada quadro para conferir.

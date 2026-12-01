# Checklist — o que conferir/aplicar no Premiere

Sequência **720×1280, 25 fps, 10.04 s (251 quadros)**. Mosaico 2×4: **uma trilha de vídeo por quadro (V1–V8)**, todos do início ao fim. Música na A1.

## 1. Importar
- [ ] **Antes de importar:** renomeie a música `Chic & Sweet (Instrumental).mp4` para **`Chic_Sweet_Instrumental.mp4`** (o Premiere recusa importar o XML com "&" e parênteses no nome). Se preferir não renomear, no Link Media aponte a música manualmente.
- [ ] Arquivo → Importar → `sequencia.xml`. Em "Link Media", aponte a pasta dos originais (MVI_0334.MP4, MVI_0669.MP4, MVI_0616.MP4, MVI_0672.MP4, MVI_0613.MP4, MVI_0724.MP4, MVI_0670.MP4, MVI_0617.MP4) e a música, com *Align by: File Name*.

## 2. Posição, escala e recorte de cada quadro (confira)
O XML leva Scale, Center e Crop. Se algum quadro vier fora do lugar, aplique à mão (Effect Controls → Motion e Effects → Transform → Crop):

| Trilha | Clipe | Position (px) | Scale | Crop Left | Crop Right |
|---|---|---|---|---|---|
| V1 | MVI_0334 | 180, 160 | 29.63% | 18.36% | 18.36% |
| V2 | MVI_0669 | 540, 160 | 29.63% | 18.36% | 18.36% |
| V3 | MVI_0616 | 180, 480 | 29.63% | 18.36% | 18.36% |
| V4 | MVI_0672 | 540, 480 | 29.63% | 18.36% | 18.36% |
| V5 | MVI_0613 | 180, 800 | 29.63% | 18.36% | 18.36% |
| V6 | MVI_0724 | 540, 800 | 29.63% | 18.36% | 18.36% |
| V7 | MVI_0670 | 180, 1120 | 29.63% | 18.36% | 18.36% |
| V8 | MVI_0617 | 540, 1120 | 29.63% | 18.36% | 18.36% |

- [ ] Resultado esperado: 2 colunas × 4 linhas de 360×320 px, sem espaço entre os quadros, cada um com a pessoa centralizada.

## 3. Fim
- [ ] Fade para preto de 0.5 s (00:00:09:14 → 00:00:10:01): no XML vai só na V1. Para escurecer o mosaico todo, selecione as 8 trilhas e aplique *Dip to Black* no fim de cada uma (ou aninhe tudo em uma sequência e aplique uma vez).
- [ ] Fade-out da música: Cross Fade de 1.5 s em 00:00:08:13 → 00:00:10:01. Se não vier, faça com keyframes de volume.
- [ ] Música começa em 32.763 s da faixa (XML: quadro 819 = 32.760 s).

## 4. Câmera lenta (filtro Time Remap no XML — confira)
- [ ] V1 MVI_0334: velocidade **87.5%** (Clique direito → Velocidade/Duração). Precisa cobrir 00:00:00:00 → 00:00:10:01.
- [ ] V4 MVI_0672: velocidade **94.2%** (Clique direito → Velocidade/Duração). Precisa cobrir 00:00:00:00 → 00:00:10:01.
- [ ] V6 MVI_0724: velocidade **97.5%** (Clique direito → Velocidade/Duração). Precisa cobrir 00:00:00:00 → 00:00:10:01.
- [ ] V7 MVI_0670: velocidade **78.4%** (Clique direito → Velocidade/Duração). Precisa cobrir 00:00:00:00 → 00:00:10:01.
- Se a importação falhar, use **`sequencia_sem_camera_lenta.xml`** e aplique essas velocidades à mão (os clipes lentos vão chegar mais curtos na timeline).

## 5. Áudio
- **A1** música (-8 dB) · **A2/A3** ambiente real do salão (MVI_0616, MVI_0613, -20 dB) · **A4** efeitos `sfx_mordidas.wav`.
- [ ] Copie **`sfx_mordidas.wav`** (entregue junto) para a pasta dos vídeos antes de importar, para o Link Media achar.
- [ ] **Os efeitos são SINTETIZADOS** (os clipes não captaram mastigação nem "hmm"): mordida crocante em cada quadro, mastigação em metade deles e 3 "hmm". Se algum não convencer, troque por um efeito gravado (Adobe Stock / banco de SFX) no mesmo ponto:
      - 00:00:00:08 — mordida (MVI_0616)
      - 00:00:00:21 — mastigação (MVI_0616)
      - 00:00:01:01 — mordida (MVI_0672)
      - 00:00:01:07 — mordida (MVI_0724)
      - 00:00:01:07 — mordida (MVI_0669)
      - 00:00:01:09 — mordida (MVI_0334)
      - 00:00:01:10 — mordida (MVI_0613)
      - 00:00:01:17 — mordida (MVI_0617)
      - 00:00:01:23 — mordida (MVI_0670)
      - 00:00:01:23 — mastigação (MVI_0334)
      - 00:00:01:24 — mastigação (MVI_0613)
      - 00:00:02:12 — mastigação (MVI_0670)
      - 00:00:03:15 — hmm (MVI_0616)
      - 00:00:05:13 — hmm (MVI_0669)
      - 00:00:07:07 — hmm (MVI_0724)
- Se as trilhas de áudio extras travarem a importação, use **`sequencia_so_musica.xml`** e arraste o `sfx_mordidas.wav` para uma trilha começando em 00:00:00:00.

## 6. Textos
- Sem texto na tela (o direcional não pede), então não há .srt.

## 7. Cor (não vai no XML)
- [ ] Os clipes vêm de lugares diferentes (salão interno, área externa, fundo rosa). Lumetri por trilha para igualar temperatura e exposição; o mosaico fica mais limpo com o tom parecido entre os quadros.

# Checklist — o que conferir/aplicar no Premiere

Sequência **720×1280, 25 fps, 7.0 s (175 quadros)**. Mosaico 2×4: **uma trilha de vídeo por quadro (V1–V8)**, todos do início ao fim. Música na A1.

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
- [ ] Fade para preto de 0.4 s (00:00:06:15 → 00:00:07:00): no XML vai só na V1. Para escurecer o mosaico todo, selecione as 8 trilhas e aplique *Dip to Black* no fim de cada uma (ou aninhe tudo em uma sequência e aplique uma vez).
- [ ] Fade-out da música: Cross Fade de 1.0 s em 00:00:06:00 → 00:00:07:00. Se não vier, faça com keyframes de volume.
- [ ] Música começa em 32.763 s da faixa (XML: quadro 819 = 32.760 s).

## 4. Áudio
- Só música (−3 dB). O som de câmera dos clipes não entra (são 8 ao mesmo tempo, só ruído de salão).

## 5. Velocidade / textos
- Sem alteração de velocidade. Sem texto na tela (o direcional não pede), então não há .srt.

## 6. Cor (não vai no XML)
- [ ] Os clipes vêm de lugares diferentes (salão interno, área externa, fundo rosa). Lumetri por trilha para igualar temperatura e exposição; o mosaico fica mais limpo com o tom parecido entre os quadros.

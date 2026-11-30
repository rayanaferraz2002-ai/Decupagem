# Checklist — o que conferir/aplicar no Premiere

Sequência **1080×1920, 30 fps, 24.367 s (731 quadros)**. Timecodes = timeline.
Trilhas: **V1** vídeo · **A1** áudio dos próprios clipes (falas/sopros) · **A2** música.

## 1. Importar
- [ ] File → Import → `sequencia.xml`. Em "Link Media", aponte a pasta dos originais (MVI_0327.MP4, MVI_0614.MP4, MVI_0671.MP4, MVI_0702.MP4, MVI_0703.MP4, MVI_0722.MP4, MVI_0723.MP4, MVI_0725.MP4) e a música
      `Grateful (Instrumental).mp4`, com *Align by: File Name*. (Ou gere com `--base "/sua/pasta"` para já sair com o caminho.)

## 2. Rotação e escala (os originais estão deitados)
- [ ] Rotation **90**: #1 MVI_0327 (00:00:00:00), #4 MVI_0722 (00:00:06:02), #6 MVI_0723 (00:00:08:23), #7 MVI_0703 (00:00:10:04), #8 MVI_0723 (00:00:11:14), #10 MVI_0722 (00:00:14:05), #12 MVI_0723 (00:00:16:26)
- [ ] Rotation **−90**: #2 MVI_0702 (00:00:01:10), #3 MVI_0614 (00:00:04:24), #5 MVI_0671 (00:00:07:12), #9 MVI_0725 (00:00:12:25), #11 MVI_0614 (00:00:15:15), #13 MVI_0725 (00:00:20:07)
- [ ] Se um grupo vier de cabeça para baixo, inverta o sinal (90 ↔ −90) desse grupo. Scale base = 100.00%.

## 3. Zoom-in (keyframes de Scale — confira se vieram)
- [ ] #2 MVI_0702: Scale 100.00% em 00:00:01:10 → 120.00% em 00:00:04:23 (linear).
- Se os keyframes não vierem no import, crie-os à mão (Effect Controls → Motion → Scale).

## 4. Áudio
- Edição só com música (os clipes não têm fala; o áudio de câmera é só ruído do salão e não entra). A1 fica vazia; música na A2 a -3 dB.
- [ ] Fade-out da música: Cross Fade de 1.5 s em 00:00:22:26 → 00:00:24:11. Se não vier, faça com keyframes de volume.
- [ ] Música começa em 70.194 s da faixa (XML: quadro 2106 = 70.200 s, diferença de 6 ms).

## 5. Transições e fim
- Cortes secos, todos na batida.
- [ ] Fade para preto no fim: 00:00:23:26 → 00:00:24:11.

## 6. Velocidade / textos
- Nenhuma alteração de velocidade. Sem texto na tela: o direcional não pede texto e não há referência; por isso não há .srt.

## 7. Cor (não vai no XML)
- [ ] Lumetri leve na sequência toda (exposição/contraste e tons de pele).
- [ ] Brilho médio por plano (0–255): #1 75, #2 47, #3 78, #4 107, #5 90, #6 67, #7 78, #8 117, #9 47, #10 64, #11 69, #12 84, #13 71. Mais escuros: #9, #2; mais claros: #4, #8. Iguale a exposição entre eles.

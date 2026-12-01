# Checklist — o que conferir/aplicar no Premiere

Sequência **1080×1920, 29,97 fps, 25.225 s (756 quadros)**. Timecodes = timeline.
Trilhas: **V1** vídeo · **A1** falas dos próprios clipes · **A2** música.

## 1. Importar
- [ ] **Antes:** renomeie a música `Dog Days (Instrumental) (1).mp4` para **`Dog_Days_Instrumental_1.mp4`** (o Premiere recusa XML com "&"/parênteses no nome).
- [ ] File → Import → `sequencia.xml`. Em "Link Media", aponte a pasta dos originais (C0839.MP4, C0845.MP4, C0848.MP4, C0851.MP4, C0853.MP4, C1069.MP4, C1070.MP4, C2829.MP4, C2831.MP4, C2835.MP4, C2838.MP4, C2840.MP4, C2910.MP4) e a música, com *Align by: File Name*. (Ou gere com `--base "/sua/pasta"` para já sair com o caminho.)

## 2. Rotação e escala (os originais estão deitados)
- [ ] Rotation **90**: #1 C2829 (00:00:00:00), #2 C2910 (00:00:01:24), #3 C2831 (00:00:03:19), #4 C0845 (00:00:05:12), #5 C0851 (00:00:07:06), #6 C0839 (00:00:09:00), #7 C2835 (00:00:10:05), #8 C2840 (00:00:12:18), #9 C0848 (00:00:13:24), #10 C2838 (00:00:15:00), #11 C0853 (00:00:16:06), #12 C1069 (00:00:17:13), #13 C1070 (00:00:21:19), #14 C1070 (00:00:23:12)
- [ ] Rotation **−90**: —
- [ ] Se um grupo vier de cabeça para baixo, inverta o sinal (90 ↔ −90) desse grupo. Scale base = 50.00%.
- [ ] Dica: os originais em pé têm 1080×1920; para exportar em resolução cheia, mude a sequência para 1080×1920 e Scale = 100.

## 3. Zoom
- Nenhum zoom nesta edição.

## 4. Áudio
- [ ] A1: ganho por clipe já no XML (Audio Levels) para igualar as vozes: #7 +2.5 dB, #12 +8.7 dB.
- [ ] Sem áudio da câmera (só música): #1 C2829 (00:00:00:00), #2 C2910 (00:00:01:24), #3 C2831 (00:00:03:19), #4 C0845 (00:00:05:12), #5 C0851 (00:00:07:06), #6 C0839 (00:00:09:00), #8 C2840 (00:00:12:18), #9 C0848 (00:00:13:24), #10 C2838 (00:00:15:00), #11 C0853 (00:00:16:06), #13 C1070 (00:00:21:19), #14 C1070 (00:00:23:12). Não há clipe de áudio na A1 nesses trechos.
- [ ] A2 (música): no XML está fixa em **-20 dB** (nível sob a fala). Suba para **-6 dB** nos trechos sem fala
      (rampas de ~0,15 s), como na prévia:
      - 00:00:00:00 → 00:00:11:09
      - 00:00:12:09 → 00:00:17:14
      - 00:00:18:29 → 00:00:25:07
      (Alternativa: Essential Sound → música como *Music* com **Ducking** em relação ao *Dialogue*.)
- [ ] Fade-out da música: Cross Fade de 1.5 s em 00:00:23:22 → 00:00:25:07. Se não vier, faça com keyframes de volume.
- [ ] Música começa em 39.683 s da faixa (XML: quadro 1189 = 39.673 s, diferença de 10 ms).

## 5. Transições e fim
- Cortes secos, todos na batida.
- [ ] Fade para preto no fim: 00:00:24:22 → 00:00:25:07.

## 6. Velocidade / textos
- Nenhuma alteração de velocidade. Sem texto na tela e sem legenda (decisão confirmada), por isso não há .srt.

## 7. Cor (não vai no XML)
- [ ] Lumetri leve na sequência toda (exposição/contraste e tons de pele).
- [ ] Brilho médio por plano (0–255): #1 67, #2 61, #3 77, #4 49, #5 101, #6 109, #7 70, #8 58, #9 135, #10 68, #11 138, #12 112, #13 117, #14 103. Mais escuros: #4, #8; mais claros: #9, #11. Iguale a exposição entre eles.

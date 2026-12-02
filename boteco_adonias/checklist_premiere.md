# Checklist — o que conferir/aplicar no Premiere

Sequência **1080×1920 (vertical), 30 fps, 30.0 s (900 quadros)**. Timecodes = timeline.
Trilhas: **V1** takes · **V2** logo · **A1** música (áudio da câmera não entra).

## 1. Importar
- [ ] Copie para a pasta dos vídeos a música **`samba2_meckavieira.mp3`** (entregue junto; é o `samba2` que você mandou, renomeado).
- [ ] Renomeie (uma cópia, se preferir) `Cópia de MVI_1412.MP4` → **`Copia_de_MVI_1412.MP4`** (o Premiere recusa alguns caracteres no XML).
- [ ] Renomeie (uma cópia, se preferir) `LOGO 1.png` → **`LOGO_1.png`** (o Premiere recusa alguns caracteres no XML).
- [ ] Arquivo → Importar → `sequencia.xml`. No "Link Media", aponte a pasta com tudo (os vídeos da raiz e os da pasta `dj/` precisam estar acessíveis; *Align by: File Name*).

## 2. Rotação (os originais foram gravados em pé e estão deitados)
- [ ] Rotation **90**: #2 MVI_1552 (00:00:01:24), #6 MVI_1566 (00:00:06:21), #8 MVI_1552 (00:00:10:09), #9 MVI_1550 (00:00:11:05), #12 MVI_1555 (00:00:14:09), #14 MVI_1566 (00:00:16:03), #15 MVI_1558 (00:00:17:01), #16 MVI_1555 (00:00:17:27)
- [ ] Rotation **−90**: #1 Copia_de_MVI_1412 (00:00:00:00), #3 MVI_1543 (00:00:03:04), #4 MVI_1544 (00:00:04:01), #5 MVI_1547 (00:00:04:28), #7 MVI_1554 (00:00:08:15), #10 MVI_1562 (00:00:12:15), #11 MVI_1554 (00:00:13:13), #13 Copia_de_MVI_1412 (00:00:15:06), #17 MVI_1554 (00:00:19:07), #18 MVI_1546 (00:00:21:01), #19 MVI_1541 (00:00:22:11), #20 MVI_1545 (00:00:23:07), #21 MVI_1565 (00:00:24:04)
- Scale 100% (girado, cada clipe tem exatamente 1080×1920). Se um grupo vier de cabeça para baixo, inverta o sinal (90 ↔ −90).

## 3. Fim do vídeo e logo
- [ ] Último take (#21 MVI_1565) escurece para preto: 00:00:26:12 → 00:00:27:00 (Cross Dissolve/Dip to Black no fim do clipe).
- [ ] Logo `LOGO_1.png` na **V2**, de 00:00:27:00 a 00:00:30:00 (últimos 3 s), **centralizada**, Scale 100% (tamanho original: 515×307 px), sobre o **preto**.
- [ ] Fade in da logo: 00:00:27:00 → 00:00:27:24 (Cross Dissolve no início do clipe). Se não vier, keyframes de Opacity 0% → 100%.
- A logo é **clara (creme) com fundo transparente**: aparece bem sobre o preto, não foi preciso fundo claro.
- Se quiser a logo maior, suba o Scale (ex.: 150%); como é um PNG de 515 px, acima disso pode perder nitidez.

## 4. Música
- [ ] A1: `samba2_meckavieira.mp3` a partir de 131.541 s da faixa (XML: quadro 3946 = 131.533 s), volume -3 dB, até o fim (inclusive sob a logo).
- [ ] Fade-out da música: 00:00:28:15 → 00:00:30:00. Se não vier, keyframes de volume.
- Cortes nas batidas (samba ~132 BPM, batida a cada 0,454 s). O fim do último take (00:00:27:00) é ajustado para a logo ter exatamente 3 s (ali é um fade, não um corte seco).

## 5. Textos / velocidade
- Sem texto na tela (você aplica no Premiere), por isso não há .srt. Sem alteração de velocidade.

## 6. Cor (não vai no XML)
- [ ] Boteco à noite, luz quente. Lumetri leve na sequência toda (contraste e tons de pele), mantendo o tom âmbar.
- [ ] Brilho médio por plano (0–255): #1 60, #2 30, #3 33, #4 38, #5 53, #6 64, #7 50, #8 55, #9 54, #10 73, #11 59, #12 70, #13 61, #14 41, #15 73, #16 71, #17 78, #18 24, #19 46, #20 15, #21 50. Mais escuros: #20, #18, #2 (takes do DJ, pedem +exposição); mais claros: #10, #17.

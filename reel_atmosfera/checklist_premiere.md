# Checklist — o que conferir/aplicar no Premiere

Sequência **1280×720 (horizontal), 30 fps, 15.8 s (474 quadros)**. V1 = planos · A1 = música.

## 1. Importar
- [ ] **Antes:** renomeie a música `Corinthian Leather (Instrumental).mp4` para **`Corinthian_Leather_Instrumental.mp4`** (o Premiere recusa XML com "&"/parênteses no nome).
- [ ] Arquivo → Importar → `sequencia.xml`. No "Link Media", aponte a pasta dos originais (MVI_9471.MP4, MVI_9479.MP4, MVI_9488.MP4, MVI_9489.MP4, MVI_9490.MP4, MVI_9550.MP4, MVI_9551.MP4) com *Align by: File Name*.

## 2. Clipes gravados em pé (girados e recortados em 16:9)
- [ ] #6 MVI_9551 (00:00:09:04): Rotation **−90**, Scale **118.52%**, Position **640, 314**.
- [ ] #7 MVI_9551 (00:00:11:20): Rotation **−90**, Scale **118.52%**, Position **640, 314**.
- [ ] #8 MVI_9550 (00:00:13:10): Rotation **−90**, Scale **118.52%**, Position **640, 246**.
- Se vierem de cabeça para baixo, inverta o sinal da rotação (90 ↔ −90). Se a faixa mostrada não for a da prévia, ajuste a Position vertical.
- Clipes horizontais: Scale **66.67%**, Position 640, 360 (centro).
- Dica: para exportar em 1920×1080, mude a sequência e multiplique os Scales por 1,5.

## 3. Transições
- [ ] Cross Dissolve de 10 quadros centrado em 00:00:05:25 (entrada do #4, 3 luminárias e arquitetura).
- [ ] Cross Dissolve de 10 quadros centrado em 00:00:09:04 (entrada do #6, 4 revelar o salão).
- [ ] Fade para preto: 00:00:15:06 → 00:00:15:24.
- Demais cortes: secos, na batida (cada 4 ou 6 batidas, 144 BPM).

## 4. Música
- [ ] Começa em 46.765 s da faixa (XML: quadro 1403 = 46.767 s). Volume -3 dB.
- [ ] Fade-out: Cross Fade de 1.5 s em 00:00:14:09 → 00:00:15:24. Se não vier, keyframes de volume.
- Áudio de câmera não entra (sem fala; só ruído).

## 5. Velocidade / textos
- Sem alteração de velocidade, sem texto (o direcional não pede), sem .srt.

## 6. Cor (não vai no XML)
- [ ] Material noturno e quente. Para atmosfera: Lumetri na sequência com leve contraste, pretos um pouco abertos e tom âmbar consistente; brilho medido na prévia (0–255): #1 59, #2 48, #3 19, #4 57, #5 48, #6 43, #7 40, #8 30. O #3 (fachada, 19) e o #8 (clientes, 30) pedem +exposição; o #1 (selo) e o #4 (luminária) são os mais claros.

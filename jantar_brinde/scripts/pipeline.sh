#!/usr/bin/env bash
# "Jantar e brindes": roda tudo. Originais nunca são alterados.
# Variáveis: MATERIAL (padrão /home/user/material7), SKIP_DOWNLOAD=1, BASE=/pasta/real, FIXAR=1 (mantém trechos), VERIFICAR=1 (transcreve as falas da prévia)
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; G="$R/../scripts"
MAT="${MATERIAL:-/home/user/material7}"; MUS="$MAT/trilha/Dog Days (Instrumental) (1).mp4"; WORK="${WORK:-/home/user/work7}"
export HF_HUB_DISABLE_XET=1; mkdir -p "$WORK"
if [ "${SKIP_DOWNLOAD:-0}" != 1 ]; then
  "$G/baixar_drive.sh" "$R/dados/drive_clipes.tsv" "$MAT/clipes"; "$G/baixar_drive.sh" "$R/dados/drive_trilha.tsv" "$MAT/trilha"
fi
"$G/gerar_proxies.sh" "$MAT/clipes" "$WORK/proxies"   # 720p para medir nitidez/tremor (os originais são 4K)
[ -f "$WORK/musica.wav" ] || ffmpeg -v error -y -i "$MUS" -ac 2 -ar 48000 "$WORK/musica.wav"
[ -f "$R/dados/mapa_batidas_musica.json" ] || python3 -I "$G/analisar_musica.py" "$WORK/musica.wav" "$R/dados/mapa_batidas_musica.json"
FIX=(); if [ "${FIXAR:-0}" = 1 ] && [ -f "$R/plano.json" ]; then cp "$R/plano.json" "$WORK/plano_anterior.json"; FIX=(--fixar "$WORK/plano_anterior.json"); fi
python3 -I "$R/scripts/montar_plano.py" "$R/dados/escolhas.json" "$R/dados/orientacao.json" "$R/dados/mapa_batidas_musica.json" "$WORK/proxies" "$MAT/clipes" "$R/plano.json" "${FIX[@]}"
python3 -I "$R/scripts/gerar_preview.py" "$R/plano.json" "$MAT/clipes" "$MUS" "$R/preview.mp4"
python3 -I "$R/scripts/gerar_xml.py" "$R/plano.json" "$MAT/clipes" "$MUS" "$R/sequencia.xml" ${BASE:+--base "$BASE"}
python3 -I "$R/scripts/validar_xml.py" "$R/sequencia.xml" "$R/plano.json" "$MAT/clipes"
python3 -I "$R/scripts/gerar_docs.py" "$R/plano.json" "$R" "$R/preview.mp4"
[ "${VERIFICAR:-0}" = 1 ] && python3 -I "$R/scripts/verificar_falas.py" "$R/plano.json" "$R/preview.mp4"
exit 0

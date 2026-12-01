#!/usr/bin/env bash
# Mosaico das mordidas: roda tudo. Originais nunca são alterados.
# Variáveis: MATERIAL (padrão /home/user/material5), SKIP_DOWNLOAD=1, BASE=/pasta/real (caminho no XML)
# Trocar quadro/ordem/entrada/duração: edite dados/escolhas.json e rode com SKIP_DOWNLOAD=1.
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; G="$R/../scripts"
MAT="${MATERIAL:-/home/user/material5}"; MUS="$MAT/trilha/Chic & Sweet (Instrumental).mp4"; WORK="${WORK:-/home/user/work5}"
mkdir -p "$WORK"
if [ "${SKIP_DOWNLOAD:-0}" != 1 ]; then
  "$G/baixar_drive.sh" "$R/dados/drive_clipes.tsv" "$MAT/clipes"; "$G/baixar_drive.sh" "$R/dados/drive_trilha.tsv" "$MAT/trilha"
fi
[ -f "$WORK/musica.wav" ] || ffmpeg -v error -y -i "$MUS" -ac 2 -ar 48000 "$WORK/musica.wav"
[ -f "$R/dados/mapa_batidas_musica.json" ] || python3 -I "$G/analisar_musica.py" "$WORK/musica.wav" "$R/dados/mapa_batidas_musica.json"
python3 -I "$R/scripts/montar_plano.py" "$R/dados/escolhas.json" "$R/dados/mapa_batidas_musica.json" "$MAT/clipes" "$R/plano.json"
python3 -I "$R/scripts/gerar_preview.py" "$R/plano.json" "$MAT/clipes" "$MUS" "$R/preview.mp4"
python3 -I "$R/scripts/gerar_xml.py" "$R/plano.json" "$MAT/clipes" "$MUS" "$R/sequencia.xml" ${BASE:+--base "$BASE"}
python3 -I "$R/scripts/validar_xml.py" "$R/sequencia.xml" "$R/plano.json" "$MAT/clipes"
python3 -I "$R/scripts/gerar_docs.py" "$R/plano.json" "$R"

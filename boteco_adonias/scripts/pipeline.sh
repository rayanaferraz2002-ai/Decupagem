#!/usr/bin/env bash
# Reel Boteco Adonias: roda tudo. Originais nunca são alterados (usa links com nomes seguros em $MAT/todos).
# Variáveis: MATERIAL (padrão /home/user/material8), SKIP_DOWNLOAD=1, BASE=/pasta/real, FIXAR=1 (mantém trechos já escolhidos)
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; G="$R/../scripts"
MAT="${MATERIAL:-/home/user/material8}"; WORK="${WORK:-/home/user/work8}"; T="$MAT/todos"
mkdir -p "$WORK" "$T"
if [ "${SKIP_DOWNLOAD:-0}" != 1 ]; then
  "$G/baixar_drive.sh" "$R/dados/drive_clipes.tsv" "$MAT/clipes"; "$G/baixar_drive.sh" "$R/dados/drive_dj.tsv" "$MAT/dj"
  "$G/baixar_drive.sh" "$R/dados/drive_trilha.tsv" "$MAT/trilha"; "$G/baixar_drive.sh" "$R/dados/drive_logo.tsv" "$MAT/logo"
fi
# links com nomes seguros (o Premiere recusa alguns caracteres no XML)
for f in "$MAT"/dj/*.MP4 "$MAT"/clipes/MVI_*.MP4; do ln -sf "$(realpath "$f")" "$T/$(basename "$f")"; done
ln -sf "$(realpath "$MAT/clipes/Cópia de MVI_1412.MP4")" "$T/Copia_de_MVI_1412.MP4"; ln -sf "$(realpath "$MAT/logo/LOGO 1.png")" "$T/LOGO_1.png"
# música: só o áudio do .mp4 (cópia sem recompressão)
ffmpeg -v error -y -i "$MAT/trilha/Wiloso Y Leslita.mp4" -vn -c:a copy "$R/Wiloso_Y_Leslita_audio.m4a"
"$G/gerar_proxies.sh" "$T" "$WORK/proxies"
[ -f "$WORK/musica.wav" ] || ffmpeg -v error -y -i "$R/Wiloso_Y_Leslita_audio.m4a" -ac 2 -ar 48000 "$WORK/musica.wav"
[ -f "$R/dados/mapa_batidas_musica.json" ] || python3 -I "$G/analisar_musica.py" "$WORK/musica.wav" "$R/dados/mapa_batidas_musica.json"
FIX=(); if [ "${FIXAR:-0}" = 1 ] && [ -f "$R/plano.json" ]; then cp "$R/plano.json" "$WORK/plano_anterior.json"; FIX=(--fixar "$WORK/plano_anterior.json"); fi
python3 -I "$R/scripts/montar_plano.py" "$R/dados/escolhas.json" "$R/dados/orientacao.json" "$R/dados/mapa_batidas_musica.json" "$WORK/proxies" "$T" "$R/plano.json" "${FIX[@]}"
python3 -I "$R/scripts/gerar_preview.py" "$R/plano.json" "$T" "$R/Wiloso_Y_Leslita_audio.m4a" "$R/preview.mp4" "$T/LOGO_1.png"
python3 -I "$R/scripts/gerar_xml.py" "$R/plano.json" "$T" "$R/Wiloso_Y_Leslita_audio.m4a" "$R/sequencia.xml" --logo "$T/LOGO_1.png" ${BASE:+--base "$BASE"}
python3 -I "$R/scripts/validar_xml.py" "$R/sequencia.xml" "$R/plano.json" "$T"
python3 -I "$R/scripts/gerar_docs.py" "$R/plano.json" "$R" "$R/preview.mp4" "$R/dados/nomes_arquivos.json"

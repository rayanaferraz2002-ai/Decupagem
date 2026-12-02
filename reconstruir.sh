#!/usr/bin/env bash
# Refaz um caderno do zero a partir de templates/modelos.yaml + cadernos/<caderno>/plano.yaml.
# Uso: ./reconstruir.sh arte
# Gera: indesign/<caderno>/Melchior_<caderno>_rascunho.idml (abre direto), montar-caderno.jsx, dados/<caderno>.json, saida/<caderno>_rascunho.pdf,
#       cadernos/<caderno>/relatorio.md
# O PDF/X-4 de gráfica sai do InDesign: montar-caderno.jsx → completar → exportar-pdfx4.jsx.
set -euo pipefail
cd "$(dirname "$0")"
CAD="${1:-arte}"
python3 indesign/gerar_caderno.py "$CAD"
python3 indesign/gerar_idml.py "$CAD"
python3 verificar.py "$CAD"

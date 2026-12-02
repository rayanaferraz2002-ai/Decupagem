# Registro de recebimentos

## 2026-12-02 — Mensagem 1 (contexto)
- Contexto do projeto, regras e specs preliminares → `CLAUDE.md`, `templates/modelos.yaml` (só specs dadas; resto `null`).
- Nada baixado do Drive.

## 2026-12-02 — Pedido: documento-base InDesign
- Rayana: modelos virão em .idml.
- Gerado `indesign/base/Melchior_base.idml` + `criar-documento-base.jsx` via `indesign/gerar_base.py` (lê `modelos.yaml`).
- Valores usados: A4 210×297, sangria 5 mm, páginas espelhadas (para margens espelhadas), FOGRA39, preset PDF/X-4 (só no .jsx). Margens = 0 (não medidas).
- IDML não testado em InDesign (não há InDesign aqui); .jsx é o caminho garantido.

# Jantar e brindes — Terral Gastrobar

Entregas: `preview.mp4` · `sequencia.xml` (FCP7 XML para o Premiere) · `checklist_premiere.md` · `relatorio.md` · `plano.json` · `tabela_planos.md`

Rodar: `scripts/pipeline.sh`.
- `SKIP_DOWNLOAD=1`: não baixa de novo.
- `FIXAR=1`: mantém os trechos já escolhidos.
- `BASE=/pasta`: grava o caminho real dos originais no XML.
- `VERIFICAR=1`: transcreve as falas da prévia para conferir.

Trocar planos: edite `dados/escolhas.json`. Cada plano tem estes campos:
- `clipe`;
- `janela` [a,b] em segundos do original;
- `batidas`;
- `in_fixo` (opcional);
- `som` + `voz`: para usar a fala do clipe.

Scripts em `scripts/`: `montar_plano.py`, `gerar_preview.py`, `gerar_xml.py`, `validar_xml.py`, `gerar_docs.py`, `transcrever.py`, `verificar_falas.py`. Os reaproveitados estão em `../scripts/`: `baixar_drive.sh`, `gerar_proxies.sh` e `analisar_musica.py`.

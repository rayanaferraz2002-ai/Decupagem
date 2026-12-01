# Reel de atmosfera — Só Luiz Gastronomia

Entregas: `preview.mp4` · `sequencia.xml` (FCP7 XML para o Premiere) · `checklist_premiere.md` · `relatorio.md` · `plano.json` · `tabela_planos.md`

Rodar: `scripts/pipeline.sh`.
- `SKIP_DOWNLOAD=1`: não baixa de novo.
- `FIXAR=1`: mantém os trechos já escolhidos.
- `BASE=/pasta`: grava o caminho real dos originais no XML.

Trocar planos: edite `dados/escolhas.json`. Cada plano tem estes campos:
- `clipe`;
- `janela` [a,b] em segundos do original;
- `batidas`;
- `transicao_entrada` (corte/dissolve);
- `y_centro`: só para clipes em pé, define a altura da faixa 16:9.

Scripts em `scripts/`: `montar_plano.py`, `gerar_preview.py`, `gerar_xml.py`, `validar_xml.py`, `gerar_docs.py`. Os reaproveitados estão em `../scripts/`: `baixar_drive.sh` e `analisar_musica.py`.

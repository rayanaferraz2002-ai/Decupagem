# Ketchup T.T. — máquina e lanche

Entregas: `preview.mp4` · `sequencia.xml` (FCP7 XML para o Premiere) · `checklist_premiere.md` · `relatorio.md` · `plano.json` · `tabela_planos.md`

Rodar: `scripts/pipeline.sh`.
- `SKIP_DOWNLOAD=1`: não baixa de novo.
- `FIXAR=1`: mantém os trechos já escolhidos.
- `BASE=/pasta`: grava o caminho real dos originais no XML.

Trocar planos: edite `dados/escolhas.json`. Cada plano tem `clipe`, `janela` [a,b] em segundos do original, `batidas` (duração) e, opcionalmente, `zoom` (ex.: 1.2) e `fade_out`.

Scripts:
- em `scripts/`: `montar_plano.py` (escolhe o melhor trecho dentro da janela, com corte na batida), `gerar_preview.py`, `gerar_xml.py`, `validar_xml.py`, `gerar_docs.py`;
- reaproveitados em `../scripts/`: `baixar_drive.sh` e `analisar_musica.py`.

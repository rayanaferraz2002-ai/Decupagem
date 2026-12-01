# Mosaico — embaixadores mordendo o hambúrguer

Entregas: `preview.mp4` · `sequencia.xml` (FCP7 XML: 8 trilhas de vídeo + música) · `checklist_premiere.md` · `relatorio.md` · `plano.json` · `tabela_planos.md`

Rodar: `scripts/pipeline.sh` (`SKIP_DOWNLOAD=1` para só remontar; `BASE=/pasta` grava o caminho real no XML).

Trocar quadros, ordem, início da ação ou duração: edite `dados/escolhas.json`. Os campos são:
- `colunas`, `linhas`;
- `batidas` (duração);
- por quadro: `clipe`, `entrada` (s no original) e `x_centro` (0–1, centro do recorte).

Scripts em `scripts/`: `montar_plano.py`, `gerar_preview.py` (grade com xstack), `gerar_xml.py`, `validar_xml.py`, `gerar_docs.py`. Os reaproveitados estão em `../scripts/`: `baixar_drive.sh` e `analisar_musica.py`.

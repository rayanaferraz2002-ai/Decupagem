# Reel sensorial — Boteco Adonias

Entregas: `preview.mp4` · `sequencia.xml` (FCP7 XML: V1 takes, V2 logo, A1 música) · `Wiloso_Y_Leslita_audio.m4a` (música extraída) · `checklist_premiere.md` · `relatorio.md` · `plano.json` · `tabela_planos.md`

Rodar: `scripts/pipeline.sh`.
- `SKIP_DOWNLOAD=1`: não baixa de novo.
- `FIXAR=1`: mantém os trechos já escolhidos.
- `BASE=/pasta`: grava o caminho real dos originais no XML.

Trocar takes: edite `dados/escolhas.json`. Cada plano tem `clipe`, `janela` [a,b] em segundos do original e `batidas`. A logo é configurada em `logo`, e o fim do conteúdo em `conteudo_s`.

Scripts em `scripts/`: `montar_plano.py`, `gerar_preview.py` (fade + logo com fade in), `gerar_xml.py` (V2 logo), `validar_xml.py`, `gerar_docs.py`. Os reaproveitados estão em `../scripts/`: `baixar_drive.sh`, `gerar_proxies.sh` e `analisar_musica.py`.

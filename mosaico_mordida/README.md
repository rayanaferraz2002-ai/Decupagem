# Mosaico — embaixadores mordendo o hambúrguer

Entregas: `preview.mp4` · `sequencia.xml` (FCP7 XML: 8 trilhas de vídeo + música, ambiente e efeitos) · `sfx_mordidas.wav` (efeitos sintetizados) · reservas `sequencia_sem_camera_lenta.xml` e `sequencia_so_musica.xml` · `checklist_premiere.md` · `relatorio.md` · `plano.json` · `tabela_planos.md`

Rodar: `scripts/pipeline.sh` (`SKIP_DOWNLOAD=1` para só remontar; `BASE=/pasta` grava o caminho real no XML).

Trocar quadros, ordem, início da ação ou duração: edite `dados/escolhas.json`. Os campos são:
- `colunas`, `linhas`;
- `batidas` (duração);
- por quadro: `clipe`, `entrada` (s no original) e `x_centro` (0–1, centro do recorte).

Scripts em `scripts/`: `montar_plano.py` (calcula a câmera lenta quando falta material), `gerar_sfx.py` (sintetiza mordida/mastigação/'hmm'), `gerar_reservas_xml.py`, `gerar_testes_xml.py`/`gerar_testes_audio.py` (isolam erros de importação), `gerar_preview.py` (grade com xstack), `gerar_xml.py`, `validar_xml.py`, `gerar_docs.py`. Os reaproveitados estão em `../scripts/`: `baixar_drive.sh` e `analisar_musica.py`.

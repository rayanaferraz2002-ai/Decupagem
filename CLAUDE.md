# Projeto Melchior: regras permanentes

Rediagramação do livro **Melchior** (A4, ~238 pp, 7 cadernos: Direção, Assistência de Direção,
Fotografia, Produção, Arte, Som, Montagem). Cliente: Rayana / Raya Criativa (Brasil).
Prioridade de entrega: **Caderno de Arte** (pp. 142–226 do PDF antigo).

## Regras
0. **Antes de diagramar qualquer página, consulte `docs/padrao.md`** (sistema medido no Caderno de Arte aprovado).
   Toda correção da Rayana entra em `docs/padrao.md` (seção 12) e vale para as páginas seguintes.
1. **Nunca invente estilo.** Siga só os modelos de página da Rayana. Valor sem medição = `null` + pendência em `docs/pendencias.md`.
2. **Fonte única de geometria:** `templates/modelos.yaml` alimenta o PDF e o script do InDesign.
   Uma página = um modelo + parâmetros. Nunca estilo por página, nunca modelo novo sem aprovação.
3. **Nunca altere o texto dos originais.**
4. **Tabelas são HTML real**, geradas das planilhas Excel originais.
5. **Pare e espere aprovação** ao fim de cada etapa.
6. Não baixe nada do Drive até a Rayana mandar o link e pedir.

## Referências
- `Melchior_V5.pdf` (designer antigo): só conteúdo e estrutura. **Não copiar o visual.**
- `Todos os Sons` (livro impresso, 323 pp): lógica do sistema (mundos de cor, tipografia, folio,
  legendas, margens) e specs de gráfica. Não é template rígido.

## Specs de gráfica (a confirmar pelos modelos)
A4 210×297 mm · sangria 5 mm · marcas de corte · PDF/X-4 Coated FOGRA39 · imagens ≥ 300 ppi ·
páginas simples (não espelhos) · margens espelhadas. Em aberto: margens, folio, fontes, cores,
corpo mínimo de tabela.

## Entregáveis por caderno
- PDF/X-4 para a gráfica
- `indesign/`: `montar-caderno.jsx` (monta .indd, empacota, exporta PDF/X-4), `00-teste.jsx`,
  `dados/<caderno>.json`, `LEIA-ME`
- `reconstruir.sh` (refaz o PDF do zero) · `relatorio.md` (verificação final)
- `diagramar.py` (texto/roteiro → páginas, PDF e JSON do InDesign)

## Protocolo de recebimento (a cada envio, resposta em até 5 linhas)
1. o que recebeu e onde guardou (`patterns/`, `docs/` …);
2. o que mediu/extraiu e que valor entrou em `modelos.yaml`;
3. só o que falta e bloqueia o próximo passo.
Registrar tudo em `docs/` (`docs/registro.md` = log de recebimentos).

## Pastas
- `patterns/` modelos de página recebidos · `docs/` registro, decisões, pendências
- `templates/modelos.yaml` geometria única

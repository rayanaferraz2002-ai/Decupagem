# Relatório — Reel sensorial Boteco Adonias (v3)

## O que mudou na v3
- **Música começa forte:** o samba agora entra no clímax de 2:11,5 (antes começava num respiro em 0:52). O segundo clímax (2:24) cai nos garçons/comida e segue até o fim.
- **Pessoas conversando e interagindo:** entram o amigo em pé gesticulando para a mesa (1554, 2–5 s), a mesa comprida rindo e gesticulando (1566, 6 s), o casal rindo (1562) e a moça falando com o rapaz rindo (1555, 9,3 s). Saíram os takes de gente parada/de costas.
- **Mais planos abertos:** salão cheio (1547), mesa comprida (1566) e salão lotado sob o toldo (1550, 2,3 s, quando a câmera abre).
- 21 takes. A v2 fica em `dados/escolhas_v2.json`.



## O que mudou na v2 (pedido após a v1)
- **Letreiro no começo:** abre com o letreiro "Boteco Adonias" (início da Cópia de MVI_1412), depois a moça com o cardápio.
- **Mais takes:** de 15 para **22 takes** (cortes de 2 a 4 batidas, ~0,9 a 1,8 s), mesma ordem do direcional.
- **Mais boteco raiz:** entraram latinha + fritas + garrafa (1566), chopeiras e letreiro da Heineken (1412), salão lotado sob o toldo (1549, 1550), mesas rindo (1552, 1562, 1555) e rapazes conversando (1554).
- **Música nova:** o samba que você mandou (`meckavieira-samba2`), no lugar de "Wiloso Y Leslita". Copiei como `samba2_meckavieira.mp3` (nome seguro para o XML).
- **Futebol:** a camisa listrada não foi destacada (você respondeu "Não"). Não há outro elemento de futebol no material.
- A v1 fica guardada em `dados/escolhas_v1_wiloso.json`.

## Material e como interpretei
| Local no Drive | Arquivo | Interpretação |
|---|---|---|
| raiz | `MVI_1547, 1549, 1550, 1552, 1554, 1555, 1558, 1562, 1565, 1566` + `Cópia de MVI_1412.MP4` (1920×1080, 23,976 fps) | **clipes/**: salão, garçons, comida, clientes. O **MVI_1565 é um take de DJ**, mesmo estando na raiz, e o tratei como DJ. |
| `dj/` | `MVI_1541, 1543, 1544, 1545, 1546` | **DJ**. O pedido citava "MVI_1541 a MVI_1546", mas **não existe MVI_1542**: são 5 arquivos. |
| raiz | `LOGO 1.png` (515×307, fundo transparente, logo **creme/clara**) | logo "Boteco Adonias" |
| raiz | `Wiloso Y Leslita.mp4` (só áudio AAC, **194 s**, ou seja, mais de 30 s) | música da v1 (áudio extraído para `Wiloso_Y_Leslita_audio.m4a`). **Na v2 foi trocada pelo samba que você mandou.** |
| raiz | `.DS_Store` | ignorado (arquivo de sistema) |
| — | `referencia/` | **não existe**; usei o link do Pinterest do pedido (ver Passo 2) |

**Orientação:** todos foram gravados em pé e estão salvos deitados. Conferi um a um: 1550, 1552, 1555, 1558 e 1566 giram 90° no sentido horário; os outros, no anti-horário.

**Nomes:** para o XML, usei nomes seguros: `Copia_de_MVI_1412.MP4` e `LOGO_1.png`. O Premiere já recusou importar XML com "&"/parênteses (projeto do mosaico). Os originais não foram alterados; criei links com esses nomes.

## Passo 1 — Direcional
| # | Direção de imagem | Edição | Duração | Áudio |
|---|---|---|---|---|
| 1 | moça com o cardápio (abre) | corte na batida | 5 batidas (2,9 s) | música |
| 2 | DJ: no máx. 2–3 takes | 2 takes | 3 + 3 b | música |
| 3 | pessoal conversando | 3 takes | 3 + 3 + 3 b | música |
| 4 | garçons entregando os pedidos | 2 takes | 3 + 3 b | música |
| 5 | comidas no prato, pessoal comendo e petiscando | 2 takes | 3 + 3 b | música |
| 6 | o cara tomando uma cerveja | 1 take | 4 b | música |
| 7 | resto dos takes do DJ | 4 takes; entra no **clímax** da música | 3 + 2 + 3 + 4 b | música (clímax) |
| 8 | último take escurece para preto e a **LOGO** aparece centralizada nos **últimos 3 s**, com fade in | V2, 27–30 s | 3 s | música com fade-out |

**Formato:** Reel vertical **1080×1920, 30 fps, 30,0 s**. Sem texto na tela; você aplica no Premiere.

**Futebol:** o material não tem TV com jogo nem torcida. A única referência é um cliente com **camisa listrada vermelho e preto** no salão (MVI_1547), e ela entrou na etapa 3. Não inventei nada além disso.

**Logo:** é clara (luminância média 236/255) com fundo transparente. Aparece bem sobre o preto, então **não foi preciso fundo claro**.

## Passo 2 — Referência
O link `https://pin.it/qmtzq4cfv` **não abriu**: o domínio `pin.it` não resolve nesta sessão (rede restrita). Por isso não analisei duração, ritmo nem transições da referência. Como o direcional já define ordem, formato, duração e final, o ritmo seguiu a música: cortes a cada 3 batidas (~1,7 s), planos de 4–5 batidas na abertura, no cara da cerveja e no último DJ.


## Passo 3 — Música (`dados/mapa_batidas_samba2.json`)
- **Faixa:** `samba2_meckavieira.mp3`, 2:42,9. Parece ser do Pixabay: **confirme a licença** antes de publicar.
- **Andamento:** ~132 BPM (batida a cada 0,454 s; o librosa estimou 129 no global). Um compasso tem ~1,83 s.
- **Seções:** clímax 0:15–0:31 · subida 0:31–0:48 · respiro 0:48–0:55 · subida 0:55–1:08 · **clímax 1:08,4–1:21,1** · …
- **Trecho usado (v2, substituído na v3 por 2:11,54 → 2:41,54):** 0:51,99 → 1:21,99 (30 s). Abre no fim do respiro (letreiro e cardápio com o som mais baixo). **A música "entra" (0:55,7) no 1º take do DJ** (3,7 s da edição). O **clímax (1:08,4) começa na comida** (16,4 s) e segue até o fim, cobrindo cerveja e DJ.
- **Cortes:** todos caem na batida. O fim do último take fica em 27,0 s, para a logo durar exatamente 3 s.

## Passo 4 — Escolha dos trechos
- **Janelas:** defini a janela de cada plano. Dentro dela, o script pega o trecho mais nítido, estável e bem exposto.
- **Clipes usados duas vezes, em momentos diferentes:**
  - 1412: letreiro 0 s e garçom/Heineken 6,9 s;
  - 1552: cardápio 0,3 s e mesa conversando 5,4 s;
  - 1566: mesa lotada 6,6 s e fritas/latinha 0,3 s;
  - 1554: conversa 3,8 s e cerveja 9,2 s;
  - 1555: garçom 1,2 s, comendo 6,9 s e rindo 9,9 s.
- **Cara da cerveja (MVI_1554):** começa em 9,2 s, antes de o rapaz de branco entrar na frente.

## Cena → clipe escolhido
| # | Etapa do direcional | Timeline | Dur. | Batidas | Arquivo original | Entrada → saída no original | Rotação | Motivo |
|---|---|---|---|---|---|---|---|---|
| 1 | 0 letreiro (abertura) | 00:00:00:00 | 1.80s | 4 | Cópia de MVI_1412.MP4 | 0.00s → 1.80s (00:00:00 → 00:01:19) | 90° anti-horário | letreiro 'Boteco Adonias' com a caricatura |
| 2 | 1 moça com o cardápio | 00:00:01:24 | 1.33s | 3 | MVI_1552.MP4 | 0.30s → 1.63s (00:00:07 → 00:01:15) | 90° horário | cliente lendo o cardápio |
| 3 | 2 DJ (1ª parte) | 00:00:03:04 | 0.90s | 2 | MVI_1543.MP4 | 1.70s → 2.60s (00:01:17 → 00:02:14) | 90° anti-horário | DJ de fone sorrindo |
| 4 | 2 DJ (1ª parte) | 00:00:04:01 | 0.90s | 2 | MVI_1544.MP4 | 4.70s → 5.60s (00:04:17 → 00:05:14) | 90° anti-horário | mão no vinil |
| 5 | 3 pessoal conversando | 00:00:04:28 | 1.77s | 4 | MVI_1547.MP4 | 0.00s → 1.77s (00:00:00 → 00:01:18) | 90° anti-horário | plano aberto: salão cheio, mesas conversando |
| 6 | 3 pessoal conversando | 00:00:06:21 | 1.80s | 4 | MVI_1566.MP4 | 6.05s → 7.85s (00:06:01 → 00:07:20) | 90° horário | plano aberto: mesa comprida rindo e gesticulando |
| 7 | 3 pessoal conversando | 00:00:08:15 | 1.80s | 4 | MVI_1554.MP4 | 2.88s → 4.67s (00:02:21 → 00:04:16) | 90° anti-horário | amigo em pé contando história, gesticulando para a mesa |
| 8 | 3 pessoal conversando | 00:00:10:09 | 0.87s | 2 | MVI_1552.MP4 | 5.33s → 6.19s (00:05:08 → 00:06:04) | 90° horário | mesa conversando, moça de vermelho gesticulando |
| 9 | 3 pessoal conversando | 00:00:11:05 | 1.33s | 3 | MVI_1550.MP4 | 2.30s → 3.63s (00:02:07 → 00:03:15) | 90° horário | plano aberto do salão lotado sob o toldo |
| 10 | 3 pessoal conversando | 00:00:12:15 | 0.93s | 2 | MVI_1562.MP4 | 8.78s → 9.71s (00:08:18 → 00:09:17) | 90° anti-horário | casal rindo à mesa |
| 11 | 3 pessoal conversando | 00:00:13:13 | 0.87s | 2 | MVI_1554.MP4 | 7.92s → 8.79s (00:07:22 → 00:08:19) | 90° anti-horário | rapaz falando e rindo com a mesa |
| 12 | 4 garçons entregando | 00:00:14:09 | 0.90s | 2 | MVI_1555.MP4 | 1.68s → 2.58s (00:01:16 → 00:02:14) | 90° horário | garçom pondo o prato na mesa |
| 13 | 4 garçons entregando | 00:00:15:06 | 0.90s | 2 | Cópia de MVI_1412.MP4 | 7.33s → 8.22s (00:07:08 → 00:08:05) | 90° anti-horário | garçons no balcão, chopeiras e Heineken ao fundo |
| 14 | 5 comida e petisco | 00:00:16:03 | 0.93s | 2 | MVI_1566.MP4 | 0.25s → 1.18s (00:00:06 → 00:01:04) | 90° horário | mesa com fritas, latinha e garrafa |
| 15 | 5 comida e petisco | 00:00:17:01 | 0.87s | 2 | MVI_1558.MP4 | 0.00s → 0.87s (00:00:00 → 00:00:21) | 90° horário | mãos pegando os petiscos |
| 16 | 5 comida e petisco | 00:00:17:27 | 1.33s | 3 | MVI_1555.MP4 | 9.25s → 10.58s (00:09:06 → 00:10:14) | 90° horário | moça falando e rapaz rindo à mesa |
| 17 | 6 cara tomando cerveja | 00:00:19:07 | 1.80s | 4 | MVI_1554.MP4 | 9.20s → 11.00s (00:09:05 → 00:11:00) | 90° anti-horário | cliente tomando cerveja |
| 18 | 7 resto do DJ | 00:00:21:01 | 1.33s | 3 | MVI_1546.MP4 | 2.33s → 3.66s (00:02:08 → 00:03:16) | 90° anti-horário | DJ mixando |
| 19 | 7 resto do DJ | 00:00:22:11 | 0.87s | 2 | MVI_1541.MP4 | 5.25s → 6.12s (00:05:06 → 00:06:03) | 90° anti-horário | DJ na cabine |
| 20 | 7 resto do DJ | 00:00:23:07 | 0.90s | 2 | MVI_1545.MP4 | 2.70s → 3.60s (00:02:17 → 00:03:14) | 90° anti-horário | toca-discos (vista de cima) |
| 21 | 7 resto do DJ + fim | 00:00:24:04 | 2.87s | 6 | MVI_1565.MP4 | 4.83s → 7.69s (00:04:20 → 00:07:16) | 90° anti-horário | mãos do DJ no vinil; último take, escurece para preto (fade para preto) |
| — | 8 logo | 00:00:27:00 | 3.00s | — | LOGO 1.png | imagem | — | logo centralizada sobre o preto, fade in de 0.8 s |

(Entrada/saída em segundos do original; entre parênteses, mm:ss:qq a 23,976 fps.)

## Descartados (motivo)
- **Camisa listrada (MVI_1547, 2,6–6 s):** não destaquei, a seu pedido. O 1547 entra só como plano geral do salão (0–0,9 s).
- **Os outros trechos dos clipes:** ficaram de fora por tempo (27 s de conteúdo).

## Premissas
1. **DJ:** 2 takes na etapa 2 (o direcional pede no máximo 2 ou 3) e os outros 4 na etapa 7.
2. **Áudio:** só música (−3 dB). O áudio de câmera não entra.
3. **Logo:** Scale 100%, clara sobre preto, com fade in de 0,8 s. O último take escurece em 0,6 s.
4. **Início mais baixo:** a música começa no respiro, para o letreiro "respirar" e a entrada do samba cair no DJ. Se preferir que comece forte, mude `musica.inicio_aprox` em `dados/escolhas.json` (ex.: 15,07 = outro clímax) e rode o pipeline com `FIXAR=1`.

## Validação do XML
- **Checagem estrutural** (`scripts/validar_xml.py`): XML bem formado, 1080×1920@30, V1 contígua de 0 a 27 s com 22 takes, logo na V2 de 27 a 30 s, música cobrindo os 30 s, in/out dentro de cada mídia e nomes sem caracteres proibidos.
- **Leitura independente** (OpenTimelineIO): 23 clipes de vídeo, 1 de áudio, 900 quadros.
- **Não testei no Premiere.** Os pontos a conferir são o sinal da rotação e o fade da logo (ver checklist).

"""checklist_premiere.md + tabela_planos.md do Reel Boteco Adonias.
Uso: python3 -I gerar_docs.py plano.json pasta_saida [preview.mp4] [nomes_arquivos.json]"""
import json, sys, os

P = json.load(open(sys.argv[1])); out = sys.argv[2]; prev = sys.argv[3] if len(sys.argv) > 3 else None
NOMES = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
S = P["sequencia"]; FPS = S["fps"]; DUR = S["duracao_f"]; M = P["musica"]; pl = P["planos"]; L = P.get("logo"); CF = P.get("conteudo_f", DUR)


def tc(f): s = int(f // FPS); return f"00:00:{s:02d}:{int(round(f - s * FPS)):02d}"


def stc(x): f = round(x * 24000 / 1001); return f"{f // 24 // 60:02d}:{f // 24 % 60:02d}:{f % 24:02d}"


T = ["| # | Etapa do direcional | Timeline | Dur. | Batidas | Arquivo original | Entrada → saída no original | Rotação | Motivo |", "|---|---|---|---|---|---|---|---|---|"]
for p in pl:
    d = (p["timeline_out_f"] - p["timeline_in_f"]) / FPS; arq = NOMES.get(p["arquivo"], p["arquivo"])
    T.append(f"| {p['n']} | {p['cena']} | {tc(p['timeline_in_f'])} | {d:.2f}s | {p['batidas']} | {arq} | {p['in_s']:.2f}s → {p['out_s']:.2f}s "
             f"({stc(p['in_s'])} → {stc(p['out_s'])}) | {'90° horário' if p['rotacao'] == 'cw' else '90° anti-horário'} | {p['motivo']}{' (fade para preto)' if p.get('fade_out') else ''} |")
if L:
    T.append(f"| — | 8 logo | {tc(L['in_f'])} | {(L['out_f'] - L['in_f']) / FPS:.2f}s | — | {NOMES.get(L['arquivo'], L['arquivo'])} | imagem | — | logo centralizada sobre o preto, fade in de {L['fade_in_s']} s |")
open(os.path.join(out, "tabela_planos.md"), "w").write("\n".join(T) + "\n")

brilho = {}
if prev:
    import cv2
    cap = cv2.VideoCapture(prev)
    for p in pl:
        v = []
        for fr in range(p["timeline_in_f"] + 2, p["timeline_out_f"] - 6, 6):
            cap.set(cv2.CAP_PROP_POS_FRAMES, fr); ok, im = cap.read()
            if ok: v.append(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).mean())
        if v: brilho[p["n"]] = sum(v) / len(v)
ren = [(orig, seg) for seg, orig in NOMES.items() if orig != seg and not seg.endswith((".m4a",)) and "Wiloso" not in seg]
fv = P["fade_video_f"]; fo = round(M["fade_out_s"] * FPS)
C = f"""# Checklist — o que conferir/aplicar no Premiere

Sequência **{S['largura']}×{S['altura']} (vertical), {FPS} fps, {S['duracao_s']:.1f} s ({DUR} quadros)**. Timecodes = timeline.
Trilhas: **V1** takes · **V2** logo · **A1** música (áudio da câmera não entra).

## 1. Importar
- [ ] Copie para a pasta dos vídeos o arquivo **`{M['arquivo_xml'] if 'arquivo_xml' in M else 'Wiloso_Y_Leslita_audio.m4a'}`** (entregue junto: é o áudio extraído de `Wiloso Y Leslita.mp4` com ffmpeg, sem recompressão).
""" + "".join(f"- [ ] Renomeie (uma cópia, se preferir) `{o}` → **`{s}`** (o Premiere recusa alguns caracteres no XML).\n" for o, s in ren) + f"""- [ ] Arquivo → Importar → `sequencia.xml`. No "Link Media", aponte a pasta com tudo (os vídeos da raiz e os da pasta `dj/` precisam estar acessíveis; *Align by: File Name*).

## 2. Rotação (os originais foram gravados em pé e estão deitados)
- [ ] Rotation **90**: {', '.join(f"#{p['n']} {p['clipe']} ({tc(p['timeline_in_f'])})" for p in pl if p['rotacao'] == 'cw')}
- [ ] Rotation **−90**: {', '.join(f"#{p['n']} {p['clipe']} ({tc(p['timeline_in_f'])})" for p in pl if p['rotacao'] == 'ccw')}
- Scale 100% (girado, cada clipe tem exatamente 1080×1920). Se um grupo vier de cabeça para baixo, inverta o sinal (90 ↔ −90).

## 3. Fim do vídeo e logo
- [ ] Último take (#{pl[-1]['n']} {pl[-1]['clipe']}) escurece para preto: {tc(CF - fv)} → {tc(CF)} (Cross Dissolve/Dip to Black no fim do clipe).
"""
if L:
    C += f"""- [ ] Logo `{L['arquivo']}` na **V2**, de {tc(L['in_f'])} a {tc(L['out_f'])} (últimos {L['duracao_s']:.0f} s), **centralizada**, Scale {100 * L['escala']:.0f}% (tamanho original: 515×307 px), sobre o **preto**.
- [ ] Fade in da logo: {tc(L['in_f'])} → {tc(L['in_f'] + L['fade_in_f'])} (Cross Dissolve no início do clipe). Se não vier, keyframes de Opacity 0% → 100%.
- A logo é **clara (creme) com fundo transparente**: aparece bem sobre o preto, não foi preciso fundo claro.
- Se quiser a logo maior, suba o Scale (ex.: 150%); como é um PNG de 515 px, acima disso pode perder nitidez.
"""
C += f"""
## 4. Música
- [ ] A1: `{'Wiloso_Y_Leslita_audio.m4a'}` a partir de {M['in_s']:.3f} s da faixa (XML: quadro {round(M['in_s'] * FPS)} = {round(M['in_s'] * FPS) / FPS:.3f} s), volume {M['volume_livre_db']} dB, até o fim (inclusive sob a logo).
- [ ] Fade-out da música: {tc(DUR - fo)} → {tc(DUR)}. Se não vier, keyframes de volume.
- Cortes nas batidas (106,5 BPM). O fim do último take ({tc(CF)}) fica 0,19 s antes da batida, para a logo ter exatamente 3 s (ali é um fade, não um corte seco).

## 5. Textos / velocidade
- Sem texto na tela (você aplica no Premiere), por isso não há .srt. Sem alteração de velocidade.

## 6. Cor (não vai no XML)
- [ ] Boteco à noite, luz quente. Lumetri leve na sequência toda (contraste e tons de pele), mantendo o tom âmbar.
"""
if brilho:
    o = sorted(brilho.items(), key=lambda kv: kv[1])
    C += (f"- [ ] Brilho médio por plano (0–255): {', '.join(f'#{n} {b:.0f}' for n, b in sorted(brilho.items()))}. "
          f"Mais escuros: {', '.join(f'#{n}' for n, _ in o[:3])} (takes do DJ, pedem +exposição); mais claros: {', '.join(f'#{n}' for n, _ in o[-2:])}.\n")
open(os.path.join(out, "checklist_premiere.md"), "w").write(C)
print("ok")

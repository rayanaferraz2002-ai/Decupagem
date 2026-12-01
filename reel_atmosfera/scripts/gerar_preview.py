"""preview.mp4 do Reel horizontal (ffmpeg, a partir dos originais): rotação quando o clipe foi gravado em pé,
preenchimento 16:9 (clipes em pé: faixa recortada na altura y_centro), fusões (dissolve) e fade final; música com fade-out.
Uso: python3 -I gerar_preview.py plano.json pasta_originais musica.mp4 saida.mp4"""
import json, os, subprocess, sys, tempfile
P = json.load(open(sys.argv[1])); orig, musica, saida = sys.argv[2:5]
S = P["sequencia"]; FPS = S["fps"]; W, H = S["largura"], S["altura"]; D = P["dissolve_f"]; h = D // 2
tmp = tempfile.mkdtemp(prefix="prevreel_"); pl = P["planos"]


def seg(p, pre, pos, i):
    nf = p["timeline_out_f"] - p["timeline_in_f"] + pre + pos
    rot = {"cw": "transpose=1,", "ccw": "transpose=2,"}.get(p["rotacao"], "")
    if rot:  # em pé: largura do quadro = W; recorta faixa 16:9 centrada em y_centro
        vf = f"{rot}scale={W}:-2,crop={W}:{H}:0:'min(max(ih*{p['y_centro']}-{H}/2,0),ih-{H})'"
    else:
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    o = os.path.join(tmp, f"{i:02d}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{p['in_s'] - pre / FPS:.4f}", "-i", os.path.join(orig, p["arquivo"]), "-an",
                    "-vf", f"{vf},fps={FPS},setsar=1", "-frames:v", str(nf), "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                    "-pix_fmt", "yuv420p", o], check=True)
    return o, nf


grupos, g = [], []
for i, p in enumerate(pl):
    if p["transicao_entrada"] == "dissolve" and g: grupos.append(g); g = []
    g.append(i)
grupos.append(g)
arqs = []
for gi, g in enumerate(grupos):
    lst = os.path.join(tmp, f"g{gi}.txt"); tot = 0
    with open(lst, "w") as f:
        for k, i in enumerate(g):
            o, nf = seg(pl[i], h if (k == 0 and gi > 0) else 0, h if (k == len(g) - 1 and gi < len(grupos) - 1) else 0, i)
            tot += nf; f.write(f"file '{o}'\n")
    go = os.path.join(tmp, f"g{gi}.mp4"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", go], check=True)
    arqs.append((go, tot))
inp = sum([["-i", a] for a, _ in arqs], []); fc, last, acc = [], "[0:v]", arqs[0][1]
for k in range(1, len(arqs)):
    fc.append(f"{last}[{k}:v]xfade=transition=fade:duration={D / FPS:.4f}:offset={(acc - D) / FPS:.4f}[x{k}]"); last = f"[x{k}]"; acc += arqs[k][1] - D
d = S["duracao_f"] / FPS; fv = P["fade_video_f"] / FPS; M = P["musica"]
fc.append(f"{last}trim=end_frame={S['duracao_f']},fade=t=out:st={d - fv:.4f}:d={fv:.4f}[v]")
fc.append(f"[{len(arqs)}:a]atrim=start={M['in_s']}:duration={d:.4f},asetpts=PTS-STARTPTS,volume={M['volume_fala_db']}dB,"
          f"afade=t=out:st={d - M['fade_out_s']:.4f}:d={M['fade_out_s']}[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-i", musica, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-r", str(FPS),
                "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida], check=True)
print("ok", saida)

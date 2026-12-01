"""preview.mp4 do mosaico (ffmpeg): recorta/escala cada clipe original para o seu quadro (com a velocidade do plano)
e monta a grade (xstack). Áudio: música + ambiente (som real dos clipes indicados) + efeitos sintetizados.
Uso: python3 -I gerar_preview.py plano.json pasta_originais musica.mp4 saida.mp4 [sfx.wav]"""
import json, subprocess, sys
P = json.load(open(sys.argv[1])); orig, musica, saida = sys.argv[2:5]; sfx = sys.argv[5] if len(sys.argv) > 5 else None
S = P["sequencia"]; FPS = S["fps"]; d = S["duracao_s"]; Q = P["quadros"]; M = P["musica"]
args, fc = [], []
for i, q in enumerate(Q):
    v = q.get("velocidade", 1.0)
    args += ["-ss", f"{q['in_s']:.3f}", "-t", f"{d * v + 0.2:.3f}", "-i", f"{orig}/{q['arquivo']}"]
    fc.append(f"[{i}:v]setpts=(PTS-STARTPTS)/{v},crop={q['recorte_w']:.0f}:ih:{q['recorte_x0']:.0f}:0,scale={q['w']}:{q['h']},fps={FPS},setsar=1,"
              f"trim=end_frame={S['duracao_f']},setpts=PTS-STARTPTS[t{i}]")
lay = "|".join(f"{q['x']}_{q['y']}" for q in Q)
fv = P["fade_video_s"]
fc.append("".join(f"[t{i}]" for i in range(len(Q))) + f"xstack=inputs={len(Q)}:layout={lay},fade=t=out:st={d - fv:.3f}:d={fv}[v]")
n = len(Q); extra = []; mix = []
fc.append(f"[{n}:a]atrim=start={M['in_s']}:duration={d:.3f},asetpts=PTS-STARTPTS,volume={M['volume_db']}dB,aresample=48000,aformat=channel_layouts=stereo[mu]"); mix.append("[mu]")
k = n + 1
for c in (P.get("ambiente") or {}).get("clipes", []):  # ambiente: som real do clipe, na mesma entrada do quadro (velocidade 100%)
    q = next(q for q in Q if q["clipe"] == c)
    extra += ["-ss", f"{q['in_s']:.3f}", "-t", f"{d:.3f}", "-i", f"{orig}/{q['arquivo']}"]
    fc.append(f"[{k}:a]asetpts=PTS-STARTPTS,volume={P['ambiente']['volume_db']}dB,aresample=48000,aformat=channel_layouts=stereo[am{k}]"); mix.append(f"[am{k}]"); k += 1
if sfx:
    extra += ["-i", sfx]; fc.append(f"[{k}:a]atrim=duration={d:.3f},volume={P['sfx']['volume_db']}dB,aresample=48000,aformat=channel_layouts=stereo[fx]"); mix.append("[fx]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,afade=t=out:st={d - M['fade_out_s']:.3f}:d={M['fade_out_s']},alimiter=limit=0.95[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-i", musica, *extra, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-r", str(FPS), "-frames:v", str(S["duracao_f"]), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida], check=True)
print("ok", saida)

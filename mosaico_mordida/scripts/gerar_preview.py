"""preview.mp4 do mosaico (ffmpeg): recorta/escala cada clipe original para o seu quadro e monta a grade (xstack).
Uso: python3 -I gerar_preview.py plano.json pasta_originais musica.mp4 saida.mp4"""
import json, subprocess, sys
P = json.load(open(sys.argv[1])); orig, musica, saida = sys.argv[2:5]
S = P["sequencia"]; FPS = S["fps"]; d = S["duracao_s"]; Q = P["quadros"]; M = P["musica"]
args, fc = [], []
for i, q in enumerate(Q):
    args += ["-ss", f"{q['in_s']:.3f}", "-t", f"{d + 0.2:.3f}", "-i", f"{orig}/{q['arquivo']}"]
    fc.append(f"[{i}:v]crop={q['recorte_w']:.0f}:ih:{q['recorte_x0']:.0f}:0,scale={q['w']}:{q['h']},fps={FPS},setsar=1,"
              f"trim=end_frame={S['duracao_f']},setpts=PTS-STARTPTS[t{i}]")
lay = "|".join(f"{q['x']}_{q['y']}" for q in Q)
fv = P["fade_video_s"]
fc.append("".join(f"[t{i}]" for i in range(len(Q))) + f"xstack=inputs={len(Q)}:layout={lay},fade=t=out:st={d - fv:.3f}:d={fv}[v]")
n = len(Q)
fc.append(f"[{n}:a]atrim=start={M['in_s']}:duration={d:.3f},asetpts=PTS-STARTPTS,volume={M['volume_db']}dB,"
          f"afade=t=out:st={d - M['fade_out_s']:.3f}:d={M['fade_out_s']}[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-i", musica, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-r", str(FPS), "-frames:v", str(S["duracao_f"]), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida], check=True)
print("ok", saida)

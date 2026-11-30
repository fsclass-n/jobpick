# -*- coding: utf-8 -*-
"""장면 클립(프레임 단위) → 연결 → 오디오 후처리 → 자막 포함 2-pass 인코딩 → 하이라이트·썸네일"""
import json, os, shutil, subprocess, sys
from scenes import SCENES

T = os.path.join(os.environ["TEMP"], "vid")
os.chdir(T)
FPS = 30
FONT_B = "C\\:/Windows/Fonts/malgunbd.ttf"
OUTDIR = r"E:\wi\git\jobpick\docs\video"
os.makedirs("clips", exist_ok=True)
os.makedirs("txt", exist_ok=True)
os.makedirs("s", exist_ok=True)

offs = json.load(open("rec/offsets.json", encoding="utf-8"))
if os.path.exists("rec/offsets_E.json"):
    e = json.load(open("rec/offsets_E.json", encoding="utf-8"))["E"]
    offs["E"] = e
VIDEO = {k: v["video"] for k, v in offs.items()}
START = {}
for part, v in offs.items():
    for sid, o in v["scenes"].items():
        START[sid] = (part, o["start"])
START["d13"] = ("E", offs["E"]["scenes"]["d13"]["start"]) if "E" in offs else START["d13"]

for n in range(1, 17):
    shutil.copy(os.path.join("slides", f"슬라이드{n}.PNG"), os.path.join("s", f"s{n}.png"))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print("FFMPEG FAIL:", " ".join(cmd)[:300]); print(r.stderr[-1500:]); sys.exit(1)
    return r


def overlay(idx, label, tag):
    lf, tf = f"txt/l{idx}.txt", f"txt/t{idx}.txt"
    open(lf, "w", encoding="utf-8").write(label)
    f = (f"drawtext=fontfile='{FONT_B}':textfile={lf}:x=36:y=h-80:fontsize=26:fontcolor=white:"
         f"box=1:boxcolor=0x0F1033@0.88:boxborderw=12")
    if tag:
        open(tf, "w", encoding="utf-8").write(tag)
        f += (f",drawtext=fontfile='{FONT_B}':textfile={tf}:x=36:y=h-142:fontsize=24:fontcolor=white:"
              f"box=1:boxcolor=0xFF5A3C:boxborderw=12")
    return f


ENC = ["-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", "30", "-an"]
clips = []
for i, (sid, start, dur, kind, src, label, tag, sents) in enumerate(SCENES):
    n = dur * FPS
    ov = overlay(i, label, tag)
    out = f"clips/{i:02d}_{sid}.mp4"
    vf_still = f"scale=1920:1080:flags=lanczos,fps={FPS},format=yuv420p,{ov}"
    if kind == "slide":
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", f"s/s{src}.png",
             "-vf", vf_still, "-frames:v", str(n), *ENC, out])
        clips.append(out)
    elif kind == "card":
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", "card.png",
             "-vf", vf_still, "-frames:v", str(n), *ENC, out])
        clips.append(out)
    elif kind == "trans":
        a = f"clips/{i:02d}_{sid}a.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", f"s/s{src}.png",
             "-vf", vf_still, "-frames:v", str(int(9.5 * FPS)), *ENC, a])
        # 마지막 0.5초: 슬라이드 14 → 브라우저 홈 크로스페이드
        part, off = START["d01"]
        b = f"clips/{i:02d}_{sid}b.mp4"
        ov_user = overlay(900, "일반 사용자", "")
        run(["ffmpeg", "-v", "error", "-y",
             "-loop", "1", "-framerate", str(FPS), "-t", "0.5", "-i", f"s/s{src}.png",
             "-ss", f"{off + 0.4:.3f}", "-t", "1.0", "-i", VIDEO[part],
             "-filter_complex",
             f"[0:v]scale=1920:1080,fps={FPS},format=yuv420p[a];"
             f"[1:v]fps={FPS},scale=1920:1080:flags=lanczos,format=yuv420p,trim=duration=0.5,setpts=PTS-STARTPTS[b];"
             f"[a][b]xfade=transition=fade:duration=0.5:offset=0,format=yuv420p,{ov}[v]",
             "-map", "[v]", "-frames:v", str(int(0.5 * FPS)), *ENC, b])
        clips += [a, b]
    else:  # demo
        part, off = START[sid]
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{off:.3f}", "-i", VIDEO[part],
             "-vf", f"fps={FPS},tpad=stop_mode=clone:stop_duration=3,{vf_still}",
             "-frames:v", str(n), *ENC, out])
        clips.append(out)
    print("clip", sid)

with open("concat.txt", "w", encoding="utf-8") as f:
    for c in clips:
        f.write(f"file '{c}'\n")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt", "-c", "copy", "video_nosub.mp4"])
r = run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
         "stream=nb_read_frames", "-of", "csv=p=0", "video_nosub.mp4"])
print("frames:", r.stdout.strip(), "(expect 18000)")

# 오디오 후처리: 저역 제거 · 부드러운 압축 · 3kHz 명료도 · -16 LUFS
run(["ffmpeg", "-v", "error", "-y", "-i", "narration_raw.wav", "-af",
     "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=10:release=200,"
     "equalizer=f=3000:t=q:w=1:g=2,loudnorm=I=-16:TP=-1.5:LRA=11",
     "-ar", "48000", "-ac", "2", "-t", "600", "narration.wav"])

# 최종 2-pass (자막 번인)
sub = ("subtitles=jobpick_final.srt:original_size=1920x1080:fontsdir='C\\:/Windows/Fonts':"
       "force_style='FontName=Malgun Gothic,FontSize=40,Bold=1,PrimaryColour=&HFFFFFF&,OutlineColour=&H99000000&,"
       "BorderStyle=3,Outline=6,Shadow=0,Alignment=2,MarginV=46'")
X264 = ["-c:v", "libx264", "-preset", "slow", "-profile:v", "high", "-r", "30", "-b:v", "1050k", "-maxrate", "3000k",
        "-bufsize", "6000k", "-pix_fmt", "yuv420p", "-x264-params", "keyint=150:min-keyint=30"]
for p in (1, 2):
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", "video_nosub.mp4", "-i", "narration.wav", "-vf", sub, *X264,
           "-pass", str(p), "-passlogfile", "x264log"]
    if p == 1:
        cmd += ["-an", "-f", "null", "NUL"]
    else:
        cmd += ["-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2", "-metadata:s:a:0", "language=kor",
                "-t", "600", "-movflags", "+faststart", "jobpick_final.mp4"]
    run(cmd)
    print("pass", p, "done")

os.makedirs(OUTDIR, exist_ok=True)
run(["ffmpeg", "-v", "error", "-y", "-ss", "195", "-t", "60", "-i", "jobpick_final.mp4", "-vf", "scale=1280:-2",
     "-c:v", "libx264", "-b:v", "1000k", "-maxrate", "2000k", "-bufsize", "4000k", "-c:a", "aac", "-b:a", "96k",
     "-movflags", "+faststart", "jobpick_highlight.mp4"])
run(["ffmpeg", "-v", "error", "-y", "-ss", "197.4", "-i", "jobpick_final.mp4", "-frames:v", "1", "video-thumbnail.png"])
print("size MB:", os.path.getsize("jobpick_final.mp4") / 1e6, os.path.getsize("jobpick_highlight.mp4") / 1e6)

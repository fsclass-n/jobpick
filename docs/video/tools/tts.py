# -*- coding: utf-8 -*-
"""문장 단위 합성 → 장면 시간에 맞는 속도 선택 → 600초 트랙 믹스 + 자막(SRT) 생성"""
import asyncio, hashlib, json, os, subprocess, sys, wave
import numpy as np
import edge_tts
from scenes import SCENES

VOICE = "ko-KR-HyunsuMultilingualNeural"
PITCH = "-2Hz"
GAP = 0.35       # 문장 사이 쉼
LEAD = 0.30      # 장면 시작 후 첫 음성까지
TAIL = 0.45      # 장면 끝 여유
RATES = [-6, -3, 0, 4, 8]
SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "tts_cache")
os.makedirs(CACHE, exist_ok=True)


def ffprobe_dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


async def synth(text, rate):
    key = hashlib.md5(f"{VOICE}|{rate}|{PITCH}|{text}".encode()).hexdigest()[:16]
    path = os.path.join(CACHE, key + ".mp3")
    if not os.path.exists(path):
        for attempt in range(4):
            try:
                await edge_tts.Communicate(text, VOICE, rate=f"{rate:+d}%", pitch=PITCH).save(path)
                break
            except Exception as e:
                print("retry", attempt, e)
                await asyncio.sleep(2)
    return path


async def plan():
    timeline = []   # {scene, start, dur, text, file}
    report = []
    for sid, start, dur, kind, src, label, tag, sents in SCENES:
        if not sents:
            continue
        chosen = None
        for rate in RATES:
            files = await asyncio.gather(*[synth(s, rate) for s in sents])
            durs = [ffprobe_dur(f) for f in files]
            total = LEAD + sum(durs) + GAP * (len(sents) - 1) + TAIL
            if total <= dur:
                chosen = (rate, files, durs, total)
                break
        if chosen is None:
            chosen = (RATES[-1], files, durs, total)
            print("!! OVERFLOW", sid, round(total, 2), ">", dur)
        rate, files, durs, total = chosen
        t = start + LEAD
        for s, f, d in zip(sents, files, durs):
            timeline.append({"scene": sid, "start": round(t, 3), "dur": round(d, 3), "text": s, "file": f})
            t += d + GAP
        report.append((sid, dur, round(total, 1), rate))
    return timeline, report


def decode(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def mix(timeline, out_wav):
    total = np.zeros(int(600.5 * SR), dtype=np.float32)
    for it in timeline:
        a = decode(it["file"])
        i = int(it["start"] * SR)
        total[i:i + len(a)] += a
    total = np.clip(total, -1, 1)
    st = np.stack([total, total], axis=1)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


def chunks(text, limit=18):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > limit:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    # 너무 짧은 마지막 줄은 앞과 합치지 않고 그대로 둔다(한 줄 18자 원칙)
    return lines


def fmt(t):
    h, m = int(t // 3600), int(t % 3600 // 60)
    s = t % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def write_srt(timeline, path):
    n, out = 1, []
    for it in timeline:
        cs = chunks(it["text"])
        w = [len(c.replace(" ", "")) for c in cs]
        tot = sum(w)
        t = it["start"]
        span = it["dur"] + 0.15
        for c, k in zip(cs, w):
            d = span * k / tot
            out.append(f"{n}\n{fmt(t)} --> {fmt(t + d)}\n{c}\n")
            n += 1
            t += d
    open(path, "w", encoding="utf-8").write("\n".join(out))
    return n - 1


if __name__ == "__main__":
    timeline, report = asyncio.run(plan())
    for r in report:
        print(r)
    json.dump(timeline, open(os.path.join(HERE, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    mix(timeline, os.path.join(HERE, "narration_raw.wav"))
    print("subtitle cues:", write_srt(timeline, os.path.join(HERE, "jobpick_final.srt")))
    print("sentences:", len(timeline))

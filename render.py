"""Adds an American female voice-over to each video in scripts.txt. Output: out/NUMBER.mp4"""
import pathlib, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VOICE = "af_bella"
CTA = "Want the full recipe? It's in the first comment below!"
REELS = "https://github.com/omarelazri2007-source/food-reels/releases/download/reels/"
OUT = pathlib.Path("out"); OUT.mkdir(exist_ok=True)

def run(*a):
    return subprocess.run([str(x) for x in a], check=True, capture_output=True, text=True).stdout.strip()

def length(f):
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f))

def voice(k, lines, wav):
    rate, out = 24000, [np.zeros(int(24000 * 0.15), dtype=np.float32)]
    for line in lines:
        audio, rate = k.create(line, voice=VOICE, speed=1.05, lang="en-us")
        out += [audio.astype(np.float32), np.zeros(int(rate * 0.18), dtype=np.float32)]
    sf.write(wav, np.concatenate(out), rate)

def render(k, item):
    n = item["id"]; src, wav, dst = OUT / f"{n}.src.mp4", OUT / f"{n}.wav", OUT / f"{n}.mp4"
    if item["path"].startswith("reel:"):  # A finished reel gets a new voice.
        run("curl", "-fsSL", "--retry", "3", "-o", src, f"{REELS}{item['path'][5:]}.mp4")
    for size in () if src.exists() else ("large", "medium"):
        try:
            run("curl", "-fsSL", "--retry", "3", "-A", "Mozilla/5.0", "-o", src, f"https://cdn.pixabay.com/video/{item['path']}_{size}.mp4"); break
        except subprocess.CalledProcessError:
            if size == "medium": raise
    voice(k, [item["hook"], item["appeal"], CTA], wav)
    total = length(wav) + 0.6
    # Short clips are slowed down to the length of the voice, so nothing loops or jumps.
    slow = max(1.0, total / max(length(src) - 0.1, 1))
    if slow > 2.4:
        raise RuntimeError("clip too short")
    vf = "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,unsharp=5:5:0.5"
    vf += f",setpts={slow:.4f}*PTS,minterpolate=fps=30:mi_mode=blend" if slow > 1.02 else ",fps=30"
    run("ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", wav, "-t", f"{total:.2f}",
        "-map", "0:v:0", "-map", "1:a:0", "-vf", vf + ",tpad=stop_mode=clone:stop_duration=1,format=yuv420p",
        "-af", "loudnorm=I=-15:TP=-1.5,apad", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-movflags", "+faststart", dst)
    if abs(length(dst) - total) > 0.5:
        raise RuntimeError("wrong length")
    src.unlink(); wav.unlink()

if __name__ == "__main__":
    k = Kokoro("k.onnx", "v.bin"); bad = []
    lines = [l for l in open("scripts.txt", encoding="utf-8").read().splitlines() if l.strip()]
    for line in lines:
        item = dict(zip(("id", "path", "dish", "hook", "appeal"), line.split("|")))
        try:
            render(k, item); print("ok", item["id"], flush=True)
        except Exception as e:
            bad.append(item["id"]); print("FAILED", item["id"], getattr(e, "stderr", "") or e, flush=True)
    print("failed:", bad)
    sys.exit(1 if len(bad) > 8 else 0)

import os, json, subprocess
import numpy as np
from scipy.io import wavfile

WORK = os.environ.get("WORK") or os.getcwd()
if os.environ.get("FFMPEG_DIR"):
    os.environ["PATH"] = os.environ["FFMPEG_DIR"] + os.pathsep + os.environ.get("PATH", "")
os.chdir(WORK)

SR = 44100
tl = json.load(open("out/timeline.json", encoding="utf-8"))
T = tl["T0"]
END = tl["END"]
TR = tl["T_REVEAL"]  # 26.47s

SEGS_TIMING = [
    ("S01", 0.00, 2.35),
    ("S02", 2.35, 3.65),
    ("S03", 3.65, 6.55),
    ("S04", 6.55, 8.05),
    ("S05", 8.05, 11.15),
    ("S06", 11.15, 14.55),
    ("S07", 14.55, 16.88),
    ("S08", 16.88, 18.85),
    ("S09", 18.85, 20.88),
    ("S10", 20.88, 23.90),
    ("S11", 23.90, 26.47),
    ("S12", 26.47, 28.40),
    ("G1",  28.40, 37.08),
    ("S16", 37.08, 38.95),
    ("S17", 38.95, 40.97),
    ("S18", 40.97, END),
]

def rd_mono(p, dur=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", p]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    res = subprocess.run(cmd, capture_output=True)
    if res.returncode != 0 or not res.stdout:
        return np.zeros(0, dtype=np.float64)
    return np.frombuffer(res.stdout, np.float32).astype(np.float64)

def wr(p, a):
    wavfile.write(p, SR, a.astype(np.float32))

def mix_sfx_builtin(out_path, total_dur, sfx_items):
    """内置 peak/onset 精确对齐音效混音（零 soundfile 依赖）"""
    buf = np.zeros(int(total_dur * SR) + SR, dtype=np.float64)
    for path, t_target, mode, gain in sfx_items:
        sx = rd_mono(path)
        if len(sx) == 0:
            continue
        pk_s = np.abs(sx).max()
        if pk_s > 1e-4:
            sx = sx / pk_s * gain
        if mode == "peak":
            anchor = int(np.argmax(np.abs(sx)))
        else:
            nz = np.where(np.abs(sx) > 0.05 * gain)[0]
            anchor = int(nz[0]) if len(nz) > 0 else 0
        st = int(t_target * SR) - anchor
        src_st = max(0, -st)
        dst_st = max(0, st)
        n_copy = min(len(sx) - src_st, len(buf) - dst_st)
        if n_copy > 0:
            buf[dst_st:dst_st + n_copy] += sx[src_st:src_st + n_copy]
    wr(out_path, np.clip(buf[:int(total_dur * SR)], -0.98, 0.98))

def align_bgm_direct(src_bgm, out_bgm, bgm_drop_sec, target_reveal_sec, total_dur):
    """当 BGM Drop 晚于产品登场点时，直接从 Drop - T_REVEAL 切入实现毫秒级无接缝踩点"""
    bgm_ss = max(0.0, bgm_drop_sec - target_reveal_sec)
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-y",
        "-ss", f"{bgm_ss:.3f}", "-i", src_bgm, "-t", f"{total_dur + 1.0:.3f}",
        "-ar", str(SR), "-ac", "2", out_bgm
    ], check=True)

# 1. Build original H3 clip audio track (with 30ms fade in/out per clip)
orig = np.zeros(int(END * SR) + SR, dtype=np.float64)
loaded = 0
fade_n = int(SR * 0.03)
for name, t0, t1 in SEGS_TIMING:
    if name == "G1":
        continue
    dur = t1 - t0
    x = rd_mono(f"clips/{name}.mp4", dur=dur)
    if len(x) == 0:
        print(f"  [WARN] {name} has no audio stream")
        continue
    loaded += 1
    # Normalize each clip's soundscape mildly so quiet & loud clips balance well
    pk = np.abs(x).max()
    if pk > 1e-4:
        x = x / pk * 0.55
    if len(x) > fade_n * 2:
        x[:fade_n] *= np.linspace(0.0, 1.0, fade_n)
        x[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    st = int(t0 * SR)
    ed = min(len(orig), st + len(x))
    orig[st:ed] += x[:ed - st]

orig = orig[:int(END * SR)]
wr("out/clip_orig_sfx.wav", orig)
print(f"Original H3 clip audio extracted: {loaded}/15 clips")

# 2. Mix VO + Transition SFX + Original H3 Clip Audio + Louder BGM (Drop aligned to TR)
# v2 BGM levels raised from (0.28 / 0.34 / 0.46) -> (0.44 / 0.56 / 0.78), gentler ducking (ratio=2.8)
flt = (
    f"[2:a]aformat=sample_rates={SR}:channel_layouts=stereo,"
    f"volume='if(lt(t,2.3),0.44,if(lt(t,{TR - 0.04:.3f}),0.56,0.78))':eval=frame,"
    f"afade=t=in:st=0:d=0.35,afade=t=out:st={END - 1.4:.3f}:d=1.4,atrim=0:{END:.3f}[bgm];"
    "[0:a]asplit[vo1][vo2];"
    "[bgm][vo1]sidechaincompress=threshold=0.04:ratio=2.8:attack=18:release=320[bgd];"
    "[vo2]aformat=channel_layouts=stereo[vos];"
    "[1:a]aformat=channel_layouts=stereo,volume=0.95[sfx];"
    "[3:a]aformat=channel_layouts=stereo,volume=0.45[orig];"
    f"[vos][sfx][bgd][orig]amix=inputs=4:normalize=0:duration=longest,"
    f"loudnorm=I=-14:TP=-1.5:LRA=9,atrim=0:{END:.3f}[a]"
)

subprocess.run([
    "ffmpeg", "-nostdin", "-v", "error", "-y",
    "-i", "out/vo.wav",
    "-i", "out/sfx.wav",
    "-i", "out/bgm_aligned.wav",
    "-i", "out/clip_orig_sfx.wav",
    "-filter_complex", flt, "-map", "[a]", "-ar", str(SR), "out/audio_v2.wav"
], check=True)

OUT_MP4 = "out/天士力鱼油_阿炎横屏_成片_v2.mp4"
subprocess.run([
    "ffmpeg", "-nostdin", "-v", "error", "-y",
    "-i", "out/video_noaudio.mp4", "-i", "out/audio_v2.wav",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT_MP4
], check=True)
print("Muxed:", OUT_MP4)

ebur = subprocess.run(
    ["ffmpeg", "-nostdin", "-i", OUT_MP4, "-af", "ebur128", "-f", "null", "-"],
    capture_output=True, text=True
).stderr
for line in ebur.splitlines()[-12:]:
    if any(k in line for k in ("I:", "LRA:", "Peak:", "Summary:")):
        print("QA_AUDIO_V2:", line.strip())

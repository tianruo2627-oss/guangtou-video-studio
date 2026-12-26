import sys, os, json, math, subprocess
WORK = os.environ.get("WORK") or os.getcwd()
if os.environ.get("FFMPEG_DIR"):
    os.environ["PATH"] = os.environ["FFMPEG_DIR"] + os.pathsep + os.environ.get("PATH", "")
os.environ["WORK"] = WORK
if not os.environ.get("FONT_PATH"):
    for _c in (r"C:\Windows\Fonts\msyhbd.ttc", "/System/Library/Fonts/PingFang.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"):
        if os.path.exists(_c):
            os.environ["FONT_PATH"] = _c
            break
os.environ.setdefault("FONT_IDX", "0")

sys.path.insert(0, os.path.join(WORK, "scripts"))
os.chdir(WORK)

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import build as B
import gridgrp as G
from build import W, H, FPS, push, enter, exit_fx, subtitle, eb, eo

hz = B.hz
OUT = os.path.join(WORK, "out")
os.makedirs(OUT, exist_ok=True)

# 0. Polish card_90.png so red circle doesn't touch ">90%"
def fix_card_90():
    FONT_BD = r"C:\Windows\Fonts\msyhbd.ttc"
    FONT_RG = r"C:\Windows\Fonts\msyh.ttc"
    CW, CH = 640, 760
    im = Image.new("RGB", (CW, CH), (248, 251, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, CW, 155), fill=(18, 62, 148))
    d.rectangle((0, 155, CW, 165), fill=(255, 196, 36))
    f_title = ImageFont.truetype(FONT_BD, 46)
    f_sub = ImageFont.truetype(FONT_RG, 28)
    f_sm = ImageFont.truetype(FONT_BD, 30)
    f_num = ImageFont.truetype(FONT_BD, 60)
    d.text(((CW - d.textlength("核心起效成分占比", font=f_title)) / 2, 30), "核心起效成分占比", font=f_title, fill=(255, 255, 255))
    d.text(((CW - d.textlength("EPA + DHA 实测高含量", font=f_sub)) / 2, 95), "EPA + DHA 实测高含量", font=f_sub, fill=(195, 228, 255))
    cx, cy, r, ri = CW // 2, 375, 162, 108
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(220, 232, 248))
    d.pieslice((cx - r, cy - r, cx + r, cy + r), start=-90, end=240, fill=(28, 118, 238))
    d.pieslice((cx - r, cy - r, cx + r, cy + r), start=240, end=270, fill=(255, 192, 24))
    d.ellipse((cx - ri, cy - ri, cx + ri, cy + ri), fill=(248, 251, 255))
    d.ellipse((cx - ri - 6, cy - ri - 6, cx + ri + 6, cy + ri + 6), outline=(235, 38, 38), width=7)
    d.text((cx - d.textlength(">90%", font=f_num) / 2, cy - 46), ">90%", font=f_num, fill=(220, 32, 32))
    d.text((cx - d.textlength("EPA + DHA", font=f_sm) / 2, cy + 28), "EPA + DHA", font=f_sm, fill=(20, 62, 140))
    d.rounded_rectangle((60, 585, CW - 60, 685), radius=24, fill=(230, 242, 255), outline=(45, 120, 230), width=3)
    d.text(((CW - d.textlength("每粒实打实核心营养", font=f_sm)) / 2, 615), "每粒实打实核心营养", font=f_sm, fill=(18, 62, 148))
    im.save(os.path.join(WORK, "cards", "card_90.png"))

fix_card_90()

# 1. Timeline (synced to full_vo.wav 43.733s)
END = 44.30
SEGS = [
    # (name, t0, t1, clip_ss, tr_in, tr_out, subs_list)
    ("S01", 0.00, 2.35, 0.00, "hard",  "hard",  [
        (0.05, 2.32, [("这才是你", 0), ("体脂", 1), ("一直下不去的", 0), ("真正元凶", 1)])
    ]),
    ("S02", 2.35, 3.65, 0.00, "hard",  "hard",  []),  # Split title handles "今天我们讲 | 鱼油"
    ("S03", 3.65, 6.55, 0.00, "hard",  "hard",  [
        (3.68, 5.10, [("明明体重还没到", 0), ("160", 1)]),
        (5.10, 6.52, [("肚子却鼓得像", 0), ("怀了孕", 1), ("一样", 0)]),
    ]),
    ("S04", 6.55, 8.05, 0.00, "zoom",  "hard",  [
        (6.58, 8.02, [("那", 0), ("鱼油", 1), ("真得重视起来", 0)])
    ]),
    ("S05", 8.05, 11.15, 0.00, "white", "hard", [
        (8.08, 9.45, [("鱼油里的", 0), ("Omega-3", 1)]),
        (9.45, 11.12, [("是身体参与", 0), ("代谢", 1), ("的关键营养", 0)]),
    ]),
    ("S06", 11.15, 14.55, 0.00, "black", "hard", [
        (11.18, 12.80, [("普通人就算不运动", 0)]),
        (12.80, 14.52, [("每天也至少得补", 0), ("250mg", 1)]),
    ]),
    ("S07", 14.55, 16.88, 0.00, "hard",  "hard", [
        (14.58, 16.85, [("运动量大的一天更是要补够", 0), ("1000mg", 1)])
    ]),
    ("S08", 16.88, 18.85, 0.00, "hard",  "hwhip", [
        (16.92, 18.82, [("可咱们平时天天吃", 0), ("外卖", 1), ("、", 0), ("重油重盐", 1)])
    ]),
    ("S09", 18.85, 20.88, 0.00, "hwhip", "hard", [
        (18.88, 20.85, [("大半年都吃不上几顿", 0), ("深海鱼", 1)])
    ]),
    ("S10", 20.88, 23.90, 0.00, "hard",  "hard", [
        (20.92, 22.35, [("光靠食补想吃够量", 0)]),
        (22.35, 23.86, [("普通人既", 0), ("吃不下", 1), ("也", 0), ("吃不起", 1)]),
    ]),
    ("S11", 23.90, 26.47, 0.00, "zoom",  "hard", [
        (23.94, 25.20, [("不如直接", 0), ("两粒鱼油", 1)]),
        (25.20, 26.44, [("轻松补齐日常所需", 0)]),
    ]),
    ("S12", 26.47, 28.40, 0.00, "white", "hard", [
        (26.50, 28.36, [("推荐这款常年霸榜的", 0), ("天士力鱼油", 1)])
    ]),
    ("G1",  28.40, 37.08, 0.00, "black", "hwhip", [
        (28.44, 31.26, [("有效成分", 0), ("Omega-3", 1), ("纯度高达", 0), ("97%", 1)]),
        (31.30, 34.12, [("核心起效的", 0), ("EPA和DHA", 1), ("含量超过", 0), ("90%", 1)]),
        (34.16, 37.04, [("还拿下了", 0), ("IFOS、SGS", 1), ("等多项权威认证", 0)]),
    ]),
    ("S16", 37.08, 38.95, 0.00, "hwhip", "hard", [
        (37.12, 38.92, [("关键它是", 0), ("小颗粒", 1), ("、很好吞咽", 0)])
    ]),
    ("S17", 38.95, 40.97, 0.00, "hard",  "hard", [
        (38.98, 40.94, [("而且", 0), ("没有鱼腥味", 1), ("，每天都容易坚持", 0)])
    ]),
    ("S18", 40.97, END,   0.00, "zoom",  "hard", [
        (41.00, 42.35, [("长期", 0), ("肚子顽固", 1), ("的", 0)]),
        (42.35, 44.15, [("刷到有货直接", 0), ("多囤几件", 1)]),
    ]),
]

T0 = {s[0]: s[1] for s in SEGS}
T_REVEAL = T0["S12"]
T_LINE2 = 0.62
T_KEY = T0["S02"] + 0.56
T_S14 = 31.30
T_S15 = 34.15

tl = {
    "END": END,
    "T0": T0,
    "T_REVEAL": T_REVEAL,
    "t_line2": T_LINE2,
    "t_key": T_KEY,
    "t_s14": T_S14,
    "t_s15": T_S15,
}
with open(os.path.join(OUT, "timeline.json"), "w", encoding="utf-8") as f:
    json.dump(tl, f, ensure_ascii=False, indent=2)

# 2. Pre-render Huazi & Split Title & Compliance Badge
L1 = hz.render_line([("体脂下不去的", 64, "white", 0.12)])
L2 = hz.render_line([("真正元凶", 118, "gold", 0.14)])

def render_split_title():
    f_t = hz.font(96)
    text = "今天我们讲"
    bbox = f_t.getbbox(text, stroke_width=6)
    pad = 30
    tw, th = bbox[2] - bbox[0] + pad * 2, bbox[3] - bbox[1] + pad * 2
    ox, oy = pad - bbox[0], pad - bbox[1]
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((ox, oy), text, font=f_t, fill=(245, 248, 255, 255), stroke_width=6, stroke_fill=(18, 16, 12, 255))
    mid = th // 2
    top_half = im.crop((0, 0, tw, mid))
    bot_half = im.crop((0, mid, tw, th))
    kw = hz.render_word("鱼油", 114, "gold", stroke=8, shear=0.12)
    return top_half, bot_half, kw, th

TITLE_TOP, TITLE_BOT, TITLE_KW, TITLE_H = render_split_title()

# Compliance small text (top-right, ~16px white with black outline)
COMP_F = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 16)
COMP_TXT = "营养膳食科普分享，个体情况因人而异"
def draw_compliance(fr):
    d = ImageDraw.Draw(fr)
    tw = d.textlength(COMP_TXT, font=COMP_F)
    d.text((W - tw - 18, 14), COMP_TXT, font=COMP_F, fill=(245, 245, 245), stroke_width=2, stroke_fill=(15, 15, 15))

# 3. Collage assets for G1 (S13, S14, S15)
fig_cut = Image.open(os.path.join(WORK, "figs", "F01_cutout.png")).convert("RGBA")
fs_sc = 630 / fig_cut.height
fig_cut = fig_cut.resize((int(fig_cut.width * fs_sc), 630), Image.LANCZOS)

card_box = B.make_card(B.card_img(os.path.join(WORK, "cards", "card_box.png")), 350, 440)[0]
card_pouch = B.make_card(B.card_img(os.path.join(WORK, "cards", "card_pouch.png")), 350, 440)[0]
card_97 = B.make_card(B.card_img(os.path.join(WORK, "cards", "card_97.png")), 350, 440)[0]
card_90 = B.make_card(B.card_img(os.path.join(WORK, "cards", "card_90.png")), 350, 440)[0]
card_cert = B.make_card(B.card_img(os.path.join(WORK, "cards", "card_cert.png")), 350, 440)[0]

def flash_card(card_im, lt_flash):
    if 0 <= lt_flash < 0.22:
        k = 1.0 - lt_flash / 0.22
        white = Image.new("RGBA", card_im.size, (255, 255, 255, 255))
        white.putalpha(card_im.getchannel("A"))
        return Image.blend(card_im, white, 0.72 * k)
    return card_im

def paste_elem(canvas, im, cx, cy, sc=1.0, al=1.0):
    if sc != 1.0:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if al < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * al))
        im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def render_g1_frame(bg_rgb, t_abs):
    fr = bg_rgb.convert("RGBA")
    lt = t_abs - T0["G1"]
    # Subtle glow behind character
    gl = G.glow((40, 150, 255), 340)
    fr.alpha_composite(gl, (W // 2 - 340, H // 2 - 310))

    # Left card: box (S13-S14) -> pouch (S15)
    if t_abs < T_S15:
        c_left = card_box
        lt_l = lt
    else:
        c_left = flash_card(card_pouch, t_abs - T_S15)
        lt_l = t_abs - T_S15
    k_l = min(1.0, lt_l / 0.32)
    lx = 235 - 320 * (1 - eb(k_l)) if lt_l < 0.32 else 235
    ly = 330 + 6 * math.sin(lt * 2.1)
    sc_l = 1.0 + (0.06 * eo((t_abs - T_S15) / 0.30) if 0 <= t_abs - T_S15 < 0.35 else 0.0)
    paste_elem(fr, c_left, lx, ly, sc=sc_l, al=min(1.0, lt_l / 0.10))

    # Right card: card_97 (S13) -> card_90 (S14) -> card_cert (S15)
    if t_abs < T_S14:
        c_right = card_97
        lt_r = max(0.0, lt - 0.12)
    elif t_abs < T_S15:
        c_right = flash_card(card_90, t_abs - T_S14)
        lt_r = t_abs - T_S14
    else:
        c_right = flash_card(card_cert, t_abs - T_S15)
        lt_r = t_abs - T_S15
    if lt >= 0.12:
        k_r = min(1.0, lt_r / 0.32)
        rx = 1045 + 320 * (1 - eb(k_r)) if lt_r < 0.32 and t_abs < T_S14 else 1045
        ry = 330 + 6 * math.sin(lt * 2.1 + 1.5)
        sc_r = 1.0 + (0.07 * eo(lt_r / 0.30) if lt_r < 0.35 else 0.0)
        paste_elem(fr, c_right, rx, ry, sc=sc_r, al=min(1.0, lt_r / 0.10))

    # Center figure cutout
    k_f = min(1.0, lt / 0.35)
    sc_f = (0.75 + 0.25 * eb(k_f)) * (1.0 + 0.015 * math.sin(lt * 2.5))
    paste_elem(fr, fig_cut, W // 2, 405, sc=sc_f, al=min(1.0, lt / 0.12))
    return fr.convert("RGB")

# 4. Preload clip frames per segment
def read_clip_frames(path, ss, n):
    dur_ = n / FPS
    cmd = [
        "ffmpeg", "-nostdin", "-v", "error", "-ss", str(ss), "-t", str(dur_ + 0.5), "-i", path,
        "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS}",
        "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"
    ]
    raw = subprocess.run(cmd, capture_output=True).stdout
    fs = [Image.frombytes("RGB", (W, H), raw[i * W * H * 3:(i + 1) * W * H * 3]) for i in range(len(raw) // (W * H * 3))]
    if not fs:
        raise RuntimeError(f"Failed to read {path}")
    while len(fs) < n:
        fs.append(fs[-1])
    return fs[:n]

# 5. Stream frames to ffmpeg encoder
out_video = os.path.join(OUT, "video_noaudio.mp4")
enc = subprocess.Popen([
    "ffmpeg", "-nostdin", "-v", "error", "-y",
    "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out_video
], stdin=subprocess.PIPE)

total_frames = int(round(END * FPS))
print(f"Rendering {total_frames} frames ({END:.2f}s) at {W}x{H}@{FPS}...")

for seg_idx, (name, t0, t1, ss, tr_in, tr_out, subs) in enumerate(SEGS):
    f0 = int(round(t0 * FPS))
    f1 = int(round(t1 * FPS)) if seg_idx + 1 < len(SEGS) else total_frames
    n_f = f1 - f0
    if name == "G1":
        src_path = os.path.join(WORK, "grid", "动态黑色网格_1280x720_60秒循环.mp4")
    else:
        src_path = os.path.join(WORK, "clips", f"{name}.mp4")
    frames = read_clip_frames(src_path, ss, n_f)
    print(f"  [{name:3s}] {t0:5.2f}s -> {t1:5.2f}s ({n_f:3d} frames) in={tr_in} out={tr_out}")

    for i in range(n_f):
        t_abs = (f0 + i) / FPS
        lt = i / FPS
        rem = (n_f - 1 - i) / FPS
        fr = frames[i]

        if name == "G1":
            fr = render_g1_frame(fr, t_abs)

        # Enter & exit transitions
        fr = enter(fr, tr_in, lt)
        fr = exit_fx(fr, tr_out, rem)

        # S01 Opening Huazi
        if name == "S01":
            rgba = fr.convert("RGBA")
            k1 = hz.ease_out((lt - 0.12) / 0.22)
            if k1 > 0:
                hz.place(rgba, L1, W * 0.45, H * 0.50, scale=1.18 - 0.18 * k1, alpha=k1, blur=10 * (1 - k1))
            k2 = (lt - T_LINE2) / 0.26
            if k2 > 0:
                e2 = eb(k2)
                hz.place(rgba, L2, W * 0.57, H * 0.64, scale=1.22 - 0.22 * min(1, e2), alpha=min(1, k2 * 2), dx=65 * (1 - e2))
            fr = rgba.convert("RGB")

        # S02 Split Title ("今天我们讲" -> splits -> "鱼油")
        if name == "S02":
            if lt < 0.08:
                fr = B.bright(fr, 0.15)
            elif lt < 0.42:
                fr = B.bright(fr, 0.25 + 0.75 * eo((lt - 0.08) / 0.34))
            rgba = fr.convert("RGBA")
            cx, cy = W // 2, int(H * 0.50)
            if lt < 0.50:
                # Glitch jitter
                jx = (18 if (i % 3 == 0) else -14) if (0.06 < lt < 0.44) else 0
                rgba.alpha_composite(TITLE_TOP, (cx - TITLE_TOP.width // 2 + jx, cy - TITLE_TOP.height))
                rgba.alpha_composite(TITLE_BOT, (cx - TITLE_BOT.width // 2 - jx, cy))
            else:
                sp = eo((lt - 0.50) / 0.16)
                gap = int(TITLE_H * 0.34 * sp)
                rgba.alpha_composite(TITLE_TOP, (cx - TITLE_TOP.width // 2, cy - TITLE_TOP.height - gap))
                rgba.alpha_composite(TITLE_BOT, (cx - TITLE_BOT.width // 2, cy + gap))
                if lt >= 0.56:
                    kk = (lt - 0.56) / 0.24
                    sc_k = 0.45 + 0.55 * eb(kk)
                    hz.place(rgba, TITLE_KW, cx, cy + 4, scale=sc_k, alpha=min(1.0, kk * 3))
            fr = rgba.convert("RGB")

        # Subtitles
        for s_st, s_ed, parts in subs:
            if s_st <= t_abs < s_ed:
                slt = t_abs - s_st
                pop = 0.90 + 0.10 * eb(slt / 0.14) if slt < 0.14 else 1.0
                subtitle(fr, parts, big=False, pop=pop, ycen=H * 0.905)
                break

        # Top-right compliance text
        draw_compliance(fr)
        enc.stdin.write(fr.tobytes())

enc.stdin.close()
ret = enc.wait()
if ret != 0:
    raise RuntimeError(f"ffmpeg encode failed: {ret}")
print("Rendered successfully:", out_video)

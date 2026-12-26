import os, sys, json, math, shutil, subprocess
import numpy as np
from scipy.io import wavfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def _resolve_pack():
    for cand in [
        os.environ.get("PACK"),
        os.path.join(os.environ.get("VIDEO_STUDIO_ROOT", ""), "pack") if os.environ.get("VIDEO_STUDIO_ROOT") else None,
        os.path.join(os.path.expanduser("~"), "ai-video-studio", "pack"),
        os.path.join(os.path.expanduser("~"), "学员素材包"),
    ]:
        if cand and os.path.isdir(os.path.join(cand, "脚本")):
            return cand
    raise FileNotFoundError("未找到素材包 PACK，请设置环境变量 PACK 或运行仓库 install 脚本。")


def _pick_font(env_key, cands):
    p = os.environ.get(env_key)
    if p and os.path.exists(p):
        return p
    for c in cands:
        if os.path.exists(c):
            return c
    return cands[0]


WORK = os.environ.get("WORK") or os.getcwd()
PACK = _resolve_pack()
if os.environ.get("FFMPEG_DIR"):
    os.environ["PATH"] = os.environ["FFMPEG_DIR"] + os.pathsep + os.environ.get("PATH", "")

FONT_BD = _pick_font("FONT_PATH", [
    r"C:\Windows\Fonts\msyhbd.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc",
])
FONT_RG = _pick_font("FONT_REG_PATH", [
    r"C:\Windows\Fonts\msyh.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
])

os.makedirs(os.path.join(WORK, "scripts"), exist_ok=True)
os.makedirs(os.path.join(WORK, "cards"), exist_ok=True)
os.makedirs(os.path.join(WORK, "figs"), exist_ok=True)

# 1. Copy helper scripts from PACK and patch FIDX for Windows msyhbd.ttc
for fn in ["huazi.py", "build.py", "gridgrp.py", "transitions.py", "sfxmix.py"]:
    shutil.copy2(os.path.join(PACK, "脚本", fn), os.path.join(WORK, "scripts", fn))

hz_p = os.path.join(WORK, "scripts", "huazi.py")
txt = open(hz_p, "r", encoding="utf-8").read()
txt = txt.replace(
    'FONT = os.environ.get("FONT_PATH", "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc")  # 换机器时用环境变量 FONT_PATH 指向中文粗体字体\nFIDX = 2  # SC',
    'FONT = os.environ.get("FONT_PATH", r"C:\\Windows\\Fonts\\msyhbd.ttc")\nFIDX = int(os.environ.get("FONT_IDX", "0"))'
)
open(hz_p, "w", encoding="utf-8").write(txt)

# 2. Analyze VO pauses
sr, data = wavfile.read(os.path.join(WORK, "vo", "full_vo.wav"))
if data.ndim > 1:
    data = data.mean(axis=1)
x = data.astype(np.float64) / (np.max(np.abs(data)) + 1e-9)
dur_vo = len(x) / sr
hop = int(sr * 0.01)
rms = np.sqrt(np.mean(x[: (len(x) // hop) * hop].reshape(-1, hop) ** 2, axis=1))
quiet = rms < 0.025
pauses = []
in_q = False
st = 0
for i, q in enumerate(quiet):
    if q and not in_q:
        in_q = True; st = i
    elif not q and in_q:
        in_q = False
        if (i - st) * 0.01 >= 0.08:
            pauses.append((round(st * 0.01, 3), round(i * 0.01, 3), round((i - st) * 0.01, 3)))
if in_q:
    pauses.append((round(st * 0.01, 3), round(len(quiet) * 0.01, 3), round((len(quiet) - st) * 0.01, 3)))

print(f"VO duration: {dur_vo:.3f}s, pauses ({len(pauses)}):")
for p in pauses:
    print(f"  {p[0]:6.3f} - {p[1]:6.3f} (len {p[2]:.3f}s)")

# 3. Analyze BGM drop point (energy jump)
bsr, bdata = wavfile.read(os.path.join(WORK, "bgm", "full.wav"))
if bdata.ndim > 1:
    bdata = bdata.mean(axis=1)
bx = bdata.astype(np.float64) / (np.max(np.abs(bdata)) + 1e-9)
bdur = len(bx) / bsr
bhop = int(bsr * 0.05)
brms = np.sqrt(np.mean(bx[: (len(bx) // bhop) * bhop].reshape(-1, bhop) ** 2, axis=1))
# Print energy profile around 14-21s
print(f"\nBGM duration: {bdur:.3f}s. Energy 15.0-20.0s:")
for s10 in range(150, 200, 2):
    t = s10 / 10.0
    idx = int(t / 0.05)
    if idx < len(brms):
        bar = "#" * int(brms[idx] * 40)
        print(f"  {t:5.2f}s: {brms[idx]:.3f} {bar}")

# 4. Cutout F01 (pure white background floodfill + edge cleanup alpha<20)
src_f01 = Image.open(os.path.join(WORK, "figs", "F01_主角手持鱼油立绘.png")).convert("RGBA")
arr = np.array(src_f01)
h, w, _ = arr.shape
# Floodfill from borders for near-white pixels
rgb = arr[:, :, :3].astype(np.int16)
is_bg_cand = (rgb[:, :, 0] > 235) & (rgb[:, :, 1] > 235) & (rgb[:, :, 2] > 235)
visited = np.zeros((h, w), dtype=bool)
stack = []
for xx in range(w):
    if is_bg_cand[0, xx]: stack.append((0, xx)); visited[0, xx] = True
    if is_bg_cand[h - 1, xx]: stack.append((h - 1, xx)); visited[h - 1, xx] = True
for yy in range(h):
    if is_bg_cand[yy, 0]: stack.append((yy, 0)); visited[yy, 0] = True
    if is_bg_cand[yy, w - 1]: stack.append((yy, w - 1)); visited[yy, w - 1] = True

while stack:
    cy, cx = stack.pop()
    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
        if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg_cand[ny, nx]:
            visited[ny, nx] = True
            stack.append((ny, nx))

alpha = np.where(visited, 0, 255).astype(np.uint8)
# Slight erode & smooth alpha to kill white fringe
a_img = Image.fromarray(alpha, "L").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
a_arr = np.array(a_img)
a_arr[a_arr < 20] = 0
arr[:, :, 3] = a_arr
cut = Image.fromarray(arr, "RGBA")
bb = cut.getbbox()
if bb:
    cut = cut.crop(bb)
cut.save(os.path.join(WORK, "figs", "F01_cutout.png"))
print(f"\nSaved F01_cutout.png: {cut.size}")

# 5. Generate 5 high-res collage cards (600x760)
prod = Image.open(os.path.join(WORK, "产品原图", "天士力鱼油_正面原图.jpg")).convert("RGB")
pw, ph = prod.size

# Card 1: Real Box Crop
box_crop = prod.crop((int(pw * 0.28), int(ph * 0.06), int(pw * 0.90), int(ph * 0.58)))
box_crop.save(os.path.join(WORK, "cards", "card_box.png"))

# Card 2: Real Pouch Crop
pouch_crop = prod.crop((int(pw * 0.05), int(ph * 0.55), int(pw * 0.92), int(ph * 0.98)))
pouch_crop.save(os.path.join(WORK, "cards", "card_pouch.png"))

def make_info_card(filename, title, subtitle, main_num, sub_tag, theme="blue", mode="pure"):
    W, H = 640, 760
    im = Image.new("RGB", (W, H), (248, 251, 255))
    d = ImageDraw.Draw(im)
    # Top header gradient-ish bar
    top_c = (18, 62, 148) if theme == "blue" else (16, 86, 138)
    d.rectangle((0, 0, W, 155), fill=top_c)
    d.rectangle((0, 155, W, 165), fill=(255, 196, 36))

    f_title = ImageFont.truetype(FONT_BD, 46)
    f_sub = ImageFont.truetype(FONT_RG, 28)
    f_big = ImageFont.truetype(FONT_BD, 136)
    f_mid = ImageFont.truetype(FONT_BD, 40)
    f_sm = ImageFont.truetype(FONT_BD, 30)

    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 30), title, font=f_title, fill=(255, 255, 255))
    sw = d.textlength(subtitle, font=f_sub)
    d.text(((W - sw) / 2, 95), subtitle, font=f_sub, fill=(195, 228, 255))

    if mode == "pure":
        # Big 97% with red highlight circle
        nw = d.textlength(main_num, font=f_big)
        nx, ny = (W - nw) / 2, 235
        d.text((nx, ny), main_num, font=f_big, fill=(14, 52, 132))
        # Red circle highlight around number
        d.ellipse((nx - 35, ny - 10, nx + nw + 35, ny + 185), outline=(235, 38, 38), width=10)
        # Bottom pill bars
        d.rounded_rectangle((60, 470, W - 60, 560), radius=24, fill=(230, 242, 255), outline=(45, 120, 230), width=3)
        t1 = "nTG 型高浓缩鱼油"
        d.text(((W - d.textlength(t1, font=f_mid)) / 2, 490), t1, font=f_mid, fill=(18, 62, 148))
        d.rounded_rectangle((60, 595, W - 60, 685), radius=24, fill=(255, 246, 214), outline=(240, 168, 20), width=3)
        d.text(((W - d.textlength(sub_tag, font=f_sm)) / 2, 620), sub_tag, font=f_sm, fill=(160, 90, 0))

    elif mode == "donut":
        # Donut chart >90%
        cx, cy, r = W // 2, 375, 155
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(220, 232, 248))
        d.pieslice((cx - r, cy - r, cx + r, cy + r), start=-90, end=240, fill=(28, 118, 238))
        d.pieslice((cx - r, cy - r, cx + r, cy + r), start=240, end=270, fill=(255, 192, 24))
        ri = 96
        d.ellipse((cx - ri, cy - ri, cx + ri, cy + ri), fill=(248, 251, 255))
        f_num2 = ImageFont.truetype(FONT_BD, 72)
        nw = d.textlength(main_num, font=f_num2)
        d.text((cx - nw / 2, cy - 52), main_num, font=f_num2, fill=(220, 32, 32))
        st2 = "EPA + DHA"
        d.text((cx - d.textlength(st2, font=f_sm) / 2, cy + 32), st2, font=f_sm, fill=(20, 62, 140))
        # Red circle accent
        d.ellipse((cx - ri - 12, cy - ri - 12, cx + ri + 12, cy + ri + 12), outline=(235, 38, 38), width=7)
        d.rounded_rectangle((60, 585, W - 60, 685), radius=24, fill=(230, 242, 255), outline=(45, 120, 230), width=3)
        d.text(((W - d.textlength(sub_tag, font=f_sm)) / 2, 615), sub_tag, font=f_sm, fill=(18, 62, 148))

    elif mode == "cert":
        items = [
            ("IFOS 五星认证", "国际鱼油品质权威评级", (245, 166, 18)),
            ("SGS 权威检测", "严苛品控安全实测", (28, 126, 224)),
            ("Friend of the Sea", "海洋之友可持续深海渔源", (22, 163, 74)),
        ]
        y = 210
        for name, desc, col in items:
            d.rounded_rectangle((48, y, W - 48, y + 145), radius=24, fill=(255, 255, 255), outline=col, width=5)
            # Check badge on left
            d.ellipse((74, y + 36, 146, y + 108), fill=col)
            d.line([(92, y + 72), (106, y + 88), (130, y + 56)], fill=(255, 255, 255), width=8)
            d.text((170, y + 26), name, font=f_mid, fill=(20, 30, 50))
            d.text((170, y + 84), desc, font=f_sub, fill=(90, 105, 125))
            y += 170

    im.save(os.path.join(WORK, "cards", filename))

make_info_card("card_97.png", "Omega-3 有效纯度", "天士力大健康 · 复合鱼油", "97%", "高纯浓缩 · 剔除多余杂油", mode="pure")
make_info_card("card_90.png", "核心起效成分占比", "EPA + DHA 实测高含量", ">90%", "每粒实打实核心营养", mode="donut")
make_info_card("card_cert.png", "多项国际权威认证", "品质检测 · 安心溯源", "", "", mode="cert")

# Preview sheet of cutout + 5 cards
prev = Image.new("RGB", (1800, 420), (30, 34, 42))
items_p = [
    os.path.join(WORK, "figs", "F01_cutout.png"),
    os.path.join(WORK, "cards", "card_box.png"),
    os.path.join(WORK, "cards", "card_pouch.png"),
    os.path.join(WORK, "cards", "card_97.png"),
    os.path.join(WORK, "cards", "card_90.png"),
    os.path.join(WORK, "cards", "card_cert.png"),
]
for idx, p in enumerate(items_p):
    im = Image.open(p).convert("RGBA")
    im.thumbnail((280, 380), Image.LANCZOS)
    x0 = idx * 300 + (300 - im.width) // 2
    y0 = (420 - im.height) // 2
    prev.paste(im, (x0, y0), im)
prev.save(os.path.join(WORK, "检查记录", "拼贴素材预览.jpg"), quality=90)
print("Saved 拼贴素材预览.jpg")

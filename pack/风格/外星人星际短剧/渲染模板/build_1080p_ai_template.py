#!/usr/bin/env python3
"""外星人星际短剧 · 通用 1080p AI 超分 / Lanczos 高清成片构建模板（零硬编码跨机版）

功能：
1. 自动探测 ffmpeg / ffprobe、系统粗体中文字体与 Real-ESRGAN (ncnn-vulkan) 路径；
2. 支持单段或多段（如 A段 + B段）按精确起止时间裁剪、可选物理微裁去边角水印（如 480x854 -> 432x768）；
3. 支持两种高清升采模式：
   - --mode auto / ai      : 探测到 Real-ESRGAN 自动跑 4x AI 纹理重建再超采样下缩目标 1080p + 轻度 CAS 锐化；
   - --mode lanczos        : 纯 FFmpeg Lanczos + 轻度锐化极速出片（无独立 GPU 电脑推荐）；
4. 音轨自动 48kHz 立体声对齐 + 20ms 音频交叉淡变 + 尾声淡出 + -14 LUFS 响度标准化；
5. 2x 超采样原生 PIL 双色高亮字幕（白字黑描边 + 鎏金关键词高亮，100% 官方正字防乱码）+ 自动输出 20 格抽帧质检总览图。

用法示例：
  python build_1080p_ai_template.py --project ./projects/20261215_示例 --src-a 试片/A段_v1.mp4 --src-b 试片/B段_v1.mp4 --mode auto
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ==================== 1. 按项目修改此处配置 ====================
# 目标成片分辨率（9:16 竖屏 1080x1920；若为 16:9 横屏改为 1920, 1080）
OUT_W, OUT_H = 1080, 1920
# 物理去水印裁剪滤镜（例如 480x854 裁去边角水印为纯净 9:16 432x768；不需要裁剪设为 None）
CROP_EXPR = "crop=432:768:24:39"

# A/B 段精确起止时间（秒）与交叉淡变时长
A_START, A_END = 0.00, 14.85
B_START, B_END = 0.05, 14.90
XFADE = 0.02

# 官方正字双色字幕表：(开始秒, 结束秒, [(文本, 是否金色高亮), ...])
SUBTITLES = [
    (0.40, 2.80, [("你敢这样自律", False), ("30天", True), ("吗？", False)]),
    (3.20, 6.00, [("每天只需", False), ("10分钟", True), ("彻底重启状态", False)]),
]
# ===============================================================


def find_exe(name: str, extra_paths: list[Path]) -> Path:
    hit = shutil.which(name)
    if hit:
        return Path(hit)
    for p in extra_paths:
        if p and p.exists():
            return p
    raise FileNotFoundError(f"未找到可执行程序 {name}，请安装并加入 PATH 或通过参数指定。")


def find_realesrgan(explicit: str | None) -> Path | None:
    if explicit and Path(explicit).exists():
        return Path(explicit)
    env_p = os.environ.get("REALESRGAN_EXE")
    if env_p and Path(env_p).exists():
        return Path(env_p)
    studio_root = Path(os.environ.get("VIDEO_STUDIO_ROOT") or (Path.home() / "ai-video-studio"))
    exe_name = "realesrgan-ncnn-vulkan.exe" if os.name == "nt" else "realesrgan-ncnn-vulkan"
    cands = [
        studio_root / "tools" / "realesrgan" / exe_name,
        Path.cwd() / "tools" / "realesrgan" / exe_name,
    ]
    for c in cands:
        if c.exists():
            return c
    hit = shutil.which(exe_name)
    return Path(hit) if hit else None


def find_font() -> str:
    env_f = os.environ.get("FONT_PATH")
    if env_f and Path(env_f).exists():
        return env_f
    for c in [
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    ]:
        if Path(c).exists():
            return c
    raise FileNotFoundError("未找到中文字体，请设置环境变量 FONT_PATH 指向粗体中文字体文件。")


def render_subtitle_png(parts: list[tuple[str, bool]], out_png: Path, font_path: str, w: int, h: int) -> None:
    scale = 2
    cw, ch = w * scale, h * scale
    base_size = 63 if h >= w else 56
    font_size = base_size * scale
    stroke_w = 6 * scale
    font = ImageFont.truetype(font_path, font_size)

    tmp = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(tmp)
    widths = [int(round(tdraw.textlength(txt, font=font))) for txt, _ in parts]
    total_w = sum(widths)

    start_x = (cw - total_w) // 2
    y_pos = int(ch * (0.785 if h >= w else 0.84))

    shadow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    x = start_x
    for (txt, _), tw in zip(parts, widths):
        sdraw.text(
            (x + 4 * scale, y_pos + 6 * scale),
            txt,
            font=font,
            fill=(0, 0, 0, 185),
            stroke_width=stroke_w + 3,
            stroke_fill=(0, 0, 0, 185),
        )
        x += tw
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=4.5 * scale))

    fg = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    fdraw = ImageDraw.Draw(fg)
    x = start_x
    for (txt, is_gold), tw in zip(parts, widths):
        color = (255, 235, 56, 255) if is_gold else (255, 255, 255, 255)
        fdraw.text(
            (x, y_pos),
            txt,
            font=font,
            fill=color,
            stroke_width=stroke_w,
            stroke_fill=(10, 12, 16, 255),
        )
        x += tw

    merged = Image.alpha_composite(shadow, fg)
    merged.resize((w, h), Image.Resampling.LANCZOS).save(out_png, format="PNG")


def make_contact_sheet(ffmpeg: Path, video_path: Path, out_jpg: Path, total_dur: float, cols: int = 5, rows: int = 4) -> None:
    tmp_dir = out_jpg.parent / "_sheet_frames"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    n = cols * rows
    thumbs = []
    for i in range(n):
        ts = max(0.05, min(total_dur - 0.05, total_dur * (i + 0.5) / n))
        fp = tmp_dir / f"f_{i:02d}.jpg"
        subprocess.run(
            [str(ffmpeg), "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(video_path), "-frames:v", "1", str(fp)],
            check=True,
        )
        if fp.exists():
            thumbs.append(Image.open(fp).convert("RGB"))
    if not thumbs:
        return
    tw = 270
    th = int(round(tw * thumbs[0].height / thumbs[0].width))
    canvas = Image.new("RGB", (tw * cols, th * rows), (12, 14, 18))
    for idx, im in enumerate(thumbs):
        r, c = divmod(idx, cols)
        canvas.paste(im.resize((tw, th), Image.Resampling.LANCZOS), (c * tw, r * th))
    canvas.save(out_jpg, quality=90)
    shutil.rmtree(tmp_dir, ignore_errors=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="外星人星际短剧 1080p AI超分/Lanczos 成片构建模板")
    parser.add_argument("--project", required=True, help="项目根目录路径")
    parser.add_argument("--src-a", required=True, help="A 段视频路径（相对项目目录或绝对路径）")
    parser.add_argument("--src-b", default="", help="可选 B 段视频路径（单段 15s 片可留空）")
    parser.add_argument("--out-name", default="成片_1080p_终版.mp4", help="输出文件名")
    parser.add_argument("--mode", choices=["auto", "ai", "lanczos"], default="auto", help="超分模式")
    parser.add_argument("--realesrgan", default=None, help="手动指定 realesrgan-ncnn-vulkan 可执行路径")
    parser.add_argument("--model", default="realesrgan-x4plus", help="Real-ESRGAN 模型名称")
    args = parser.parse_args()

    t0 = time.time()
    proj = Path(args.project).resolve()
    src_a = Path(args.src_a) if Path(args.src_a).is_absolute() else proj / args.src_a
    src_b = (Path(args.src_b) if Path(args.src_b).is_absolute() else proj / args.src_b) if args.src_b else None
    work = proj / "成片工程"
    out_dir = proj / "成片交付"
    work.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    ffmpeg = find_exe("ffmpeg", [])
    font_path = find_font()
    esrgan = find_realesrgan(args.realesrgan)

    use_ai = args.mode == "ai" or (args.mode == "auto" and esrgan is not None)
    if args.mode == "ai" and esrgan is None:
        raise FileNotFoundError("指定了 --mode ai 但未找到 Real-ESRGAN，请先运行 scripts/download-realesrgan.ps1 下载。")

    print(f"[信息] 超分模式: {'Real-ESRGAN 4x AI重建' if use_ai else 'FFmpeg Lanczos 高清升采'}")

    crop_f = f",{CROP_EXPR}" if CROP_EXPR else ""
    if src_b:
        total_dur = (A_END - A_START) + (B_END - B_START) - XFADE
        inputs = ["-i", str(src_a), "-i", str(src_b)]
        fc_vid = (
            f"[0:v]trim=start={A_START:.2f}:end={A_END:.2f},setpts=PTS-STARTPTS,fps=30{crop_f}[v0];"
            f"[1:v]trim=start={B_START:.2f}:end={B_END:.2f},setpts=PTS-STARTPTS,fps=30{crop_f}[v1];"
            "[v0][v1]concat=n=2:v=1:a=0[vout]"
        )
        fade_st = max(0.0, total_dur - 0.22)
        fc_aud = (
            "[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"atrim=start={A_START:.2f}:end={A_END:.2f},asetpts=PTS-STARTPTS[a0];"
            "[1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"atrim=start={B_START:.2f}:end={B_END:.2f},asetpts=PTS-STARTPTS[a1];"
            f"[a0][a1]acrossfade=d={XFADE:.2f}:c1=tri:c2=tri,"
            f"afade=t=out:st={fade_st:.2f}:d=0.22,loudnorm=I=-14:TP=-1.5:LRA=9[aout]"
        )
    else:
        total_dur = A_END - A_START
        inputs = ["-i", str(src_a)]
        fc_vid = f"[0:v]trim=start={A_START:.2f}:end={A_END:.2f},setpts=PTS-STARTPTS,fps=30{crop_f}[vout]"
        fade_st = max(0.0, total_dur - 0.22)
        fc_aud = (
            "[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"atrim=start={A_START:.2f}:end={A_END:.2f},asetpts=PTS-STARTPTS,"
            f"afade=t=out:st={fade_st:.2f}:d=0.22,loudnorm=I=-14:TP=-1.5:LRA=9[aout]"
        )

    audio_master = work / "audio_master_lufs.m4a"
    master_nosub = work / "master_1080p_nosub.mp4"
    final_mp4 = out_dir / args.out_name
    sheet_jpg = out_dir / (final_mp4.stem + "_抽帧核验.jpg")

    print("[1/4] 标准化 -14 LUFS 母带音频...")
    subprocess.run(
        [str(ffmpeg), "-y", "-v", "error", *inputs, "-filter_complex", fc_aud, "-map", "[aout]", "-c:a", "aac", "-b:a", "192k", str(audio_master)],
        check=True,
    )

    print("[2/4] 生成 1080p 无字幕高清母版...")
    if use_ai:
        f_in = work / "sr_frames_in"
        f_out = work / "sr_frames_out"
        for d in (f_in, f_out):
            if d.exists():
                shutil.rmtree(d)
            d.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [str(ffmpeg), "-y", "-v", "error", *inputs, "-filter_complex", fc_vid, "-map", "[vout]", str(f_in / "frame_%05d.png")],
            check=True,
        )
        subprocess.run(
            [str(esrgan), "-i", str(f_in), "-o", str(f_out), "-n", args.model, "-s", "4", "-f", "png"],
            cwd=str(esrgan.parent),
            check=True,
        )
        subprocess.run(
            [
                str(ffmpeg), "-y", "-v", "error", "-framerate", "30", "-i", str(f_out / "frame_%05d.png"),
                "-vf", f"scale={OUT_W}:{OUT_H}:flags=lanczos,cas=0.25",
                "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                str(master_nosub),
            ],
            check=True,
        )
        shutil.rmtree(f_in, ignore_errors=True)
        shutil.rmtree(f_out, ignore_errors=True)
    else:
        fc_up = fc_vid.replace("[vout]", "[vbase]") + f";[vbase]scale={OUT_W}:{OUT_H}:flags=lanczos,unsharp=3:3:0.35:3:3:0.0[vout]"
        subprocess.run(
            [
                str(ffmpeg), "-y", "-v", "error", *inputs, "-filter_complex", fc_up, "-map", "[vout]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                str(master_nosub),
            ],
            check=True,
        )

    print("[3/4] 压制 2x 超采样双色高亮字幕...")
    sub_dir = work / "sub_pngs"
    if sub_dir.exists():
        shutil.rmtree(sub_dir)
    sub_dir.mkdir(parents=True, exist_ok=True)

    sub_inputs = ["-i", str(master_nosub), "-i", str(audio_master)]
    fc_parts = []
    cur = "[0:v]"
    for idx, (st, ed, parts) in enumerate(SUBTITLES):
        png = sub_dir / f"sub_{idx:02d}.png"
        render_subtitle_png(parts, png, font_path, OUT_W, OUT_H)
        sub_inputs += ["-loop", "1", "-i", str(png)]
        in_idx = idx + 2
        nxt = f"[vsub{idx}]"
        fc_parts.append(f"{cur}[{in_idx}:v]overlay=0:0:enable='between(t,{st:.2f},{ed:.2f})':shortest=1{nxt}")
        cur = nxt

    if fc_parts:
        subprocess.run(
            [
                str(ffmpeg), "-y", "-v", "error", *sub_inputs,
                "-filter_complex", ";".join(fc_parts),
                "-map", cur, "-map", "1:a",
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                "-c:a", "copy", "-movflags", "+faststart", "-shortest",
                str(final_mp4),
            ],
            check=True,
        )
    else:
        subprocess.run(
            [
                str(ffmpeg), "-y", "-v", "error", "-i", str(master_nosub), "-i", str(audio_master),
                "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", "-shortest",
                str(final_mp4),
            ],
            check=True,
        )

    print("[4/4] 生成 20 格成片抽帧质检总览图...")
    make_contact_sheet(ffmpeg, final_mp4, sheet_jpg, total_dur)
    print(f"[完成] 耗时 {time.time() - t0:.1f}s -> {final_mp4}")
    print(f"[核验] 20 格质检图 -> {sheet_jpg}")


if __name__ == "__main__":
    main()

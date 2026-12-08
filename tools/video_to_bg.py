"""把用户视频转成手表动态背景帧包（MJPEG 帧 + manifest）。
用法:
  python tools/video_to_bg.py "C:\\path\\video.mp4" docs/bg-pack/video30
  python tools/video_to_bg.py "C:\\path\\video_1.mp4" docs/bg-pack/video177 --crop 640:280:0:20
选项: --fps 12 --w 410 --h 502 --quality 3 --mode cover|fit-blur --start 0 --duration 0
输出: f_000001.jpg ... + manifest.json
"""
import argparse
import json
import os
import shutil
import subprocess
import sys


def ffmpeg_path():
    p = shutil.which("ffmpeg")
    if p:
        return p
    cand = r"C:\Users\y2463\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"
    return cand if os.path.exists(cand) else None


def cover_filter(args):
    parts = [f"fps={args.fps}"]
    if args.crop:
        parts.append(f"crop={args.crop}")
    parts.append(f"scale={args.w}:{args.h}:force_original_aspect_ratio=increase")
    parts.append(f"crop={args.w}:{args.h}")
    return ",".join(parts)


def fitblur_filter(args):
    pre = f"fps={args.fps}"
    if args.crop:
        pre += f",crop={args.crop}"
    return (
        f"[0:v]{pre},split=2[bg][fg];"
        f"[bg]scale={args.w}:{args.h}:force_original_aspect_ratio=increase,"
        f"crop={args.w}:{args.h},boxblur=12:2[blur];"
        f"[fg]scale={args.w}:{args.h}:force_original_aspect_ratio=decrease[fit];"
        f"[blur][fit]overlay=(W-w)/2:(H-h)/2[out]"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("outdir")
    ap.add_argument("--fps", type=int, default=12)
    ap.add_argument("--w", type=int, default=410)
    ap.add_argument("--h", type=int, default=502)
    ap.add_argument("--quality", type=int, default=3, help="ffmpeg -q:v，2-5 之间")
    ap.add_argument("--mode", choices=["cover", "fit-blur"], default="cover")
    ap.add_argument("--crop", default="", help="先裁剪源，如 640:280:0:20（去黑边）")
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--duration", type=float, default=0, help="0=全长")
    args = ap.parse_args()

    ff = ffmpeg_path()
    if not ff:
        sys.exit("找不到 ffmpeg")
    os.makedirs(args.outdir, exist_ok=True)
    for f in os.listdir(args.outdir):
        if f.startswith("f_") and f.endswith(".jpg"):
            os.remove(os.path.join(args.outdir, f))

    vf = cover_filter(args)
    cmd = [ff, "-y", "-v", "error"]
    if args.start:
        cmd += ["-ss", str(args.start)]
    cmd += ["-i", args.video]
    if args.duration:
        cmd += ["-t", str(args.duration)]
    if args.mode == "cover":
        cmd += ["-vf", vf]
    else:
        cmd += ["-filter_complex", fitblur_filter(args), "-map", "[out]"]
    cmd += ["-q:v", str(args.quality), "-pix_fmt", "yuvj444p", "-an",
            os.path.join(args.outdir, "f_%06d.jpg")]
    print(" ".join(cmd))
    subprocess.run(cmd, check=True)

    frames = sorted(f for f in os.listdir(args.outdir) if f.startswith("f_") and f.endswith(".jpg"))
    total = sum(os.path.getsize(os.path.join(args.outdir, f)) for f in frames)
    manifest = {
        "name": os.path.basename(args.outdir),
        "source": os.path.basename(args.video),
        "w": args.w, "h": args.h, "fps": args.fps,
        "frames": len(frames),
        "bytes": total,
        "mb": round(total / 1024 / 1024, 2),
        "mode": args.mode,
    }
    with open(os.path.join(args.outdir, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

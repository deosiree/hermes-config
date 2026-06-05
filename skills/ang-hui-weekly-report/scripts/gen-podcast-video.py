#!/usr/bin/env python3
"""MP3 播客音频 → MP4 视频（文字卡片 + 背景）

用法：python3 scripts/gen-podcast-video.py --audio 完整版.mp3 --output videos/ --date 2026-06-07

依赖：ffmpeg (>=4)
"""
import subprocess, sys, argparse
from pathlib import Path

W, H = 1280, 720
BG = "0x1a1a2e"
TITLE_COLOR = "0xe94560"

PAGES = [
    ("综合达人运营", ["寄样13位达人，累计37位", "跟进24位已寄样达人视频", "已发布8条，审稿1条，催稿16条"]),
    ("抖音达人BD", ["好梦组品计划推进中", "有费达人建联25+", "挂车达人建联25位，寄样10位"]),
    ("小红书PR种草", ["种草费用已报备1万", "剩余4万走财务人事审批", "到账后启动报备小红星投放"]),
    ("运营复盘", ["完成5月复盘与6月计划", "6月分水岭：15号", "上半月安睡，下半月好梦"]),
]

def make_title_card(text: str, subtitle: str, duration: int = 5):
    return [
        "-f", "lavfi", "-i", f"color=c={BG}:s={W}x{H}:d={duration}:r=30",
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-filter_complex",
        f"drawtext=text='{text}':fontsize=52:fontcolor={TITLE_COLOR}:x=(w-text_w)/2:y=(h-text_h)/2-60:fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf,"
        f"drawtext=text='{subtitle}':fontsize=28:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2+20:fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "-shortest",
    ]

def make_page(title: str, lines: list[str], duration: int = 20):
    parts = [
        f"drawtext=text='{title}':fontsize=40:fontcolor={TITLE_COLOR}:x=(w-text_w)/2:y=(h-text_h)/2-120:fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    ]
    for j, line in enumerate(lines):
        parts.append(
            f"drawtext=text='{line}':fontsize=28:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2-40+{j*50}:fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        )
    return [
        "-f", "lavfi", "-i", f"color=c={BG}:s={W}x{H}:d={duration}:r=30",
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-filter_complex", ",".join(parts),
        "-shortest",
    ]

def make_end_card(duration: int = 8):
    return [
        "-f", "lavfi", "-i", f"color=c={BG}:s={W}x{H}:d={duration}:r=30",
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-filter_complex",
        f"drawtext=text='感谢收听':fontsize=48:fontcolor={TITLE_COLOR}:x=(w-text_w)/2:y=(h-text_h)/2-30:fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf,"
        f"drawtext=text='下周再见':fontsize=28:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2+30:fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "-shortest",
    ]

def main():
    parser = argparse.ArgumentParser(description="播客音频 → 文字视频")
    parser.add_argument("--audio", "-a", required=True, type=Path, help="输入的 MP3 路径")
    parser.add_argument("--output", "-o", default=".", type=Path, help="输出目录")
    parser.add_argument("--date", "-d", default="", help="日期标签")
    args = parser.parse_args()

    outdir = args.output
    outdir.mkdir(parents=True, exist_ok=True)
    date_suffix = f"-{args.date}" if args.date else ""
    output_path = outdir / f"昂惠周报视频{date_suffix}.mp4"

    # Get audio duration to calculate page durations
    dur_result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(args.audio)],
        capture_output=True, text=True, timeout=15)
    audio_duration = float(dur_result.stdout.strip())

    # Build video segments
    tmpdir = Path("/tmp/vid_segments")
    tmpdir.mkdir(exist_ok=True)
    segments = []
    tmp_files = []

    # Title
    title_text = "昂惠本周工作周报"
    title_sub = f"{args.date}" if args.date else ""
    out = str(tmpdir / "title.mp4")
    cmd = ["ffmpeg", "-y"] + make_title_card(title_text, title_sub, 5) + [out]
    subprocess.run(cmd, check=True, capture_output=True, timeout=30)
    tmp_files.append(out)

    # Content pages
    page_dur = max(18, int((audio_duration - 13) / max(len(PAGES), 1)))
    for i, (title, lines) in enumerate(PAGES):
        out = str(tmpdir / f"page_{i}.mp4")
        cmd = ["ffmpeg", "-y"] + make_page(title, lines, page_dur) + [out]
        subprocess.run(cmd, check=True, capture_output=True, timeout=60)
        tmp_files.append(out)

    # End card
    out = str(tmpdir / "end.mp4")
    cmd = ["ffmpeg", "-y"] + make_end_card(8) + [out]
    subprocess.run(cmd, check=True, capture_output=True, timeout=30)
    tmp_files.append(out)

    # Concat video segments
    filelist = tmpdir / "concat.txt"
    filelist.write_text("\n".join(f"file '{f}'" for f in tmp_files), encoding="utf-8")
    concat_out = str(tmpdir / "concat.mp4")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(filelist),
                   "-c", "copy", concat_out], check=True, capture_output=True, timeout=60)

    # Merge with audio
    subprocess.run(["ffmpeg", "-y", "-i", concat_out, "-i", str(args.audio),
                   "-c:v", "copy", "-map", "0:v:0", "-map", "1:a:0", "-shortest",
                   str(output_path)], check=True, capture_output=True, timeout=120)

    # Cleanup
    import shutil
    shutil.rmtree(tmpdir, ignore_errors=True)

    info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size",
                          "-of", "default=noprint_wrappers=1:nokey=1", str(output_path)],
                         capture_output=True, text=True, timeout=15)
    lines = info.stdout.strip().split("\n")
    duration_s = float(lines[0]) if lines else 0
    size_mb = float(lines[1]) / 1024 / 1024 if len(lines) > 1 else 0
    print(f"✅ {output_path}")
    print(f"   时长: {duration_s/60:.1f} 分 ({duration_s:.0f}s)")
    print(f"   大小: {size_mb:.1f} MB")

if __name__ == "__main__":
    main()

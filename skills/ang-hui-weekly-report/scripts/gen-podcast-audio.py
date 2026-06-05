#!/usr/bin/env python3
"""播客朗读稿 → MP3（edge-tts + ffmpeg concat，不依赖 pydub）

用法：python3 scripts/gen-podcast-audio.py --input 播客朗读稿-*.md --output 完整版.mp3

依赖：edge-tts (>=6), ffmpeg (>=4)
"""
import subprocess, tempfile, os, re, sys, argparse
from pathlib import Path

HOST_VOICE = "zh-CN-XiaoxiaoNeural"
GUEST_VOICE = "zh-CN-YunjianNeural"
RATE = "+0%"
PAUSE_SEC = 0.6

def parse_segments(md_text: str):
    """Parse 播客朗读稿 into [(role, text)] where role='host'|'guest'|'pause'."""
    segments = []
    for line in md_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith(">") or line.startswith("---"):
            continue
        if line == "[停顿]":
            segments.append(("pause", ""))
            continue
        m = re.match(r"^\*\*(主播|嘉宾)\*\*[:：](.*)$", line)
        if m:
            role = "host" if m.group(1) == "主播" else "guest"
            text = re.sub(r"\s+", "", m.group(2).strip())
            if text:
                segments.append((role, text))
    return segments

def synth(text: str, voice: str, rate: str, out: Path):
    r = subprocess.run(
        ["edge-tts", "--text", text, "--write-media", str(out), "--voice", voice, "--rate", rate],
        capture_output=True, text=True, timeout=60
    )
    if r.returncode != 0:
        raise RuntimeError(f"edge-tts failed: {r.stderr[:300]}")

def main():
    parser = argparse.ArgumentParser(description="播客朗读稿 → MP3")
    parser.add_argument("--input", "-i", required=True, type=Path, help="播客朗读稿 .md 路径")
    parser.add_argument("--output", "-o", required=True, type=Path, help="输出 .mp3 路径")
    args = parser.parse_args()

    md = args.input.read_text(encoding="utf-8")
    segments = parse_segments(md)
    print(f"解析到 {len(segments)} 段")

    tmpdir = Path(tempfile.mkdtemp(prefix="podcast-"))
    tmp_files = []
    try:
        for idx, (role, text) in enumerate(segments):
            if role == "pause":
                out = tmpdir / f"pause_{idx:04d}.mp3"
                subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                               "-t", str(PAUSE_SEC), "-q:a", "9", str(out)],
                              capture_output=True, timeout=30)
                tmp_files.append(str(out))
                continue
            voice = HOST_VOICE if role == "host" else GUEST_VOICE
            out = tmpdir / f"seg_{idx:04d}.mp3"
            print(f"  [{idx}] {role} ({len(text)}字)")
            synth(text, voice, RATE, out)
            tmp_files.append(str(out))

        filelist = tmpdir / "filelist.txt"
        filelist.write_text("\n".join(f"file '{f}'" for f in tmp_files), encoding="utf-8")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(filelist),
                       "-c", "copy", str(args.output)], check=True, capture_output=True, timeout=120)

        dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "default=noprint_wrappers=1:nokey=1", str(args.output)],
                           capture_output=True, text=True, timeout=15)
        duration = float(dur.stdout.strip())
        print(f"\n✅ {args.output}")
        print(f"   时长: {duration/60:.1f} 分 ({duration:.0f}s)")
        print(f"   大小: {args.output.stat().st_size / 1024:.0f} KB")
    finally:
        import shutil
        shutil.rmtree(tmpdir, ignore_errors=True)

if __name__ == "__main__":
    main()

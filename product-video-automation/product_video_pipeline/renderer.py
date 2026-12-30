import os
import shutil
import subprocess
from pathlib import Path


def ffmpeg_escape(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("\n", " ")
    )


def write_srt(project_dir: Path, storyboard: dict) -> str:
    lines = []
    for frame in storyboard["frames"]:
        start = hms(frame["start"])
        end = hms(frame["end"])
        lines.extend([
            str(frame["frame"]),
            f"{start} --> {end}",
            str(frame.get("voiceover") or ""),
            "",
        ])
    path = project_dir / "captions.srt"
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)


def hms(seconds: float) -> str:
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    secs, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def render_preview(project_dir: Path, storyboard: dict) -> dict:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return {"rendered": False, "reason": "ffmpeg is not installed"}

    duration = storyboard["duration_seconds"]
    output = project_dir / "preview.mp4"
    title = storyboard["concept"]
    command = [
        ffmpeg, "-y",
        "-f", "lavfi",
        "-i", "color=c=0x111827:s=1080x1920:d=" + str(duration),
        "-vf",
        f"drawtext=text='{ffmpeg_escape(title)}':fontcolor=white:fontsize=72:"
        "x=(w-text_w)/2:y=(h-text_h)/2",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-t", str(duration),
        "-pix_fmt", "yuv420p",
        str(output),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        return {"rendered": False, "reason": "ffmpeg timed out"}
    except OSError as exc:
        return {"rendered": False, "reason": str(exc)}
    if result.returncode != 0:
        return {"rendered": False, "reason": result.stderr[-2000:], "command": command}
    return {"rendered": True, "path": str(output)}

#!/usr/bin/env python3
"""
video-to-audio — Extract audio from video files using ffmpeg
"""

import argparse
import subprocess
import sys
import logging
from pathlib import Path
from typing import List, Tuple

# === CONFIG ===
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
log = logging.getLogger(__name__)

DEFAULT_OUTPUT = Path.home() / "projects" / "video-to-audio" / "output"

# Supported video and audio formats
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mkv", ".mov", ".flv", ".wmv", ".webm", ".m4v", ".mpg", ".mpeg", ".3gp"}
AUDIO_FORMATS = {"mp3", "wav", "aac", "flac"}
MP3_BITRATES = {128, 192, 256, 320}

def check_ffmpeg() -> bool:
    """Check if ffmpeg is installed."""
    result = subprocess.run(["ffmpeg", "-version"], capture_output=True)
    if result.returncode != 0:
        log.error("❌ ffmpeg not found. Install with: brew install ffmpeg")
        return False
    return True

def get_video_files(path: Path, recursive: bool = False) -> List[Path]:
    """Get list of video files from path."""
    if not path.exists():
        log.error(f"❌ Path not found: {path}")
        return []
    
    if path.is_file():
        if path.suffix.lower() in VIDEO_EXTENSIONS:
            return [path]
        else:
            log.error(f"❌ Not a video file: {path}")
            return []
    
    # Directory
    if recursive:
        videos = []
        for ext in VIDEO_EXTENSIONS:
            videos.extend(path.rglob(f"*{ext}"))
            videos.extend(path.rglob(f"*{ext.upper()}"))
        return list(set(videos))  # deduplicate
    else:
        videos = []
        for ext in VIDEO_EXTENSIONS:
            videos.extend(path.glob(f"*{ext}"))
            videos.extend(path.glob(f"*{ext.upper()}"))
        return list(set(videos))

def extract_audio(
    video_file: Path,
    output_dir: Path,
    audio_format: str = "mp3",
    quality: int = 192
) -> Tuple[bool, str]:
    """Extract audio from video file using ffmpeg."""
    
    output_file = output_dir / (video_file.stem + f".{audio_format}")
    
    # Build ffmpeg command based on format
    if audio_format == "mp3":
        cmd = [
            "ffmpeg",
            "-i", str(video_file),
            "-q:a", "0",  # quality (0=best)
            "-b:a", f"{quality}k",  # bitrate
            "-map", "a",  # extract audio only
            "-y",  # overwrite without asking
            str(output_file)
        ]
    elif audio_format == "wav":
        cmd = [
            "ffmpeg",
            "-i", str(video_file),
            "-vn",  # no video
            "-acodec", "pcm_s16le",
            "-ar", "44100",
            "-ac", "2",
            "-y",
            str(output_file)
        ]
    elif audio_format == "aac":
        cmd = [
            "ffmpeg",
            "-i", str(video_file),
            "-vn",
            "-acodec", "aac",
            "-ab", f"{quality}k",
            "-y",
            str(output_file)
        ]
    elif audio_format == "flac":
        cmd = [
            "ffmpeg",
            "-i", str(video_file),
            "-vn",
            "-acodec", "flac",
            "-y",
            str(output_file)
        ]
    else:
        return False, f"unsupported format: {audio_format}"
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600  # 10 minutes max
        )
        
        if result.returncode != 0:
            # Extract useful error from ffmpeg output
            error = result.stderr.split("\n")[-2] if result.stderr else "unknown error"
            return False, error[:100]
        
        file_size = output_file.stat().st_size / (1024 * 1024)  # MB
        return True, f"{output_file.name} ({file_size:.1f}MB)"
    except subprocess.TimeoutExpired:
        return False, "extraction timed out (>10 minutes)"
    except Exception as e:
        return False, str(e)

def main():
    parser = argparse.ArgumentParser(
        description="Extract audio from video files using ffmpeg",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python3 extract.py video.mp4
  python3 extract.py video.mp4 --format wav
  python3 extract.py ~/videos/ --recursive --format flac
  python3 extract.py video.mp4 --output ~/music/ --quality 320
        """
    )
    
    parser.add_argument(
        "input",
        type=str,
        help="Video file or directory containing video files"
    )
    parser.add_argument(
        "--format",
        type=str,
        default="mp3",
        choices=AUDIO_FORMATS,
        help=f"Audio format (default: mp3)"
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=192,
        choices=MP3_BITRATES,
        help=f"MP3/AAC bitrate in kbps (default: 192)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=str(DEFAULT_OUTPUT),
        help=f"Output directory (default: {DEFAULT_OUTPUT})"
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Recursively process subdirectories"
    )
    
    args = parser.parse_args()
    
    # Check ffmpeg
    if not check_ffmpeg():
        sys.exit(1)
    
    # Parse paths
    input_path = Path(args.input).expanduser()
    output_dir = Path(args.output).expanduser()
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    log.info(f"🎵 Output directory: {output_dir}")
    log.info(f"📊 Format: {args.format} | Quality: {args.quality}kbps" if args.format in {"mp3", "aac"} else f"📊 Format: {args.format}")
    
    # Get video files
    video_files = get_video_files(input_path, args.recursive)
    
    if not video_files:
        log.error("❌ No video files found")
        sys.exit(1)
    
    log.info(f"🎬 Found {len(video_files)} video file(s)")
    
    # Extract audio
    successful = 0
    failed = 0
    
    for i, video_file in enumerate(video_files, 1):
        success, result = extract_audio(
            video_file,
            output_dir,
            audio_format=args.format,
            quality=args.quality
        )
        
        if success:
            log.info(f"✅ [{i}/{len(video_files)}] {video_file.name} → {result}")
            successful += 1
        else:
            log.error(f"❌ [{i}/{len(video_files)}] {video_file.name}: {result}")
            failed += 1
    
    # Summary
    print(f"\n📊 Summary:")
    print(f"   ✅ Successful: {successful}")
    print(f"   ❌ Failed: {failed}")
    print(f"   🎵 Output: {output_dir}")
    
    if failed > 0:
        sys.exit(1)

if __name__ == "__main__":
    main()

# video-to-audio

Extract audio tracks from video files. Fast, batch-capable, multiple formats.

## Installation

### Prerequisites
- Python 3.8+
- ffmpeg (install via `brew install ffmpeg` on macOS)

### Setup
```bash
git clone https://github.com/nakiara/video-to-audio.git
cd video-to-audio
```

## Usage

### Extract audio to MP3 (default)
```bash
python3 extract.py video.mp4
```
Output: `~/projects/video-to-audio/output/video.mp3` (192 kbps)

### Extract as different format
```bash
python3 extract.py video.mp4 --format wav
python3 extract.py video.mp4 --format flac
python3 extract.py video.mp4 --format aac
```

### Specify MP3 quality
```bash
python3 extract.py video.mp4 --quality 320   # highest quality
python3 extract.py video.mp4 --quality 128   # smaller file
```
Supported bitrates: 128, 192 (default), 256, 320 kbps

### Batch process a directory
```bash
python3 extract.py ~/videos/
```
Extracts audio from all video files (non-recursive).

### Recursive processing
```bash
python3 extract.py ~/videos/ --recursive
```
Processes all video files in subdirectories too.

### Custom output directory
```bash
python3 extract.py video.mp4 --output ~/music/
```

### Combine flags
```bash
python3 extract.py ~/videos/ --recursive --format flac --output ~/lossless-audio/
python3 extract.py video.mp4 --format mp3 --quality 320 --output ~/high-quality/
```

## Supported Formats

### Input (Video)
- `.mp4`, `.avi`, `.mkv`, `.mov`, `.flv`, `.wmv`, `.webm`, `.m4v`, `.mpg`, `.mpeg`, `.3gp`

### Output (Audio)
- **mp3** — MPEG-3 (default, bitrates: 128, 192, 256, 320 kbps)
- **wav** — WAV (lossless, PCM 16-bit stereo @ 44.1kHz)
- **aac** — AAC (bitrates: 128, 192, 256, 320 kbps)
- **flac** — FLAC (lossless)

## How It Works

1. Scans input for video files (all common formats)
2. Uses ffmpeg to extract the audio track
3. Converts to specified format with requested quality
4. Preserves original filename (changes extension)
5. Saves to output directory
6. Logs progress for each file
7. Continues on error (doesn't stop on failure)

## Output Example

```
🎵 Output directory: /Users/arm/projects/video-to-audio/output
📊 Format: mp3 | Quality: 192kbps
🎬 Found 3 video file(s)
✅ [1/3] movie1.mp4 → movie1.mp3 (45.3MB)
✅ [2/3] movie2.mkv → movie2.mp3 (38.7MB)
❌ [3/3] movie3.avi: unknown codec

📊 Summary:
   ✅ Successful: 2
   ❌ Failed: 1
   🎵 Output: /Users/arm/projects/video-to-audio/output
```

## Options

| Flag | Description |
|------|-------------|
| `input` | Video file or directory (required) |
| `--format` | Output format: mp3, wav, aac, flac (default: mp3) |
| `--quality` | Bitrate for MP3/AAC: 128, 192, 256, 320 (default: 192) |
| `--output` | Custom output directory (default: `~/projects/video-to-audio/output/`) |
| `--recursive` | Recursively process subdirectories |

## Quality Guidelines

### MP3 (lossy, smaller files)
- **128 kbps** — Adequate for speech, smallest file
- **192 kbps** — Good balance (default)
- **256 kbps** — High quality
- **320 kbps** — Maximum quality (best for music)

### WAV (lossless, large files)
- Uncompressed PCM, full quality
- ~10x larger than MP3 320k
- Best for archival or professional use

### FLAC (lossless, compressed)
- ~50% smaller than WAV, same quality
- Good compromise between size and quality

### AAC (lossy, Apple-friendly)
- Similar to MP3 but more efficient
- Better quality at same bitrate

## Troubleshooting

**"ffmpeg not found"**
```bash
brew install ffmpeg
```

**"Not a video file"**
Check file extension is one of the supported formats.

**"unknown codec" errors**
Some videos use rare audio codecs ffmpeg can't decode. Try a different video or check file integrity.

**Slow extraction**
Large video files take time. High-bitrate MP3 and lossless formats (WAV, FLAC) are slower.

---

Made with ☕ for extracting audio from videos.

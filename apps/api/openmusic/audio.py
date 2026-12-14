"""Local audio export. Input never modified; command arguments never use a shell."""
import json
import subprocess
from pathlib import Path


def probe(path):
    result = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams",
                             "-of", "json", str(Path(path).resolve(strict=True))],
                            capture_output=True, text=True, check=True, timeout=60)
    data = json.loads(result.stdout)
    if not any(stream.get("codec_type") == "audio" for stream in data.get("streams", [])):
        raise ValueError("File has no audio stream")
    return data


def export(source, destination):
    source = Path(source).resolve(strict=True)
    destination = Path(destination).resolve()
    if destination == source or destination.exists():
        raise ValueError("Export must use a new destination")
    codecs = {".mp3": "libmp3lame", ".wav": "pcm_s16le"}
    if destination.suffix.lower() not in codecs:
        raise ValueError("Supported export formats: MP3 and WAV")
    probe(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", "-i", str(source),
                        "-map", "0:a:0", "-vn", "-c:a", codecs[destination.suffix.lower()],
                        str(destination)], capture_output=True, check=True, timeout=600)
    return probe(destination)

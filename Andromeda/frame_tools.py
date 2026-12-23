"""Local video inspection and JPEG frame extraction using optional FFmpeg tools."""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent
MAX_FRAME_BYTES = 4_000_000
INSTALL_MESSAGE = ('Para generar portadas, instala FFmpeg (ffmpeg y ffprobe), '
                   'añádelos a PATH y reinicia Andromeda. También puedes colocar '
                   'los ejecutables en Andromeda/tools/ffmpeg/bin. En Windows: '
                   'winget install --id Gyan.FFmpeg --exact.')


def executable(name: str) -> str:
    suffix = '.exe' if os.name == 'nt' else ''
    for folder in (BASE / 'tools' / 'ffmpeg' / 'bin', BASE / 'ffmpeg' / 'bin'):
        candidate = folder / (name + suffix)
        if candidate.is_file():
            return str(candidate)
    found = shutil.which(name)
    if not found:
        raise ValueError(INSTALL_MESSAGE)
    return found


def run_tool(args: list[str], timeout: int) -> bytes:
    try:
        result = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True,
                                timeout=timeout, check=False,
                                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    except subprocess.TimeoutExpired as exc:
        raise ValueError('El análisis del vídeo ha tardado demasiado. Prueba otro instante o archivo.') from exc
    except OSError as exc:
        raise ValueError(INSTALL_MESSAGE) from exc
    if result.returncode:
        raise ValueError('FFmpeg no ha podido leer el vídeo o extraer ese fotograma. Prueba otro instante.')
    return result.stdout


def positive_number(value):
    try:
        number = float(value)
        return number if math.isfinite(number) and number > 0 else None
    except (TypeError, ValueError):
        return None


def inspect_video(path: Path) -> dict:
    # Check both tools so the UI can report a missing dependency immediately.
    executable('ffmpeg')
    probe = executable('ffprobe')
    raw = run_tool([probe, '-v', 'error', '-protocol_whitelist', 'file,pipe',
                    '-show_entries', 'format=duration:stream=index,codec_type,width,height,duration:stream_disposition=attached_pic',
                    '-of', 'json', str(path)], timeout=25)
    try:
        info = json.loads(raw)
        stream = next((s for s in info.get('streams', [])
                       if s.get('codec_type') == 'video' and not s.get('disposition', {}).get('attached_pic')
                       and s.get('width', 0) > 0 and s.get('height', 0) > 0), None)
        if stream is None:
            raise ValueError('El archivo no contiene una pista de vídeo utilizable.')
        duration = positive_number(stream.get('duration')) or positive_number(info.get('format', {}).get('duration'))
        return {'stream': int(stream['index']), 'duration': duration,
                'width': int(stream['width']), 'height': int(stream['height'])}
    except (KeyError, TypeError, json.JSONDecodeError) as exc:
        raise ValueError('No se pudo interpretar la información del vídeo.') from exc


def normalized_time(value, duration):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError('Introduce un instante válido en segundos.')
    try:
        seconds = float(value)
    except (OverflowError, ValueError) as exc:
        raise ValueError('Introduce un instante válido en segundos.') from exc
    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError('Introduce un instante válido en segundos.')
    seconds = round(seconds, 3)
    if duration is not None and seconds >= duration:
        raise ValueError('El instante debe ser anterior al final del vídeo.')
    # An upper bound for malformed media with no known duration; ordinary films are unaffected.
    if seconds > 604800:
        raise ValueError('El instante seleccionado es demasiado grande.')
    return seconds


def extract_jpeg(path: Path, seconds: float, stream: int) -> bytes:
    ffmpeg = executable('ffmpeg')
    raw = run_tool([ffmpeg, '-hide_banner', '-loglevel', 'error', '-nostdin',
                    '-protocol_whitelist', 'file,pipe', '-ss', f'{seconds:.3f}', '-i', str(path),
                    '-map', f'0:{stream}', '-frames:v', '1', '-an', '-sn', '-dn',
                    '-vf', "scale=w='min(1280,iw)':h='min(1280,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",
                    '-threads', '2', '-c:v', 'mjpeg', '-q:v', '3', '-f', 'image2pipe', 'pipe:1'], timeout=45)
    if not raw.startswith(b'\xff\xd8') or not raw.endswith(b'\xff\xd9') or len(raw) > MAX_FRAME_BYTES:
        raise ValueError('No se ha podido obtener un fotograma válido en ese instante. Prueba un punto anterior.')
    return raw

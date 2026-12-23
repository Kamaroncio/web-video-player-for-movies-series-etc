"""Catálogo local: servidor HTTP de la biblioteca de carpetas. Python 3.10+; sin dependencias."""
from __future__ import annotations

import argparse
import base64
import time
from collections import OrderedDict
import hashlib
import json
import mimetypes
import os
import re
import secrets
import shutil
import stat
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import frame_tools

BASE = Path(__file__).resolve().parent
WEB = BASE / 'web'
VIDEO = {'.mp4', '.mkv', '.avi', '.mov', '.wmv', '.m4v', '.webm', '.mpeg', '.mpg', '.ts', '.m2ts', '.flv', '.3gp', '.ogv', '.vob', '.mts'}
IMAGE = {'.jpg', '.jpeg', '.jfif', '.png', '.webp', '.gif', '.bmp', '.avif'}
IMAGE_TYPES = {'.jpg':'image/jpeg', '.jpeg':'image/jpeg', '.jfif':'image/jpeg', '.png':'image/png', '.webp':'image/webp', '.gif':'image/gif', '.bmp':'image/bmp', '.avif':'image/avif'}
TOKEN = secrets.token_urlsafe(32)

def natural(s):
    return tuple((1, int(x)) if x.isdigit() else (0, x.casefold()) for x in re.split(r'(\d+)', str(s)))

def uid(s):
    return hashlib.sha256(str(s).encode('utf-8', 'surrogatepass')).hexdigest()[:32]

def linked(path):
    try:
        info = path.lstat()
        return stat.S_ISLNK(info.st_mode) or bool(getattr(info, 'st_file_attributes', 0) & 0x400)
    except OSError:
        return True

def clean_text(value, limit):
    return value.strip()[:limit] if isinstance(value, str) else ''

UNCATEGORIZED = 'Sin categoría'
CATEGORY_MAX = 32767  # preserve long automatic parent paths when customizing

def clean_list(value, limit=120):
    if not isinstance(value, list):
        raise ValueError('La lista de categorías o etiquetas no es válida.')
    out = []
    seen = set()
    for raw in value[:100]:
        name = clean_text(raw, limit)
        key = name.casefold()
        if name and key not in seen:
            out.append(name)
            seen.add(key)
    return out

def clean_categories(value):
    return [c for c in clean_list(value, CATEGORY_MAX) if c.casefold() != UNCATEGORIZED.casefold()]

def meta_for(state, entry_id):
    raw = state['metadata'].get(entry_id, {})
    return dict(raw) if isinstance(raw, dict) else {}

def effective_categories(entry, meta):
    # V1 stored one category. V2 stores a list, or null to retain automatic mode.
    if 'categories' in meta:
        raw = meta['categories']
        if isinstance(raw, list):
            return clean_categories(raw), 'custom'
    elif isinstance(meta.get('category'), str) and meta['category'].strip():
        return clean_categories([meta['category']]), 'custom'
    auto = entry['autoCategory']
    return ([] if auto == UNCATEGORIZED else [auto]), 'auto'

def effective_tags(meta):
    return clean_list(meta['tags'], 60) if isinstance(meta.get('tags'), list) else []

def set_categories(meta, categories):
    meta['categories'] = categories
    meta.pop('category', None)

def apply_list_operation(current, op, new, cleaner):
    if op == 'replace':
        return cleaner(new)
    if op == 'add':
        return cleaner(current + new)
    if op == 'remove':
        keys = {x.casefold() for x in new}
        return [v for v in current if v.casefold() not in keys]
    raise ValueError('Operación no válida.')

class Catalog:
    def __init__(self, state_path):
        self.state_path = state_path
        self.cover_dir = state_path.with_name(state_path.stem + "-portadas")
        self.previews = OrderedDict()
        self.frame_probes = OrderedDict()
        self.frame_slots = threading.BoundedSemaphore(2)
        self.lock = threading.RLock()
        self.state = {'root': '', 'metadata': {}}
        self.entries = {}
        self.root = None
        self.warnings = []
        self.error = ''
        self.scanning = False
        self.read_state()
        if self.state.get('root'):
            try:
                self.scan(self.state['root'])
            except (OSError, ValueError) as e:
                self.error = f'No se puede acceder a la carpeta guardada: {e}'

    def read_state(self):
        if not self.state_path.exists():
            return
        try:
            s = json.loads(self.state_path.read_text(encoding='utf-8'))
            if not isinstance(s, dict) or not isinstance(s.get('metadata'), dict):
                raise ValueError('Formato no válido')
            self.state = s
        except (OSError, ValueError, UnicodeError) as e:
            # Keep damaged settings untouched; start fresh only on explicit save.
            self.error = f'Configuración anterior no legible: {e}'

    def save(self):
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.state_path.with_suffix('.tmp')
        tmp.write_text(json.dumps(self.state, ensure_ascii=False, indent=2), encoding='utf-8')
        os.replace(tmp, self.state_path)

    def scan(self, requested=None, persist=False):
        with self.lock:
            if self.scanning:
                raise ValueError('Ya hay una actualización en curso.')
            self.scanning = True
            root_value = requested if requested is not None else self.state.get('root', '')
        try:
            if not isinstance(root_value, str) or not root_value.strip():
                raise ValueError('Introduce la ruta completa de la carpeta.')
            supplied = Path(root_value.strip().strip('"')).expanduser()
            if not supplied.is_absolute():
                raise ValueError('La ruta debe ser absoluta, por ejemplo D:\\Biblioteca.')
            root = supplied.resolve(strict=True)
            if not root.is_dir():
                raise ValueError('La ruta no es una carpeta.')
            result = {}
            warnings = []
            def onerror(e):
                if len(warnings) < 20:
                    warnings.append(f'No se pudo leer: {getattr(e, "filename", "carpeta")}')
            for current, dirs, filenames in os.walk(root, followlinks=False, onerror=onerror):
                p = Path(current)
                dirs[:] = sorted((d for d in dirs if not linked(p / d)), key=natural)
                vids = []
                imgs = []
                for name in sorted(filenames, key=natural):
                    file = p / name
                    ext = file.suffix.lower()
                    if ext not in VIDEO and ext not in IMAGE:
                        continue
                    if linked(file) or not file.is_file():
                        continue
                    item = {'id': uid(name), 'name': name, 'path': file}
                    if ext in VIDEO:
                        vids.append(item)
                    else:
                        imgs.append(item)
                if not vids:
                    continue
                rel = p.relative_to(root)
                category = ' / '.join(rel.parts[:-1]) or 'Sin categoría'
                entry_id = uid(str(root) + '\0' + rel.as_posix())
                try:
                    modified = p.stat().st_mtime
                except OSError:
                    modified = 0
                result[entry_id] = {'id': entry_id, 'name': p.name or str(root), 'path': p, 'relative': rel.as_posix(), 'autoCategory': category, 'images': imgs, 'videos': vids, 'modified': modified}
            if warnings and not result and warnings[0].endswith(str(root)):
                raise OSError('No hay permisos de lectura en la carpeta seleccionada.')
            with self.lock:
                if persist:
                    previous = self.state.get('root', '')
                    self.state['root'] = str(root)
                    try:
                        self.save()
                    except OSError:
                        self.state['root'] = previous
                        raise
                self.root = root
                self.entries = result
                self.warnings = warnings
                self.error = ''
                return self.snapshot()
        finally:
            with self.lock:
                self.scanning = False

    def snapshot(self):
        with self.lock:
            items = []
            for entry in self.entries.values():
                meta = meta_for(self.state, entry['id'])
                categories, category_mode = effective_categories(entry, meta)
                images = [{'id': f['id'], 'name': f['name'], 'path': str(f['path']), 'url': f"/media/{entry['id']}/{f['id']}"} for f in entry['images']]
                generated = self.generated_image(entry['id'], meta)
                if generated:
                    images.append(generated)
                items.append({
                    'id': entry['id'], 'name': entry['name'], 'relative': entry['relative'],
                    'path': str(entry['path']), 'autoCategory': entry['autoCategory'],
                    'categories': categories, 'categoryMode': category_mode,
                    'category': ' / '.join(categories) if categories else UNCATEGORIZED,
                    'tags': effective_tags(meta), 'notes': clean_text(meta.get('notes'), 3000),
                    'favorite': bool(meta.get('favorite')), 'modified': entry['modified'],
                    'images': images, 'generatedCover': generated,
                    'videos': [{'id': f['id'], 'name': f['name'], 'path': str(f['path'])} for f in entry['videos']]
                })
            items.sort(key=lambda i: (natural(i['name']), i['relative']))
            return {'root': self.state.get('root', ''), 'items': items, 'warnings': self.warnings, 'error': self.error}

    def commit_metadata(self, updates):
        # Single atomic write for all changes; restore memory if the write fails.
        previous = self.state['metadata']
        self.state['metadata'] = {**previous, **updates}
        try:
            self.save()
        except OSError:
            self.state['metadata'] = previous
            raise
        return self.snapshot()

    def edit(self, body):
        with self.lock:
            id_ = body.get('id')
            if not isinstance(id_, str) or id_ not in self.entries:
                raise ValueError('La ficha ya no está disponible. Actualiza el catálogo.')
            meta = meta_for(self.state, id_)
            if 'categories' in body:
                raw = body['categories']
                set_categories(meta, None if raw is None else clean_categories(raw))
            elif 'category' in body:  # compatibility with V1
                value = clean_text(body['category'], 120)
                set_categories(meta, clean_categories([value]) if value else None)
            if 'notes' in body:
                meta['notes'] = clean_text(body['notes'], 3000)
            if 'tags' in body:
                meta['tags'] = clean_list(body['tags'], 60)
            if 'favorite' in body:
                meta['favorite'] = body['favorite'] is True
            return self.commit_metadata({id_: meta})

    def bulk_edit(self, body):
        with self.lock:
            ids = body.get('ids')
            if not isinstance(ids, list) or not ids or any(not isinstance(i,str) or i not in self.entries for i in ids):
                raise ValueError('Selecciona fichas válidas del catálogo actual.')
            ids = list(dict.fromkeys(ids))
            co = body.get('categoryOperation', 'keep')
            to = body.get('tagOperation', 'keep')
            if co not in ('keep','add','remove','replace','auto') or to not in ('keep','add','remove','replace'):
                raise ValueError('Operación en lote no válida.')
            cn = clean_categories(body.get('categories', []))
            tn = clean_list(body.get('tags', []), 60)
            favorite = body.get('favorite', None)
            if favorite is not None and type(favorite) is not bool:
                raise ValueError('Estado de favorito no válido.')
            if (co in ('add','remove') and not cn) or (to in ('add','remove') and not tn):
                raise ValueError('Introduce al menos un valor para añadir o quitar.')
            if co == 'keep' and to == 'keep' and favorite is None:
                raise ValueError('Elige al menos una modificación.')
            updates = {}
            for id_ in ids:
                meta = meta_for(self.state, id_)
                if co == 'auto':
                    set_categories(meta, None)
                elif co != 'keep':
                    cur, _ = effective_categories(self.entries[id_], meta)
                    set_categories(meta, apply_list_operation(cur, co, cn, clean_categories))
                if to != 'keep':
                    meta['tags'] = apply_list_operation(effective_tags(meta), to, tn, lambda x: clean_list(x, 60))
                if favorite is not None:
                    meta['favorite'] = favorite
                updates[id_] = meta
            return self.commit_metadata(updates)

    def taxonomy(self, body):
        with self.lock:
            kind = body.get('kind')
            if kind not in ('category','tag'):
                raise ValueError('Tipo de clasificación no válido.')
            limit = CATEGORY_MAX if kind == 'category' else 60
            old = clean_text(body.get('old'), limit)
            new = clean_text(body.get('new'), limit)
            if not old or (kind == 'category' and (old.casefold() == UNCATEGORIZED.casefold() or new.casefold() == UNCATEGORIZED.casefold())):
                raise ValueError('Selecciona una clasificación válida.')
            if body.get('operation') not in ('rename','delete'):
                raise ValueError('Operación no válida.')
            deleting = body['operation'] == 'delete'
            if not deleting and not new:
                raise ValueError('Introduce el nombre nuevo.')
            updates = {}
            for id_, entry in self.entries.items():
                meta = meta_for(self.state, id_)
                values = effective_categories(entry, meta)[0] if kind == 'category' else effective_tags(meta)
                if not any(x.casefold() == old.casefold() for x in values):
                    continue
                replaced = [new if x.casefold() == old.casefold() else x for x in values if not (deleting and x.casefold() == old.casefold())]
                if kind == 'category':
                    set_categories(meta, clean_categories(replaced))
                else:
                    meta['tags'] = clean_list(replaced, 60)
                updates[id_] = meta
            if not updates:
                raise ValueError('No se encontraron fichas con esa clasificación.')
            return self.commit_metadata(updates)

    def video_signature(self, path):
        info = path.stat()
        return (info.st_size, info.st_mtime_ns)

    def probe_frame_video(self, body):
        entry_id, video_id = body.get('id'), body.get('video')
        if not isinstance(entry_id, str) or not isinstance(video_id, str):
            raise ValueError('Selecciona un vídeo válido.')
        path = self.find_path(entry_id, 'videos', video_id)
        signature = self.video_signature(path)
        cache_key = (str(path), signature)
        with self.lock:
            found = self.frame_probes.get(cache_key)
            if found is not None:
                self.frame_probes.move_to_end(cache_key)
                return (path, signature, found)
        if not self.frame_slots.acquire(timeout=3):
            raise ValueError('Hay otras capturas en curso. Inténtalo de nuevo en unos segundos.')
        try:
            info = frame_tools.inspect_video(path)
        finally:
            self.frame_slots.release()
        if self.video_signature(path) != signature:
            raise ValueError('El vídeo ha cambiado. Actualiza el catálogo y vuelve a intentarlo.')
        with self.lock:
            self.frame_probes[cache_key] = info
            self.frame_probes.move_to_end(cache_key)
            while len(self.frame_probes) > 64:
                self.frame_probes.popitem(last=False)
        return (path, signature, info)

    def frame_info(self, body):
        _, _, info = self.probe_frame_video(body)
        return {key: info[key] for key in ('duration', 'width', 'height')}

    def prune_previews(self):
        expired = [key for key, preview in self.previews.items() if time.monotonic() - preview['created'] > 600]
        for key in expired:
            self.previews.pop(key, None)
        while len(self.previews) > 16:
            self.previews.popitem(last=False)

    def frame_preview(self, body):
        path, signature, info = self.probe_frame_video(body)
        timestamp = frame_tools.normalized_time(body.get('time'), info['duration'])
        if not self.frame_slots.acquire(timeout=3):
            raise ValueError('Hay otras capturas en curso. Inténtalo de nuevo en unos segundos.')
        try:
            jpeg = frame_tools.extract_jpeg(path, timestamp, info['stream'])
        finally:
            self.frame_slots.release()
        if self.video_signature(path) != signature:
            raise ValueError('El vídeo ha cambiado. Vuelve a seleccionar el fotograma.')
        preview_id = secrets.token_urlsafe(24)
        with self.lock:
            self.prune_previews()
            self.previews[preview_id] = {'id': body['id'], 'video': body['video'], 'path': path,
                                         'signature': signature, 'time': timestamp, 'jpeg': jpeg,
                                         'created': time.monotonic()}
            self.prune_previews()
        return {'previewId': preview_id, 'time': timestamp, 'image': 'data:image/jpeg;base64,' + base64.b64encode(jpeg).decode('ascii')}

    def cover_path(self, entry_id, meta):
        generated = meta.get('generated_cover')
        if not isinstance(generated, dict) or not isinstance(generated.get('file'), str):
            return None
        if not isinstance(entry_id, str) or not re.fullmatch(r'[a-f0-9]{32}', entry_id):
            return None
        file = generated['file']
        if not re.fullmatch(re.escape(entry_id) + r'-[a-f0-9]{64}\.jpg', file):
            return None
        directory = self.cover_dir
        if not directory.is_dir() or linked(directory):
            return None
        path = directory / file
        if not path.is_file() or linked(path):
            return None
        return path

    def generated_image(self, entry_id, meta):
        path = self.cover_path(entry_id, meta)
        if path is None:
            return None
        generated = meta['generated_cover']
        digest = path.stem.split('-', 1)[1]
        return {'id': 'frame-' + digest, 'name': 'Fotograma generado', 'path': str(path),
                'url': f'/generated/{entry_id}/{digest}', 'generated': True,
                'time': generated.get('time', 0), 'videoName': clean_text(generated.get('video_name'), 512)}

    def generated_path(self, entry_id, digest):
        with self.lock:
            if entry_id not in self.entries:
                raise ValueError('Ficha no disponible.')
            path = self.cover_path(entry_id, meta_for(self.state, entry_id))
            if path is None or path.stem != f'{entry_id}-{digest}':
                raise ValueError('Portada no disponible.')
            return path

    def frame_save(self, body):
        entry_id, preview_id = body.get('id'), body.get('previewId')
        if not isinstance(entry_id, str) or not isinstance(preview_id, str):
            raise ValueError('Selecciona un fotograma antes de guardarlo.')
        with self.lock:
            self.prune_previews()
            preview = self.previews.get(preview_id)
            if not preview or preview['id'] != entry_id:
                raise ValueError('La previsualización ha caducado. Genera otra antes de guardar.')
            current = self.find_path(entry_id, 'videos', preview['video'])
            if current != preview['path'] or self.video_signature(current) != preview['signature']:
                raise ValueError('El vídeo ha cambiado. Vuelve a seleccionar el fotograma.')
            directory = self.cover_dir
            directory.mkdir(parents=True, exist_ok=True)
            if linked(directory) or not directory.is_dir():
                raise ValueError('No se puede utilizar la carpeta de portadas locales.')
            digest = hashlib.sha256(preview['jpeg']).hexdigest()
            target = directory / f'{entry_id}-{digest}.jpg'
            meta = meta_for(self.state, entry_id)
            previous = self.cover_path(entry_id, meta)
            # The JPEG is exactly the image selected in the preview; never edit the source video.
            created = not target.exists()
            if not created and (linked(target) or not target.is_file()):
                raise ValueError('La ruta de portada local no es válida.')
            if created:
                temporary = directory / (target.name + '.' + secrets.token_hex(8) + '.tmp')
                try:
                    with temporary.open('xb') as handle:
                        handle.write(preview['jpeg'])
                    os.replace(temporary, target)
                finally:
                    temporary.unlink(missing_ok=True)
            meta['generated_cover'] = {'file': target.name, 'video_id': preview['video'],
                                       'video_name': current.name, 'time': preview['time']}
            try:
                result = self.commit_metadata({entry_id: meta})
            except OSError:
                if created:
                    target.unlink(missing_ok=True)
                raise
            self.previews.pop(preview_id, None)
            if previous is not None and previous != target:
                try:
                    previous.unlink(missing_ok=True)
                except OSError:
                    pass
            return result

    def frame_remove(self, body):
        entry_id = body.get('id')
        with self.lock:
            if not isinstance(entry_id, str) or entry_id not in self.entries:
                raise ValueError('Ficha no disponible.')
            meta = meta_for(self.state, entry_id)
            previous = self.cover_path(entry_id, meta)
            meta.pop('generated_cover', None)
            result = self.commit_metadata({entry_id: meta})
            if previous is not None:
                try:
                    previous.unlink(missing_ok=True)
                except OSError:
                    pass
            return result

    def find_path(self, entry_id, kind, file_id=None):
        with self.lock:
            entry = self.entries.get(entry_id)
            if not entry or self.root is None:
                raise ValueError('Ficha no disponible. Actualiza el catálogo.')
            candidate = entry['path'] if kind == 'folder' else next((f['path'] for f in entry[kind] if f['id'] == file_id), None)
            if candidate is None:
                raise ValueError('Archivo no encontrado.')
            # Check every path component so a folder replaced with a junction/symlink after indexing is not followed.
            for p in (candidate, *candidate.parents):
                if p == self.root:
                    break
                if linked(p):
                    raise ValueError('El archivo ha cambiado. Actualiza el catálogo.')
            resolved = candidate.resolve(strict=True)
            if not resolved.is_relative_to(self.root):
                raise ValueError('El archivo está fuera de la biblioteca.')
            if kind == 'folder' and not resolved.is_dir() or kind != 'folder' and not resolved.is_file():
                raise ValueError('El archivo ya no existe.')
            return resolved

def open_local(path):
    if sys.platform == 'win32':
        os.startfile(str(path))
    elif sys.platform == 'darwin':
        subprocess.Popen(['open', str(path)])
    else:
        subprocess.Popen(['xdg-open', str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def choose_folder():
    # Separate process avoids keeping Tk GUI objects inside HTTP worker threads.
    script = "import tkinter as t; from tkinter import filedialog; r=t.Tk(); r.withdraw(); r.attributes('-topmost',True); p=filedialog.askdirectory(title='Seleccionar carpeta de la biblioteca'); r.destroy(); print(p)"
    try:
        env = dict(os.environ, PYTHONIOENCODING='utf-8')
        result = subprocess.run([sys.executable, '-c', script], capture_output=True, text=True, encoding='utf-8', env=env, timeout=300)
        if result.returncode:
            raise ValueError('No se pudo abrir el selector de carpetas. Escribe la ruta manualmente.')
        return result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        raise ValueError('No se pudo abrir el selector. Escribe la ruta manualmente.')

class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    def __init__(self, address, catalog):
        self.catalog = catalog
        super().__init__(address, Handler)

class Handler(BaseHTTPRequestHandler):
    server_version = 'Andromeda/2.2'
    def log_message(self, fmt, *args):
        if len(args) > 1 and str(args[1]).startswith(('4', '5')):
            super().log_message(fmt, *args)

    def valid_host(self):
        return self.headers.get('Host', '').lower() in (f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}')

    def reply(self, content, status=200, mime='application/json; charset=utf-8', cache='no-store'):
        if not isinstance(content, bytes):
            content = json.dumps(content, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', cache)
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        try:
            self.wfile.write(content)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def error_json(self, msg, code=400):
        self.reply({'error': msg}, code)

    def do_GET(self):
        if not self.valid_host():
            return self.error_json('Solo disponible en localhost.', 403)
        path = urlparse(self.path).path
        if path in ('/', '/index.html', '/style.css', '/app.js'):
            filename = 'index.html' if path in ('/', '/index.html') else path[1:]
            content = (WEB / filename).read_bytes()
            if filename == 'index.html':
                content = content.replace(b'__CATALOG_TOKEN__', TOKEN.encode('ascii'))
            return self.reply(content, mime={'index.html':'text/html; charset=utf-8', 'style.css':'text/css; charset=utf-8','app.js':'text/javascript; charset=utf-8'}[filename])
        if path == '/api/catalog':
            return self.reply(self.server.catalog.snapshot())
        generated = re.fullmatch(r'/generated/([a-f0-9]{32})/([a-f0-9]{64})', path)
        if generated:
            try:
                file = self.server.catalog.generated_path(generated[1], generated[2])
                return self.reply(file.read_bytes(), mime='image/jpeg', cache='private, no-cache')
            except (OSError, ValueError):
                return self.error_json('Portada generada no disponible.', 404)
        match = re.fullmatch(r'/media/([a-f0-9]{32})/([a-f0-9]{32})', path)
        if match:
            try:
                image = self.server.catalog.find_path(match[1], 'images', match[2])
                # Open before sending headers; the underlying file isn't exposed as a filesystem URL.
                with image.open('rb') as f:
                    self.send_response(200)
                    self.send_header('Content-Type', IMAGE_TYPES[image.suffix.lower()])
                    self.send_header('Content-Length', str(os.fstat(f.fileno()).st_size))
                    self.send_header('Cache-Control', 'no-cache')
                    self.send_header('X-Content-Type-Options', 'nosniff')
                    self.end_headers()
                    shutil.copyfileobj(f, self.wfile)
            except (BrokenPipeError, ConnectionResetError):
                pass
            except (OSError, ValueError, KeyError):
                self.error_json('Imagen no disponible.', 404)
            return
        self.error_json('No encontrado.', 404)

    def do_POST(self):
        if not self.valid_host() or not secrets.compare_digest(self.headers.get('X-Catalog-Token', ''), TOKEN):
            return self.error_json('Petición no autorizada. Recarga la página.', 403)
        origin = self.headers.get('Origin')
        if origin and origin != f"http://{self.headers.get('Host')}":
            return self.error_json('Origen no autorizado.', 403)
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if size < 0 or size > 2_000_000:
                return self.error_json('Petición demasiado grande.', 413)
            body = json.loads(self.rfile.read(size) or b'{}')
            if not isinstance(body, dict):
                raise ValueError('Petición no válida.')
            catalog = self.server.catalog
            route = urlparse(self.path).path
            if route == '/api/root':
                return self.reply(catalog.scan(body.get('path'), persist=True))
            if route == '/api/scan':
                return self.reply(catalog.scan())
            if route == '/api/edit':
                return self.reply(catalog.edit(body))
            if route == '/api/bulk':
                return self.reply(catalog.bulk_edit(body))
            if route == '/api/taxonomy':
                return self.reply(catalog.taxonomy(body))
            if route == '/api/frame/info':
                return self.reply(catalog.frame_info(body))
            if route == '/api/frame/preview':
                return self.reply(catalog.frame_preview(body))
            if route == '/api/frame/save':
                return self.reply(catalog.frame_save(body))
            if route == '/api/frame/remove':
                return self.reply(catalog.frame_remove(body))
            if route == '/api/pick':
                return self.reply({'path': choose_folder()})
            if route == '/api/open':
                kind = 'folder' if body.get('kind') == 'folder' else 'videos'
                file = catalog.find_path(body.get('id'), kind, body.get('video'))
                open_local(file)
                return self.reply({'ok': True})
            self.error_json('No encontrado.', 404)
        except (OSError, ValueError, TypeError) as e:
            self.error_json(str(e) or 'No se pudo completar la operación.')
        except Exception as e:
            print('Error:', e, file=sys.stderr)
            self.error_json('Error interno. Revisa la ventana del servidor.', 500)

def main():
    parser = argparse.ArgumentParser(description='Catálogo audiovisual local')
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--data', type=Path, default=BASE / 'catalogo.json')
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    catalog = Catalog(args.data.resolve())
    try:
        server = Server(('127.0.0.1', args.port), catalog)
    except OSError as e:
        print(f'No se pudo iniciar el servidor: {e}. Si ya está abierto, visita http://127.0.0.1:{args.port}.')
        return 1
    url = f'http://127.0.0.1:{server.server_port}'
    print(f'Catálogo local: {url}\nNo cierres esta ventana mientras uses la biblioteca. Ctrl+C para terminar.')
    if not args.no_browser:
        threading.Timer(0.35, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nCatálogo cerrado.')
    finally:
        server.server_close()
    return 0

if __name__ == '__main__':
    raise SystemExit(main())

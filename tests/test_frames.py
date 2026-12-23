"""Integration tests. No media downloads; test videos are generated locally."""
from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Andromeda'))
import app
import frame_tools


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Install FFmpeg and FFprobe to run video integration tests.')
class FrameCaptureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.root = base / 'Mi biblioteca'
        self.folder = self.root / 'Películas' / 'Sin portada'
        self.folder.mkdir(parents=True)
        self.video = self.folder / 'Vídeo de prueba.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=red:s=320x180:r=10:d=2',
                        '-f', 'lavfi', '-i', 'color=blue:s=320x180:r=10:d=2', '-filter_complex',
                        '[0:v][1:v]concat=n=2:v=1:a=0[v]', '-map', '[v]', '-c:v', 'mpeg4',
                        '-threads', '1', str(self.video)], check=True)
        other = self.root / 'Series' / 'Con portada'
        other.mkdir(parents=True)
        self.mkv = other / 'Capítulo 01.mkv'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(self.video), '-c', 'copy', str(self.mkv)], check=True)
        self.original_photo = other / 'original.jpg'
        self.original_photo.write_bytes(frame_tools.extract_jpeg(self.mkv, .5, frame_tools.inspect_video(self.mkv)['stream']))
        self.original_hash = digest(self.video)
        self.photo_hash = digest(self.original_photo)
        self.state = base / 'appdata' / 'catalogo.json'
        self.catalog = app.Catalog(self.state)
        self.catalog.scan(str(self.root), persist=True)
        self.server = app.Server(('127.0.0.1', 0), self.catalog)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)
        self.url = f'http://127.0.0.1:{self.server.server_port}'
        self.item = self.entry('Sin portada')
        self.other = self.entry('Con portada')

    def stop_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(3)

    def entry(self, name):
        return next(i for i in self.catalog.snapshot()['items'] if i['name'] == name)

    def post(self, path, body, token=app.TOKEN):
        req = Request(self.url+path, data=json.dumps(body).encode(),
                      headers={'Content-Type':'application/json', 'X-Catalog-Token':token})
        with urlopen(req, timeout=60) as response:
            return json.load(response)

    def preview(self, item, timestamp):
        return self.post('/api/frame/preview', {'id':item['id'], 'video':item['videos'][0]['id'], 'time':timestamp})

    def test_preview_save_rescan_replace_remove(self):
        ref = {'id': self.item['id'], 'video': self.item['videos'][0]['id']}
        self.assertFalse(self.item['images'])
        info = self.post('/api/frame/info', ref)
        self.assertAlmostEqual(info['duration'], 4, places=1)
        first = self.preview(self.item, .5)
        second = self.preview(self.item, 2.5)
        self.assertNotEqual(first['image'], second['image'], 'Different timestamps should produce different colors')
        result = self.post('/api/frame/save', {'id':self.item['id'], 'previewId':second['previewId']})
        saved = self.entry('Sin portada')['generatedCover']
        self.assertTrue(saved['generated'])
        self.assertEqual(saved['time'], 2.5)
        self.assertEqual(Path(saved['path']).parent, self.state.parent / 'catalogo-portadas')
        expected = base64.b64decode(second['image'].split(',', 1)[1])
        self.assertEqual(Path(saved['path']).read_bytes(), expected)
        with urlopen(self.url+saved['url']) as response:
            self.assertEqual(response.headers['Content-Type'], 'image/jpeg')
            self.assertEqual(response.read(), expected)
        self.catalog.scan()
        restored = app.Catalog(self.state)
        self.assertEqual(next(i for i in restored.snapshot()['items'] if i['id']==self.item['id'])['generatedCover']['url'], saved['url'])
        self.post('/api/edit', {'id':self.item['id'], 'categories':['Acción'], 'favorite':True})
        self.post('/api/frame/save', {'id':self.item['id'], 'previewId':first['previewId']})
        replacement = self.entry('Sin portada')['generatedCover']
        self.assertNotEqual(replacement['url'], saved['url'])
        self.assertFalse(Path(saved['path']).exists())
        self.assertTrue(self.entry('Sin portada')['favorite'])
        self.post('/api/frame/remove', {'id':self.item['id']})
        self.assertFalse(self.entry('Sin portada')['images'])
        self.assertFalse(Path(replacement['path']).exists())
        self.assertEqual(digest(self.video), self.original_hash)

    def test_mkv_and_original_photo_preserved(self):
        original = self.other['images'][0]
        preview = self.preview(self.other, 1.0)
        self.post('/api/frame/save', {'id':self.other['id'], 'previewId':preview['previewId']})
        updated = self.entry('Con portada')
        self.assertEqual(len(updated['images']), 2)
        self.assertEqual(updated['images'][0], original)
        self.assertTrue(updated['images'][1]['generated'])
        self.post('/api/frame/remove', {'id':self.other['id']})
        self.assertEqual(self.entry('Con portada')['images'], [original])
        self.assertEqual(digest(self.original_photo), self.photo_hash)

    def test_invalid_requests_and_expired_previews(self):
        ref = {'id': self.item['id'], 'video': self.item['videos'][0]['id']}
        for bad in (-1, 4, 10000000, 'not a time'):
            with self.assertRaises(HTTPError) as error:
                self.post('/api/frame/preview', {**ref, 'time':bad})
            self.assertEqual(error.exception.code, 400)
        with self.assertRaises(HTTPError) as error:
            self.post('/api/frame/info', ref, token='bad')
        self.assertEqual(error.exception.code, 403)
        preview = self.preview(self.item, .5)
        with self.assertRaises(HTTPError):
            self.post('/api/frame/save', {'id':self.other['id'], 'previewId':preview['previewId']})
        self.catalog.previews[preview['previewId']]['created'] = time.monotonic() - 601
        with self.assertRaises(HTTPError):
            self.post('/api/frame/save', {'id':self.item['id'], 'previewId':preview['previewId']})
        self.assertIsNone(self.entry('Sin portada')['generatedCover'])

    def test_rollback_on_write_error(self):
        preview = self.preview(self.item, .5)
        with patch.object(self.catalog, 'save', side_effect=OSError('write error')):
            with self.assertRaises(HTTPError):
                self.post('/api/frame/save', {'id':self.item['id'], 'previewId':preview['previewId']})
        self.assertIsNone(self.entry('Sin portada')['generatedCover'])
        self.assertEqual(list(self.catalog.cover_dir.glob('*.jpg')), [])


class DependencyTests(unittest.TestCase):
    def test_missing_ffmpeg_reports_clear_message(self):
        with patch.object(frame_tools.shutil, 'which', return_value=None), patch.object(Path, 'is_file', return_value=False):
            with self.assertRaisesRegex(ValueError, 'instala FFmpeg'):
                frame_tools.inspect_video(Path('missing.mp4'))


if __name__ == '__main__':
    unittest.main()

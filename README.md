# Andromeda

**A local media library for movies, series and personal video collections.**

Andromeda turns existing folders into a visual catalog you can browse from your browser. Organize your collection with covers, categories, tags and favorites, while keeping the original files in their current location. Videos open in your operating system's default player; no media server, account or cloud upload is required.

[Leer en español](LEEME.md)

## Features

- Recursive folder discovery, with one catalog entry per folder containing videos.
- Responsive gallery with portrait, square and landscape covers; mixed-orientation image carousels without cropping.
- Multiple videos per entry, with a file selector and direct access to the original folder.
- Automatic or custom categories, multiple tags, favorites and personal notes.
- Combined text search and advanced include/exclude/ignore filters, with all/any matching.
- Catalog management, batch editing and classification merging.
- **Frame capture:** choose a video, navigate to a timestamp, preview a frame and save it as a generated cover. Replace or remove the generated cover without changing the source video (requires FFmpeg).
- Local JSON persistence and manual rescanning of the media library.

## Requirements

| Component | Purpose |
| --- | --- |
| Python 3.10+ | Local HTTP server; Python standard library only. |
| Windows 10/11 | Primary target platform, with the included batch launcher. |
| Modern browser | Catalog interface. |
| FFmpeg and FFprobe (optional) | Video inspection and frame capture. Required only for the cover-generation feature. |

No third-party Python packages or database installation are needed.

## Getting started

1. Download or clone this repository and extract the ZIP if necessary.
2. Install [Python](https://www.python.org/downloads/) and enable the **Add Python to PATH** option on Windows.
3. Open `Andromeda/Iniciar.bat`, or start the application from a terminal:

   ```powershell
   cd Andromeda
   py -3 app.py
   ```

4. Open [http://127.0.0.1:8765](http://127.0.0.1:8765) if the browser does not open automatically.
5. Click **Elegir carpeta**, choose your media library's root folder and click **Analizar carpeta**.

Keep the server console open while using the catalog. Press `Ctrl+C` to stop it. The interface is currently in Spanish.

To use a different local port:

```powershell
py -3 app.py --port 8766
```

### Folder structure

```text
Multimedia/
├── Movies/
│   ├── A movie/
│   │   ├── movie.mkv
│   │   ├── poster.jpg
│   │   └── still.webp
│   └── Another movie/
│       └── movie.mp4
└── Series/
    └── A series/
        ├── episode01.mp4
        ├── episode02.mp4
        └── cover.jpg
```

Selecting `Multimedia` creates three entries: `A movie`, `Another movie` and `A series`. The parent path provides the initial automatic category. An entry without an image shows a placeholder and an option to choose a video frame. Images and videos are sorted naturally by name.

## Generate a cover from a video

Install [FFmpeg](https://ffmpeg.org/download.html) together with FFprobe. On Windows, one option is WinGet:

```powershell
winget install --id Gyan.FFmpeg --exact
```

Open a new terminal and verify that both commands are available:

```powershell
ffmpeg -version
ffprobe -version
```

Alternatively, place both executables in `Andromeda/tools/ffmpeg/bin/`. Restart Andromeda after installing the tools. FFmpeg is not bundled with this repository.

1. On a card without an image, click **Elegir fotograma** (Choose frame). You can also use this action from the entry details.
2. Select the source video if the folder contains several files.
3. Move the timeline slider or enter a time in seconds. Use **Previsualizar** to inspect the frame.
4. Click **Guardar como portada** to save exactly the previewed image.

The frame is generated as a local JPEG and stored separately from your media. If original photos exist, they remain in the carousel alongside the generated image. You can replace or remove the generated cover from the entry details. Where a video duration is unavailable, you can enter the timestamp manually.

Frame capture works with codecs and containers supported by your installed FFmpeg build. Video playback itself still uses your default external player and does not require FFmpeg.

## Search and organization

Select a category or tag in the sidebar, then search by name, category, tag, note, original path or video filename. These filters can be combined with **Filtros avanzados**:

| State | Behavior |
| --- | --- |
| **Sí** | Include matching entries. |
| **No** | Exclude matching entries, overriding inclusion filters. |
| **Ignorar** | Do not apply this classification. |

For inclusion filters, choose **Todas** to require every selected classification or **Al menos una** to require any of them. Use **Administrar catálogo** to select multiple entries, edit classifications in bulk, merge or rename categories and tags, and manage favorites.

Use **Abrir carpeta** or **Copiar ruta** to access the original media location. These actions never rename, move or delete the original files.

## Storage, updates and privacy

The server listens only on `127.0.0.1`. Media and metadata stay on the local computer. Do not expose the server to the Internet or use it as a multi-user media server.

| Local data | Contents |
| --- | --- |
| `Andromeda/catalogo.json` | Media root, classifications, favorites, notes and generated-cover references. |
| `Andromeda/catalogo-portadas/` | Generated JPEG cover images. |

Both are created at runtime and excluded from Git. Back up these two locations before updating or migrating the application. Copy the new source files over the old installation while the server is stopped, keeping your local data intact. Changing the original folder path or name creates a new entry identity, so its existing metadata is not automatically transferred.

If `catalogo.json` was previously tracked by Git, removing it from the index does not erase it from your computer or from older commits:

```powershell
git rm --cached Andromeda/catalogo.json
```

## Supported media

- **Videos:** MP4, MKV, AVI, MOV, WMV, M4V, WebM, MPEG, MPG, TS, M2TS, FLV, 3GP, OGV, VOB and MTS.
- **Images:** JPG, JPEG, JFIF, PNG, WebP, GIF, BMP and AVIF (browser-dependent).
- Frame capture is subject to FFmpeg's supported codecs; external playback depends on the associated player.

## Project structure

```text
Andromeda/
├── app.py             # HTTP server, filesystem scanner and catalog persistence
├── frame_tools.py     # FFmpeg video inspection and JPEG extraction
├── Iniciar.bat        # Windows launcher
└── web/
    ├── index.html     # Application interface
    ├── app.js         # Catalog and frame-picker interactions
    └── style.css      # Responsive visual layout
README.md              # English documentation
LEEME.md               # Spanish documentation
tests/                 # Frame capture integration tests
.gitignore             # Local data, tools and Python artifacts
```

## Development and tests

From the repository root, run the standard-library integration tests:

```powershell
py -3 -m unittest discover -s tests -v
```

The tests generate their own small MP4 and MKV files locally using FFmpeg. They verify frame extraction, preview persistence, replacement, removal, and the original files remaining intact. Video integration tests are skipped if FFmpeg and FFprobe are not installed.

## Troubleshooting

| Problem | Solution |
| --- | --- |
| Python is not found | Install Python 3.10+ and enable PATH. |
| The default port is busy | Start with `py -3 app.py --port 8766`. |
| The folder picker fails | Enter the absolute path manually. |
| Frame capture is unavailable | Check that `ffmpeg` and `ffprobe` are available, then restart the server. |
| No frame at the chosen time | Select an earlier timestamp or try another video file. |
| The video does not open | Configure a Windows default player for that file extension. |
| An updated folder is missing | Click **Actualizar** to rescan. |

## Scope and limitations

Andromeda indexes local folders rather than searching online movie databases. Scanning is manual; symbolic links and Windows junctions are skipped. Original images are displayed directly, so very large collections can take longer to load. Generated covers are scaled to a maximum of 1280 pixels on either side. The project is intended for personal, local use.

# web-video-player-for-movies-series-etc
web video player for movies series etc ussing pyhton html and css, its very simple 

# REQUIREMENTS
- Windows 10/11, Python 3.10 or later, and a modern browser.
- No extra packages, database, accounts, or Internet connection required.

# FIRST LAUNCH
1. Extract the entire ZIP to a normal folder (do not run the BAT file inside the ZIP).
2. If you do not have Python, install it from https://www.python.org/downloads/
     and check Add Python to PATH. You can verify it with `py --version`.
3. Double-click Iniciar.bat. http://127.0.0.1:8765 will open.
     Keep the black console window open while using the app.
4. Click Choose folder (Elegir carpeta). Browse for or type the full path of the
     main folder, for example D:\Multimedia. Click Scan folder (Analizar carpeta).
5. Click a cover to open the video. If there are multiple videos, pick one from the list.
     The arrows show the other photos in that folder. Click the title or the
     three dots to edit the entry details and open its folder.

# EXAMPLE STRUCTURE
  D:\Multimedia\          <- select this folder
      Pelis\
          AAA1\
              video.mkv
              portada.jpg
              otra.png
          AAA2\
              pelicula.mp4
              portada.webp
      Series\
          BBB1\
              episodio1.mp4
              episodio2.mp4
              imagen.jpg

  Result: three entries named AAA1, AAA2, and BBB1. Categories: Pelis and
  Series. Only one entry is created per folder with videos directly inside.
  If there are deeper levels, the automatic category includes the full parent path.
  Folders without videos do not become entries. Without images, a neutral cover
  is shown. Photos and videos are sorted naturally by name (for example,
  imagen2 before imagen10).

# ORGANIZATION
- Search by name, category, tags, notes, or video filename.
- Sort by name, folder modification date, category, or number of videos.
- Filter by category, favorites, tags, and whether a cover is present.
- Open details to customize category, tags, and notes; mark as a favorite
    and save. Leaving category blank restores the automatic category.
- Refresh (Actualizar) scans all folders again without losing metadata for
    entries that stay in the same location. Adding, moving, or renaming a
    folder requires Refresh; a path change counts as a new entry.
- Video formats: MP4, MKV, AVI, MOV, WMV, M4V, WEBM, MPEG, MPG, TS,
    M2TS, FLV, 3GP, OGV, VOB, and MTS.
- Images: JPG/JPEG, JFIF, PNG, WEBP, GIF, BMP, and AVIF (browser-dependent).
- The video opens in the player associated with the file extension in Windows.
    The browser does not need to support its codec. If there is no association,
    configure the default player in Windows.

# PRIVACY AND BACKUP
- The server listens exclusively on 127.0.0.1. It is not exposed on the
    network or the Internet. Original files are never copied or modified.
- catalogo.json is created when setting up the library and stores its path,
    custom categories, tags, notes, and favorites. Back it up if you want to
    keep that organization. It does not contain the videos or their photos.
- Symbolic links and junctions are skipped to avoid traversing other paths.
- Images are read from disk when displayed. A collection with very large
    images may take time to load; thumbnails are not generated in this version.
- Refreshing is manual. There is no AI content classification or lookup of
    movie metadata services.

# MANUAL START / TROUBLESHOOTING
  From PowerShell, inside the extracted folder: py -3 app.py
  If port 8765 is in use: py -3 app.py --port 8766
  If Browse (Examinar) does not work, type the path directly.
  To close the program, press Ctrl+C in the server window.

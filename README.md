# web-video-player-for-movies-series-etc
web video player for movies series etc ussing pyhton html and css, its very simple 

## REQUIREMENTS
- Windows 10/11, Python 3.10 or later, and a modern browser.
- No extra packages, database, accounts, or Internet connection required.

## INSTALL OR UPDATE
1. Extract the entire ZIP to a normal folder (do not run the BAT file inside the ZIP).
2. If you already had Fotograma 1.0, close its server window before updating.
     Copy the files from the new version over the previous folder. Keep
     catalogo.json: your library, categories, tags, notes, and favorites are
     stored there. Make a backup copy of that file before updating. The ZIP does
     not include catalogo.json and does not overwrite your data. Version 2.0
     interprets single categories from version 1.0 as a one-item category list.
3. If you do not have Python, install it from https://www.python.org/downloads/
     and check Add Python to PATH. You can verify it with `py --version`.
4. Double-click Iniciar.bat. http://127.0.0.1:8765 will open.
     Keep the black console window open while using the app.
5. Click Choose folder (Elegir carpeta). Browse for or type the full path of the
     main folder, for example D:\Multimedia. Click Scan folder (Analizar carpeta).
6. Click a cover to open the video. If there are multiple videos, pick one from the list.
     The arrows show the other photos in that folder. Click the title or the
     three dots to open the details, edit classifications, and view the
     original paths.

## EXAMPLE STRUCTURE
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

## MULTIPLE CATEGORIES AND TAGS
- Click the three dots or an entry's name.
- Uncheck "Use automatic category" ("Usar categoría automática"). Type one category per line:
      Pelis
      Acción
      Ciencia ficción
- Tags are also entered one per line, for example Pendiente, 4K, Favoritas
    (each on its own line). Categories and tags appear in the sidebar and
    update when saved.
- Saving an empty custom category list leaves the entry with no category.
    Re-checking automatic category restores the parent path.
- You can edit notes and favorite status in the same details view.

## SEARCH AND COMBINED FILTERS
- Search by name, category, tags, notes, path, or video filename.
    Example: typing "acción AAA1" searches for both words in the entry.
- The sidebar selection and search box combine with each other. They also
    combine with the cover filter and advanced filters.
- Click "Advanced filters" ("Filtros avanzados") to see detected categories
    and tags. Each one has three states: Yes (include), No (exclude), Ignore
    (do not apply).
- Matching for Yes filters: "All" ("Todas") requires the entry to have every
    classification marked Yes; "At least one" ("Al menos una") requires one of them.
- No filters always exclude an entry even if it matches Yes filters.
    If there are no Yes filters, all non-excluded entries are shown.
- Filters remain active when closing the panel, and "Clear filters"
    ("Limpiar filtros") resets all classifications in the panel to Ignore. These
    are session filters; they do not change your saved categories or tags.
- Sort by name, folder modification date, category, or number of videos.
    Filter by favorites, tags, and whether a cover is present.

## MANAGE CATALOG
- In the sidebar, click "Manage catalog" ("Administrar catálogo") to view
    entries in a table with categories, tags, original path, and access to details.
- You can select entries by checking their boxes or all visible ones. Selection
    is preserved when changing filters: the counter shows how many selected
    entries are outside the current view. "Clear selection" ("Limpiar selección")
    unchecks them.
- "Batch edit" ("Edición en lote"): adds, removes, or replaces categories and
    tags on selected entries. You can also restore the automatic category or
    mark/unmark favorites. Replacing with an empty list removes ALL categories
    or tags from selected entries (without touching files). "Do not change"
    ("No cambiar") options keep current information.
- "Manage classifications" ("Gestionar clasificaciones"): pick an existing
    category or tag and rename or delete it from indexed entries. If renamed to an
    existing classification, they merge without duplicates. Affected automatic
    categories become custom ones. New videos indexed later continue using their
    automatic path-based classification.
- To edit notes, favorites, or an entry's full details, click its name or the
    edit button in the table.

## ACCESS TO ORIGINAL FILES
- On each entry, "Open folder" ("Abrir carpeta") opens its location in File
    Explorer. "Copy path" ("Copiar ruta") copies the folder's full path to the
    clipboard.
- The full original path is shown in the details view. You can select and copy
    it manually, or use the copy button.
- Each video has a button to copy the exact file path. In the "Original
    images" ("Imágenes originales") section, you can also copy photo paths.
- Clicking a cover or video name opens the video in the player associated with
    its extension in Windows. The browser does not need to support its codec.
    If there is no association, configure the default player.

## UPDATES, FORMATS, AND PRIVACY
- Refresh (Actualizar) scans all folders again without losing metadata for
    entries that stay in the same location. Adding, moving, or renaming a
    folder requires Refresh; a path change counts as a new entry.
- Video formats: MP4, MKV, AVI, MOV, WMV, M4V, WEBM, MPEG, MPG, TS,
    M2TS, FLV, 3GP, OGV, VOB, and MTS.
- Images: JPG/JPEG, JFIF, PNG, WEBP, GIF, BMP, and AVIF (browser-dependent).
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

## MANUAL START / TROUBLESHOOTING
  From PowerShell, inside the extracted folder: py -3 app.py
  If port 8765 is in use: py -3 app.py --port 8766
  If Browse (Examinar) does not work, type the path directly.
  To close the program, press Ctrl+C in the server window.

# MANUAL START / TROUBLESHOOTING
  From PowerShell, inside the extracted folder: py -3 app.py
  If port 8765 is in use: py -3 app.py --port 8766
  If Browse (Examinar) does not work, type the path directly.
  To close the program, press Ctrl+C in the server window.

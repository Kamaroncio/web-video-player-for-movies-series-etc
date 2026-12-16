# REQUISITOS
  - Windows 10/11, Python 3.10 o posterior y un navegador moderno.
  - No requiere paquetes adicionales, base de datos, cuentas ni Internet.

## INSTALAR O ACTUALIZAR
  1. Extrae todo el ZIP a una carpeta normal (no ejecutes el BAT dentro del ZIP).
  2. Si no tienes Python, instálalo desde https://www.python.org/downloads/
     y marca Add Python to PATH. Se puede comprobar con `py --version`.
  3. Haz doble clic en Iniciar.bat. Se abrirá http://127.0.0.1:8765.
     Mantén abierta la ventana negra mientras uses la aplicación.
  4. Pulsa Elegir carpeta. Examina o escribe la ruta absoluta de la carpeta
     principal, por ejemplo D:\Multimedia. Pulsa Analizar carpeta.
  5. Pulsa una portada para abrir el vídeo. Si hay varios, elige de la lista.
     Las flechas muestran las otras fotos de esa carpeta. Pulsa el título o los
     tres puntos para abrir los detalles, editar las clasificaciones y consultar
     las rutas originales.

## ESTRUCTURA DE EJEMPLO
  D:\Multimedia\          <- selecciona esta carpeta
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

  Resultado: tres fichas llamadas AAA1, AAA2 y BBB1. Categorías: Pelis y
  Series. Solo se crea una ficha por carpeta con vídeos directamente dentro.
  Si hay más niveles, la categoría automática incluye toda la ruta de padres.
  Las carpetas sin vídeos no se convierten en fichas. Sin imágenes, se muestra
  una portada neutra. Las fotos y los vídeos se ordenan de forma natural por
  nombre (por ejemplo, imagen2 antes de imagen10).

## MÚLTIPLES CATEGORÍAS Y ETIQUETAS
  - Pulsa los tres puntos o el nombre de una ficha.
  - Desmarca «Usar categoría automática». Escribe una categoría por línea:
      Pelis
      Acción
      Ciencia ficción
  - Las etiquetas también se introducen una por línea, por ejemplo Pendiente,
    4K, Favoritas (cada una en su propia línea). Las categorías y etiquetas
    aparecen en el menú lateral y se actualizan al guardar.
  - Guardar la lista personalizada de categorías vacía deja la ficha sin
    categoría. Volver a marcar la categoría automática restaura la ruta de padres.
  - Puedes modificar las notas y el estado de favorito en los mismos detalles.

## BÚSQUEDA Y FILTROS COMBINADOS
  - Buscar por nombre, categoría, etiquetas, notas, ruta o nombre de vídeo.
    Ejemplo: escribir «acción AAA1» busca las dos palabras en la ficha.
  - La selección del menú lateral y el buscador se combinan entre sí. También se
    combinan con el filtro de portada y los filtros avanzados.
  - Pulsa «Filtros avanzados» para ver las categorías y etiquetas detectadas.
    Cada una admite tres estados: Sí (incluir), No (excluir), Ignorar (no aplicar).
  - Coincidencia de los filtros Sí: «Todas» exige que la ficha tenga cada una de
    las clasificaciones marcadas Sí; «Al menos una» exige una de ellas.
  - Los filtros No siempre excluyen una ficha aunque cumpla los filtros Sí.
    Si no hay filtros Sí, se muestran todas las fichas que no estén excluidas.
  - Los filtros se mantienen al cerrar el panel, y «Limpiar filtros» vuelve
    todas las clasificaciones del panel a Ignorar. Son filtros de sesión;
    no cambian tus categorías ni etiquetas guardadas.
  - Ordenar por nombre, fecha de modificación de la carpeta, categoría o número
    de vídeos. Filtrar por favoritos, etiquetas y existencia de portada.

## ADMINISTRAR CATÁLOGO
  - En el menú lateral, pulsa «Administrar catálogo» para ver las fichas en una
    tabla con categorías, etiquetas, ruta original y acceso a los detalles.
  - Puedes seleccionar fichas marcando sus casillas o todas las visibles. La
    selección se conserva al cambiar los filtros: el contador indica cuántas
    fichas seleccionadas están fuera de la vista. «Limpiar selección» las desmarca.
  - «Edición en lote»: añade, quita o reemplaza categorías y etiquetas de las
    fichas seleccionadas. También puedes restaurar la categoría automática o
    marcar/quitar favoritos. Reemplazar por una lista vacía elimina TODAS las
    categorías o etiquetas de las fichas seleccionadas (sin tocar los archivos).
    Las opciones «No cambiar» conservan la información actual.
  - «Gestionar clasificaciones»: elige una categoría o etiqueta existente y
    renómbrala o elimínala de las fichas indexadas. Si se renombra a una
    clasificación existente, se fusionan sin duplicados. Las categorías
    automáticas afectadas pasan a ser personalizadas. Los nuevos vídeos que se
    indexen posteriormente siguen usando su clasificación automática por ruta.
  - Para editar notas, favoritos o la información completa de una ficha,
    pulsa su nombre o el botón de edición en la tabla.

## ACCESO A LOS ARCHIVOS ORIGINALES
  - En cada ficha, «Abrir carpeta» abre su ubicación en el Explorador de Windows.
    «Copiar ruta» copia la ruta absoluta de la carpeta al portapapeles.
  - En los detalles se muestra la ruta original completa. Puedes seleccionarla
    y copiarla manualmente, o usar el botón de copia.
  - Cada vídeo tiene un botón para copiar la ruta exacta del archivo. En el
    apartado «Imágenes originales» también puedes copiar las rutas de las fotos.
  - Pulsar una portada o un nombre de vídeo abre el vídeo en el reproductor
    asociado a su extensión en Windows. No es necesario que el navegador soporte
    su códec. Si no hay asociación, configura el reproductor predeterminado.

## ACTUALIZACIÓN, FORMATOS Y PRIVACIDAD
  - Actualizar vuelve a explorar todas las carpetas sin perder los metadatos de
    las fichas que mantienen su misma ubicación. Añadir, mover o renombrar una
    carpeta requiere Actualizar; un cambio de ruta cuenta como ficha nueva.
  - Formatos de vídeo: MP4, MKV, AVI, MOV, WMV, M4V, WEBM, MPEG, MPG, TS,
    M2TS, FLV, 3GP, OGV, VOB y MTS.
  - Imágenes: JPG/JPEG, JFIF, PNG, WEBP, GIF, BMP y AVIF (según navegador).
  - El servidor escucha exclusivamente en 127.0.0.1. No está publicado en la
    red ni en Internet. Los archivos originales nunca se copian ni se alteran.
  - catalogo.json se crea al configurar la biblioteca y contiene su ruta,
    categorías personalizadas, etiquetas, notas y favoritos. Haz una copia si
    quieres conservar esa organización. No contiene los vídeos ni sus fotos.
  - Se omiten enlaces simbólicos y junctions para evitar recorrer otras rutas.
  - Las imágenes se leen del disco al mostrarlas. Una colección con imágenes
    muy grandes puede tardar en cargar; no se generan miniaturas en esta versión.
  - La actualización es manual. No se clasifica por contenido con IA ni se
    consultan servicios de información sobre películas.

## INICIO MANUAL / INCIDENCIAS
  Desde PowerShell, dentro de la carpeta extraída: py -3 app.py
  Si el puerto 8765 está ocupado: py -3 app.py --port 8766
  Si Examinar no funciona, escribe la ruta directamente.
  Para cerrar el programa pulsa Ctrl+C en la ventana del servidor.

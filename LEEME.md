# Andromeda

**Catálogo multimedia local para películas, series y colecciones personales de vídeo.**

Andromeda convierte tus carpetas existentes en una biblioteca visual que puedes explorar desde el navegador. Organiza los archivos con portadas, categorías, etiquetas y favoritos sin cambiar su ubicación. Los vídeos se abren en el reproductor predeterminado del sistema: no requiere una cuenta, un servicio externo ni subir archivos a Internet.

[English documentation](README.md)

## Funcionalidades

- Exploración recursiva de carpetas: una ficha por cada carpeta que contiene vídeos.
- Galería adaptable a portadas verticales, horizontales y cuadradas; carruseles mixtos sin recortar imágenes.
- Selector de archivos para fichas con varios vídeos y acceso directo a la ruta original.
- Categorías automáticas o personalizadas, etiquetas múltiples, favoritos y notas.
- Búsqueda combinada y filtros avanzados de inclusión, exclusión e ignorar, con coincidencia de todas o alguna clasificación.
- Administración del catálogo, edición en lote y fusión de clasificaciones.
- **Captura de fotogramas:** selecciona un vídeo, busca un instante, previsualiza la imagen y guárdala como portada. Puedes reemplazarla o quitarla sin cambiar el vídeo original (requiere FFmpeg).
- Persistencia local en JSON y actualización manual de las carpetas.

## Requisitos

| Componente | Finalidad |
| --- | --- |
| Python 3.10 o posterior | Servidor HTTP local; solo biblioteca estándar de Python. |
| Windows 10/11 | Plataforma principal, con lanzador BAT incluido. |
| Navegador moderno | Interfaz del catálogo. |
| FFmpeg y FFprobe (opcionales) | Necesarios únicamente para analizar vídeos y generar portadas desde fotogramas. |

No es necesario instalar paquetes adicionales de Python ni una base de datos.

## Primer inicio

1. Descarga o clona el repositorio y descomprime el ZIP si procede.
2. Instala [Python](https://www.python.org/downloads/) y marca **Add Python to PATH** en Windows.
3. Ejecuta `Andromeda/Iniciar.bat` o inicia el servidor desde PowerShell:

   ```powershell
   cd Andromeda
   py -3 app.py
   ```

4. Abre [http://127.0.0.1:8765](http://127.0.0.1:8765) si el navegador no se inicia automáticamente.
5. Pulsa **Elegir carpeta**, selecciona la raíz de tu colección y pulsa **Analizar carpeta**.

Mantén abierta la consola mientras utilices la aplicación. Para cerrar el servidor, pulsa `Ctrl+C`. Si el puerto está ocupado, utiliza:

```powershell
py -3 app.py --port 8766
```

### Organización de carpetas

```text
Multimedia/
├── Películas/
│   ├── Una película/
│   │   ├── pelicula.mkv
│   │   ├── portada.jpg
│   │   └── imagen.webp
│   └── Otra película/
│       └── pelicula.mp4
└── Series/
    └── Una serie/
        ├── episodio01.mp4
        ├── episodio02.mp4
        └── portada.jpg
```

Al seleccionar `Multimedia`, se crean tres fichas. El nombre de la carpeta que contiene directamente los vídeos será el título; la ruta superior será su categoría automática. Las fichas sin imágenes mostrarán una portada neutra y la opción de elegir un fotograma. Los archivos se ordenan naturalmente por nombre.

## Crear una portada desde un fotograma

Instala [FFmpeg](https://ffmpeg.org/download.html) y FFprobe. Una forma de hacerlo en Windows es mediante WinGet:

```powershell
winget install --id Gyan.FFmpeg --exact
```

Abre una consola nueva y comprueba ambos ejecutables:

```powershell
ffmpeg -version
ffprobe -version
```

También puedes colocar los dos ejecutables en `Andromeda/tools/ffmpeg/bin/`. Reinicia Andromeda tras instalar las herramientas. FFmpeg no se distribuye incluido en el repositorio.

1. En una ficha sin imágenes, pulsa **Elegir fotograma**. La opción también está en los detalles de cualquier ficha.
2. Selecciona el vídeo si hay varios archivos.
3. Desplázate por la barra de tiempo o introduce el instante en segundos y previsualiza la imagen.
4. Pulsa **Guardar como portada** para utilizar exactamente el fotograma previsualizado.

Se guarda un JPG generado en una carpeta de datos independiente de los vídeos originales. Si existen otras fotos, permanecerán en el carrusel junto con el fotograma generado. Desde los detalles puedes cambiar o quitar el fotograma. Si no se conoce la duración del vídeo, introduce el instante manualmente.

La extracción depende de los códecs compatibles con tu instalación de FFmpeg. Reproducir vídeos con el reproductor externo no requiere FFmpeg.

## Búsqueda y clasificación

Combina la búsqueda por nombre, categoría, etiquetas, notas, ruta o nombre de vídeo con las opciones del menú lateral. En **Filtros avanzados** puedes asignar tres estados:

| Estado | Comportamiento |
| --- | --- |
| **Sí** | Incluir fichas que coincidan. |
| **No** | Excluir fichas que coincidan, aunque cumplan los filtros positivos. |
| **Ignorar** | No aplicar esa clasificación. |

Para los filtros positivos, **Todas** exige cada clasificación marcada y **Al menos una** exige cualquiera de ellas. Con **Administrar catálogo**, selecciona fichas y modifica categorías, etiquetas o favoritos en lote. Puedes fusionar, renombrar o eliminar clasificaciones del catálogo sin modificar carpetas ni vídeos.

Usa **Abrir carpeta** y **Copiar ruta** para acceder a las ubicaciones originales.

## Datos, actualización y privacidad

El servidor escucha exclusivamente en `127.0.0.1`. Los archivos y los metadatos permanecen en tu equipo. No expongas el servidor a Internet ni lo uses como servicio multiusuario.

| Datos locales | Contenido |
| --- | --- |
| `Andromeda/catalogo.json` | Raíz multimedia, categorías, etiquetas, favoritos, notas y referencias de las portadas generadas. |
| `Andromeda/catalogo-portadas/` | Imágenes JPG generadas desde vídeos. |

Estos datos se crean automáticamente y están excluidos de Git. Antes de actualizar, guarda una copia de ambas ubicaciones. Cierra el servidor, sustituye los archivos del programa y conserva los datos locales. Si mueves o renombras una carpeta original, se considerará una ficha nueva y sus metadatos no se transferirán automáticamente.

Si `catalogo.json` ya estaba incluido en Git, elimina su seguimiento sin borrarlo del disco:

```powershell
git rm --cached Andromeda/catalogo.json
```

Esta operación no elimina la información de versiones anteriores del repositorio.

## Formatos compatibles

- **Vídeo:** MP4, MKV, AVI, MOV, WMV, M4V, WebM, MPEG, MPG, TS, M2TS, FLV, 3GP, OGV, VOB y MTS.
- **Imagen:** JPG, JPEG, JFIF, PNG, WebP, GIF, BMP y AVIF (según el navegador).
- Los formatos de extracción dependen de FFmpeg y la reproducción externa depende del reproductor asociado.

## Estructura del proyecto

```text
Andromeda/
├── app.py             # Servidor HTTP, exploración y persistencia del catálogo
├── frame_tools.py     # Análisis de vídeos y extracción JPG mediante FFmpeg
├── Iniciar.bat        # Lanzador para Windows
└── web/
    ├── index.html     # Interfaz
    ├── app.js         # Catálogo y selector de fotogramas
    └── style.css      # Diseño adaptable
README.md              # Documentación en inglés
LEEME.md               # Documentación en español
tests/                 # Pruebas de captura de fotogramas
.gitignore             # Configuraciones y archivos locales excluidos
```

## Desarrollo y pruebas

Desde la raíz del repositorio, ejecuta las pruebas con la biblioteca estándar de Python:

```powershell
py -3 -m unittest discover -s tests -v
```

Las pruebas generan archivos MP4 y MKV pequeños localmente con FFmpeg. Verifican la captura, la persistencia, la sustitución y eliminación de portadas generadas y la conservación de los originales. Las pruebas de vídeo se omiten si no están instalados FFmpeg y FFprobe.

## Solución de incidencias

| Problema | Solución |
| --- | --- |
| No se encuentra Python | Instala Python 3.10+ y habilita PATH. |
| El puerto está ocupado | Ejecuta `py -3 app.py --port 8766`. |
| Falla el selector de carpeta | Introduce la ruta absoluta manualmente. |
| No aparece un fotograma | Comprueba `ffmpeg` y `ffprobe`; reinicia el servidor. |
| Falla un instante concreto | Prueba un punto anterior u otro vídeo. |
| No se abre un vídeo | Configura la asociación de archivos en Windows. |
| No aparecen los archivos nuevos | Pulsa **Actualizar** para volver a explorar. |

## Alcance y limitaciones

Andromeda indexa carpetas locales, no consulta bases de datos cinematográficas en Internet. El escaneo es manual y omite enlaces simbólicos y junctions de Windows. Las imágenes originales se sirven directamente del disco; en colecciones muy grandes pueden tardar más en cargar. Las portadas generadas se escalan a un máximo de 1280 píxeles por lado. El proyecto está pensado para uso personal y local.

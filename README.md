# Portafolio de Ramiro Aleem Tapia Torres

Sitio estático en español e inglés. La portada, el currículum y las fichas funcionan al abrir el HTML. La descarga contiene los archivos ya generados. El idioma principal es español. El selector de idioma conserva la página actual.

El retrato autorizado aparece en las portadas y en el encabezado del CV web. Cada idioma ofrece una descarga ATS de texto y otra con fotografía. La impresión desde el navegador incluye el retrato. Para sustituirlo, guarda la nueva imagen sin metadatos en `assets/img/` y actualiza `portrait.file` y los textos alternativos bilingües en el JSON de perfil.

## Vista previa

Extrae el ZIP en una carpeta nueva. Entra en la carpeta que contiene este README e inicia un servidor local.

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Abre <http://127.0.0.1:8000/> o <http://127.0.0.1:8000/en/>. En Windows puedes usar `py` en lugar de `python`. Detén el servidor con Ctrl+C.

## Editar una vez y regenerar

- `data/perfil.public.json` contiene nombre, ubicación, contacto, formación, perfil, idioma, fecha ISO, habilidades y el proyecto de portada. En cada habilidad, `projects` enlaza los identificadores que la demuestran. En `hero`, indica un proyecto existente y una imagen propia.
- `data/proyectos.json` es una lista ordenada. Cada objeto de texto bilingüe tiene dos claves de texto plano: `es` y `en`. El generador escapa los textos al escribir HTML. El orden de la lista determina el del portafolio y del CV.
- Para añadir una ficha, duplica una entrada del JSON, elige un `slug` único en minúsculas con guiones, edita sus campos y coloca sus imágenes en `assets/img/proyectos/`. La ficha Markdown sirve para preparar el contenido fuera del sitio.
- `title`, `context`, `status`, `summary`, `role`, `problem`, `solution`, `hardware`, `result` e `improve` describen el caso. Omite campos de detalle sin respaldo. `period` es opcional. `team` es el número de integrantes, incluido el titular. Si se desconoce, omite el campo. `software` es opcional.
- `tags` contiene etiquetas bilingües. `featured` es un booleano; la portada muestra hasta seis proyectos destacados. Con siete o más entradas, el índice general habilita un filtro por área o tecnología, un contador, un mensaje de selección vacía y un botón para restablecer.
- `blocks` describe un diagrama opcional. Cada bloque lleva `label` y `detail` bilingües, en el orden del recorrido de la señal.
- `image` y `alt` definen la evidencia principal y su texto alternativo. `gallery` admite imágenes adicionales con `image` y `caption`. El PDF opcional va en `downloads/evidencia/`; en `document`, indica `file` y el texto bilingüe `label`. Usa nombres de archivo simples con letras ASCII, números, puntos o guiones.
- `cv` es la frase bilingüe para postulación. Omite esa clave en proyectos que deban aparecer solo en el sitio. Mantén una página por idioma. Actualiza la fecha de perfil cada vez que cambies el contenido público.
- Ejecuta `python tools/generar.py` desde la carpeta del sitio. Regenera HTML y Markdown en ambos idiomas. Si cambias un identificador o retiras un proyecto, comprueba las referencias en el perfil y elimina de forma expresa las fichas antiguas en `proyectos/` y `en/proyectos/`.
- Después de cambiar el CV, regenera los cuatro PDF (dos idiomas, con versión fotográfica y versión ATS por idioma). El generador de PDF usa Chromium y dos dependencias locales opcionales. GitHub Pages no las necesita.

```sh
python -m pip install playwright pymupdf
python -m playwright install chromium
python tools/exportar_pdf.py
```

También puedes indicar el binario de Chrome con `--chromium "/ruta/al/ejecutable"`. El script exige una página por archivo, elimina metadatos de autor y productor y conserva vínculos externos de contacto. Puedes imprimir manualmente desde cada CV web en tamaño Carta, escala 100 %, sin encabezados ni pies del navegador. Antes de distribuir un PDF manual, comprueba el texto seleccionado, los metadatos y el número de páginas.

## Publicar por primera vez

1. Elige un destino. Para el sitio de usuario, crea el repositorio `ballenito89.github.io`; el destino previsto es `https://ballenito89.github.io/`. Para un sitio de proyecto, elige otro nombre; por ejemplo, `portafolio` se serviría en `https://ballenito89.github.io/portafolio/`. Estas direcciones son ejemplos de destino.
2. Si el repositorio ya existe, examina sus ramas, Pages y su historial antes de copiar archivos. En un sitio ocupado, trabaja en una rama nueva y revisa los conflictos. Para un destino nuevo, puedes crear un repositorio público con un README inicial y clonarlo. Los comandos siguientes ilustran una publicación futura; ejecútalos únicamente en el repositorio elegido.
3. Copia **el contenido** del ZIP en la raíz del clon, incluidos `.nojekyll` y `.gitignore`. Deja la revisión privada fuera del clon. Conserva los archivos ajenos al sitio y concilia el README si ya existía. Para publicar desde `/docs`, coloca el contenido en esa carpeta y ajusta las rutas del comando de preparación de archivos.
4. Opcionalmente, una vez confirmado el destino real, ejecuta `python tools/generar.py --base-url https://ballenito89.github.io/portafolio/` con tu URL exacta. Esto añade enlaces canónicos, sitemap y direcciones absolutas para las imágenes de vista previa social. Antes de elegir destino, esas imágenes se referencian de forma relativa y su interpretación depende de la plataforma.
5. Desde la raíz del clon, revisa los archivos y luego el conjunto exacto preparado. Para un repositorio nuevo con el sitio en la raíz usa:

```sh
git status --short --untracked-files=all
git add -- index.html cv.html proyectos en assets data downloads tools README.md plantilla-proyecto.md .gitignore .nojekyll
git diff --cached --name-status
git diff --cached --stat
git commit -m "Agregar CV bilingüe y portafolio de electrónica"
git push origin main
```

Si generaste `sitemap.xml`, añádelo expresamente antes del commit. Sustituye `main` por tu rama real. En un repositorio compartido, incorpora los cambios mediante la revisión de la rama antes de seleccionar la fuente de publicación.

6. En GitHub, abre **Settings → Pages → Build and deployment → Source → Deploy from a branch**. Selecciona la rama y **/(root)** (o **/docs** si usaste esa carpeta). Pulsa **Save**.
7. Espera al despliegue de Pages. Abre **Visit site** y comprueba en una ventana privada la portada, el cambio de idioma, una ficha, ambos PDF y la navegación debajo de la ruta del proyecto. La publicación se confirma al abrir la URL desplegada.

GitHub indica un máximo de 1 GB para el sitio publicado. Enlaza los videos externos y comprime las fotos. El sitio usa rutas relativas, archivos locales y fuentes del sistema. [Tipos de sitio](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) · [Publicación desde rama](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) · [Límites](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)

## Derechos y mantenimiento

Para repositorios de proyectos, MIT es una opción habitual para código y CERN-OHL para diseños abiertos de hardware.
CC BY permite reutilizar documentación con atribución. La elección de licencia corresponde a cada titular.

Antes de compartir una solución de curso reutilizada, consulta al profesor y a quienes tengan derechos sobre el material. Usa imágenes propias autorizadas y sin EXIF. Revisa el historial completo de cada repositorio de firmware antes de enlazarlo y revoca las credenciales expuestas. [Documentación de secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning)

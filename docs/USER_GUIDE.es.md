# KatieCAD – Manual (Español)

> Versión alemana: [ANLEITUNG.md](ANLEITUNG.md) · Original en inglés: [USER_GUIDE.md](USER_GUIDE.md) · Versión francesa: [USER_GUIDE.fr.md](USER_GUIDE.fr.md)

Este manual te explica paso a paso cómo trabajar con KatieCAD. Puedes leerlo desde el principio o abrir un capítulo cuando busques una función concreta. En el programa lo encuentras en **Ayuda › Guía del usuario**; allí también puedes buscar términos.

## Contenido

1. [Bienvenida a KatieCAD](#1-bienvenida-a-katiecad)
2. [Inicio rápido: tu primer dibujo](#2-inicio-rápido-tu-primer-dibujo)
3. [La ventana del programa](#3-la-ventana-del-programa)
4. [Vista, referencias y línea de entrada](#4-vista-referencias-y-línea-de-entrada)
5. [Dibujar](#5-dibujar)
6. [Seleccionar y editar](#6-seleccionar-y-editar)
7. [Capas, colores, líneas y fuentes](#7-capas-colores-líneas-y-fuentes)
8. [Archivos: guardar, importar y exportar](#8-archivos-guardar-importar-y-exportar)
9. [Proyectos y hojas](#9-proyectos-y-hojas)
10. [Presentación, cajetín e impresión](#10-presentación-cajetín-e-impresión)
11. [Bloques, atributos y referencias externas](#11-bloques-atributos-y-referencias-externas)
12. [Eléctrico: dibujar esquemas](#12-eléctrico-dibujar-esquemas)
13. [Crear listas y documentación](#13-crear-listas-y-documentación)
14. [Planificar edificios](#14-planificar-edificios)
15. [Vista 3D y armario eléctrico](#15-vista-3d-y-armario-eléctrico)
16. [Atajos de teclado, acciones del ratón y comandos](#16-atajos-de-teclado-acciones-del-ratón-y-comandos)
17. [Resolver problemas y preguntas frecuentes](#17-resolver-problemas-y-preguntas-frecuentes)

---

## 1. Bienvenida a KatieCAD

KatieCAD es un programa de CAD para dibujar planos técnicos. Con él dibujas, por ejemplo:

- dibujos 2D generales con líneas, círculos, textos y acotaciones,
- esquemas eléctricos con conductores automáticos, planes de bornes, listas de aparatos y listas de materiales,
- plantas de edificios con muros, puertas, ventanas, habitaciones, tejado y escaleras,
- modelos 3D, por ejemplo un armario eléctrico con placa de montaje y barras colectoras.

### Los términos más importantes

- **Dibujo:** Un archivo con la extensión `.kdraw`. Contiene todo lo que has dibujado.
- **Modelo:** El área de dibujo en la que dibujas a tamaño real (1 unidad = 1 milímetro, si no ajustas otra cosa).
- **Presentación (layout):** La hoja de papel (por ejemplo DIN A4 apaisado). En la presentación están el marco del dibujo, el cajetín y las ventanas gráficas.
- **Ventana gráfica (viewport):** Una ventana en la presentación que muestra una parte del modelo a una escala determinada.
- **Proyecto:** Un conjunto de varias hojas de dibujo que van juntas (por ejemplo todas las páginas de un esquema). El archivo de proyecto tiene la extensión `.kproj`.
- **Hoja:** Un dibujo individual dentro de un proyecto.
- **Bloque:** Un grupo reutilizable de objetos, por ejemplo un símbolo eléctrico. Lo creas una vez y lo insertas tantas veces como quieras.
- **Capa:** Una «transparencia» en la que están los objetos. Puedes mostrar y ocultar capas y dar un color a cada una.

### Idioma y ayuda

- El idioma lo ajustas en **Configuración › Idioma** (Deutsch, English, Español, Français). Se guarda.
- **Ayuda › Guía del usuario** abre este manual.
- **Ayuda › Atajos de teclado y comandos** (tecla F1) muestra todas las teclas, acciones del ratón y comandos en una lista con búsqueda.
- **Ayuda › Acerca de** muestra la versión y la licencia y, si hace falta, abre el archivo de registro (véase el capítulo 17).

## 2. Inicio rápido: tu primer dibujo

En diez pasos dibujas un pequeño ejemplo y lo guardas. Todas las funciones se explican con más detalle en los capítulos siguientes.

1. **Inicia el programa.** Se abre un dibujo vacío.
2. **Dibuja un rectángulo.** Elige la herramienta **Rectángulo** (icono de la barra de herramientas o menú **Insertar › Rectángulo**). Haz clic en dos esquinas opuestas del área de dibujo.
3. **Dibuja una línea.** Elige la herramienta **Línea**, haz clic en el punto inicial y luego en el punto final. Con **Esc** terminas la herramienta.
4. **Dibuja con precisión.** Activa la **referencia a objetos** (tecla **F3**). Si ahora haces clic cerca de una esquina, el punto se engancha allí. Como alternativa, escribe coordenadas como `x,y` en la línea de entrada situada bajo el área de dibujo y confirma con Intro.
5. **Escribe un texto.** Elige la herramienta **Texto**, haz clic en el lugar del dibujo y escribe el texto en el cuadro de diálogo.
6. **Acota.** Elige la herramienta **Acotación**, haz clic en dos puntos y luego en el lugar de la línea de cota.
7. **Cambia algo.** Elige la herramienta **Seleccionar**, haz clic en un objeto y muévelo con **Editar › Mover (punto base)**. Con los tiradores amarillos de un objeto seleccionado cambias directamente su tamaño y su forma.
8. **Deshacer.** Con **Ctrl+Z** deshaces el último paso, con **Ctrl+Y** lo restableces.
9. **Guardar.** Pulsa **Ctrl+S**. La primera vez eliges carpeta y nombre en el cuadro de archivos. El archivo recibe la extensión `.kdraw`.
10. **Sacar como PDF.** Elige **Archivo › Imprimir…** (Ctrl+P) y luego **Guardar PDF…**.

En el Mac usa la tecla **Cmd** en lugar de **Ctrl**.

## 3. La ventana del programa

De arriba abajo, la ventana se compone de estas áreas:

- **Barra de menús:** Archivo, Proyecto, Editar, Insertar, Ver, Bloques, Eléctrico, 3D, Configuración, Ayuda.
- **Barras de herramientas:** Iconos de las funciones más importantes. Hay una barra para herramientas de dibujo (morada), una para herramientas eléctricas (roja), una para 3D y una para construcción y otra para armario. Si dejas el ratón un momento sobre un icono, aparece su nombre. La herramienta activa tiene un fondo más claro.
- **Ajustes para objetos nuevos:** En la barra eliges capa, color, tipo de línea, grosor de línea, unidad y escala. Valen para todo lo que dibujes a continuación.
- **Barra lateral** (izquierda): En un proyecto muestra la lista de hojas. **F4** la oculta y la muestra.
- **Área de dibujo:** Aquí dibujas. Si tienes varios dibujos abiertos, cada uno tiene su propia pestaña.
- **Línea de entrada** (bajo el área de dibujo): Aquí escribes coordenadas y comandos.
- **Barra de estado** (abajo del todo): Muestra coordenadas del ratón, zoom, capa y selección, además de una indicación de lo que espera a continuación la herramienta activa. Allí también activas y desactivas referencia a objetos, cuadrícula y orto.

### Colocar las barras de herramientas

- Arrastra una barra por el tirador ⋮⋮ de su comienzo hasta el borde superior, inferior, derecho o izquierdo de la ventana. Allí se engancha.
- Con un clic derecho sobre una barra la ocultas. El mismo menú vuelve a mostrar las barras ocultas y restablece la disposición predeterminada.
- Todos los ajustes los encuentras también en **Ver › Colocar barras de herramientas (iconos)**.

### Ajustar el aspecto

- **Configuración › Combinación de colores:** Violeta (predeterminado), Negro o Claro. El cambio se aplica enseguida.
- **Configuración › Fondo del modelo… / Fondo de la presentación…:** Color de fondo del área de dibujo. Vale para tu programa, no para el archivo de dibujo.
- **Configuración › Color de la cuadrícula…:** Color de la cuadrícula.
- **Configuración › Tamaño de la interfaz:** Si en una pantalla de alta resolución (4K) todo se ve demasiado pequeño, elige aquí 150 % o 200 %. El cambio se aplica tras reiniciar.
- **Ver › Pantalla completa** (tecla F11): Oculta la barra de título y la barra de tareas.

### Conectar un asistente (MCP)

Un asistente de IA como Claude puede trabajar en tu dibujo abierto: ves en directo cómo dibuja, mueve o borra, crea un proyecto con varias hojas, inserta símbolos de la biblioteca y construye esquemas. También puede comprobar el esquema él mismo (comprobación del proyecto, conexiones abiertas, listas de conexiones, aparatos y bornes). Cada cambio se puede deshacer con **Ctrl+Z**.

1. Marca **Configuración › Interfaz MCP**. Después KatieCAD te muestra los datos de conexión.
2. Conecta tu asistente. Para Claude Code, el comando ya preparado está en el portapapeles. Para Claude Desktop indicas el puente `tools/katiecad_mcp_bridge.py` (la ruta figura en los datos de conexión).
3. Puedes volver a abrir los datos de conexión en cualquier momento en **Configuración › Datos de conexión MCP…**.

La interfaz solo es accesible desde tu propio equipo y está protegida por un token secreto. No compartas el token, porque quien lo conozca puede modificar tu dibujo. Con la marca quitada no se ejecuta nada.

## 4. Vista, referencias y línea de entrada

### Navegar con el ratón

- **Rueda del ratón:** Hace zoom hacia el puntero.
- **Mantener pulsado el botón derecho y arrastrar:** Desplaza la vista. Un clic derecho breve abre el menú contextual.
- **Doble clic con el botón central o el derecho** (o la tecla **G**): Muestra todo el dibujo (zoom extensión).

### Dibujar con precisión: referencia, cuadrícula y orto

Estas ayudas las activas y desactivas en la barra de estado o con una tecla:

- **Referencia a objetos (F3):** El puntero se engancha a puntos finales, puntos medios, centros de círculos, intersecciones, puntos de cuadrante, puntos perpendiculares y al punto más cercano de un objeto. En 3D vale para esquinas de cuerpos, puntos medios de aristas y centros.
- **Mostrar cuadrícula (F7):** Muestra una cuadrícula de puntos o de líneas.
- **Forzar cuadrícula (F9):** El puntero se engancha a los puntos de la cuadrícula.
- **Orto (F8):** Limita las líneas y las canaletas a horizontal y vertical, también en la vista 3D.

### La línea de entrada

La línea de entrada está bajo el área de dibujo. Siempre está lista para escribir mientras no haya otro campo de entrada activo.

- **Coordenadas:** Escribe `x,y` (por ejemplo `100,50`) y confirma con Intro. Con `@dx,dy` indicas un punto relativo al último punto.
- **Comandos:** Escribe el comando corto y confirma con Intro. Comandos habituales son:
  - `L` línea, `CIRCLE` círculo, `REC` rectángulo, `T` texto
  - `M` mover, `CO` copiar, `RO` girar, `AR` matriz, `STR` estirar
  - `TR` recortar, `BR` partir, `O` desfase, `F` empalme
  - `ZG` zoom extensión, `U` deshacer
  - `B` crear bloque, `I` insertar bloque, `X` descomponer bloque

Todos los comandos con sus formas cortas los ves en **Ayuda › Atajos de teclado y comandos**. Los comandos también existen en alemán.

### Cancelar y terminar

- **Esc** cancela la operación actual y vuelve a la herramienta **Seleccionar**. En muro, habitación, suelo/techo, tejado y canaleta, el primer Esc solo descarta lo que has empezado. Solo el segundo Esc vuelve a Seleccionar.
- **Intro** en la línea de entrada vacía o un **clic derecho** termina una herramienta como polilínea, muro o habitación.

## 5. Dibujar

Elige una herramienta en la barra de herramientas o en el menú **Insertar**. Después haces clic en puntos del dibujo o escribes coordenadas en la línea de entrada. La indicación de la barra de estado te dice qué espera a continuación la herramienta.

### Línea, polilínea, círculo, arco

- **Línea:** Haz clic en el punto inicial y en el punto final. La herramienta sigue activa, de modo que puedes dibujar enseguida la siguiente línea. Esc la termina.
- **Polilínea:** Haz clic en varios puntos uno tras otro. Intro o clic derecho la termina. Un clic en el punto inicial la cierra.
- **Círculo:** Haz clic en el centro, luego haz clic en el radio o escríbelo en la línea de entrada.
- **Arco:** En la barra de herramientas eliges el tipo. Con **Centro-Inicio-Fin** (predeterminado) haces clic en el centro, en el punto inicial (que determina el radio) y en el punto final; el sentido sigue al ratón. Con **3 puntos** haces clic en el punto inicial, en un punto del arco y en el punto final.

### Rectángulo, elipse, spline

- **Rectángulo:** Haz clic en dos esquinas opuestas.
- **Elipse:** Indica el centro, el extremo del primer eje y luego la longitud del segundo semieje.
- **Spline:** Coloca puntos de control uno tras otro. La curva pasa suavemente por todos los puntos. Intro o clic derecho la termina, un clic en el punto inicial la cierra.

### Texto

Elige la herramienta **Texto**, haz clic en el lugar e introduce el texto en el cuadro de diálogo. Allí ajustas también altura del texto, ángulo y fuente. Un doble clic en un texto existente vuelve a abrir el cuadro de diálogo.

### Acotar

El menú **Insertar › Acotación** contiene:

- **Cota lineal:** Haz clic en dos puntos y luego en la posición de la línea de cota.
- **Acotación de radio** y **Acotación de diámetro:** Haz clic en un círculo o arco y luego en la posición del texto de la cota.
- **Acotación en cadena:** Como la cota lineal. Después basta un clic por cada punto adicional, y cada nueva cota empieza en el último punto.
- **Acotación angular (3 puntos):** Vértice, punto del primer lado, punto del segundo lado y luego la posición del arco de cota.
- **Acotación angular (2 líneas):** Haz clic en ambas líneas y coloca el arco de cota.

Con un doble clic en una cota cambias el texto mostrado, la altura del texto, la fuente, la forma de la flecha y los decimales. En el campo *Texto mostrado* puedes escribir un texto propio. El carácter `<>` representa allí el valor medido. *Restablecer valor medido* vuelve a mostrar el valor real.

### Sombreado

Elige **Insertar › Sombrear selección** y luego patrón, separación y ángulo. Después haz clic dentro de un área cerrada: KatieCAD encuentra la superficie más pequeña alrededor del punto y la sombrea. Puedes hacer clic en varias áreas seguidas. Esc o clic derecho termina. Si ya hay un contorno cerrado seleccionado, se sombrea ese.

### Insertar imágenes y logotipos

- **Imagen:** Con **Archivo › Importar…** insertas una foto o un gráfico (PNG, JPG, BMP, GIF, TIFF). La imagen se guarda en el dibujo; después ya no necesitas el archivo original. El tamaño lo cambias en el tirador amarillo de la esquina. Mover, girar y reflejar funcionan como con otros objetos.
- **Campo de logotipo:** Con **Insertar › Campo de logotipo** dibujas un marco con dos puntos de esquina. Un doble clic en el marco abre un cuadro de archivos; la imagen elegida se ajusta, manteniendo la proporción. Tamaño y posición los cambias como en un rectángulo. En pantalla el marco es muy fino y no se imprime.

## 6. Seleccionar y editar

### Seleccionar objetos

Con la herramienta **Seleccionar** marcas objetos:

- **Clic** en un objeto lo selecciona. Más clics añaden objetos a la selección.
- **Arrastrar una ventana:** Si arrastras de izquierda a derecha, solo se seleccionan los objetos que quedan completamente dentro de la ventana. Si arrastras de derecha a izquierda, se seleccionan todos los que la ventana toca.
- **Ctrl+A** selecciona todo. **Esc** anula la selección.
- **Editar › Selección rápida** (comando `QSELECT`) selecciona todos los objetos con un tipo de objeto, capa, color o tipo de línea determinados. Varias condiciones valen a la vez.

Los objetos seleccionados muestran tiradores amarillos. Si arrastras un tirador, cambias el objeto directamente. En líneas, la referencia a objetos y el orto funcionan al hacerlo. Un doble clic en un objeto abre su cuadro de edición.

### Mover, copiar, girar

Selecciona primero los objetos. Después encuentras todo en el menú **Editar** y en el menú del clic derecho:

- **Mover (punto base):** Haz clic en un punto base del objeto y luego en el punto de destino. También puedes escribir una distancia.
- **Copiar:** Como mover, pero el original se conserva. **Copiar con punto base** y **Copiar con precisión** colocan varias copias seguidas; Esc termina.
- **Duplicar** (Ctrl+D): Crea una copia con un pequeño desfase.
- **Girar…:** Haz clic en un punto base y luego indica el ángulo.
- **Escala** (comando `SCALE` o `SC`): Haz clic en un punto base e introduce el factor (por ejemplo `2` o `0,5`). Los bloques se escalan con su tamaño. Los elementos eléctricos de tamaño fijo (uniones, referencias cruzadas, máscaras, bornes) conservan su tamaño y solo se desplazan a la nueva posición.
- **Simetría** (comando `MIRROR` o `MI`): Haz clic en dos puntos del eje de simetría y decide si se borran los originales. Los textos siguen siendo legibles.
- **Matriz…:** Crea muchas copias en un patrón regular.
- **Cortar, copiar, pegar:** Ctrl+X, Ctrl+C, Ctrl+V. El portapapeles funciona también entre hojas.

El **manipulador** (Editar › Manipulador activado/desactivado, comando `MANIP`) muestra unos ejes en la selección. Haz clic en la flecha roja X o en la flecha verde Y y el objeto se mueve solo sobre ese eje. También puedes escribir la distancia. El cuadrado amarillo mueve libremente.

### Cambiar formas

- **Estirar** (comando `STR`): Arrastra una ventana de derecha a izquierda sobre los puntos que se van a mover. Luego haz clic en punto base y punto de destino. Si ya has seleccionado los objetos con una ventana así, se continúa directamente con el punto base.
- **Recortar** (comando `TR`): Los objetos seleccionados antes son los bordes de corte; sin selección lo son todos los objetos visibles. Haz clic después en la pieza que debe desaparecer. Intro, clic derecho o Esc termina.
- **Partir** (comando `BR`): Haz clic en el objeto en el primer punto de ruptura y luego en el segundo punto de ruptura. La pieza intermedia desaparece.
- **Desfase** (comandos `OFFSET` o `O`): Introduce la distancia, haz clic en el objeto y luego en el lado en el que debe crearse la copia paralela. Funciona con líneas, círculos, arcos, rectángulos y polilíneas.
- **Cambiar longitud** (comando `LENGTHEN`): Haz clic en la línea cerca del extremo que debe cambiar. Luego haz clic en el nuevo extremo o escribe `+5` (alargar 5), `-5` (acortar 5) o `=50` (poner la longitud en 50).
- **Empalme** (comando `FILLET` o `F`) y **Chaflán** (comando `CHAMFER`): Introduce el radio o la distancia y haz clic en dos líneas. También puedes hacer clic en un rectángulo o una polilínea: un clic en una esquina trata solo esa esquina, un clic en un lado trata todas las esquinas. Si el redondeo no es posible (por ejemplo con líneas paralelas), KatieCAD te lo indica.
- **Alinear:** En **Editar › Alinear** hay **Alinear en dos puntos** (como en AutoCAD) y la alineación de varios objetos al borde izquierdo, derecho, superior o inferior o al centro.

### Cambiar propiedades

- **Propiedades** (Ctrl+1 o **Editar › Propiedades…**): Abre una ventana para la selección actual con capa, color, tipo de línea y grosor de línea, y en los textos también altura del texto, ángulo y fuente. Los valores distintos aparecen como *VARIOS*. Un cambio vale enseguida para todos los objetos seleccionados.
- **Igualar propiedades** (comando `MA`): Haz clic primero en el objeto de origen y luego, uno tras otro, en los objetos de destino. Se transfieren capa, color, tipo de línea y grosor de línea, en los textos también altura y fuente.
- **Orden de dibujo:** Qué queda encima de qué lo decides en **Editar › Orden de dibujo** (Traer al frente, Adelante un nivel, Atrás un nivel, Enviar al fondo).

### Buscar, reemplazar y medir

- **Buscar y reemplazar** (Ctrl+F): Introduce el texto buscado y el texto nuevo y elige el ámbito: *Hoja actual*, *Proyecto completo* o *Solo selección*. KatieCAD lista todas las coincidencias con hoja, tipo de objeto y campo. Un doble clic en una coincidencia salta al objeto. Se buscan textos, textos de cota, referencias cruzadas, máscaras, bornes, cables, pines y atributos de bloque. *Reemplazar selección* cambia solo las líneas marcadas, *Reemplazar todo* cambia todas. Los cambios de la hoja abierta puedes deshacerlos con Ctrl+Z; los cambios en otras hojas se guardan enseguida (KatieCAD pregunta antes).
- **Medir** (comandos `MEASURE` o `DI`): Haz clic en dos puntos. La barra de estado muestra distancia, dX, dY y ángulo. Esc termina.

### Deshacer y rehacer

**Ctrl+Z** deshace el último paso, **Ctrl+Y** lo restablece. En un proyecto esto vale para cada hoja por separado.

## 7. Capas, colores, líneas y fuentes

### Capas

Una capa es un nivel en el que están los objetos. Con las capas mantienes la visión de conjunto: puedes ocultar capas y dar a cada una un color y un grosor de línea.

- **Administrar capas:** El botón **Capas…** de la barra de herramientas abre la ventana de capas. Allí creas capas, las renombras y ajustas color y grosor.
- **Cambiar la capa de un objeto:** Selecciona objetos y elige otra capa en la lista de capas de la barra de herramientas. La capa actual para objetos nuevos no cambia.
- **Depurar:** El botón *Depurar* de la ventana de capas borra todas las capas que ningún objeto utiliza. La capa 0 y la capa actual se conservan. KatieCAD pregunta antes y muestra una lista.
- **Tomar capas:** *Tomar de archivo…* copia las capas con color y grosor de otro dibujo o de un proyecto.
- **Plantilla:** *Guardar como plantilla* recuerda todas las capas del dibujo actual para dibujos nuevos. *Restablecer plantilla* restaura las capas estándar. Los archivos existentes nunca cambian por ello.

### Color y grosor de línea

- En la barra de herramientas ajustas color, tipo de línea y grosor de línea para objetos nuevos.
- **Por capa:** Si el color o el grosor están en *Por capa*, los objetos nuevos toman el valor de la capa. Si cambia el color de la capa, cambian con él todos los objetos que hay en ella. Es el ajuste predeterminado.
- **Selector de color:** Siempre que eliges un color se abre el selector de color de KatieCAD. Tiene tres pestañas: **RAL** (paleta RAL Classic, introducción del número RAL de cuatro cifras), **Campo de color** (tono, saturación, brillo, valor hexadecimal o rojo/verde/azul) y **ACI** (índice de color de AutoCAD de 1 a 255). Los valores RAL son aproximaciones en pantalla.

### Fuentes

- De forma predeterminada están disponibles las fuentes habituales de tu equipo.
- **Escritura normalizada:** Las fuentes **ISO** e **ISO cursiva** están integradas en KatieCAD (fuente de trazos al estilo de ISO 3098). Se ven igual en cualquier equipo y en el PDF y no hay que instalarlas en ninguna parte.
- **Fuentes propias:** En **Configuración › Administrar fuentes…** eliges fuentes adicionales instaladas en tu equipo. Después aparecen en la lista de fuentes. En el PDF se incrustan.
- **Exportación DXF de la fuente ISO** (Configuración): *Como texto* escribe texto DXF normal con el estilo de texto ISO, que sigue siendo editable en otros programas. *Como líneas* se ve igual en todas partes, pero ya no es texto.

## 8. Archivos: guardar, importar y exportar

### El cuadro de archivos

KatieCAD tiene su propio cuadro de archivos, que se ve igual en todos los sistemas. A la izquierda están los lugares (Inicio, Escritorio, unidades), en el centro la lista de carpetas. Un doble clic abre una carpeta o un archivo. Arriba está la línea de ruta: allí puedes escribir una ruta y saltar a ella con Intro. La flecha ↑ va a la carpeta superior. Abajo eliges nombre y tipo de archivo. *Nueva carpeta* crea una carpeta. Si al guardar ya existe un archivo con ese nombre, KatieCAD pregunta antes de reemplazarlo.

### Abrir y guardar

- **Archivo › Nuevo:** Abre un dibujo vacío en una pestaña nueva. Si hay un proyecto abierto, KatieCAD lo cierra tras preguntar.
- **Archivo › Abrir…:** Abre `.kdraw`, pero también `.dwg` y `.dxf` como dibujo propio. También puedes abrir un archivo con doble clic en el explorador de archivos.
- **Archivo › Guardar** (Ctrl+S): Guarda. Si el dibujo aún no tiene archivo, se te pregunta el nombre. En un proyecto, Ctrl+S guarda todo el proyecto.
- **Archivo › Guardar como…** (Ctrl+Mayús+S): Guarda con un nombre nuevo. Puedes elegir `.kdraw`, `.dxf` o `.dwg`. Después Ctrl+S sigue guardando en ese formato.

Nota sobre DXF y DWG: Estos formatos no conocen las definiciones de bloque de KatieCAD con atributos ni las presentaciones en el sentido de KatieCAD. Lo que no pueden contener se pierde al guardar en ese formato. KatieCAD te muestra qué se ha visto afectado. Por eso debes guardar además el dibujo completo como `.kdraw`.

### Copias de seguridad

- **Archivo › Conservar copia de seguridad (.bak)** (activado de forma predeterminada): Al guardar, la versión anterior queda junto al archivo como `<nombre de archivo>.bak`. Para recuperarla, copia el archivo `.bak` y quita la terminación `.bak`.
- **Archivo › Guardado automático…:** Deja una copia de seguridad a un intervalo ajustable (predeterminado 10 minutos, 0 = desactivado) cuando hay cambios sin guardar. El archivo original nunca se toca. Tras un fallo, KatieCAD pregunta en el siguiente inicio si debe restaurarse la copia. Guárdala después con un nombre.

### Importar

**Archivo › Importar…** inserta contenido en el dibujo **actual**:

- **DWG y DXF:** KatieCAD pregunta si el archivo debe abrirse como dibujo nuevo o insertarse en el actual. Después la vista hace zoom al dibujo. El espacio modelo va al área del modelo, cada presentación (espacio papel) se toma como presentación propia con tamaño de papel y ventanas; también se abre un archivo que solo contiene presentaciones. Las caras 3D (3DFACE, MESH) se convierten en cuerpos 3D, las caras conectadas en un solo cuerpo. La importación DWG funciona sin programa adicional. Si un archivo DWG no se lee limpiamente, guárdalo en el programa de origen como DXF o como DWG más reciente (R2013 o R2018).
- **.kdraw:** Se toman objetos, capas y definiciones de bloque con sus atributos. Los nombres de bloque que ya existen no cambian.
- **PDF:** Una página del PDF se lee como geometría vectorial, no como imagen. Eliges la página y un factor de escala (1 = tamaño del papel; para un trazado 1:50 introduces 50). Las capas del PDF se convierten en capas de KatieCAD. No se toman imágenes escaneadas, patrones de sombreado ni tipos de línea discontinua.
- **Imágenes:** Véase el capítulo 5.

### Exportar

- **Archivo › Exportar…:** Escribe el dibujo como DXF, DWG o `.kdraw`. El dibujo abierto conserva su propio archivo. Para DXF y DWG un diálogo pregunta qué se exporta: el **área del modelo**, una o varias **presentaciones**, o ambos. Las presentaciones se escriben como presentaciones reales del espacio papel (tamaño, marco, textos; las ventanas se guardan como geometría, como al imprimir), los cuerpos 3D como MESH (DXF) o 3DFACE (DWG).
- **Exportación DWG:** Funciona sin programa adicional. Si el dibujo contiene cuerpos 3D o presentaciones, KatieCAD escribe el formato R2000 (AC1015), porque solo este contiene caras 3D y espacio papel; si no, R2018. Un DWG puede llevar una presentación en el espacio papel; KatieCAD coloca las demás como hojas junto al modelo y te lo indica tras la exportación. El escritor no conoce todos los tipos de elemento: elipses, splines y polilíneas de arco se toman como líneas y arcos, los sombreados solo como contorno. Tras la exportación KatieCAD muestra qué se vio afectado. Para entregas importantes exporta además como DXF y compruébalo en el programa de destino.
- **Exportar proyecto como DWG / DXF…** (menú Proyecto): Coloca todas las hojas una junto a otra en un archivo, como al imprimir.
- **PDF y salida en papel:** Véase el capítulo 10.
- **Listas:** Véase el capítulo 13.

## 9. Proyectos y hojas

Un **proyecto** reúne varias hojas de dibujo. Consta de una carpeta con un archivo de proyecto (`.kproj`), un archivo por hoja y una carpeta `Bloecke` para archivos de bloques. Los archivos de hoja se llaman siempre `<número de hoja>_<nombre de hoja>.kdraw`. Si renombras, mueves, borras o duplicas una hoja, KatieCAD renombra los archivos automáticamente y ajusta las referencias (XREF) entre las hojas.

### Crear y abrir un proyecto

Todo está en el menú **Proyecto**:

- **Crear proyecto…:** Elige nombre y ubicación. Se crea la primera hoja.
- **Abrir proyecto… / Guardar proyecto / Cerrar proyecto / Renombrar proyecto… / Eliminar proyecto…**
- **Propiedades del proyecto…:** Aquí introduces instalación, cliente, número de pedido, número de plano, empresa, dibujado/revisado por, fecha, revisión y la tabla de revisiones. Además eliges el **logotipo de la empresa**. Estos datos aparecen automáticamente en los cajetines de todas las hojas.
- **Ajustar nombres de archivo del proyecto:** Renombra los archivos de proyectos antiguos según el esquema `<número de hoja>_<nombre de hoja>.kdraw`.

### Trabajar con hojas

- En la **barra lateral** cambias de hoja con un clic. La hoja actual se guarda automáticamente.
- **Nueva hoja** y **Duplicar hoja…** están en el menú Proyecto.
- **Propiedades de la hoja** (tecla F2, doble clic en una hoja o clic derecho › *Propiedades de la hoja…*): Aquí indicas nombre de la hoja, **lugar de montaje** (por ejemplo «Cuadro UV1»), el **tipo de hoja** (esquema, vista de bastidor, resumen, presentación o texto propio) y una descripción. Lugar de montaje, tipo y descripción aparecen en el cajetín y en el índice.
- Con **Ctrl** o **Mayús** + clic seleccionas varias hojas. Las mueves con las teclas de flecha o las borras con «−».
- Bajo la lista de hojas ajustas qué aparece al cambiar de hoja: *Último usado*, siempre el *área del modelo* o siempre el *área de presentación*.

### Trabajar sin proyecto

También puedes usar un dibujo individual sin proyecto (menú **Archivo**). Todo lo de este manual vale también allí; solo no existen las funciones de proyecto como lista de hojas, documentación y comprobación del proyecto.

## 10. Presentación, cajetín e impresión

### Modelo y presentación

En el **modelo** (menú **Ver › Modelo**) dibujas a tamaño real. La **presentación** (**Ver › Presentación**) es la hoja de papel en la que compones el dibujo para imprimirlo.

- **Colocar ventana gráfica** (**Insertar › Colocar ventana gráfica**): Crea en la presentación una ventana que muestra una parte del modelo con su propia escala. Un doble clic en la ventana gráfica la activa; entonces puedes hacer zoom y desplazar dentro de ella. Un doble clic fuera la abandona.
- Una hoja puede tener **varias presentaciones** (por ejemplo A0 y A1).
- Una ventana gráfica también puede mostrar una **vista 3D** (véase el capítulo 15).

### Marco y cajetín

**Insertar › Marco + cajetín…** coloca en la presentación el margen de la hoja y el cajetín a partir de una plantilla. Los campos del cajetín (página, número de páginas, nombre de la hoja, nombre del proyecto, fecha, escala, formato, cliente, dibujado por, revisiones …) se rellenan automáticamente.

**En un proyecto:**

- Los datos proceden de **Proyecto › Propiedades del proyecto…** y de las propiedades de la hoja.
- El formato de la hoja sigue al formato de presentación elegido.

**Sin proyecto:**

- Puedes rellenar todos los campos a mano. Haz doble clic en el cajetín o elige clic derecho › *Editar atributos*. Solo el formato de hoja y la escala siguen siendo automáticos.
- Al insertar, fecha y página reciben una vez un valor inicial. Puedes cambiar ambos.
- Si más tarde abres la misma hoja a través de un proyecto, los campos del proyecto se sobrescriben de nuevo con los valores del proyecto. Los campos que no proceden del proyecto se conservan.

### Logotipo de la empresa

Los cajetines suministrados tienen en el campo *Empresa* un marco para tu logotipo.

- **Dibujo individual:** Haz doble clic en el marco y elige la imagen en el cuadro de archivos. Un clic derecho en el cajetín ofrece *Elegir logotipo* y *Quitar logotipo*. También puedes ajustar el logotipo en el cuadro de diálogo **Atributos** del cajetín (doble clic en el cajetín), en la fila *Logotipo de la empresa*, con *Elegir imagen …* o *Quitar*. En un proyecto esa fila solo indica que el logotipo viene de las propiedades del proyecto.
- **Proyecto:** Elige el logotipo una vez en **Proyecto › Propiedades del proyecto… › Logotipo de la empresa**. Vale entonces automáticamente para todas las hojas y páginas de informe con un cajetín así. En un proyecto, un doble clic en el marco abre las propiedades del proyecto.

Los cajetines que insertaste antes de esta función aún no tienen marco de logotipo. En ese caso inserta de nuevo el cajetín con **Marco + cajetín…**.

### Plantillas de cajetín propias

Los cajetines son dibujos normales (`.kdraw`) en la carpeta `title_blocks`. Con **Insertar › Guardar dibujo como plantilla de cajetín…** creas una plantilla nueva a partir de un dibujo. El punto cero de la plantilla es la esquina inferior derecha del margen de la hoja. Los nombres de los campos están en `title_blocks/README.md`. **Ayuda › Comprobar campos del cajetín…** muestra qué campos conoce un cajetín.

### Imprimir y PDF

- **Archivo › Imprimir…** (Ctrl+P) imprime la hoja actual, **Proyecto › Imprimir proyecto…** varias hojas en un archivo. En el cuadro de diálogo eliges:
  - **Presentación** (hoja, escala como en las ventanas gráficas) o **Modelo** (ajustado a la hoja).
  - El **formato de hoja**.
  - **Blanco y negro** (recomendado) o **Color** (con los colores de capa).
  - Si se imprimen también los **marcos de las ventanas gráficas**.
- Después haces clic en **Vista previa**, **Guardar PDF…** o **Imprimir**.
- Si una hoja tiene varias presentaciones, cada presentación va a una página propia. Las presentaciones vacías se omiten.
- En el PDF las capas de KatieCAD son capas PDF. En un programa de PDF puedes mostrarlas y ocultarlas.

## 11. Bloques, atributos y referencias externas

### Bloques

Un **bloque** es un grupo de objetos que insertas varias veces como una unidad. Todo sobre ello está en el menú **Bloques**.

- **Crear bloque** (comando `B`): Selecciona objetos, introduce `B`, haz clic en el punto base y elige nombre y ubicación. El punto base es después el punto de inserción.
- **Insertar bloque/aparato** (comando `I`, Ctrl+B): Abre el explorador de bloques. Con un doble clic en un bloque lo colocas en el dibujo.
- **Descomponer bloque** (comando `X`): Vuelve a descomponer un bloque en sus partes.
- **Guardar bloque/aparato en archivo / Cargar bloque/aparato desde archivo:** Los bloques son archivos `.kdraw` normales.

Con **Ver › Barra del explorador de bloques** (o el botón *Acoplar como barra*) acoplas el explorador de bloques a la izquierda o a la derecha del área de dibujo. El explorador muestra también la biblioteca de símbolos suministrada con los símbolos básicos para esquemas (contactos, pulsadores, fusibles, interruptores automáticos, bobinas, motores, instrumentos de medida …) y la carpeta `Bloecke` de tu proyecto.

Con *Añadir carpeta…* añades más carpetas al explorador de bloques. Con *Quitar carpeta* (botón de la ventana o clic derecho en la carpeta, también en la barra) las quitas de la lista. Los archivos del disco se conservan. Esto vale para carpetas enteras que hayas añadido tú; la biblioteca de símbolos, tus bloques y los bloques del proyecto permanecen siempre en la lista. Si más tarde guardas un bloque en una carpeta quitada, esta vuelve a aparecer.

También puedes abrir un bloque como dibujo y editarlo (Archivo › Abrir). El punto cero del dibujo es entonces el punto de inserción del bloque. Guardar vuelve a escribir el archivo de bloque.

Los textos de los bloques nunca quedan boca abajo. Si un bloque se gira de modo que un texto quedaría invertido, KatieCAD vuelve a girar el texto y lo mantiene legible.

### Atributos

Un **atributo** es un campo de texto en el bloque cuyo valor puede ser distinto en cada bloque insertado (por ejemplo la designación del aparato).

1. Dibuja el símbolo y añade los atributos con **Bloques › Definir atributo…** (comando `ATTDEF`).
2. Selecciona juntos símbolo y atributos y crea el bloque.
3. Al insertar, KatieCAD pregunta los valores.
4. Más tarde los cambias con **Bloques › Editar atributos…** (comando `ATTEDIT`) o con doble clic en el bloque.

### Variantes

Un bloque puede tener varias **variantes**, por ejemplo un enchufe en cuatro orientaciones.

1. Crea el bloque con la primera variante.
2. Dibuja la otra variante y selecciónala.
3. Elige **Bloques › Añadir variante al bloque…**, haz clic en el punto base, elige el archivo de bloque e introduce un nombre de variante.

Al insertar y más tarde en el cuadro de edición eliges la variante en el campo **Variante** de arriba. Los valores de atributo se conservan al cambiar.

### Referencias externas (XREF)

Con una **referencia** colocas otro dibujo debajo del actual, por ejemplo una planta debajo de un plano de instalación, sin copiarlo. Si cambia el archivo de origen, la referencia se actualiza sola.

Abre **Bloques › Referencias externas (XREF)…**. Allí encuentras:

- **Añadir…:** Elige un archivo (`.kdraw`, `.dxf` o `.dwg`) y haz clic en el punto de inserción.
- **Activar / Desactivar:** Conecta o desconecta la referencia (también con doble clic en la fila).
- **Actualizar:** Vuelve a leer el archivo.
- **Cambiar ruta…:** Apunta a otro archivo, por ejemplo tras moverlo. Si falta el archivo, la ventana dice «Falta el archivo».
- **Quitar:** Borra la referencia.

La referencia solo se muestra y no se edita, pero la referencia a objetos se engancha a ella. También aparece en DXF, DWG y PDF. Si el archivo de origen contiene cuerpos 3D, aparecen en la vista 3D en el lugar de la referencia. El menú **3D › Referencia externa (XREF3D)…** inserta una referencia directamente en la vista 3D.

## 12. Eléctrico: dibujar esquemas

Todas las herramientas eléctricas están en el menú **Eléctrico** y en la barra de herramientas roja. Los objetos eléctricos van automáticamente a capas propias: **E_DEVICES** (aparatos), **E_LINES** (conductores, uniones, referencias cruzadas), **E_CABLE** (cables), **E_CLAMPS** (bornes) y **E_PIN** (pines sueltos).

### Los elementos básicos

- **Pin** (`PIN`): Un punto de conexión con denominación (por ejemplo `1`, `2`, `A1`). Aquí terminan los conductores.
- **Máscara eléctrica** (`MASKE`): El campo de rotulación de un aparato con los campos **IND** (designación del aparato, por ejemplo `K1`), **MAN** (fabricante), **TYP** (tipo) y **PER** (denominación). El campo **REF** se rellena solo.
- **Unión** (`VERBINDUNG`): Una esquina, una derivación en T o un cruce. En el cuadro de diálogo marcas las direcciones (norte, oeste, este, sur) en las que se conecta un conductor (al menos dos). Con «Con punto» la unión está conectada eléctricamente. Un cruce sin punto es solo un cruce sin conexión.
- **Referencia cruzada** (`QV`): Una flecha que continúa un camino de corriente en otra hoja. El mismo texto significa: van juntas.
- **Borne** (`KLEMME`): Un borne de regleta con dos conexiones (arriba y abajo) y los campos IND (regleta de bornes), MAN, TYP, PER y NUM (número).
- **Cable** (`KABEL`): Una línea horizontal con rótulo. Donde la cruza un conductor vertical se crea automáticamente una marca de hilo (L1, L2, L3, N, PE …).
- **Cuadrícula de coordenadas** (`FELD`): Una cuadrícula de columnas y filas de la hoja para poder indicar referencias como «hoja/columna/fila». En el cuadro de diálogo eliges DIN A4, DIN A3 o valores propios.
- **Texto de función** (`FTEXT`): Un texto de varias líneas que describe para qué sirven los aparatos y bornes que hay detrás de su punto de inserción. Un aparato o borne pertenece al texto de función más cercano de la misma hoja que esté a su izquierda o directamente encima. El texto aparece en la lista de aparatos y en el plan de bornes en la columna *Función*.

En los cuadros de diálogo de aparatos, bornes y cables puedes desmarcar **mostrar** en cada campo de texto. Entonces el texto no aparece en el dibujo, pero se conserva para las listas. Los rótulos se pueden mover libremente en el tirador amarillo. *Restablecer posiciones de texto* en el menú del clic derecho restaura la posición predeterminada.

### Usar símbolos ya preparados

En el explorador de bloques (**Bloques › Insertar bloque/aparato…**, comando `I`) encuentras la biblioteca de símbolos. Un doble clic inserta un símbolo. Máscara y pines ya están preparados. Al insertar, KatieCAD pregunta designación (IND), fabricante (MAN), tipo (TYP), denominación (PER) y los nombres de los pines.

### Crear un aparato propio

1. Dibuja el símbolo con líneas, rectángulos y demás y coloca los **pines** en él.
2. Coloca una **máscara eléctrica** al lado. Elige la clase: **aparato principal** (por ejemplo una bobina) o **aparato auxiliar** (por ejemplo un contacto auxiliar).
3. Selecciona **juntos** símbolo, pines y máscara. La ventana de selección debe contener también por completo el texto de la máscara.
4. Elige **Eléctrico › Crear aparato a partir de la selección…**, haz clic en el punto base y asigna un nombre.
5. Inserta el aparato con **Insertar bloque/aparato** (comando `I`) o **Cargar bloque/aparato desde archivo…**.

Los aparatos con la **misma designación (IND)** van juntos: El aparato principal muestra en REF las hojas de todos los aparatos auxiliares, un aparato auxiliar muestra el aparato principal. Así tienes, por ejemplo, una bobina `K1` en la hoja 3 y sus contactos `K1` en las hojas 5 y 6. Cada aparato solo puede contener una máscara. En aparatos con varios contactos creas cada contacto como aparato auxiliar propio.

### Conductores

- **Automáticos:** Si dos puntos de conexión (pines, uniones, bornes, referencias cruzadas) están exactamente en una línea horizontal o vertical y sus direcciones encajan, el conductor rojo se crea solo. Desaparece cuando quitas uno de los puntos.
- **A mano:** Elige la herramienta **Conductor** (`LEITUNG`) y haz clic en dos conexiones una tras otra.
- **Interrumpir un conductor:** Si colocas un pin, un aparato, un borne o una unión sobre un conductor existente, el conductor se interrumpe allí y queda conectado.
- **Conductor de protección:** Si un punto de una red de conductores conectados está rotulado **PE** o **PEN**, se dibujan todos los conductores automáticos de esa red: a trazos para PE, a trazo y punto para PEN.
- Un doble clic en una unión cambia direcciones y punto.

Si no se crea un conductor, comprueba que los puntos de conexión estén exactamente uno debajo de otro o uno junto a otro. Con la referencia a objetos (F3) activada aciertas con exactitud.

### Referencias cruzadas entre varias hojas

Al final de un conductor coloca una **referencia cruzada** (clase *saliente* o *entrante*, dirección, texto por ejemplo `L1`) y en la otra hoja una con el mismo texto. El destino (hoja/columna/fila) aparece automáticamente.

- **Cadena a lo largo de varias hojas:** Con el mismo nombre, una flecha saliente apunta a la flecha entrante de la hoja siguiente y una entrante a la saliente de la hoja anterior. Así `L1` va de la hoja 1 por la 2 y la 3 hasta la 4, sin que tengas que escribir `L1.1`, `L1.2` ….
- **Transferencia / externo:** Las referencias cruzadas que se quedan a propósito sin pareja (por ejemplo una alimentación) las marcas en el cuadro de diálogo de la referencia cruzada con *Transferencia / externo*. No aparecen en la comprobación del proyecto.
- **Textos:** Denominación y destino tienen alturas ajustables por separado y se pueden mover en el tirador amarillo.

### Colocar bornes y cables

- **Bornes:** Coloca los bornes uno junto a otro. **NUM** cuenta solo hacia arriba la siguiente vez. La regleta de bornes (IND) solo tienes que introducirla en el primer borne de una fila; los bornes de su derecha la toman. En *Representación* eliges un círculo o un rectángulo con número. Rectángulos a una distancia de 5 mm forman una regleta de bornes a ras.
- **Cables:** Coloca el cable con dos clics (inicio, fin) cruzando los conductores verticales. CAB es el identificador del cable (por ejemplo `W1`). El final se puede alargar en el tirador.

### Representación unipolar

Si dibujas el mismo aparato una vez multipolar (esquema de circuitos) y otra unipolar (por ejemplo plano de distribución), marca en el cuadro de diálogo del símbolo unipolar **Representación unipolar**. Un símbolo marcado así no se cuenta en listas, red, referencias cruzadas ni comprobación del proyecto. Da al símbolo unipolar la misma designación (IND) que al multipolar. En el campo **Número de polos** introduces por ejemplo `3` o `3+N`; aparece sobre la designación.

Un aparato dibujado solo unipolar no aparece en ninguna lista, salvo que marques en el cuadro de diálogo de documentación **Evaluar representación unipolar**. Si dibujas el mismo aparato multipolar y unipolar, deja sin marcar esta casilla; si no, aparecería dos veces.

### Espejo de contactos

En el cuadro de diálogo del aparato eliges en *Representación*: lista de referencias, espejo de contactos a la derecha del símbolo o (en relés) debajo. KatieCAD determina los contactos a partir de las partes auxiliares con la misma designación. Reconoce contactos normalmente abiertos, normalmente cerrados y conmutados por las denominaciones de los pines (13/14, 21/22, 11/12/14 …). El espejo de contactos lo mueves en el tirador amarillo.

### Comprobar el proyecto

**Proyecto › Comprobar proyecto…** examina todas las hojas en busca de errores frecuentes: aparatos principales y cables duplicados, partes auxiliares sin aparato principal, bornes duplicados, referencias cruzadas sin pareja, con más de dos apariciones o con el mismo tipo de flecha, y conexiones de bornes abiertas. Un doble clic en un resultado salta al lugar.

## 13. Crear listas y documentación

### Crear documentación

**Proyecto › Crear / actualizar documentación…** crea automáticamente hojas en el proyecto a partir de tus esquemas, en DIN A4 o DIN A3:

- **Portada** e **índice** (delante de las hojas de dibujo).
- **Lista de aparatos**, **plan de bornes** y **plan de cables** (detrás).
- **Lista PLC:** La lista de E/S de todos los módulos PLC. Cualquier bloque con el atributo `SPS` = `DI`, `DO`, `AI` o `AO` cuenta como módulo PLC (los símbolos de «10 PLC» lo tienen).
- Más listas que activas en el cuadro de diálogo: **lista de conexiones**, **lista de materiales**, **lista de referencias cruzadas**, **resumen de potenciales**, **resumen de conectores**, **lista de etiquetas** y **resumen de revisiones**.

En el cuadro de diálogo eliges las hojas deseadas, la plantilla de cajetín, la fuente de los documentos (predeterminada Arial, por ejemplo ISO a elección) y el formato de hoja. Las hojas de informe se crean por completo de nuevo en cada ejecución. Los cambios que hagas a mano en ellas se pierden. Tus propias hojas de dibujo no cambian. Los datos del proyecto (instalación, cliente, empresa …) se cambian solo en **Proyecto › Propiedades del proyecto…**; el cuadro de diálogo las usa para la portada y los cajetines.

### ¿De dónde salen los datos?

Las listas se crean a partir de las máscaras (IND, MAN, TYP, PER), los bornes, los cables y los conductores entre ellos. Los lugares se indican como hoja/columna/fila. En las listas las columnas se llaman: *ID* (IND), *Fabricante* (MAN), *Designación de tipo* (TYP) y *Potencia* (PER).

- **Fabricante (MAN):** Aparece en la lista de aparatos, plan de bornes, plan de cables y lista de materiales. En la lista de materiales vale primero el campo MAN del aparato; si falta, el fabricante del catálogo de componentes.
- **Catálogo de componentes** (**Proyecto › Catálogo de componentes…**): Aquí asignas a cada TYP fabricante, número de pedido y descripción. *Tomar tipos del dibujo* introduce todos los valores TYP encontrados; solo añades los datos. La lista de materiales los toma automáticamente.
- **Lugar de montaje:** La columna *Lugar de montaje* aparece en las listas de aparatos, bornes y cables en cuanto al menos una hoja tiene lugar de montaje. Las mismas designaciones en distintos lugares de montaje cuentan como aparatos distintos.
- **Función:** La columna *Función* procede de los textos de función.

### Numerar aparatos automáticamente

**Proyecto › Numerar aparatos automáticamente** (comando `AUTONUM`) asigna designaciones a los aparatos que solo tienen un prefijo (`-K` o `K?`): `-K1`, `-K2` … Los números continúan tras el más alto ya asignado. Los números ya asignados nunca cambian. Eliges si se numera todo el proyecto o solo la hoja actual.

### El plan de bornes

- Cada regleta de bornes (por lugar de montaje) empieza en una hoja propia. Las regletas largas continúan en hojas siguientes.
- Las columnas son: regleta de bornes, lugar de montaje, tipo, conexión arriba, borne (NUM), puente, conexión abajo y hoja/columna/fila.
- Los bornes de la misma regleta que conectas directamente por arriba o por abajo cuentan como **puente**. La columna *Puente* solo aparece si hay al menos un puente.
- Si un borne está conectado a una barra de potencial (por ejemplo PE o N), en «Conexión» solo aparece el nombre del potencial.

### Exportar listas

**Proyecto › Exportar listas…** guarda listas fuera de KatieCAD. Eliges las listas deseadas (el número entre paréntesis es el número de filas) y en la ventana de guardado el formato de archivo:

- **Excel** (`.xlsx`): Una hoja de cálculo por lista.
- **Hoja de cálculo OpenDocument** (`.ods`): Para LibreOffice, una hoja por lista.
- **Texto OpenDocument** (`.odt`): Un documento de texto con título y tabla por lista.
- **CSV:** Un archivo por lista, separado por punto y coma, UTF-8.

Para ello no necesitas ni Excel ni ninguna biblioteca adicional.

### Adaptar las columnas de las listas

Copia `report_templates/geraete.example.json` y cambia el nombre de la copia a `geraete.json`, `klemmen.json`, `kabel.json` o `inhalt.json`. Después puedes cambiar columnas. Más información en `report_templates/README.md`.

## 14. Planificar edificios

Las herramientas de construcción están en el menú **Insertar** y en la barra de herramientas **Construcción**. Funcionan en la planta 2D y en parte también directamente en la vista 3D.

### Muros

1. Elige **Insertar › Muro (edificio)…**.
2. Indica el **espesor del muro** y la **posición de la línea dibujada** (centro del muro, borde izquierdo o derecho) así como la **altura del muro** (predeterminada 2500 mm).
3. Haz clic en los puntos de esquina uno tras otro. También puedes escribir coordenadas o longitud y ángulo.
4. Intro o clic derecho termina el muro. Un clic en el punto inicial (o escribir `S`) cierra una habitación.

Los muros están en un nivel propio llamado «Wände» (muros). Un doble clic en un muro abre sus propiedades: espesor, posición de la línea, altura y **sombreado** (ninguno, oblicuo 45°, cruz o relleno completo).

- **Unir muros:** Elige **Unir muros** y haz clic en dos muros uno tras otro. Se unen por sus extremos más cercanos formando un muro con una esquina a inglete limpia. Como alternativa, selecciona dos muros y elige clic derecho › *Unir muros*.
- **Cerrar muro:** Haz clic por segunda vez en el mismo muro (o clic derecho › *Cerrar muro*).
- **Encuentro en T:** Si un muro termina en otro, se alarga o se acorta hasta su línea central.
- Si los muros se tocan o se solapan, forman automáticamente un contorno común.
- Con **Esc** descartas el muro empezado.

### Puertas, ventanas y aberturas

- **Puerta en muro / Ventana en muro:** Primero aparece una ventana de propiedades cuyos valores valen para todos los clics siguientes. Después haces clic en el muro. El objeto se orienta según la dirección y el espesor del muro, y una puerta corta el hueco en el muro.
- **Modelos de puerta:** De una hoja, doble puerta, doble puerta con hoja mayor, persiana enrollable y puerta corredera.
- **Abertura en muro:** Como una ventana, pero sin cristal.
- Puertas y ventanas se pueden seleccionar, mover, copiar, reflejar, girar y borrar como todos los objetos. Con los tiradores de los extremos cambias la anchura.
- Un doble clic abre las propiedades: anchura, altura, en ventanas la altura sobre el suelo, en puertas las casillas *Bisagra en el otro lado* y *La puerta abre hacia el otro lado del muro*.

### Habitaciones

Elige **Insertar › Habitación** y haz clic en las esquinas de la habitación una tras otra (también en forma de L o de U, mejor con referencia a objetos en las esquinas interiores de los muros). Un clic en el primer punto o Intro cierra la habitación. Después introduces número y denominación de la habitación. KatieCAD calcula automáticamente la **superficie en m²**. Solo es visible el rótulo. Un clic en el rótulo muestra el recuadro con tiradores de esquina con los que cambias el tamaño de la habitación.

### Plantas

Muros, puertas, ventanas, aberturas, suelo y techo tienen en su cuadro de diálogo el campo **Planta** (0 = planta baja). La planta 1 empieza en el borde superior del techo sobre la planta 0, la planta 2 en el techo sobre la planta 1 y así sucesivamente.

**Ver › Planta…** abre una ventana: *Todas* muestra todas las plantas. Con *Planta n* ves solo los componentes de esa planta, y los componentes nuevos se crean en ella. El techo sobre la planta se oculta para que veas el interior. Con **Acoplar** conviertes la selección en una barra junto al área de dibujo. En la presentación la elección vale para la ventana gráfica activa.

### Suelo, techo, tejado y escalera

- **Suelo / techo** (**Insertar › Suelo / techo…**): Indica clase, espesor y altura y haz clic en los puntos de esquina como en una habitación.
- **Tejado** (**Insertar › Tejado…**): Indica pendiente del tejado, altura del alero y planta. Con *Tejado en punta* el tejado llega hasta la cumbrera; si no, indicas una altura del tejado. Después haces clic en los puntos de esquina del contorno del tejado. De un rectángulo resulta un tejado a cuatro aguas. Con **bordes de hastial** (números de borde, por ejemplo «2, 4») creas un tejado a dos aguas. En la vista 3D el tejado corta los muros que hay debajo. Aún no incluidos están el voladizo, las buhardillas y las ventanas de tejado.
- **Escalera** (**Insertar › Escalera…**): Elige la clase (recta, en L, en U o de caracol) e indica anchura de la escalera, altura de planta, número de contrahuellas, huella y construcción. Después haces clic en el punto de arranque y en la dirección del tramo. Opcionalmente hay barandillas, zancas, una línea de rotura y una abertura automática en el techo.

Un doble clic en suelo, techo, tejado o escalera cambia todos los valores.

### Canaletas

- **Canaleta** (**Insertar › Canaleta…**): Indica anchura (en 3D también altura) y la posición de la línea dibujada y haz clic en los puntos uno tras otro. Las canaletas están en la capa «CD». En 2D se crea una canaleta plana, en la vista 3D un cuerpo.
- **Sombreado de la canaleta:** En el diálogo de la canaleta eliges *Ninguno*, *Diagonal*, *Sombreado cruzado*, *Relleno sólido* o *Semitransparente*. El sombreado semitransparente rellena la canaleta muy claramente en el color de su capa, en 2D, en la vista 3D, en el layout y en el PDF. En 3D solo tiene efecto este sombreado. En canaletas 3D existentes se activa y desactiva con clic derecho › *Canaleta: sombreado semitransparente*. No se escribe en DXF ni DWG.
- **Conectar canaletas con la referencia a objetos (2D y 3D):** Si están activados la referencia a objetos (F3) y el modo *Punto medio*, el punto se ajusta al centro del extremo de otra canaleta en cuanto el ratón está sobre ese extremo. Si el nuevo tramo se desvía muy poco del centro, queda recto y se ajusta al eje. Con el modo *Perpendicular* colocas derivaciones rectas sobre el eje. Si te ajustas al inicio del trazado que estás dibujando, el marco se cierra con esquinas enrasadas. Los demás objetos cercanos al ratón tienen prioridad.
- **Unir canaletas:** Haz clic en dos canaletas una tras otra. KatieCAD crea la pieza de unión adecuada: conector, codo o pieza en T.
- **Canaleta de armario:** La misma herramienta de la barra *Armario* dibuja las esquinas y derivaciones sin solapamiento, en 2D y en la vista 3D. En las esquinas la canaleta horizontal pasa de largo y la vertical termina en su borde.

## 15. Vista 3D y armario eléctrico

La vista 3D muestra tu dibujo como estructura alámbrica. La activas y desactivas con el icono del cubo, con **3D › Vista 3D activada/desactivada** o con el comando `3D`. Tu dibujo 2D está plano sobre el plano base. Las herramientas 2D como arco, elipse, spline, recortar, partir, desfase y las herramientas eléctricas están bloqueadas en 3D.

### Mover la vista

- **Arrastrar con el botón central del ratón:** Gira la vista.
- **Arrastrar con el botón derecho del ratón:** Desplaza la vista.
- **Rueda del ratón:** Zoom.
- **Doble clic con el botón central:** Muestra todo.
- **Cubo de vistas** (arriba a la derecha): Un clic en una cara fija la vista estándar (Superior, Frontal, Izquierda …). El cubo muestra siempre la orientación real de la vista (en una vista frontal exacta solo la cara frontal); las caras no visibles se alcanzan con el menú del clic derecho o las bolas. La vista se alinea exactamente en esa dirección. Un **clic derecho** en el cubo abre un menú con todas las vistas (Superior, Inferior, Derecha, Izquierda, Frontal, Posterior) y las cuatro vistas de 45° (isométricas); la elección salta exactamente a ella. Cada anillo lleva una **bola** arriba, abajo, a la izquierda y a la derecha: un clic en ella lleva exactamente a la vista Superior, Inferior, Izquierda o Derecha; los nombres están impresos en las caras.
- **Anillos del cubo de vistas**: Los dos anillos alrededor del cubo giran la vista: arrastra el **anillo horizontal** para girar alrededor del eje vertical y el **anillo vertical** para inclinar la vista; el anillo sigue al puntero. Un simple clic en un anillo gira por pasos (90° o 45°).
- Los iconos de la parte superior del área 3D activan y desactivan cubo de vistas, perspectiva y cuadrícula y fijan la vista isométrica.

### Crear cuerpos

Elige un cuerpo (caja, cilindro, cono, pirámide, esfera) en la barra o en el menú **3D**. Haz clic primero en la cara sobre la que debe estar el cuerpo. Después escribe las medidas en la línea de entrada y confirma con Intro:

- Caja: `longitud,anchura,altura` (por ejemplo `600,400,200`)
- Cilindro y cono: `radio,altura`
- Pirámide: `esquinas,anchura,profundidad,altura`
- Esfera: `radio`

También puedes dibujar una forma en 2D (rectángulo, círculo, polilínea cerrada), seleccionarla en 3D y arrastrar la flecha azul Z hacia arriba o hacia abajo. Así se crea un cuerpo («levantar»). Con la herramienta **Agujero / taladro** practicas agujeros en cuerpos.

Con las herramientas de dibujo normales dibujas en 3D directamente sobre caras: Mueve el ratón sobre un cuerpo, la cara bajo el cursor se resalta en azul y el primer clic dibuja sobre esa cara.

### Editar cuerpos

- **Manipulador:** Si seleccionas un cuerpo, aparecen las flechas X (roja), Y (verde) y Z (azul). Arrastra una flecha para mover el cuerpo sobre ese eje. Para una distancia exacta, escribe el número mientras mantienes la flecha y confirma con Intro.
- **Cambiar medidas** (comando `3DMASS`, o doble clic en el cuerpo): Cambia anchura, profundidad, altura o radio.
- **Girar alrededor de un eje…** (comando `3DROTATE`) y **Redondear aristas…** (comando `3DFILLET`) están en el menú **3D**.
- **Estirar, mover y copiar** funcionan también en 3D. Mover y copiar piden punto base y punto de destino; ambos se enganchan con la referencia a objetos a esquinas, puntos medios de aristas y centros.
- **Bloque 3D:** Selecciona varios cuerpos y elige **3D › Crear bloque 3D**. El bloque se selecciona y se mueve como una unidad. *Descomponer bloque 3D* lo separa de nuevo.
- **Bloque 3D desde el explorador de bloques:** Un bloque formado solo por cuerpos 3D se inserta como bloque 3D. En la vista 3D se alinea con la cara bajo el puntero. Los bornes, módulos de PLC y otros aparatos de carril se acoplan solos a un carril DIN cercano: centrados, en vertical y justo al lado del aparato vecino. También funciona al arrastrar bloques existentes hasta el carril con el ratón o al pegar copias. Los aparatos altos, como las regletas seccionadoras con fusibles NH, se acoplan a ras del aparato vecino. Desactiva la referencia a objetos (`F3`) para colocarlos libremente.
- **Fusionar cuerpos 3D:** Une al menos dos cuerpos en uno. Después las partes ya no se pueden editar por separado (Ctrl+Z las restablece).
- **Acotación 3D:** Haz clic en dos puntos (las esquinas del cuerpo se enganchan) y luego en la posición de la línea de cota.
- **Ocultar aristas ocultas:** El botón de la barra 3D muestra los cuerpos como un modelo sólido.

### Armario eléctrico, placa de montaje y barra colectora

En la barra *Armario* y en el menú **3D** encuentras componentes ya preparados:

- **Armario eléctrico** (comando `CABINET`): Haz clic en la cara sobre la que debe estar. En el cuadro de diálogo eliges un tamaño estándar o medidas libres y decides si le pertenecen placa de montaje, pared trasera, puerta (con tirador a la izquierda o a la derecha), paredes laterales y zócalo. El frente apunta hacia delante. Con un doble clic cambias el armario más tarde.
- **Placa de montaje** (comando `MOUNTINGPLATE`): Una placa sin armario. Tamaño de la lista o libre. Con un doble clic en la vista 3D la abres de nuevo más tarde y cambias tamaño, grosor y posición. El borde izquierdo, el borde inferior y la cara trasera quedan en su sitio, los agujeros de fijación pasan a las nuevas esquinas y tus propios taladros se conservan.
- **Barra colectora** (comando `BUSBAR`): Un juego de una a cinco barras planas de cobre (L1, L2, L3, N, PE) con perfil, distancia entre polos y trayecto ajustables.
- **Carril DIN** (comando `DINRAIL`): Haz clic en la canaleta superior y en la inferior y KatieCAD coloca el carril DIN centrado entre ellas.

La placa de montaje y la barra colectora las colocas en dos pasos: primero haces clic en la posición (el punto de inserción se engancha con la referencia a objetos) y después una segunda ventana pregunta profundidad y altura respecto al punto del clic.

### 3D en la presentación

En la presentación, haz clic en una ventana gráfica y activa allí la vista 3D. La ventana gráfica muestra el modelo como estructura alámbrica y se imprime a escala. Activa la ventana gráfica con un doble clic y gírala con el botón central del ratón. Con clic derecho › *Vista 3D en esta ventana gráfica* eliges una vista estándar y activas **Ocultar aristas ocultas** y **Ocultar puertas de armario** para esta ventana gráfica. Así muestras el mismo armario con y sin puerta sin dibujarlo dos veces. Cada ventana gráfica tiene además un campo **Planta** propio.

Si acotas en la presentación puntos dentro de una ventana gráfica, la cota muestra el valor del modelo (no la medida en papel). El valor es la longitud real solo si la vista está alineada exactamente con un eje. Al girar, la vista se engancha por eso exactamente a una dirección estándar hasta 4° de distancia.

## 16. Atajos de teclado, acciones del ratón y comandos

En el Mac usa **Cmd** en lugar de **Ctrl**. Una lista completa con búsqueda de todas las teclas, acciones del ratón y comandos se abre con la tecla **F1** (**Ayuda › Atajos de teclado y comandos**).

### Teclas

| Tecla | Función |
|---|---|
| Ctrl+S | Guardar |
| Ctrl+Mayús+S | Guardar como |
| Ctrl+P | Imprimir |
| Ctrl+Z / Ctrl+Y | Deshacer / Rehacer |
| Ctrl+C / Ctrl+X / Ctrl+V | Copiar / Cortar / Pegar |
| Ctrl+Mayús+C | Copiar con punto base |
| Ctrl+D | Duplicar (con desfase) |
| Ctrl+A | Seleccionar todo |
| Ctrl+F | Buscar y reemplazar |
| Ctrl+B | Insertar bloque/aparato |
| Ctrl+1 | Propiedades |
| Supr | Borrar selección |
| Esc | Cancelar / anular selección |
| F1 | Atajos de teclado y comandos |
| F2 | Propiedades de la hoja |
| F3 | Referencia a objetos activada/desactivada |
| F4 | Mostrar/ocultar barra lateral |
| F7 | Mostrar cuadrícula activado/desactivado |
| F8 | Orto activado/desactivado |
| F9 | Forzar cuadrícula activado/desactivado |
| F11 | Pantalla completa activada/desactivada |
| G | Mostrar todo (zoom extensión) |

### Ratón

| Acción | Efecto |
|---|---|
| Clic izquierdo | Seleccionar o fijar un punto |
| Arrastrar con el izquierdo | Ventana de selección (izquierda→derecha: completamente dentro, derecha→izquierda: tocando) |
| Doble clic izquierdo | Propiedades del objeto |
| Rueda del ratón | Zoom |
| Arrastrar con botón derecho o central | Desplazar la vista |
| Clic derecho | Menú contextual; al dibujar: terminar herramienta |
| Doble clic central o derecho | Mostrar todo |

### Comandos importantes para la línea de entrada

| Comando | Función |
|---|---|
| `L`, `CIRCLE`, `REC`, `T` | Línea, círculo, rectángulo, texto |
| `M`, `CO`, `RO`, `SC`, `MI` | Mover, copiar, girar, escala, simetría |
| `AR`, `STR`, `TR`, `BR` | Matriz, estirar, recortar, partir |
| `O`, `F`, `CHAMFER`, `LENGTHEN` | Desfase, empalme, chaflán, cambiar longitud |
| `MEASURE`, `DI` | Medir distancia |
| `FIND`, `QSELECT`, `MA` | Buscar y reemplazar, selección rápida, igualar propiedades |
| `B`, `I`, `X` | Crear, insertar, descomponer bloque |
| `ATTDEF`, `ATTEDIT` | Definir, editar atributo |
| `XREF` | Referencias externas |
| `ZG`, `G` | Mostrar todo |
| `U` | Deshacer |
| `WALL`, `DOOR`, `WINDOW`, `ROOM` | Herramientas de construcción |
| `PIN`, `MASKE`, `KLEMME`, `KABEL`, `QV`, `LEITUNG` | Herramientas eléctricas |
| `3D`, `CABINET`, `BOX` | Vista 3D, armario eléctrico, caja |

## 17. Resolver problemas y preguntas frecuentes

### Dibujar y editar

- **Un punto no acierta con exactitud:** Activa la referencia a objetos (F3). Como alternativa escribe las coordenadas en la línea de entrada.
- **No se puede seleccionar un objeto:** Comprueba si su capa está oculta y si la herramienta *Seleccionar* está activa.
- **He hecho algo mal:** Pulsa Ctrl+Z. En un proyecto, deshacer vale para cada hoja por separado.

### Eléctrico

- **«Crear aparato a partir de la selección» dice que falta la máscara:** La máscara debe estar seleccionada también. Arrastra la ventana de izquierda a derecha con un tamaño suficiente para que el texto de la máscara quede completamente dentro. Si la máscara ya forma parte de un bloque insertado, descompón primero el bloque (comando `X`).
- **No se crea un conductor:** Los puntos de conexión deben estar exactamente uno debajo de otro o uno junto a otro y sus direcciones deben encajar.
- **En las listas aparece «→ L1» o algo parecido:** El camino de corriente termina en una referencia cruzada sin pareja clara o en un potencial como L1. Es lo previsto.
- **Los bornes aparecen sin regleta de bornes:** Introduce IND en el primer borne de la fila. Los bornes de su derecha la toman.

### Guardar y archivos

- **Las hojas de dibujo se guardan automáticamente al cambiar de hoja.** Con Ctrl+S puedes guardar el proyecto en cualquier momento.
- **Un archivo está dañado o se guardó mal:** Busca junto al archivo la copia de seguridad `<nombre de archivo>.bak`.
- **Archivos antiguos:** Los archivos en el formato antiguo (`.cadjson`, `.katieblock`, `.katieprj`) se pueden seguir abriendo y editando. Al guardar se escriben en el formato nuevo; el archivo antiguo se conserva como `.bak`.

### Visualización

- **Todo es demasiado pequeño (pantalla 4K):** En **Configuración › Tamaño de la interfaz** elige 150 % o 200 % y reinicia.
- **En el Mac la visualización es incorrecta:** Desmarca **Configuración › Visualización nítida (Retina)** y reinicia.
- **La ventana da problemas (tamaño, posición, pantalla completa):** Por defecto KatieCAD dibuja su propio marco de ventana. Desmarca **Configuración › Marco de ventana propio de KatieCAD** y reinicia; KatieCAD usa entonces el marco normal de tu sistema. Vuelve a marcarlo para cambiar de nuevo en cualquier momento.
- **La vista 3D va a saltos o muestra errores:** KatieCAD dibuja el 3D con la tarjeta gráfica. Si se produce un error, cambia sola a una visualización clásica. También puedes desactivar el dibujo con la tarjeta gráfica iniciando KatieCAD con la variable de entorno `KATIECAD_GPU3D=0`.
- **En Linux la barra de menús tiene otro aspecto:** KatieCAD la dibuja allí por sí misma. Si prefieres los menús estándar de Tk, inicia con `KATIECAD_NATIVE_MENU=1`.
- **No se puede salir de la pantalla completa:** Pulsa F11 o elige **Ver › Pantalla completa**.

### Ayuda ante errores

- **Ayuda › Acerca de › Registro** abre el archivo de registro `katiecad-log.txt` en el editor predeterminado. Ayuda con los mensajes de error. El archivo de la sesión anterior se conserva como `katiecad-log.txt.old`.
- Notifica los errores en GitHub (`Merecete/KatieCAD`) y adjunta el archivo de registro.

# SAMUR V14 beta — Rediseño de interfaz

Base: SAMUR-V13-beta-Proyecto.zip. Esta entrega cambia la presentación y los accesos a funciones existentes. No modifica los algoritmos de cálculo de rutas, las fuentes cartográficas, los datos hospitalarios, los registros, el modelo de almacenamiento ni los componentes nativos. No sustituye una versión publicada.

## Cambios
- Nueva Home responsive: panel de conductor, planificación, estado real de GPS y perfil de vehículo, accesos a asistente, hospitales, mapa, mapa 3D, tráfico, GPS, favoritos, historial, vehículo, ajustes y caché.
- Nueva identidad visual de la interfaz, no oficial: fondo azul oscuro, turquesa y ámbar; uso de la fotografía existente recortada; iconos SVG integrados; tarjetas jerarquizadas y controles de alto contraste.
- Asistente de voz: pantalla de órdenes, acceso al reconocedor existente y animación de escucha ligada al estado del reconocedor; cancelación al cerrar la pantalla durante la escucha. El dictado de direcciones permanece dentro del formulario de destino.
- Mapa: cabecera compacta, mayor superficie cartográfica, controles de navegación, panel de herramientas; se conserva el modo conducción y sus estados.
- Hospitales, comparador, tráfico, GPS, historial, ajustes y vehículo: lenguaje visual común; esquema de dimensiones sin escala. Sin nuevos valores o coordenadas ficticias.
- Acceso directo a favoritos abre el formulario de destino con la lista de favoritos. Acceso a cartografía guardada abre los ajustes con la sección de caché desplegada. Acceso a 3D utiliza la integración original y su recuperación 2D.

## Evidencia de esta versión
- `python tools/build.py`: compilación de HTML autónomo correcta.
- `node --test tests/*.test.cjs`: 34 pruebas superadas, 0 fallos.
- `python tests/v14_browser.py`: 4 dimensiones, 320×568, 393×852, 852×393, 1440×900. Accesos a hospitales, favoritos, asistente y vehículo, sin errores JavaScript. La prueba inicial contra V13 falló por ausencia del nuevo acceso de voz, y pasa tras el cambio. Las demás verificaciones de esa prueba se ejecutaron después de implementar el rediseño.
- `python tests/responsive_browser.py`: 12/12 dimensiones, entre 280×653 y 2560×1440, sin desbordamiento horizontal en las pantallas probadas.
- `python tests/v13_browser.py`: directorio, búsqueda, reconocimiento simulado en la API, destino y recuperación 2D, parser DATEX II con XML de prueba.
- `python tests/v12_browser.py`: pausa, reanudación, fin, con estado de navegación inyectado.
- Verificación adicional: acceso directo a caché y mapa 3D con recuperación 2D ante CDN bloqueada.
- `python tests/startup_welcome_browser.py`: no ejecuta el flujo por bloqueo `net::ERR_BLOCKED_BY_ADMINISTRATOR` de navegación file://. Se ha actualizado únicamente el selector de la imagen al nuevo diseño. Las pruebas unitarias de bienvenida están incluidas en las 34 pruebas JS.
- No se ha repetido toda la batería histórica de integración. La prueba antigua de audio de `routing_browser.py` tenía un fallo ya documentado en V12/V13. No se afirma regresión íntegra.
- Las capturas son de Chromium con red externa bloqueada, no de un teléfono físico ni del servicio en producción. No se dibuja un mapa ficticio para compensar el bloqueo.

## Límites conservados
Consultar `docs/V13-ESTADO.md`: tráfico dinámico no validado, grafos offline regionales no incluidos, motor 3D externo no verificado en red, entradas de ambulancias no verificadas y componentes móviles sin compilar ni probar. Aplicación no oficial de prueba, no apta para dirigir emergencias. Los cambios visuales no cambian ese estado.

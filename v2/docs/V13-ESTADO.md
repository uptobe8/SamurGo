# SAMUR V13 beta — estado de desarrollo y validación

Fecha: 18/12/2026. Base: archivo SAMUR-V12-Proyecto.zip recuperado de la conversación. Se preservan los archivos de V12 y sus recursos gráficos y locuciones, excepto las modificaciones de integración descritas aquí. No se publica ni sustituye ninguna versión remota. Aplicación personal no oficial, de prueba, no apta para dirigir emergencias.

## Entrega real

| Funcionalidad | Implementación | Pendiente / limitación |
|---|---|---|
| Órdenes por voz | Reconocimiento Web Speech API; 16 acciones deterministas, confirmación de cambios de destino y parada; busca hospitales, prepara dirección, maneja navegación existente, lee estimaciones, cambia mapa y voz. | Micrófono y servicios reales no comprobados. Reconocimiento Vosk, palabra de activación y modelo offline no incluidos. El reconocimiento local del navegador se usa solo si la API declara que está disponible. |
| Cartografía 3D | MapLibre GL JS 5.6.1 con estilo OpenFreeMap Liberty, extrusión del estilo, rutas y marcadores GeoJSON, seguimiento GPS, giro e inclinación; alternativa 2D si falla carga o WebGL. | Biblioteca y teselas externas no descargadas; visualización 3D real en red no comprobada. No se incorpora relieve IGN ni PMTiles regional. Alturas OSM pueden ser estimadas. |
| Rutas offline | Modo local explícito y proxy de bucle local para Valhalla; configuración Docker y datos regionales a generar. No envía peticiones al motor público si el local falla. Permite buscar por coordenadas sin geocodificador. | Docker y Valhalla no instalados; no se ha generado ni incluido grafo PBF/Valhalla. No equivale a offline autónomo móvil. No hay índice regional de direcciones. El mapa 2D conserva caché previa; tráfico y otros servicios pueden seguir intentando consultas de red. |
| Tráfico | Conserva KML municipal; adaptador DATEX II DGT, fechas y filtrado de registros, consulta periódica, visualización y propuestas de ruta que transmiten `exclude_locations` a Valhalla después de confirmación. | No se obtuvo XML real en este entorno. Parser probado con XML sintético únicamente. Evitación de punto aproximada, no correspondencia confirmada de tramo/sentido. No se inyectan velocidades, tiles dinámicos ni cierres verificados; ETA no confirma tráfico. |
| Ambulancia | Conserva parámetros dimensionales y restricciones, preferencias y comparador experimental de V12. La propuesta de evitación conserva el perfil. | No hay un perfil oficial de emergencia, no se ha modificado el núcleo de Valhalla, no se ha validado con recorridos reales; no se acredita aptitud para ambulancias. |
| Hospitales | 38 centros de la red SERMAS, buscador local, JSON y SQLite, tres descripciones de acceso al servicio de urgencias de fuentes oficiales. Una dirección exterior publicada: Ramón y Cajal, C/ San Modesto 42. | No es catálogo público y privado completo. No se atribuyen coordenadas generales a entradas de ambulancias. No hay accesos de ambulancias georreferenciados/verificados ni búsqueda por distancia. |
| GPS segundo plano | Conserva Core Location y servicio Android de V12. Añade contador diagnóstico de posiciones recibidas mientras la interfaz nativa está inactiva, disponible al volver y sin guardar histórico de fondo. | Código fuente sin compilar/instalar en dispositivo. El seguimiento y audio con pantalla bloqueada no se han probado. La guía giro a giro sigue suspendida con interfaz web oculta. No se entrega APK/IPA. |

## Ejecución

- Web: abrir `index.html` o servir mediante HTTPS. El HTML contiene recursos de la interfaz y locuciones; la cartografía, rutas públicas, geocodificación y tráfico son servicios externos.
- Servidor local: `python3 tools/serve.py --port 8080`, abrir `http://localhost:8080/`.
- Valhalla local (requiere Docker y descarga inicial): `cd backend && docker compose up -d`. Consultar logs hasta finalizar construcción del grafo. En SAMUR, Ajustes > Motor de rutas > Valhalla local > Guardar ajustes. El proxy solo acepta rutas/trace_attributes y solo accede a 127.0.0.1. El modo local no cambia automáticamente al público. No se ha ejecutado Docker en este entorno; la imagen usa etiqueta latest por no contar con un digest validado. Para producción, fijar digest, comprobar licencias e integridad y validar cobertura. Geofabrik Madrid no incluye todo el margen interprovincial previsto.
- Native: instrucciones de `native/README.md` (Capacitor). Los scripts generan proyectos, no se incluyen plataformas precompiladas. Swift solo validado sintácticamente.
- El archivo `db/hospitals.sqlite3` es una copia estructurada del directorio incluido en el HTML y en `data/hospitals/sermas.json`. No contiene datos de pacientes.

## Pruebas ejecutadas

- `node --test tests/*.test.cjs`: 34/34, sin fallos. Las pruebas nuevas de órdenes, directorio y motor local observaron fallo inicial y pasaron después del cambio; la exclusión de puntos se comprobó después de implementar el código, no mediante ciclo red-green.
- `python tests/v13_browser.py`: pasa. Chromium: búsqueda y filtro hospitalario, órdenes mediante doble de SpeechRecognition, destino por coordenadas, retorno al mapa 2D ante CDN bloqueada, parser XML de prueba y caducidad.
- `python tests/v13_server_test.py`: pasa. Servicio HTTP de prueba en loopback, rechazo de endpoints no autorizados y consultas mal formadas; fallo inicial y posterior paso. No es prueba de motor Valhalla.
- `python tests/responsive_browser.py`: 12/12 resoluciones; `python tests/v12_browser.py`: pasa pausa, reanudación, fin con estado de navegación inyectado. No equivalen a recorrido real.
- `python tests/server_test.py`: pasa persistencia y controles SQLite (ejecutado antes de los últimos cambios en interfaz).
- `swiftc -frontend -parse native/src/ios/SamurTracking.swift`: sin errores sintácticos. No resuelve módulos ni compila para iOS.
- `python tests/routing_browser.py`: falla por espera de audio de bienvenida separado (`Bienvenido.`). Se reprodujo el mismo fallo contra el ZIP V12 original: el botón usa la locución completa `Bienvenido. Introduce tu destino para comenzar.`. No se ha ejecutado el resto de esta prueba; por tanto, no se puede certificar regresión íntegra. No se ha eliminado ni relajado la prueba original.
- `PRAGMA integrity_check` del directorio SQLite: ok.
- Entorno sin acceso DNS a descargas externas (`curl` a Geofabrik: no se pudo resolver el host), sin Docker, sin Valhalla local ni Xcode/Android SDK. La publicación XML de DGT no fue accesible por el navegador de investigación. No se ha verificado disponibilidad de la CDN, CORS, cobertura 3D o respuestas en vivo. Las pruebas usan dobles explícitos de dependencias externas.

## Fuentes de integración

- MapLibre GL JS: https://maplibre.org/maplibre-gl-js/docs/examples/display-buildings-in-3d/ ; OpenFreeMap: https://openfreemap.org/quick_start/ .
- Geofabrik Madrid: https://download.geofabrik.de/europe/spain/madrid.html ; Valhalla Docker: https://github.com/valhalla/valhalla/tree/master/docker ; API: https://valhalla.github.io/valhalla/api/route/api-reference/ ; tráfico: https://valhalla.github.io/valhalla/concepts/speeds/ .
- DGT NAP DATEX v3.7: https://nap.dgt.es/es/dataset/incidencias-dgt-datex2-v3-7 ; distribución localizada en https://datex2.naps.inqms.tamtamresearch.com/naps-browser/nap/nap.dgt.es/catalogue-record/es-dgt_d2-accidents/index.html ; endpoint https://infocar.dgt.es/datex2/v3/dgt/SituationPublication/incidencias.xml .
- Ayuntamiento: https://datos.madrid.es/dataset/208252-0-incidencias-viapublica-mapa ; https://datos.madrid.es/dataset/208223-0-trafico-intensidad-tramas .
- Hospitales SERMAS: https://www.comunidad.madrid/salud/hospitales-red-servicio-madrileno-salud ; accesos: https://www.comunidad.madrid/hospital/ramonycajal/ciudadanos/urgencias ; https://www.comunidad.madrid/hospital/lapaz/profesionales/hospital-general-traumatologia/urgencias ; https://www.comunidad.madrid/hospital/infantacristina/profesionales/urgencias .
- Voz y GPS: https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API ; https://developer.apple.com/documentation/corelocation/handling-location-updates-in-the-background ; https://developer.android.com/develop/background-work/services/fgs/service-types ; https://capacitorjs.com/docs .

## Bloqueos de la especificación aprobada

No se incluye el grafo regional, PMTiles, relieve IGN, geocodificador offline, Vosk, tráfico de velocidad en tiempo real, correspondencia de tramos/dirección, MCP trafico.live (requeriría credenciales), todos los accesos hospitalarios verificados, ni compilaciones móviles. Las propuestas de evitación son exploratorias, no sustituyen órdenes oficiales. Se utiliza OpenFreeMap para teselas vectoriales online y Valhalla local en PC como primera integración, no como sustitución declarada de las funcionalidades offline móviles aprobadas. No se certifica una V13 final ni se debe desplegar para uso de emergencia.

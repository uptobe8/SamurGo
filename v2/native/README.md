# Preparación nativa — código pendiente de compilación y prueba física

Capacitor 8, puente de GPS sin credenciales de mapas, implementación Core Location para iOS y LocationManager + foreground service de tipo location para Android. El servicio se inicia tras un permiso de ubicación y una acción del usuario; muestra indicador de fondo en iOS o notificación con parada en Android. En el retorno al primer plano entrega la última posición. No se guarda historial de fondo salvo lecturas recibidas por la interfaz cuando está activa. No se inicia automáticamente tras reiniciar o matar la app. Las indicaciones y recálculo de rutas están en JavaScript y se suspenden cuando la interfaz no está visible.

## Preparación
1. Desde la raíz: `python3 tools/build.py`.
2. En `native/`: `npm install`. Requiere conexión y Node compatible con Capacitor 8.
3. Android: `npm run prepare:android`, abrir `android/` con Android Studio, compilar y firmar con una clave propia de desarrollo. Requiere Android SDK/JDK compatibles.
4. iOS: en macOS, `npm run prepare:ios`, abrir `ios/App/App.xcodeproj` en Xcode, seleccionar equipo de firma, compilar e instalar en un iPhone autorizado. Para distribución, revisar requisitos de Apple.
5. En ambos: probar en un entorno seguro, sin servicios activos, conceder ubicación precisa, iniciar seguimiento en primer plano, bloquear pantalla, esperar y comprobar la nueva lectura tras desbloquear. Verificar indicador, pérdida de permiso, parada y cierre de app.

`prepare.mjs` crea la plataforma si no existe; `permissions.mjs` copia y registra el plugin local y configura los permisos. `build.mjs` empaqueta el index autónomo con el puente nativo. `npm run sync` recompila la interfaz para plataformas ya preparadas. No se han ejecutado npm install, cap add, Xcode ni Android Studio en este entorno. No se entrega un APK/IPA verificado. La sintaxis Swift se ha analizado sin resolución de módulos; no equivale a compilación.

Fuentes: https://capacitorjs.com/docs/ios/custom-code, https://capacitorjs.com/docs/android/custom-code, https://developer.apple.com/documentation/corelocation/cllocationmanager/allowsbackgroundlocationupdates, https://developer.android.com/develop/background-work/services/fgs/service-types.

## V13 beta
Se añade contador diagnóstico de actualizaciones GPS con interfaz no activa. En GPS > Comprobar GPS en segundo plano. No se conserva historial de fondo ni se garantiza locución o recálculo con pantalla bloqueada. Pendiente de compilación y verificación física.

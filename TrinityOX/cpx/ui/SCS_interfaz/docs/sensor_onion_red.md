# Sensor .onion y RED // EN VIVO

Dos piezas que se complementan: el **panel RED** muestra en Génesis cómo está
la red en este momento, y el **sensor .onion** vigila que ninguna actividad
Tor no autorizada pase desapercibida. XentinelX detecta; CypherX decide.

## Panel RED // EN VIVO

Integrado en Génesis, bajo `SISTEMA // EN VIVO`, sin reiniciar la app:

- **Cada segundo:** velocidades reales de entrada y salida leídas de
  `/proc/net/dev`, sobre la interfaz física (`wlan0`, `eth…`), nunca sobre el
  túnel de la VPN. `SYSTEM_PULSE // LIVE_FEED` dibuja ese tráfico: línea
  verde de entrada y morada de salida.
- **Cada pocos segundos:** estado Tor/VPN con la revisión ligera validada
  (proceso Tor Browser y puertos locales). Activar la VPN, abrir Tor o
  cerrar Tor se refleja en vivo.
- **Estado siempre completo:** `SUPERFICIE [VPN DESACTIVADA]`,
  `SUPERFICIE [VPN ACTIVA]`, `TOR [VPN DESACTIVADA]` o `TOR [VPN ACTIVA]`.
  El texto de VPN nunca desaparece: dice activa o desactivada.

## Sensor .onion

`TrinityOX/xnx/sentinel_watch/scs_xnx_onion_sensor.py`, de solo lectura y sin root.
Nació de mediciones reales en laboratorio (Tor con y sin VPN, puertos,
captura de tráfico), no de teoría, y se validó en cinco estados sin falsas
alarmas: sin Tor, Tor sin VPN, Tor con VPN, VPN sin Tor y tras cerrar Tor.

### Qué detecta XentinelX

1. **Proceso residual de Tor Browser** tras cerrarlo (modo `--tras-cerrar`):
   si sigue vivo, el equipo no salió de la deep. Riesgo medio.
2. **Servicio oculto no autorizado:** clave `hs_ed25519_secret_key` o
   `HiddenService` activo en la configuración de Tor. Riesgo alto.
3. **Direcciones .onion v3 desconocidas** en archivos del usuario o en
   arranque automático. Riesgo medio.
4. **Proceso desconocido hablando con Tor** (SOCKS local). Riesgo medio.
5. **Puerto Tor expuesto** fuera de localhost (`0.0.0.0` o IP de red).
   Riesgo alto: lo sano es escuchar solo en `127.0.0.1`.

### Lista blanca

No alerta por lo legítimo: el repositorio oficial de Tor (incluido su espejo
.onion), la carpeta local de Tor Browser, el demonio Tor y Privoxy en
localhost, los puertos 9150/9151/9050 en `127.0.0.1`, ni por la simple
mención de «.onion» en notas o código. Con VPN primero solo se ve el túnel
WireGuard en la interfaz física, así que no ver Tor en la red **no** prueba
que no haya Tor: por eso el sensor revisa procesos y puertos locales.

El escaneo de archivos es acotado por diseño (solo texto, tamaño máximo,
carpetas del sistema y cachés excluidas, límite duro de tiempo): nunca debe
quedarse pegado ni frenar la app. El escaneo completo corre al entrar o con
botón; el panel RED usa solo la revisión ligera.

## Regla de CypherX

Riesgo bajo: avisa. Riesgo medio: avisa y propone acción esperando
confirmación. Riesgo alto —fuga de información, puerto no autorizado,
servicio oculto— CypherX actúa y después reporta, en este orden:

1. **Matar solo el proceso sospechoso.** Nada de castigar toda la red por un
   proceso: cambiar la MAC o bloquear IPs es defensa de superficie y no corta
   una fuga por Tor.
2. **Contención completa solo con persistencia** (servicio oculto, arranque
   automático o puerto expuesto), usando la contención ya existente.
3. **Reportar la evidencia sin borrarla.** La limpieza la decide el usuario.

## Actualización 2026-12-18 — sensor conectado a la tarjeta

El sensor ya no vive solo como script manual: XentinelX corre un chequeo
ligero periódico (procesos, puertos, configuración y persistencia, sin
barrer el home) en hilo aparte, y CypherX dictamina con tarjeta:

- **INFO** (Tor Browser abierto normal, lista blanca): silencio.
- **Bajo:** solo registro, sin tarjeta.
- **Medio:** tarjeta de CypherX que propone y espera confirmación.
- **Alto:** tarjeta de alerta de CypherX, con sonido si el interruptor
  está activo.

El mismo evento no repite tarjeta cada ciclo: solo al cambiar de nivel o
tras el enfriamiento. Esta fase **solo avisa**: ninguna acción
automática, ni matar procesos ni contención, hasta que la tarjeta tenga
credibilidad probada. La regla de riesgo alto de arriba sigue siendo el
diseño destino, no el comportamiento actual.

Validación del operador: activaciones de Tor y VPN dentro de SCS en
silencio, incluido buscador `.onion` con y sin VPN, y simulación de los
tres niveles correcta. El escaneo completo de archivos sigue siendo
manual; el periódico es solo el ligero, por respeto al hardware.

<!-- cierre-docs-2026-12-20 -->
## Actualización 2026-12-20 — Sensor en el registro de seguridad [VALIDADO]

Los eventos del sensor `.onion` y de la tarjeta de CypherX se escriben en el
registro estructurado, categoría **seguridad**, con nivel y acción tomada,
consultable desde KERNEL/HARDWARE con filtro por categoría y nivel. La regla
no cambia: XentinelX detecta, CypherX dictamina por nivel y esta fase solo
avisa, sin acción automática. El ticker inferior ya no expone IP pública; el
panel RED de Génesis sigue siendo la vista de red en vivo y HARDWARE no lo
duplica.

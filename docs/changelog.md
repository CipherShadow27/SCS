# Changelog

Cambios validados en Debian real, del más reciente al más antiguo. Cada
entrada corresponde a trabajo probado por el usuario, no a planes.

## 2026-12-18 — Personalidad, sonidos y sensor a tarjeta

- **Prompts detallados anti-bot** conforme al lore y a la web pública,
  validados en pantalla: PrimeNodeX enseña y deja plan, XentinelX lee
  intención con datos primero, CypherX frío y sin inventar estado.
- **Guardia local de intención:** una petición indebida del propio
  operador (entrar a cuentas ajenas, espiar, dañar) se corta en local y
  en personaje, sin depender del modelo en la nube, redirigiendo a
  defensa o a laboratorio autorizado. La ingeniería social de XentinelX
  es bidireccional: un antivirus no ve intenciones, ella sí.
- **Sonidos por evento** cerrados: login correcto y erróneo, alerta
  CypherX, VPN, Tor, fin de tarea y salir, con interruptor en Extras
  que persiste. Sutiles y significativos, nunca por cada clic.
- **Sensor `.onion` conectado a la tarjeta de CypherX:** chequeo ligero
  periódico de XentinelX en hilo, dictamen por nivel (bajo solo registro,
  medio tarjeta que propone, alto tarjeta de alerta), sin acción
  automática en esta fase. Silencio validado con Tor y VPN en todas las
  combinaciones, incluido buscador `.onion` con y sin VPN, y simulación
  de los tres niveles correcta.
- **Roadmap beta cerrado** tras lluvia de ideas y análisis de
  viabilidad: 8 fases por dependencias, salud de la manada y SMART
  primero, roles y Laboratorio dentro de la beta. Ver `roadmap.md`.

## 2026-12-16 — `c8460ec` (31 commits)

- **RED // EN VIVO en Génesis:** interfaz física, velocidades reales cada
  segundo, `SYSTEM_PULSE // LIVE_FEED` con tráfico real (verde entrada,
  morado salida) y estado `SUPERFICIE`/`TOR` con `[VPN ACTIVA|DESACTIVADA]`
  siempre visible, sin parpadeos al activar Proton VPN.
- **Sensor .onion de XentinelX** en su ruta definitiva
  `TrinityOX/xnx/`, validado en cinco estados sin falsas alarmas, con regla
  de riesgo alto de CypherX definida.
- **Sonidos por IA** integrados, apagados por defecto.
- Limpieza: retirado un audio decorativo sin uso.

## 2026-12-14 / 15

- Debian completado como sistema diario y punto de restauración creado.
- Tor Browser oficial funcionando en Debian; laboratorio de medición Tor con
  y sin VPN (puertos, captura y escaneo) como base del sensor .onion.
- Lógica del sensor .onion definida: XentinelX detecta, CypherX decide.

## 2026-12-11

- **Trinity con scripts reales:** XentinelX (CPU, RAM, intrusiones), CypherX
  (estado/análisis de solo lectura y acciones root con confirmación +
  pkexec) y PrimeNodeX (análisis completo del equipo), todos en terminal
  embebida.
- **Herramientas completas:** terminal fija, una salida limpia a la vez,
  cancelación segura del proceso y tarjetas para cada utilidad.
- **Génesis:** botones por IA, tarjeta de la IA en guardia con Ejecutar y
  Preguntar, dock siempre disponible.
- **Asistente Fase 2:** respuestas en la nube para PrimeNodeX y XentinelX
  (con redacción previa de secretos), CypherX local, análisis de ingeniería
  social de XentinelX y chats independientes por IA.
- Convención de nombres `scs_*` y regla de mensajes emergentes solo desde la
  interfaz Python.

## 2026-12-06

- **Asistente Fase 1:** tarjetas no invasivas por evento (CPU, RAM, error de
  script, riesgo) probadas en vivo.
- Extras integrado y efecto glitch en login y Génesis, cerrado tal cual.
- Endurecimiento de Debian en red compartida: servicios innecesarios
  detenidos y cortafuegos activo.

## 2026-12-04 / 05

- Esqueleto completo en una sola ventana: login, carga Cerberus, Génesis con
  turnos de guardia y pantallas de módulo con terminal embebida.
- Definiciones base: TrinityOX y sus roles, asistente no-chatbot, regla de
  riesgo de CypherX y filosofía de laboratorio solo para administrador.

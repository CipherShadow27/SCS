# Changelog

Cambios validados en Debian real, del más reciente al más antiguo. Cada
entrada corresponde a trabajo probado por el usuario, no a planes.

<!-- roles-bd-2026-12-20 -->
## 2026-12-20 — BD de roles: FIXER / RUNNER / VIGÍA / GHOST

- **Roles en SQLite local** (`db/scs.db`, permisos 600, fuera de git):
  por dentro `admin`/`operator`/`viewer`/`lab_admin`, en pantalla
  **FIXER / RUNNER / VIGÍA / GHOST**, componibles y con permisos por
  acción (`tiene_permiso`), no por nombre de rol.
- **Migración sin perder el login:** fuentes legacy (`db/bigshadow.db`,
  `data/users.json`) importadas; primer usuario FIXER, resto RUNNER;
  rehash transparente a scrypt al primer acceso; `users.json` queda
  como `.migrado`. `SCS_USUARIO_ADMIN` deja de usarse.
- **Matriz:** VIGÍA chatea (solo `/ayuda`) y no ejecuta; root CPX solo
  FIXER; GHOST ejecuta laboratorio sin root ni usuarios; prompts y
  temperaturas solo FIXER; botón sin permiso visible y deshabilitado
  («Requiere FIXER/GHOST/RUNNER»).
- **Tarjeta Manada / Usuarios** en KERNEL > NÚCLEO, código de
  recuperación de un solo uso, último FIXER protegido, auditoría
  categoría `roles` y usuarios de prueba opcionales
  (primex/xentix/cypherx) con temporales de un solo uso y cambio
  forzado, nunca en el repositorio.

<!-- beta-interfaz-completa-2026-12-20 -->
## 2026-12-20 — Beta: interfaz completa [VALIDADO]

- **SCS pasa de alfa a beta (0.1.0-beta).** Login, Cerberus, Génesis,
  módulos Trinity, KERNEL (NÚCLEO / RED_NEURAL / UTIL_DECK / HARDWARE /
  DOSSIER), tarjeta y chat de la IA en guardia y Salir con confirmación
  quedan como interfaz completa y validada en máquina real.
- **Scripts existentes unificados:** nomenclatura `scs_<accion>` y
  `scs_<ia>_<accion>` en minúsculas e inglés, rutas por tipo y codenames
  internos documentados.
- **Siguiente paso:** base de datos de roles (FIXER / RUNNER / VIGÍA /
  GHOST en pantalla, nombres tradicionales por dentro), antes de agregar
  scripts nuevos.

<!-- cierre-docs-2026-12-20 -->
## 2026-12-20 — KERNEL y cierre alfa [VALIDADO]

- **Extras pasa a llamarse KERNEL** en la interfaz, con pestañas
  **NÚCLEO / RED_NEURAL / UTIL_DECK / HARDWARE / DOSSIER**, cada una con
  descripción corta de producto y sin comentarios de desarrollo visibles.
  Solo cambia la etiqueta visible; los módulos internos conservan su nombre.
- **Administrador alfa = usuario que inicia sesión.** Sin sesión no hay
  máximos permisos. Una variable de entorno opcional puede restringir la
  administración a un nombre; la base de datos de roles de la beta cambiará
  solo el punto de decisión de sesión.
- **NÚCLEO:** sesión visible solo ahí (nunca en Génesis, por privacidad si
  alguien ve la pantalla), sonido persistente, idioma y formato regional
  honestos en alfa, arranque y sesión, actualizaciones con comprobación
  manual (nunca automática) y limpieza de caché y procesos hijos propios.
- **RED_NEURAL:** estado nube/local, rol y límites explícitos por IA,
  temperaturas desde la misma fuente que el chat (corregida la
  inconsistencia tarjeta/slider de CypherX) y **prompts modulares
  versionados** (base, reglas, contexto) con editor interno solo para
  administración: guardar sube versión y actualiza el manifiesto, cancelar
  no toca nada, sin rutas locales visibles y sin salir de SCS.
- **UTIL_DECK:** utilidades y Laboratorio solo con máximos permisos, con la
  terminal fija y cancelación ya validadas.
- **HARDWARE:** telemetría de salud de módulos, equipo y red sin repetir el
  dock, datos sensibles enmascarados con revelado temporal de 10 segundos y
  **registro de eventos estructurado** por categoría: accesos, errores,
  scripts (con quién los activó), seguridad y sistema, con filtro por
  categoría y nivel. Los registros históricos quedan solo de lectura.
- **DOSSIER:** propósito, identidad y versión, créditos, contacto oficial,
  política de privacidad, términos, licencia, transparencia de datos y uso
  responsable en tarjetas, con **visor interno de solo lectura** dentro de
  SCS, sin rutas visibles. Solo la web oficial abre el navegador.
- **Ticker inferior sin IP pública** en ninguna pantalla y sin consulta
  externa para obtenerla.
- **Salir con confirmación** dentro de la misma ventana: nombra el proceso
  activo si lo hay, cancelar no toca nada y confirmar limpia solo procesos
  hijos propios de SCS, registra la salida y recién entonces cierra.
- **Alfa cerrado y validado por el operador** el 2026-12-20: KERNEL
  integrado y respondiendo como debe. Siguiente paso del roadmap: Fase 1,
  salud de la manada y SMART (ver `roadmap.md`).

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

## 2026-12-20 — Salud de la manada PNX

Chequeos PNX sin root, PLANWEAVER, tarjeta Génesis solo atención y SMART completo FIXER con pkexec.

## 2026-12-20 PNX unificado PNX-UNIFICADO-V1 [VALIDADO diseno]
- Registro unico/autoprueba, bus evidencia redactada con vigencia, plan_builder puro consolida PNX+XNX+CPX sin re-ejecutar, guided audit checklist, 3 acciones PNX, SMART una elevacion, sin catalogo duplicado.

## 2026-12-20 — PNX plan visible <!-- PNX-PLAN-VISIBLE-V1 -->

Plan guiado con scroll y pasos especificos en panel, sin terminal ni indice falso; SMART desde su paso; tarjeta PNX abre el plan sin re-ejecutar.

## 2026-12-20 — PNX layout y persistencia <!-- PNX-LAYOUT-PERSISTENCIA-V1 -->

Terminal arriba, plan guiado zona grande, chat amplio multilinea con expediente IA+plan+paso+usuario local redactado 600 fuera de git, reanudar tras reinicio, automatizar solo acciones registradas seguras.

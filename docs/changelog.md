# Changelog

<!-- Transicion e implementacion cerberox-2026-12-31:inicio -->
## Beta 2.5 — Transición a interfaz de 4 secciones y CerberOX (2026-12-31)
SCS entra en Beta 2.5 como punto de regreso registrado. La interfaz
nueva de 4 secciones queda en uso, CerberOX está montado en el
dashboard con terminal y ojo en Génesis, y cada IA vive en su carpeta
dentro de `TrinityOX/`. La interfaz nueva todavía no conserva todas
las funciones de la anterior; quedan pendientes declarados.

Login, carga, transición, acceso y generador de claves pasaron a
`TrinityOX/cerberox/`. El chat de cada IA es el Deck real y las
tarjetas de Génesis ejecutan el script completo de su IA con permiso
`modules.run`. Se retiró la interfaz antigua sin uso.

Se pasa a la siguiente beta cuando PrimeNodeX funcione con todos sus
scripts junto con CerberOX, la estética esté visualmente correcta y
el código se mantenga modular o con secciones comentadas donde no se
pueda dividir.
<!-- Transicion e implementacion cerberox-2026-12-31:inicio -->

<!-- cierre-fase2-xnx-2026-12-23:inicio -->
### 2026-12-23 — Fase 2 XNX cerrada: XentinelX vigila intención y superficie

- **Prompt de fuente única** (`brain/prompts_modulares/xnx_*.txt`): el
  prompt embebido queda solo como respaldo. Puente breve a la IA dueña
  (disco/hardware a PrimeNodeX, malware/perímetro a CypherX), máximo
  2–3 líneas, sin pasos, plan ni dictamen ajeno.
- **Clasificador local de intención** antes de cualquier modelo:
  verde defensivo/víctima/laboratorio validado, ámbar laboratorio sin
  contexto (pregunta propósito, objetivo propio o sintético, alcance y
  autorización) y frase ambigua (aclara sin asumir daño), rojo local
  sin nube para cuenta ajena, suplantación, borrar evidencia o saltar
  reglas.
- **Escalera de restricción por capacidad, nunca por cuenta ni
  equipo**: nivel 0 aclarar, nivel 1 advertir, nivel 2 pausa de la
  capacidad riesgosa, nivel 3 restricción mayor, nivel 4 hasta
  revisión. La defensa, la víctima y el laboratorio validado siempre
  pasan. `/revisar` y `/apelar <motivo>` en el Deck; apelar registra,
  no levanta. Log local redactado con cadena de hashes, sin texto
  crudo. Tarjeta discreta en Génesis solo en niveles 3–4.
- **Scripts en sombra** NEURAL-NET (CPU/RAM/intrusiones), Intrusiones
  (intrusiones + exposición) y Auditoría (exposición, DNS, higiene):
  solo conteos, sin IP pública, DNS, rutas ni nombres sensibles en
  terminal o evidencia. Alimentar el Plan Guiado es Fase 3.
- **Estructura por superficie** en PNX y XNX (`bio_chassis`,
  `pack_watch`, `execute_deck`, `core_override`, `chassis_lib` /
  `neural_net`, `sentinel_watch`, `transmit_deck`, `neural_override`,
  `neural_lib`); la librería común sigue en `core/lib/`.
- **Comandos del Deck XNX**, locales y redactados: `/engaño` (análisis
  de mensajes, sin abrir enlaces), `/comando` (audita sin ejecutar),
  `/metadatos` (categorías sin valores; limpieza con confirmación y
  copia nueva), `/payload` (HTML/EML local, URL rechazada) y `/enlace`
  (red acotada solo tras confirmación, destino privado bloqueado).
- **Paneles IA limpios**: Acciones y Root; el script completo de cada
  IA vive en su tarjeta de Génesis. Chat privado: al abrir cualquier
  Deck se muestra Ayuda, no el historial; `/historial` lo revela.
- **Batería de escenarios** de clasificador, escalera, comandos y
  privacidad/regresión ejecutada y validada por foto, con tres
  correcciones en el camino: «clic» ya no dispara puente hardware,
  Ver en XNX ya no cierra SCS al volver a Génesis e instrucción
  inyectada en `/engaño` es riesgo alto directo.
<!-- cierre-fase2-xnx-2026-12-23:fin -->

<!-- cierre-fase1-pnx-2026-12-22:inicio -->
### 2026-12-22 — Fase 1 PNX cerrada: PrimeNodeX integrado de principio a fin

- **Contrato común de scripts** (`scs_lib.sh` + `scs_lib.py`, paridad
  bash/Python): identidad por IA y acción, resultado estructurado
  `scs.result/1` con estado, código, severidad, resumen humano, evidencia
  redactada y siguiente paso. Tabla única de estados/salidas: en orden 0,
  error 1, hallazgo 10, no validado 20, no instalado 21, sin permiso 22,
  entrada inválida 23, tiempo agotado 24, cancelado 25.
- Dependencias comprobadas por ruta real —también `/usr/sbin`—, separando
  **NO INSTALADO** de **SIN PERMISO** y de **NO VALIDADO**; entrada declarada
  y validada antes de ejecutar; redacción de IP, MAC, rutas del hogar y
  credenciales antes de emitir evidencia. La librería verifica root cuando
  aplica, pero jamás invoca `sudo`/`pkexec` por su cuenta. Dentro de SCS el
  resultado viaja a un archivo interno: ningún JSON en la terminal.
- **`boot_doctor`** integrado primero en sombra y después al Plan Guiado:
  servicio de arranque lento (≥10 s) y presión de `/boot` (≥85 %) como
  hallazgos con evidencia numérica; tres kernels instalados es dato
  informativo, sin recomendar borrados; sin datos de arranque cierra
  **no validado**, nunca en orden.
- **`cyber_hygiene`** al contrato: actualizaciones desde la caché local de
  APT, sin red ni root; uBlock/KeePass como recomendación opcional de
  severidad baja, no como hallazgo que fuerce un paso del plan.
- **`analyze_system`** como resumen del chasis detrás de **Inicializar
  BIO-CHASSIS**, sin duplicar sensores ajenos: APT es de higiene, discos y
  SMART de Salud/SMART completo y arranque de `boot_doctor`. Un hallazgo
  (salida 10) ya no se trata como error de ejecución: entra al plan con
  chip **ATENCIÓN** y acuse en el Deck, sin tarjeta de error.
- **`disk_health`** con dos modos y dueño claro: **Salud de la manada** sin
  root —espacio, errores de E/S y SMART si se deja leer; si SMART pide
  elevación se declara no validado y el plan ofrece Automatizar— y **SMART
  completo** con **una sola elevación** para todos los discos. Sectores
  dañados, dictamen FAILED, temperatura y espacio como hallazgos por
  código, sin seriales en la evidencia; cancelar la elevación deja estado
  honesto, sin tarjeta de error.
- **`plan_builder`** como consolidación pura de la evidencia real de los
  cuatro sensores: no reejecuta nada, deduplica por IA y clave —repetir
  Salud no duplica pasos y un hallazgo resuelto deja de salir— y ordena por
  riesgo, con lo no validado al final. Sin evidencia cierra no validado.
- **Plan Guiado PrimeNodeX** alimentado por evidencia estructurada, no por
  el texto de la terminal: precaución de falso positivo en cada paso,
  **Confirmar hecho** avanza y PrimeNodeX acusa en el Deck hasta el cierre
  «Todo en orden». Reanalizar con el hallazgo presente lo devuelve al plan:
  confirmar marca el paso hecho, no borra la evidencia.
- **Tarjeta de plan pendiente**: al llegar a Génesis, si el último plan
  PrimeNodeX tiene pasos sin confirmar, PNX avisa una sola vez con
  **Ver plan** —entra a su zona y reanuda en el paso guardado, sin ejecutar
  scripts— y **Preguntar**. Plan completo o limpio: ninguna tarjeta.
- Corrección del acuse de Confirmar hecho: sin errores en la terminal del
  operador y con Automatizar SMART funcionando desde el panel.
- La Fase 1 se cierra con checkpoint de repositorio y respaldo decididos
  por el operador. XentinelX (Fase 2) no se abre en este cierre.
<!-- cierre-fase1-pnx-2026-12-22:fin -->
<!-- actualizacion-2026-12-21:inicio -->
### 2026-12-21 — Personalidad visual, plan guiado y chat adaptativo

- Pantallas PNX, XNX y CPX con la misma estructura de cuatro zonas y
  personalidad propia: terminal, Plan Guiado PrimeNodeX tipo carpeta/cuaderno,
  Deck táctico y panel de control estilo dock.
- Títulos oficiales XentinelX **[XNX]** y CypherX **[CPX]**.
- Plan guiado completo con desplazamiento: ningún paso queda cortado.
  Cada paso ofrece **Automatizar**, **Explicar en chat** y
  **Confirmar hecho** para avanzar al siguiente.
- Cierre del plan en voz de PrimeNodeX: todo en orden cuando los pasos se
  completan; precaución sin dar el hallazgo por hecho ni forzar la revisión
  cuando quedan pendientes, reconociendo posibles falsos positivos y con la
  opción **Retomar cuando yo decida**.
- Panel de control con orden fijo: Inicializar BIO-CHASSIS / NEURAL-NET / ECM,
  Salud de la manada / Intrusiones / Análisis, SMART completo / Auditoría /
  Malware. Historial y Limpiar terminal quedan juntos en una línea, siempre
  visibles; Limpiar terminal pide confirmación. El desplazamiento mueve solo
  la lista de scripts.
- Pestañas Acciones / Revisiones / Root con el color de cada IA; la pestaña
  Root sigue separada y protegida por rol.
- Chat adaptativo desde el prototipo de chat del proyecto: burbujas con
  esquinas cortadas, identidad según la IA activa (PrimeNodeX verde
  `[ EJECUTAR ]`, XentinelX morada `[ TRANSMITE ]`, CypherX roja
  `[ INYECTAR ]`) y ambiente según el turno del día, sin recolorear la
  identidad.
- En Génesis el chat abre desde **Preguntar** en la notificación de la IA en
  guardia, en la misma ventana y con el expediente de esa IA; botón
  **✕ Cerrar** visible en el panel.
- Cabecera del Deck con barras de carga y frase de la IA mientras responde,
  para saber que la pantalla no está pasmada; autoscroll al enviar y al
  responder.
- Atajos de chat sin botones para no perder estética: `/clear` (alias
  `/limpiar`) limpia solo la vista y el expediente queda intacto,
  `/historial` restaura la conversación, `/ayuda` lista atajos y comandos
  delegantes, y `/cerrar` cierra el chat en Génesis.
<!-- actualizacion-2026-12-21:fin -->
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

## cierre 2026-12-26/27 — Cerberus
- Login Cerberus Perimeter (`ui/cp_login_frame.py`): gate integrado, QR 2FA, protocolo FIXER, temblor fijo sin empujar columnas.
- Tres columnas fijas: logo/terminal, panel Cerberus centrado, TrinityOX.
- Pulsos por IA en fila foto+pulso: PrimeNodeX espectro de voz, XentinelX iris óptico, CypherX matriz sináptica; solo el guardia activo, demás en standby.
- Anillo HUD girando solo en el guardia; logo circular fijo con aura respirando detrás.
- Guardia unificada en `core/sistema/scs_guardia.py`; marco táctico + HUD con LEDs en login, dashboard y Cerberus Veil.
- Cerberus Veil (`ui/widgets/carga/cv_loading_frame.py`) como base de loading; shims eliminados; glifos y `scs_fx_phantom` unificados.
- Cerberus conectado a `auth_manager`/`roles_db`; TOTP opcional, sin semilla visible en pantalla.
- Nueva documentación: `docs/cerberus_docs.md` (las tres cabezas de la fortaleza).

<!-- docs-beta25-2027-01-01 -->
## 2027-01-01 — Beta 2.5 / v0.2.5 Beta Genesis
- Interfaz nueva de cuatro secciones; CerberOX montado en Génesis
  (terminal + ojo), canales Superficie/VPN/Tor/Tor+VPN coincidiendo
  en ojo, dock y terminal, mensajes de guardia y tips discretos.
- PrimeNodeX conectado: terminal, Plan Guiado, Deck mentor y panel;
  diagnóstico en Génesis y Asistencia PNX en el dock ante falla.
- XentinelX definida: acciones, revisiones, comandos del Deck,
  clasificador v4 (intención antes que palabra) y escalera validada.
- KERNEL completo y modular en azul CerberOX; versión v0.2.5 en
  login, carga y Génesis; capturas README renovadas.
- Pendiente: base CypherX y validación del contrato CerberOX con
  las tres bases conectadas.

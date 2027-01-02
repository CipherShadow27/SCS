# Roadmap — Beta SCS_App

<!-- Transicion e implementacion cerberox-2026-12-31:inicio -->
## Beta 2.5 (en curso)

- [ ] PNX con todos sus scripts funcionando junto con CerberOX.
- [ ] Terminal, Plan Guiado y botones de XNX/CPX conectados.
- [ ] KERNEL: funciones, usuarios y permisos en Centro de Control.
- [ ] Modo en línea (alertas CerberOX) y modo local (tarjetas/registro).
- [ ] Arbitraje CerberOX con apelación y decisión humana.
- [ ] Modo autónomo sin CerberOX: sigue protegiendo, sin veredictos
      de cerrar o no puertos hasta reintegrarlo.
- [ ] Estética visualmente correcta pantalla por pantalla.
- [ ] Modularidad: dividir donde se permita; comentarios de sección
      donde no, para optimización futura.
<!-- Transicion e implementacion cerberox-2026-12-31:inicio -->

<!-- cierre-fase2-xnx-2026-12-23:inicio -->
### Actualización 2026-12-23 — Fase 2 XNX cerrada

- [x] **Fase 2 — XNX**: XentinelX vigila intención y superficie sin
  depender de PNX/CPX.
  - [x] Contratos XNX: restricción solo por capacidad, defensa nunca
    bloqueada, apelación y log redactado.
  - [x] Prompt de fuente única y puente breve a la IA dueña.
  - [x] Clasificador local verde/ámbar/rojo antes de cualquier modelo.
  - [x] Escalera niveles 0–4 con `/revisar`, `/apelar` y tarjeta
    Génesis niveles 3–4.
  - [x] NEURAL-NET, Intrusiones y Auditoría en sombra, solo conteos.
  - [x] Estructura por superficie en XNX y PNX.
  - [x] `/engaño`, `/comando`, `/metadatos`, `/payload`, `/enlace`
    locales y redactados; chat privado con Ayuda al abrir.
  - [x] Batería de escenarios completa validada por foto.
  - [x] Checkpoint de repositorio + respaldo (tar) del cierre de
    Fase 2, a decisión del operador.
- [ ] **Fase 3 — PNX+XNX**: evidencia XNX alimenta resumen y Plan
  Guiado de PrimeNodeX; delegación real entre ambas.
- [ ] Fases siguientes en el orden definido: CPX, XNX+CPX, Trinity
  completa (cierre Beta) y SCS Final con instalador probado en un
  equipo que no sea producción.
<!-- cierre-fase2-xnx-2026-12-23:fin -->

<!-- cierre-fase1-pnx-2026-12-22:inicio -->
### Actualización 2026-12-22 — Fase 1 PNX cerrada

- [x] **Fase 1 — PNX**: PrimeNodeX detecta, explica, planifica y acompaña
  solo con evidencia propia, sin depender de XNX/CPX.
  - [x] Contrato común de scripts bash + Python (`scs.result/1`, estados
    honestos, dependencias por ruta real, evidencia redactada).
  - [x] `boot_doctor` en sombra y conectado al Plan Guiado.
  - [x] `cyber_hygiene` al contrato, sin duplicar APT en otros sensores.
  - [x] `analyze_system` como resumen del chasis (Inicializar BIO-CHASSIS),
    sin duplicar discos, SMART ni arranque.
  - [x] `disk_health`: Salud de la manada sin root y SMART completo con una
    sola elevación.
  - [x] `plan_builder` consolidando evidencia real, sin reejecutar ni
    duplicar pasos.
  - [x] Tarjeta de plan pendiente en Génesis (Ver plan / Preguntar) y
    silencio cuando todo está en orden.
  - [x] Checkpoint de repositorio + respaldo (tar) del cierre de Fase 1,
    a decisión del operador.
- [x] **Fase 2 — XNX**: sin abrir todavía. Empezará con contratos de
  XentinelX y un script por vez en su zona, cuando el operador lo decida.
- [ ] Fases siguientes en el orden definido: PNX+XNX, CPX, XNX+CPX,
  Trinity completa (cierre Beta) y SCS Final con instalador probado en un
  equipo distinto al de producción.
<!-- cierre-fase1-pnx-2026-12-22:fin -->
<!-- actualizacion-2026-12-21:inicio -->
### Actualización 2026-12-21

- [x] Esquema visual de las pantallas IA en cuatro zonas, validado en
  PrimeNodeX, XentinelX y CypherX.
- [x] Personalidad visual por IA: Plan Guiado PrimeNodeX, Deck táctico y
  panel de control con orden fijo de acciones.
- [x] Plan guiado completo con Automatizar / Explicar en chat /
  Confirmar hecho y cierre de precaución sin forzar, ante posibles falsos
  positivos.
- [x] Chat adaptativo con identidad por pantalla activa e IA en guardia en
  Génesis, barras de carga en cabecera y atajos `/clear`, `/historial`,
  `/ayuda`, `/cerrar`.
- [x] Validar e integrar scripts uno por uno en la zona de su IA, con su
  entrada declarada y validación antes del siguiente.
<!-- actualizacion-2026-12-21:fin -->
**BigShadow Labs · TrinityOX**
Documento de alcance cerrado el 2026-12-18, tras lluvia de ideas y análisis
de viabilidad. Sustituye a la lluvia como referencia de trabajo: lo que está
aquí entra a la beta, en este orden; lo que no está, espera. Sin fechas
compromiso: el orden es por dependencias y validación en máquina real, no
por calendario.

Criterio rector, tomado de la web pública de BigShadow Labs: misión de
escudo para quienes el sistema ha olvidado, con discreción absoluta y
lealtad a la justicia; visión de la privacidad como derecho inalienable;
valores de lealtad, precisión y evolución. TrinityOX funciona como
organismo sincronizado, no como colección de bots: XentinelX ve y lee
intenciones, PrimeNodeX calcula, reconstruye y enseña, CypherX contiene y
ejecuta solo lo autorizado, reportando con evidencia.

Reglas fijas de la beta: una sola ventana; ligero siempre para equipos
modestos; laboratorio solo para administración; ningún dato personal sale
a terceros sin autorización explícita del operador; CypherX no borra a
ciegas; secretos solo en `.env` local, nunca en repositorio ni en pantalla;
información visible informativa, no reveladora.

---

## 1. Estado actual

La interfaz está completa y validada por el propio operador; SCS entra en fase beta. Núcleo validado en
Debian real: login, Cerberus, Génesis, módulos Trinity con terminal
embebida, Herramientas completa, asistente con chat en ventana (nube para
PrimeNodeX y XentinelX, local para CypherX), panel de red en vivo y sensor
`.onion`.

Cerrado y validado el 2026-12-18, ya no es pendiente:

- **Sonidos por evento** con interruptor en Extras: login correcto y
  erróneo, alerta CypherX, VPN, Tor, fin de tarea y salir. Sutiles,
  significativos, nunca por cada clic.
- **Prompts detallados anti-bot** conforme al lore y a la web, con guardia
  local de intención: XentinelX lee también la intención del propio
  operador y corta en personaje cualquier petición indebida, redirigiendo
  a defensa o a laboratorio autorizado. Las tres personalidades validadas
  por el operador en pantalla.
- **Sensor `.onion` conectado a la tarjeta de CypherX**: XentinelX detecta
  con chequeo ligero periódico, CypherX dictamina por nivel de riesgo.
  Silencio validado con Tor y VPN en todas las combinaciones, incluido
  buscador `.onion` con y sin VPN. Esta fase solo avisa; ninguna acción
  automática.

---

<!-- cierre-docs-2026-12-20 -->
### Actualización 2026-12-20 — Alfa cerrado: KERNEL [VALIDADO]

La pantalla Extras se cerró en alfa antes de abrir scripts beta, porque el
alfa es armar el esqueleto funcional de SCS. Resultado validado por el
operador: **KERNEL** con NÚCLEO, RED_NEURAL, UTIL_DECK, HARDWARE y DOSSIER;
administración alfa desde el inicio de sesión; prompts modulares
versionados con editor interno; visor interno de documentos en DOSSIER;
registro estructurado por categoría; ticker sin IP pública; y Salir con
confirmación y limpieza de procesos hijos propios.

Esto **adelanta parte de la Fase 3** (pantalla de configuración por rol) en
su forma alfa monousuario. La Fase 3 se cierra de verdad cuando la Fase 2
traiga la base de datos de roles: ahí el punto de decisión de sesión pasa
de «quien inicia sesión» a rol real, sin rehacer KERNEL.

**Siguiente paso inmediato: Fase 1, salud de la manada y SMART.**
Decisiones aún abiertas antes de código: umbrales de aviso, tarjeta solo
cuando hay atención o resumen siempre, y modo de lectura SMART (salud sin
privilegios al entrar más detalle con confirmación, u otro). Diseño antes
que código, como siempre.

<!-- beta-interfaz-completa-2026-12-20 -->
### Actualización 2026-12-20 — Beta: interfaz completa [VALIDADO]

La interfaz quedó completa y validada (KERNEL, registro estructurado,
visores internos, tarjeta/chat elevados, nomenclatura de scripts
unificada y correcciones de diseño en git). SCS se nombra **beta
0.1.0-beta** en pantalla y documentos vigentes; la etiqueta de la Fase 8
sigue siendo el cierre presentable, no se crea tag en este paso.

Orden inmediato revisado por el operador: **base de datos de roles
(Fase 2) antes de agregar scripts nuevos**, para que cada script nazca
con permisos por rol. Salud de la manada y SMART (Fase 1) y las ideas de
scripts registradas continúan después de roles.

## 2. Alcance de la beta, por fases

Cada fase se cierra solo cuando su criterio de aceptación se cumple en la
máquina del operador. Una fase no se da por hecha por compilar: se da por
hecha por validarse.

### Fase 1 — Salud de la manada y SMART (PrimeNodeX)

Primer script nuevo, por decisión del operador. Resumen al entrar a
Génesis: discos, actualizaciones, servicios fallidos y red, con plan
numerado de PrimeNodeX, en hilo y sin bloquear la ventana. Incluye lectura
SMART de discos (solo lectura, sin pruebas largas automáticas) con aviso
si un disco empeora por sectores reasignados o pendientes. De paso se
revisan los servicios fallidos conocidos.

**Aceptación:** al entrar, el resumen aparece sin congelar Génesis; si todo
está bien, no hay tarjeta de alarma; un servicio fallido real se reporta
con plan; SMART lee los discos que lo soportan y declara NO VALIDADO en
los que no, sin inventar salud.

### Fase 2 — Base de datos con roles y Laboratorio admin

> Implementada 2026-12-20: FIXER/RUNNER/VIGÍA/GHOST, permisos por
> acción, migración sin perder el login y tarjeta Manada / Usuarios.
> Pendiente solo la validación por rol en máquina real.

Pieza grande de la beta y dependencia de la Fase 3. Entra en versión
mínima y sustituye a los condicionales, no se suma encima de todo: base
local, roles administrador y usuario, contraseñas con hash fuerte, ningún
secreto en repositorio y migración sin romper el login actual.
Laboratorio: ejecución solo para administración; otros roles, vista
informativa de qué hace cada herramienta, nunca ejecución.

**Aceptación:** un usuario sin máximos permisos no puede ejecutar
laboratorio ni ver prompts, y sí puede usar el resto de SCS; el
administrador entra y opera como hoy; el login anterior sigue funcionando
tras la migración; ningún hash ni secreto aparece en el repositorio.

### Fase 3 — Extras rediseñado por rol

Depende de la Fase 2. Génesis queda como está.

- **General:** fuera selectores de tema e idioma (post-beta, no se promete
  lo que no existe). Usuario logueado visible: línea en el dock con usuario
  y rol, y constancia en General. Botón de bandeja visible como referencia:
  al pulsarlo, tarjeta de la IA en guardia indicando que estamos en fase
  beta y que la opción se habilitará próximamente. Cerrar sigue siendo
  cerrar normal.
- **Acerca de:** pestaña propia con quiénes somos resumido desde la web,
  misión y valores, información de contacto y botón «¿Quieres conocer
  más?» hacia bigshadowlabs.pages.dev.
- **IA:** prompts visibles y editables solo con máximos permisos; para los
  demás, cara pública de cada IA. Temperaturas en solo lectura para roles
  normales y editables para administración: no se oculta información, se
  protege la modificación. Fuente única de prompts: se unifica lo que
  Extras muestra y lo que el chat usa.
- **Herramientas:** modo experto solo con máximos permisos, con
  Laboratorio dentro y terminal dedicada de laboratorio coherente con la
  terminal de Herramientas.
- **Sistema:** logs actualizándose en vivo y estado en tiempo real de la
  IA en nube y de la IA local. IP pública enmascarada por defecto, visible
  solo para administración bajo demanda.

**Aceptación:** con rol normal no se ven prompts, ni Laboratorio
ejecutable, ni IP pública, y las temperaturas no se pueden modificar; con
administración, todo lo anterior sí. El botón de bandeja muestra su
tarjeta y no deja procesos colgados.

### Fase 4 — Bitácora CypherX con evidencia

Vista legible de qué detectó la manada, qué nivel de riesgo se dictaminó,
qué se hizo y por qué, filtrable por IA, sobre el registro ya existente.
La tarjeta de riesgo incorpora una línea de evidencia concreta y botón
Preguntar; nunca acción silenciosa sin rastro.

**Aceptación:** un evento simulado del sensor `.onion` aparece en bitácora
con nivel, evidencia y decisión; la tarjeta muestra esa evidencia sin
filtrar datos sensibles en pantalla.

### Fase 5 — Comandos de chat y Ayuda por IA

El chat se vuelve puerta de entrada, estilo bot. Anti-engaño como comando
`/engaño <mensaje>` en XentinelX: pega el mensaje o enlace sospechoso y
ella explica el truco con nivel de riesgo e indicadores. Botón Ayuda en
cada IA listando sus comandos. Las acciones de defensa con privilegios
siguen fuera del chat, por su vía con confirmación en ventana.

**Aceptación:** `/engaño` con un mensaje de fraude típico devuelve riesgo,
indicadores y qué no hacer, en personaje; Ayuda lista solo los comandos de
esa IA; ningún comando de chat ejecuta acciones del sistema.

### Fase 6 — Scripts por tiempos

Nada corriendo todo el momento. Programados, con pausa inteligente en su
versión simple, cancelar siempre disponible y aviso solo si hay hallazgo.

- **Lynis filtrado** (PrimeNodeX): auditoría periódica presentada como las
  pocas cosas que sí importan en esta máquina, con plan.
- **chkrootkit por tiempos** (XentinelX): resultado presentado como
  «revisar», no como veredicto, por sus falsas alarmas conocidas.
- **ClamAV programado en horario muerto** (PrimeNodeX programa, CypherX
  reporta hallazgo): alcance limitado, prioridad baja y cuarentena nunca
  automática sin confirmación. Condición previa obligatoria: resolver el
  servicio de actualización de firmas que viene fallando.

**Aceptación:** cada script corre en su ventana sin saturar el equipo,
se puede cancelar y solo genera tarjeta si hay hallazgo real; ClamAV no
se programa hasta que las firmas se actualicen sin error.

### Fase 7 — Cierre con personalidad

- **Informe de la manada:** resumen final de cada corrida programada.
- **Modo discreción:** sin sonidos ni tarjetas, solo registro; el riesgo
  alto de CypherX se registra igual y se muestra al salir del modo.
- **Respaldo de configuración sin secretos:** exportar ajustes con lista
  blanca de claves; jamás `.env`, llaves ni hashes.
- **Tarjetas de presencia:** solo con trabajo real detrás y con cooldown.

**Aceptación:** una corrida programada termina con informe legible; en
modo discreción no suena ni aparece nada y el registro queda completo; el
archivo de respaldo no contiene ningún secreto.

### Fase 8 — Beta presentable

- Capturas reales en el README, informativas y no reveladoras.
- Instalación limpia probada desde cero con sus requisitos.
- Etiqueta de versión **v0.1.0-beta**, con changelog y devlog al día.

**Aceptación:** una persona ajena puede clonar, instalar siguiendo el
README y llegar a Génesis sin ayuda del operador; las capturas no muestran
IP, rutas personales ni datos sensibles.

---

## 3. Fuera de alcance: post-beta

- Idioma inglés y tema claro.
- rkhunter, por solapar con chkrootkit.
- Bandeja de sistema funcional y persistencia en segundo plano. En beta,
  cerrar es cerrar; el botón de bandeja es referencia comunicada.
- Modo presentación como modo propio. En beta lo cubren IP enmascarada,
  prompts por rol y Laboratorio invisible para no administración.
- Datos del operador en la deep y Maltego: **no viable en beta**. Enviar
  datos personales a terceros contradice la visión de privacidad.

## 4. Riesgos y cómo se contienen

- **Hardware modesto.** Nada de demonios residentes nuevos ni escaneos
  completos en horario de trabajo; Suricata sigue descartado en esta
  máquina por exigir SSE 4.2.
- **Falsas alarmas.** Ningún aviso nuevo se activa sin periodo de
  observación en registro.
- **Un solo desarrollador.** Roles sustituyen condicionales; cada fase se
  cierra validada antes de abrir la siguiente. Nada de código a medias.
- **Romper lo validado.** Toda fase que toca login, ventana única, sonidos,
  prompts o sensor exige repetir las validaciones que hoy pasan.
- **Secretos.** Llaves solo en `.env` local; respaldo por lista blanca;
  prompts y Laboratorio tras máximos permisos; capturas revisadas.

## 5. Regla de cierre diario

Cada día de trabajo cierra igual: documentación corporativa actualizada,
changelog y devlog con lo que cambió y por qué, este roadmap ajustado si
una decisión se movió, y commit ordenado del operador.

---

*BigShadow Labs — Protegiendo la manada con garras digitales. El futuro no
se predice, se compila.*

## cierre 2026-12-26/27 — actualización
- [x] Login Cerberus Perimeter validado en tres guardias, guardia/marco unificados, docs de Cerberus
- [ ] Rediseño Cerberus Veil (loading), segmentación del dashboard, diseño de Génesis — ideas del operador primero
- [ ] Contratos PNX pulidos, Fase 3 PNX+XNX, Fase 4 CPX

<!-- docs-beta25-2027-01-01 -->
## Beta 2.5 — estado 2027-01-01
- [x] PrimeNodeX conectado en la interfaz nueva
- [x] XentinelX definida: scripts, Deck, clasificador y escalera
- [x] CerberOX montado: A1, canales y simulador de arbitraje
- [x] KERNEL modular completo
- [ ] CypherX a la par de PNX/XNX
- [ ] Validar contrato CerberOX con las tres bases: veredicto,
      contención primero, tarjeta compartida redactada y modo
      autónomo sin CerberOX
- [ ] Tarjetas discretas coherentes con la interfaz nueva

# Devlog

<!-- Transicion e implementacion cerberox-2026-12-31:inicio -->
## 2026-12-31 — Beta 2.5 y CerberOX integrado

Tras descubrir dos generaciones mezcladas (dos dashboard, dos login,
dos cargas) se migró la interfaz completa y se retiró la antigua sin
uso. CerberOX quedó montado en Génesis con terminal y ojo, notificando
por canal visual sin comunicación directa con el usuario.

Beta 2.5 se registra como punto estable de regreso aunque conserve
fallos conocidos y pendientes: conectar scripts de las IA (PNX
primero), KERNEL, modos en línea/local, arbitraje y ordenar la raíz.
<!-- Transicion e implementacion cerberox-2026-12-31:inicio -->

<!-- cierre-fase2-xnx-2026-12-23:inicio -->
### 2026-12-23 — Fase 2: XentinelX aprende a leer intención sin dejar de proteger

La Fase 2 empezó por contratos, no por código: qué puede pausar
XentinelX, qué nunca puede bloquear y cómo se apela. La regla que
sostiene todo es simple y se repite en cada pieza: se pausa solo la
acción riesgosa, nunca la cuenta, nunca el equipo y nunca la defensa.
Quien llega como víctima siempre encuentra ayuda, incluso con una
capacidad pausada.

Sobre ese contrato entraron, en orden: el prompt de fuente única, el
clasificador local que decide verde/ámbar/rojo sin llamar a ningún
modelo, la escalera con apelación y log redactado, la tarjeta discreta
de Génesis sobre la base estable de una sola tarjeta con cola, los
scripts NEURAL-NET, Intrusiones y Auditoría en sombra —uno por vez,
validados por foto— y la estructura de carpetas por superficie, que
después se aplicó también a PNX para que ambas IA queden a la par
antes de la Fase 3.

El Deck XNX ganó herramientas locales que no exponen al operador:
`/engaño`, `/comando`, `/metadatos`, `/payload` y `/enlace`, todas con
evidencia por categorías y el contenido crudo fuera del expediente.
Abrir cualquier Deck muestra Ayuda en vez del historial: privacidad
por defecto, expediente intacto.

El cierre fue una batería de escenarios, no una declaración: clasificador,
escalera, comandos y privacidad/regresión, escenario por escenario con
foto. La batería cazó tres fallos reales —un puente hardware disparado
por la palabra «clic», un cierre de SCS al volver de Ver en XNX a
Génesis y una inyección marcada como riesgo bajo— y los tres quedaron
corregidos y revalidados antes de cerrar la fase.

Queda fuera, a propósito: alimentar el Plan Guiado con evidencia XNX
es Fase 3 (PNX+XNX), la línea base USB sigue sin crearse hasta que el
operador lo decida y CPX no se adelanta.
<!-- cierre-fase2-xnx-2026-12-23:fin -->

<!-- cierre-fase1-pnx-2026-12-22:inicio -->
### 2026-12-22 — Fase 1: PrimeNodeX ya trabaja de principio a fin

La interfaz de PNX ya estaba cerrada y congelada en su checkpoint; hoy le
tocó a la lógica. El orden fue el acordado y no se saltó ningún paso:
primero el contrato, después un script por vez, cada uno validado antes
del siguiente.

El contrato común (`scs_lib.sh` + `scs_lib.py`) es la pieza que sostiene
todo lo demás. Cada script declara quién es, emite evidencia estructurada
`scs.result/1` y cierra con un estado honesto de una sola tabla: en orden,
hallazgo, no validado, no instalado, sin permiso o entrada inválida. La
interfaz ya no adivina leyendo la terminal: lee la evidencia. Las
dependencias se buscan por ruta real, así que una herramienta instalada en
`/usr/sbin` ya no se declara ausente, y la evidencia sale redactada.

Sobre ese contrato entraron, en orden: `boot_doctor` —primero en sombra,
comparando salida visible contra evidencia, y luego conectado al Plan
Guiado—; `cyber_hygiene`, con APT solo desde caché local y las
recomendaciones opcionales sin forzar pasos; `analyze_system` como resumen
del chasis detrás de Inicializar BIO-CHASSIS, sin repetir el trabajo de
los demás sensores; `disk_health`, con Salud de la manada sin root y SMART
completo pidiendo la contraseña una sola vez para todos los discos; y
`plan_builder`, que consolida la evidencia de los cuatro sin reejecutar
nada: repetir una revisión no duplica pasos y el plan sale ordenado por
riesgo.

El Plan Guiado se comporta como se diseñó: cada hallazgo llega con
precaución de falso positivo, Confirmar hecho avanza paso a paso con acuse
de PrimeNodeX en el Deck y el cierre reconoce que todo quedó en orden. Si
se vuelve a analizar y el hallazgo sigue ahí, regresa al plan, porque
confirmar no borra la evidencia. Y si el operador cierra SCS con pasos
pendientes, al volver PrimeNodeX avisa una sola vez en Génesis y Ver plan
lo deja justo en el paso que iba; si todo está limpio, silencio.

Con esto la Fase 1 queda cerrada y lista para su checkpoint de repositorio
y respaldo. La siguiente fase, XentinelX, empezará cuando se decida, con el
mismo método: contratos primero, un script por vez, foto y checkpoint.
<!-- cierre-fase1-pnx-2026-12-22:fin -->
<!-- actualizacion-2026-12-21:inicio -->
### 2026-12-21 — La interfaz toma identidad propia

Hoy SCS dejó de verse como tres pantallas repetidas. La estructura es la
misma en PrimeNodeX, XentinelX y CypherX —terminal, plan, Deck y panel—,
pero cada zona habla con la voz de su IA: el Plan Guiado PrimeNodeX se
presenta como carpeta/cuaderno con su toque de rebeldía, el Deck usa placa
táctica, telemetría, placeholders y botón de envío propios, y las acciones
se ordenan como panel de control.

El plan guiado ahora se lee completo con desplazamiento y se avanza paso a
paso con Confirmar hecho. Si quedan pendientes, PrimeNodeX no da el
hallazgo por hecho ni obliga a seguir: avisa con precaución, reconoce que
algunos análisis dan falsos positivos y deja retomar cuando el operador
decida.

El chat adaptativo nació de un prototipo propio en Python con animaciones y
cambio según la hora del día. Adaptado a SCS, la identidad la manda la
pantalla activa y en Génesis la IA en guardia; la hora solo aporta ambiente.
Las burbujas se muestran completas e inmediatas y la cabecera del Deck
anima las barras de carga mientras la IA responde. Los atajos `/clear`,
`/historial`, `/ayuda` y `/cerrar` evitan agregar botones y cuidan la
estética.

Siguiente paso: validar e integrar los scripts uno por uno, cada uno en la
zona de su IA, sobre esta estructura ya cerrada.
<!-- actualizacion-2026-12-21:fin -->
Diario de trabajo de BigShadow Labs: decisiones, validaciones y correcciones.
El changelog dice qué cambió; este diario dice por qué.
<!-- roles-bd-2026-12-20 -->
## 2026-12-20 — Roles: nombres tradicionales dentro, manada fuera

Decisiones validadas: FIXER / RUNNER / VIGÍA / GHOST en pantalla y
`admin`/`operator`/`viewer`/`lab_admin` en BD y código. VIGÍA sí
chatea (aprender preguntando es filosofía PrimeNodeX) pero no
ejecuta; root queda solo FIXER aunque GHOST tenga laboratorio;
código de recuperación local de un solo uso; tarjeta de usuarios en
NÚCLEO sin pantalla nueva. La nomenclatura de scripts se cerró
antes para que la BD naciera sobre un árbol limpio y cada script
nuevo nazca con permisos por rol.

<!-- beta-interfaz-completa-2026-12-20 -->
## 2026-12-20 — De alfa a beta: la interfaz está completa [VALIDADO]

Decisión del operador: con KERNEL integrado, registro estructurado real,
visores internos, tarjeta y chat sin encimar el banner y scripts
unificados en nomenclatura y estructura, la interfaz deja de ser alfa.
SCS se nombra **beta 0.1.0-beta** en login, carga Cerberus y DOSSIER; el
histórico alfa de este diario y del changelog no se reescribe.

El orden que sigue no cambia: primero la base de datos de roles, para que
cada script nuevo nazca con permisos por rol y no haya que tocarlo dos
veces. Las ideas de scripts quedan registradas en la lluvia hasta cerrar
roles.

<!-- cierre-docs-2026-12-20 -->
## 2026-12-20 — KERNEL: de pantalla de extras a núcleo del aplicativo [VALIDADO]

La pantalla antes llamada Extras funcionaba, pero se leía como notas de
desarrollo: comentarios de diseño visibles, prompt completo pegado en
pantalla, texto cortado y datos repetidos del dock. Decisión del operador:
pensarla para cualquier usuario que clone el repositorio, no solo para él,
y mantener la inmersión del aplicativo. De ahí **KERNEL** con NÚCLEO,
RED_NEURAL, UTIL_DECK, HARDWARE y DOSSIER, descripciones cortas de producto
y cero comentarios meta.

Decisiones cerradas este día:

- Usuario y rol **solo en NÚCLEO**: Génesis y el dock quedan limpios y no
  exponen quién inició sesión a quien vea la pantalla.
- En alfa, **quien inicia sesión es administración** de su instalación; sin
  sesión, nadie. Nada que configurar a mano. La beta con roles cambiará
  solo ese punto de decisión.
- Prompts **modulares y versionados** (base, reglas, contexto) editables en
  un editor interno solo para administración. Filosofía PrimeNodeX: leer y
  entender dentro de SCS, no copiar y pegar a ciegas fuera. Guardar sube
  versión; cancelar no toca nada.
- Documentos legales y de identidad en **DOSSIER**, con visor interno de
  solo lectura y sin rutas visibles. Privacidad y términos viven en
  `docs/` como fuente única.
- El registro de eventos dejó de leer archivos que nadie escribía: ahora hay
  un **único escritor estructurado** por categoría (accesos, errores,
  scripts con quién los activó, seguridad, sistema), con redacción de
  secretos y datos sensibles. Lo histórico queda de lectura.
- Fuera la **IP pública del ticker**: informativa, no reveladora.
- **Salir pide confirmación** y limpia solo procesos hijos propios: un clic
  por error ya no mata un análisis en curso.

Validación: fotos por pestaña del operador, visores internos de DOSSIER y
RED_NEURAL confirmados, registro con datos reales (acceso y script con
usuario) y confirmación de salida probada. Cierre del operador: alfa
cerrado, todo respondiendo como debe. Lo siguiente es la Fase 1 del
roadmap beta, salud de la manada y SMART, con sus decisiones aún abiertas
(umbrales, tarjeta solo con atención o siempre, modo de lectura SMART).

### 2026-12-18 — Prueba de modelo local (Ollama) [VALIDADO]

Se validó la ejecución de modelos de lenguaje locales en el equipo de
desarrollo de BigShadow Labs (Intel Core 2 Quad Q9400, 4.81 GiB de RAM,
Debian 13), con el objetivo de determinar si CypherX puede contar con un
analizador local bajo demanda sin depender de la nube.

**Diagnóstico inicial.** La instalación de Ollama en Debian estaba
incompleta: el servidor respondía y descargaba modelos, pero faltaba el
binario `llama-server`, que es el motor que ejecuta el modelo. La
configuración completa se había realizado antes en Kali. Se corrigió con
la reinstalación oficial completa de Ollama, conservando los modelos ya
descargados. Tras reiniciar el equipo se validó que el servicio arranca
solo, los modelos son visibles y el uso de swap parte de cero, sin
dependencias rotas.

**Prueba de humo.** El modelo `smollm2:135m` generó texto localmente,
confirmando que el motor funciona en esta CPU sin conexión a la nube.

**Mistral 7B.** `mistral:7b-instruct` (4.07 GiB en disco) no respondió
dentro del límite de 300 segundos en dos corridas, contra
aproximadamente 3.8 GiB de RAM disponible. Queda descartado en este
hardware: un modelo que no despierta en cinco minutos no sirve como
analizador bajo demanda.

**Qwen 1.5B.** `qwen2.5:1.5b` (0.92 GiB en disco) completó la prueba con
FIN OK en dos corridas: carga entre 4.4 y 14.4 segundos, generación entre
2.62 y 2.67 tokens por segundo, descarga del modelo verificada al
terminar (`keep_alive=0`) y sin crecimiento de swap durante la prueba.

**Decisión.** `qwen2.5:1.5b` queda como candidato a CypherX-Analyzer
local bajo demanda, limitado a análisis corto. Las reglas de CypherX
siguen siendo la autoridad: el modelo actúa como segunda opinión, nunca
decide solo. No será un modelo residente ni un chat fluido; despierta
cuando se le pide, opina en pocas líneas y se descarga. Su integración
corresponde a una fase posterior y no bloquea la beta.

Con esta prueba queda validado que BigShadow Labs puede ejecutar pruebas
locales reales en su hardware actual, sin enviar datos fuera del equipo.

## Changelog

### 2026-12-18

- Validada la ejecución local de modelos con Ollama: instalación
  completada y verificada tras reinicio; `mistral:7b-instruct` descartado
  por timeout (300 s) en el hardware actual; `qwen2.5:1.5b` aprobado como
  candidato a CypherX-Analyzer bajo demanda (carga 4.4–14.4 s,
  2.62–2.67 tok/s, descarga verificada, sin swap).

## 2026-12-18 — La Trinity deja de sonar a bot

- Los prompts cortos de adjetivos producían respuestas de bot. Se
  reescribieron detallados desde el lore del proyecto y la web pública:
  origen, voz, contradicción, relación entre hermanas, misión y valores,
  con ejemplos de tono. Validado en pantalla por el operador: ya son
  acordes a las personalidades diseñadas.
- Hallazgo de la validación: ante una petición indebida, el modelo en
  la nube respondía con la negativa genérica de bot, pisando la
  personalidad. Solución de arquitectura, no de prompt: guardia local de
  intención que detecta la petición antes de la nube y responde en
  personaje. El modelo en la nube no entrena con el uso; la personalidad
  mejora iterando prompt y reglas locales.
- Principio que queda fijado: la ingeniería social de XentinelX mira en
  las dos direcciones. Muchas veces es el propio usuario quien quiere
  cometer algo indebido y eso no lo ve ningún antivirus.
- Sensor `.onion` conectado a la tarjeta: XentinelX detecta, CypherX
  dictamina. Se validó primero el silencio (Tor y VPN en uso normal,
  incluido buscador `.onion`) y después la simulación de niveles. Esta
  fase solo avisa; la acción automática espera a que la tarjeta tenga
  credibilidad probada.
- Lluvia de ideas de la beta cerrada con análisis de viabilidad contra
  la máquina real. Decisiones del operador: roles y Laboratorio entran
  a la beta sustituyendo condicionales; anti-engaño como comando de
  chat `/engaño` con Ayuda por IA; ClamAV programado en horario muerto;
  cerrar normal con botón de bandeja como referencia comunicada en
  personaje; Extras rediseñado por rol tras revisar capturas reales;
  salud de la manada y SMART como primer script nuevo. Detalle y fases
  en `roadmap.md`.

## 2026-12-16 — RED en vivo y sensor .onion

- El sensor .onion se probó en vivo en cinco estados (sin Tor, Tor sin VPN,
  Tor con VPN, VPN sin Tor, tras cerrar Tor): sin falsas alarmas. La primera
  versión se quedaba pegada escaneando todo el home; se acotó el escaneo
  (solo texto, límites de tamaño y tiempo) porque dentro de SCS un sensor
  pegado causaría errores en cadena.
- Regla de CypherX ante riesgo alto: matar solo el proceso sospechoso,
  contención solo si hay persistencia y reportar la evidencia sin borrarla.
  Cambiar MAC o bloquear IPs no corta una fuga por Tor.
- RED // EN VIVO quedó validado tras corregir tres detalles encontrados en
  uso real: la actualización moría en silencio por un `.pack()` encadenado,
  faltaba importar la interfaz física y la detección de Proton VPN parpadeaba
  porque su interfaz reporta estado `UNKNOWN` con el túnel activo.
- Punto grabado en Git (`c8460ec`) antes de seguir agregando: si algo se
  rompe, se regresa a ese commit.
- Se decidió pausar el analizador de enlaces de Telegram: no es algo que un
  usuario normal ocupe; la mayoría usa WhatsApp. Prioridad al analizador Tor.

## 2026-12-14 / 15 — Debian diario y laboratorio Tor

- Debian quedó completo como sistema de diario (multimedia, oficina,
  seguridad) y se creó punto de restauración. Decisión: dejar de instalar;
  lo que falta se decide por necesidad, no por catálogo.
- Tor Browser se instaló siguiendo solo la página oficial, sin tutoriales de
  terceros. Validado entrando a un .onion conocido, cerrando y comprobando
  que no queda rastro.
- Laboratorio de medición: Tor sin VPN y con VPN primero, revisando puertos
  y captura de tráfico, para diseñar el sensor con datos reales. Hallazgo
  clave: con VPN primero solo se ve el túnel, así que el sensor debe mirar
  procesos y puertos locales, no solo la red.

## 2026-12-11 — Trinity real y asistente Fase 2

- Los tres módulos ejecutan scripts reales en la terminal embebida.
  Herramientas quedó completa con terminal fija y cancelación segura:
  el usuario manda sobre los procesos largos.
- Root con pkexec: SCS nunca ve la contraseña. Se validó activando y
  desactivando contención real.
- Nube para PrimeNodeX y XentinelX, local para CypherX. La clave vive solo
  en `.env` local. Cada IA con su chat independiente, sin mezclar
  conversaciones.

## 2026-12-06 — Asistente Fase 1

- Tarjetas de aviso probadas con eventos reales de CPU, RAM y error.
  Confirmado el concepto: asistente que avisa, no chatbot que interrumpe.
- Debian endurecido para red compartida y punto de restauración creado.

## 2026-12-04 / 05 — Esqueleto

- Decisión fundacional: una sola ventana para todo, como la web. Login,
  Cerberus, Génesis y módulos dentro del mismo marco.
- TrinityOX definida como una mente con tres vistas y turnos de guardia.
  Laboratorio solo para administrador, con explicación visible para todos:
  enseñar sin ocultar nada.

## 2026-12-20 — Salud de la manada

PrimeNodeX gana presencia: discos/arranque/higiene solo lectura y plan consolidado. Bridge/guided audit quedan fuera por duplicar guardia/terminal.

## 2026-12-20 PNX unificado PNX-UNIFICADO-V1 [VALIDADO diseno]
- Registro unico/autoprueba, bus evidencia redactada con vigencia, plan_builder puro consolida PNX+XNX+CPX sin re-ejecutar, guided audit checklist, 3 acciones PNX, SMART una elevacion, sin catalogo duplicado.

## cierre 2026-12-26/27 — Cerberus toma el perímetro
El login dejó de ser una tarjeta y se volvió fortaleza: Cerberus valida identidad, clave y token, CypherX defiende el perímetro en rojo fijo y la guardia por turno cambia marco, anillo y pulso. TrinityOX se ve viva sin pesar: cada IA con su pulso propio y las demás en standby. Validado con fotos en las tres guardias. Siguiente, con ideas del operador primero: rediseño del loading (Cerberus Veil), dashboard y diseño de Génesis.

<!-- docs-beta25-2027-01-01 -->
## 2027-01-01 — PNX y XNX definidas en Beta 2.5
La batería XNX mostró que el clasificador delegaba a CPX por la
palabra «keylogger» antes de leer intención. Se corrigió el orden:
defensa y laboratorio se quedan en XNX, el daño a terceros sube la
escalera y CPX solo entra con perímetro real. Revalidado por foto.
SMART completo declara NO VALIDADO por permisos del entorno y
enseña el comando de terminal: nada se da por hecho.

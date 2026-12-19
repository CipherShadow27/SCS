#!/usr/bin/env python3
# aplicar_docs_beta_scs.py — Actualiza docs/ de SCS con el roadmap beta
# aprobado y las decisiones del 2026-12-18.
#
# Uso (desde la raíz de SCS):
#   python3 aplicar_docs_beta_scs.py
#
# Propiedades:
# - No reemplaza la documentación existente: inserta secciones fechadas
#   en cada documento y sustituye solo docs/roadmap.md, cuyo contenido
#   anterior era el orden de trabajo previo a cerrar la lluvia de ideas.
# - Idempotente: cada sección lleva marca; correrlo dos veces no duplica.
# - Todo o nada: si falta un archivo o un ancla, aborta sin tocar nada.
# - Respaldo de cada archivo modificado en
#   /tmp/scs_docs_beta_respaldo/ antes de escribir.
# - No documenta atajos internos ni secretos: solo estado validado y
#   alcance beta decidido.
import shutil
import sys
from pathlib import Path

RAIZ = Path.cwd()
DOCS = RAIZ / "docs"
RESPALDO = Path("/tmp/scs_docs_beta_respaldo")
MARCA = "2026-12-18"

ROADMAP_NUEVO = '''# Roadmap — Beta SCS_App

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

La interfaz se estima en 80 % por el propio operador. Núcleo validado en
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
'''

# (archivo, ancla_que_debe_existir, marca_idempotencia, modo, texto)
# modo: "tras_ancla" inserta después del ancla; "al_final" añade al final;
# "reemplaza" sustituye el archivo completo (solo roadmap).
OPERACIONES = [
    (
        "roadmap.md",
        "# Roadmap",
        "alcance cerrado el 2026-12-18",
        "reemplaza",
        ROADMAP_NUEVO,
    ),
    (
        "changelog.md",
        "no a planes.\n",
        "## 2026-12-18 — Personalidad, sonidos y sensor a tarjeta",
        "tras_ancla",
        """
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
""",
    ),
    (
        "devlog.md",
        "este diario dice por qué.\n",
        "## 2026-12-18 — La Trinity deja de sonar a bot",
        "tras_ancla",
        """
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
""",
    ),
    (
        "asistente_personalidad.md",
        "## Sonidos",
        "## Actualización 2026-12-18 — prompts detallados y guardia de intención",
        "al_final",
        """
## Actualización 2026-12-18 — prompts detallados y guardia de intención

Los prompts de las tres IAs se reescribieron detallados conforme al lore
del proyecto y a la web pública (misión, visión y valores lealtad,
precisión y evolución), con origen, voz, contradicción y ejemplos de
tono por IA. Reglas anti-bot: variar aperturas, nada de «como IA», texto
plano sin markdown en el chat y negativas siempre en personaje. La
respuesta de la nube se limpia de markdown antes de mostrarse.

XentinelX lee la intención en las dos direcciones: el mensaje sospechoso
que llega y la petición del propio operador. Una guardia local detecta
peticiones de dañar, espiar o entrar a cuentas de terceros antes de
cualquier nube y responde en personaje, cortando y redirigiendo a
defensa, aprendizaje o laboratorio autorizado. Pedir proteger lo propio,
recuperar la cuenta propia o analizar un mensaje sospechoso no dispara
la guardia.

En la beta (Fase 5 del roadmap) el chat suma comandos estilo bot, con
`/engaño <mensaje>` en XentinelX y botón Ayuda por IA listando sus
comandos. Las acciones con privilegios siguen fuera del chat.

Sonidos por evento cerrados y validados: login correcto y erróneo,
alerta CypherX, VPN, Tor, fin de tarea y salir, con interruptor en
Extras que persiste entre sesiones.
""",
    ),
    (
        "sensor_onion_red.md",
        "## Regla de CypherX",
        "## Actualización 2026-12-18 — sensor conectado a la tarjeta",
        "al_final",
        """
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
""",
    ),
    (
        "architecture.md",
        "## Principios",
        "## Extras en la beta (decidido 2026-12-18)",
        "al_final",
        """
## Extras en la beta (decidido 2026-12-18)

Diseño cerrado tras revisar capturas reales; depende de la base de datos
con roles (Fase 2 del roadmap). Génesis queda como está.

- **General:** sin selectores de tema e idioma (post-beta; no se promete
  lo que no existe). Usuario logueado visible en línea del dock con su
  rol y constancia en General. Botón de bandeja como referencia: al
  pulsarlo, tarjeta de la IA en guardia indicando fase beta y
  habilitación próxima. Cerrar sigue siendo cerrar normal.
- **Acerca de:** pestaña propia con quiénes somos resumido, misión y
  valores, contacto y botón hacia la web pública.
- **IA:** prompts solo con máximos permisos; temperaturas en solo
  lectura para roles normales y editables para administración. Fuente
  única de prompts entre Extras y el chat.
- **Herramientas:** modo experto solo con máximos permisos, con
  Laboratorio dentro y terminal dedicada coherente con la de
  Herramientas.
- **Sistema:** logs en vivo, estado en tiempo real de IA en nube y
  local, IP pública enmascarada por defecto.
""",
    ),
    (
        "seguridad_secretos.md",
        "## Red y Tor",
        "## Actualización 2026-12-18 — roles, pantalla y datos",
        "al_final",
        """
## Actualización 2026-12-18 — roles, pantalla y datos

- **Roles en la beta:** administrador y usuario en base local, con hash
  fuerte y ningún secreto en el repositorio. Prompts de las IAs, modo
  experto y Laboratorio quedan tras máximos permisos; las temperaturas
  se ven en solo lectura y solo administración las modifica. No se
  oculta información: se protege la modificación.
- **Pantalla informativa, no reveladora:** la IP pública se enmascara
  por defecto y solo administración la muestra bajo demanda. Las
  capturas para el README se revisan una a una antes de subir.
- **Datos del operador:** ninguna función de la beta envía datos
  personales a terceros. La revisión de exposición en la deep con
  herramientas externas quedó fuera de la beta por contradecir la
  visión de privacidad del proyecto.
- **Respaldo de configuración:** por lista blanca de claves; jamás
  `.env`, llaves ni hashes.
""",
    ),
    (
        "scripts_trinityox.md",
        "## Catálogo validado",
        "## Scripts de la beta (decididos 2026-12-18, aún no validados)",
        "al_final",
        """
## Scripts de la beta (decididos 2026-12-18, aún no validados)

Orden de entrada según `roadmap.md`. Nada de esto se da por hecho hasta
validarse en Debian real; se documenta aquí el alcance decidido.

1. **Salud de la manada y SMART (PrimeNodeX), primero.** Resumen al
   entrar a Génesis con plan numerado y lectura SMART de solo lectura;
   disco sin soporte se declara NO VALIDADO, nunca salud inventada.
2. **Lynis filtrado (PrimeNodeX)** y **chkrootkit por tiempos
   (XentinelX):** programados, cancelables, aviso solo si hay hallazgo;
   chkrootkit se presenta como «revisar», no como veredicto.
3. **ClamAV programado en horario muerto:** alcance limitado, prioridad
   baja, cuarentena nunca automática. Condición previa: resolver el
   servicio de actualización de firmas que viene fallando.

Regla común: por tiempos, nunca residentes; pausa si el equipo está en
uso; salida limpia con `FIN: OK`/`FIN: ERROR` como el resto del catálogo.
""",
    ),
    (
        "README.md",
        "| `roadmap.md` | Lo que falta hacia la beta, en orden de trabajo |",
        "Actualización 2026-12-18: el roadmap beta quedó cerrado",
        "al_final",
        """
> Actualización 2026-12-18: el roadmap beta quedó cerrado en 8 fases por
> dependencias, tras lluvia de ideas y análisis de viabilidad. Lo
> validado ese día (prompts, sonidos y sensor a tarjeta) ya está
> reflejado en `changelog.md`, `devlog.md` y los documentos de cada
> pieza. Lo que entra a la beta y lo que espera está en `roadmap.md`.
""",
    ),
]


def main() -> int:
    if not DOCS.is_dir():
        print("ERROR: no existe docs/ — corre esto desde la raíz de SCS.")
        return 1

    # Preflight todo-o-nada: archivos y anclas antes de tocar nada.
    planes = []  # (ruta, contenido_nuevo, ya_aplicado)
    for nombre, ancla, marca, modo, texto in OPERACIONES:
        ruta = DOCS / nombre
        if not ruta.is_file():
            print(f"ERROR: falta docs/{nombre}; no se tocó nada.")
            return 1
        actual = ruta.read_text(encoding="utf-8")
        if marca in actual:
            planes.append((ruta, actual, True))
            continue
        if ancla not in actual:
            print(f"ERROR: ancla no encontrada en docs/{nombre}: {ancla!r}")
            print("No se tocó nada. Tu árbol difiere del esperado.")
            return 1
        if modo == "reemplaza":
            nuevo = texto
        elif modo == "tras_ancla":
            nuevo = actual.replace(ancla, ancla + texto, 1)
        elif modo == "al_final":
            nuevo = actual.rstrip("\n") + "\n" + texto
        else:
            print(f"ERROR interno: modo desconocido {modo}")
            return 1
        if not nuevo.endswith("\n"):
            nuevo += "\n"
        planes.append((ruta, nuevo, False))

    cambios = [(r, n) for r, n, ya in planes if not ya]
    if not cambios:
        print("Sin cambios: la documentación beta ya estaba aplicada.")
        return 0

    RESPALDO.mkdir(parents=True, exist_ok=True)
    for ruta, nuevo in cambios:
        shutil.copy2(ruta, RESPALDO / ruta.name)
    for ruta, nuevo in cambios:
        ruta.write_text(nuevo, encoding="utf-8")
        print(f"actualizado: docs/{ruta.name}")
    print(f"Respaldo en {RESPALDO}")
    print("Revisa el diff antes de commit: git diff --stat && git diff docs/")
    return 0


if __name__ == "__main__":
    sys.exit(main())

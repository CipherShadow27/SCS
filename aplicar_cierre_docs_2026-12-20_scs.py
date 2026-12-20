#!/usr/bin/env python3
# Cierre de documentación SCS 2026-12-20. Idempotente, todo-o-nada.
# Actualiza docs existentes sin simplificar estructura. No toca
# docs/privacidad.md ni docs/terminos.md (solo verifica que existen).
import os, re, shutil, sys, tempfile
from pathlib import Path

MARCA = "<!-- cierre-docs-2026-12-20 -->"
RESPALDO = Path("/tmp/scs_cierre_docs_2026-12-20_respaldo")

SECCIONES = {
"changelog.md": ("antes_de_primera_seccion", f"""{MARCA}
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

"""),
"devlog.md": ("antes_de_primera_seccion", f"""{MARCA}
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

"""),
"roadmap.md": ("antes_de", "## 2. Alcance de la beta, por fases", f"""{MARCA}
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

"""),
"architecture.md": ("final", f"""
{MARCA}
## Actualización 2026-12-20 — Pantalla KERNEL [VALIDADO]

La antigua pantalla Extras es ahora **KERNEL** en la interfaz, dentro de la
misma ventana única. Solo cambió la etiqueta visible y la organización; los
módulos internos conservan su nombre para no romper lo validado.

| Pestaña | Responsabilidad |
|---|---|
| NÚCLEO | Sesión, sonido, idioma/formato regional, arranque y sesión, actualizaciones manuales, limpieza propia |
| RED_NEURAL | Estado nube/local, rol y límites por IA, temperaturas, prompts modulares versionados |
| UTIL_DECK | Utilidades públicas y Laboratorio solo con máximos permisos |
| HARDWARE | Telemetría de módulos, equipo/red con privacidad, registro de eventos |
| DOSSIER | Identidad, créditos, contacto oficial y documentos en visor interno |

Principios que la pantalla cumple: información visible sin ser reveladora
(usuario solo en NÚCLEO, datos sensibles enmascarados, ticker sin IP
pública); modificación protegida por permisos sin ocultar información
(temperaturas y prompts); nada sale de SCS salvo la web oficial; y un solo
punto de decisión de administración en la sesión, listo para que la beta lo
sustituya por roles reales sin tocar la pantalla.

Salir también forma parte de la arquitectura de cierre: confirmación en la
misma ventana, limpieza solo de procesos hijos propios verificados,
registro de la salida y cierre. Cancelar no altera ningún proceso.
"""),
"asistente_personalidad.md": ("final", f"""
{MARCA}
## Actualización 2026-12-20 — Prompts modulares en RED_NEURAL [VALIDADO]

Los prompts de la Trinity dejaron de ser un bloque pegado en pantalla y en
código. Cada IA tiene módulos versionados de **instrucciones base, reglas y
contexto dinámico**, con manifiesto de versión y fecha. El chat compone los
tres módulos en cada respuesta, con respaldo al prompt embebido si faltara
algún módulo: una sola fuente de verdad, la misma que RED_NEURAL muestra.

Solo administración abre el editor interno de cada módulo, dentro de SCS y
sin rutas visibles. Guardar crea respaldo, sube la versión del módulo y
aplica a la siguiente conversación; cancelar no toca nada. Las temperaturas
se leen de la misma fuente que usa el chat, visibles para todos y editables
solo con máximos permisos: no se oculta información, se protege la
modificación. Rol y límites de cada IA se declaran en su tarjeta, incluida
la regla bidireccional de XentinelX: también lee la intención del operador.
"""),
"scripts_trinityox.md": ("final", f"""
{MARCA}
## Actualización 2026-12-20 — Registro de scripts y UTIL_DECK [VALIDADO]

Las utilidades viven en **UTIL_DECK** dentro de KERNEL, con la terminal fija,
una salida limpia a la vez y cancelación segura ya validadas. El Laboratorio
solo aparece y se ejecuta con máximos permisos; sin ellos, vista informativa
de qué hace cada herramienta, nunca ejecución.

Cada script activado —desde UTIL_DECK, módulos o Génesis— queda en el
registro estructurado, categoría **scripts**: inicio, fin, error o
cancelación, con el usuario que lo activó y la vía (PNX/XNX/CPX o
utilidades), sin argumentos sensibles. Al confirmar Salir, los procesos
hijos propios en curso se cierran de forma verificada y el cierre queda
registrado; ningún proceso ajeno se toca.
"""),
"seguridad_secretos.md": ("final", f"""
{MARCA}
## Actualización 2026-12-20 — Privacidad de pantalla y registro [VALIDADO]

- **Sesión:** en alfa, quien inicia sesión es administración de su
  instalación; sin sesión no hay máximos permisos. Usuario y rol se muestran
  solo en KERNEL/NÚCLEO, nunca en Génesis ni en el dock.
- **Datos sensibles:** IP pública, gateway y DNS enmascarados por defecto;
  revelado solo para administración y re-enmascarado automático a los 10
  segundos. El ticker inferior ya no muestra IP pública ni la consulta
  fuera.
- **Documentos:** privacidad, términos y licencia se leen en el visor
  interno de DOSSIER, solo lectura y sin rutas locales visibles. La fuente
  única sigue en `docs/`; este cierre no sobrescribe `privacidad.md` ni
  `terminos.md`.
- **Registro estructurado:** un único escritor por categoría (accesos,
  errores, scripts, seguridad, sistema), una línea por evento con fecha,
  nivel, usuario y resultado, y redacción automática de contraseñas, tokens,
  llaves, direcciones y rutas personales. Los registros históricos son solo
  de lectura.
- **Salida segura:** Salir pide confirmación, nombra el proceso activo si lo
  hay y al confirmar limpia solo procesos hijos propios verificados. Lo
  ajeno o no verificable se omite y se declara, nunca se finge cerrado.
- **Secretos:** sin cambios de regla: solo en `.env` local, nunca en
  repositorio, pantalla ni registro.
"""),
"sensor_onion_red.md": ("final", f"""
{MARCA}
## Actualización 2026-12-20 — Sensor en el registro de seguridad [VALIDADO]

Los eventos del sensor `.onion` y de la tarjeta de CypherX se escriben en el
registro estructurado, categoría **seguridad**, con nivel y acción tomada,
consultable desde KERNEL/HARDWARE con filtro por categoría y nivel. La regla
no cambia: XentinelX detecta, CypherX dictamina por nivel y esta fase solo
avisa, sin acción automática. El ticker inferior ya no expone IP pública; el
panel RED de Génesis sigue siendo la vista de red en vivo y HARDWARE no lo
duplica.
"""),
"diagramas_flujo_scs.md": ("final", f"""
{MARCA}
## Actualización 2026-12-20 — KERNEL, registro y salida [VALIDADO]

```mermaid
flowchart TD
    A[Login correcto] --> B[Sesión registrada]
    B --> C[Génesis limpia: CPU, RAM, red]
    C --> D[KERNEL]
    D --> E[NÚCLEO: sesión y preferencias]
    D --> F[RED_NEURAL: roles, temperaturas, prompts modulares]
    D --> G[UTIL_DECK: utilidades y Laboratorio admin]
    D --> H[HARDWARE: telemetría y registro]
    D --> I[DOSSIER: documentos en visor interno]
    F -->|guardar módulo| J[Versión y manifiesto actualizados]
    H --> K[Registro: accesos, errores, scripts, seguridad, sistema]
    C --> L{{Salir}}
    L -->|cancelar| C
    L -->|confirmar| M[Limpiar solo procesos hijos propios]
    M --> N[Registrar logout y cierre]
    N --> O[Cerrar SCS]
```

Lo marcado en este diagrama está validado en máquina real el 2026-12-20. La
Fase 1 (salud de la manada y SMART) sigue [DECIDIDO] en el roadmap, aún no
validada.
"""),
"README.md": ("final", f"""
{MARCA}
> Actualización 2026-12-20: alfa cerrado con **KERNEL** (NÚCLEO,
> RED_NEURAL, UTIL_DECK, HARDWARE, DOSSIER), prompts modulares con editor
> interno, visor interno de documentos, registro estructurado por
> categoría, ticker sin IP pública y Salir con confirmación y limpieza de
> procesos hijos propios, todo validado por el operador. Siguiente paso:
> Fase 1 del roadmap, salud de la manada y SMART. Documentos legales en
> `privacidad.md` y `terminos.md`, leídos desde DOSSIER.
"""),
}

def transformar(nombre, texto):
    if MARCA in texto:
        return texto, False
    spec = SECCIONES[nombre]
    modo, seccion = spec[0], spec[-1]
    if modo == "antes_de_primera_seccion":
        m = re.search(r"^## ", texto, re.M)
        if not m:
            raise ValueError(f"{nombre}: sin sección ## donde insertar")
        nuevo = texto[:m.start()] + seccion + texto[m.start():]
    elif modo == "antes_de":
        ancla = spec[1]
        if ancla not in texto:
            raise ValueError(f"{nombre}: ancla no encontrada: {ancla}")
        nuevo = texto.replace(ancla, seccion + ancla, 1)
    else:
        nuevo = texto.rstrip() + "\n" + seccion
    if nombre == "README.md":
        for fila, desc in [("privacidad.md", "Política de privacidad, leída desde DOSSIER"),
                           ("terminos.md", "Términos y condiciones, leídos desde DOSSIER")]:
            if f"`{fila}`" not in nuevo.split(MARCA)[0]:
                nuevo = nuevo.replace("| `roadmap.md` |",
                    f"| `{fila}` | {desc} |\n| `roadmap.md` |", 1)
    return nuevo, True

def main():
    raiz = Path.cwd()
    docs = raiz / "docs"
    if not docs.is_dir():
        print("ERROR: no existe docs/ — corre esto desde la raíz de SCS."); return 1
    # Verificación completa antes de tocar nada (todo-o-nada).
    textos, errores = {}, []
    for nombre in list(SECCIONES) + ["privacidad.md", "terminos.md"]:
        ruta = docs / nombre
        if not ruta.is_file():
            errores.append(f"falta docs/{nombre}"); continue
        textos[nombre] = ruta.read_text(encoding="utf-8")
        if nombre in SECCIONES and not re.search(r"^# ", textos[nombre], re.M):
            errores.append(f"docs/{nombre} sin título #")
    if errores:
        for e in errores: print(f"ERROR: {e}; no se tocó nada.")
        return 1
    nuevos = {}
    try:
        for nombre in SECCIONES:
            nuevo, cambio = transformar(nombre, textos[nombre])
            if cambio: nuevos[nombre] = nuevo
    except ValueError as e:
        print(f"ERROR: {e}; no se tocó nada."); return 1
    if not nuevos:
        print("Sin cambios: el cierre 2026-12-20 ya estaba aplicado."); return 0
    RESPALDO.mkdir(parents=True, exist_ok=True)
    for nombre in nuevos:
        shutil.copy2(docs / nombre, RESPALDO / nombre)
    for nombre, contenido in nuevos.items():
        ruta = docs / nombre
        fd, tmp = tempfile.mkstemp(dir=docs, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f: f.write(contenido)
        os.replace(tmp, ruta)
        print(f"actualizado: docs/{nombre}")
    print("privacidad.md y terminos.md: verificados, no modificados.")
    print(f"Respaldo en {RESPALDO}. Revisa el diff antes de commit.")
    return 0

if __name__ == "__main__":
    sys.exit(main())

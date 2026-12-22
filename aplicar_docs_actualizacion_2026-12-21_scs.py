#!/usr/bin/env python3
"""Actualiza la documentación de SCS con los cambios validados el 2026-12-21.

Inserta entradas marcadas en README y docs/ sin reemplazar la estructura
existente. Todo-o-nada, con respaldo, --diagnostico y --revertir.
Uso: ejecutar en la raíz del repositorio SCS.
"""
import argparse, hashlib, json, os, shutil, sys
from pathlib import Path

MARCA = "actualizacion-2026-12-21"
RESPALDO = Path("/tmp/scs_docs_actualizacion_2026-12-21_respaldo")

ENTRADAS = {
"README.md": """<!-- {m}:inicio -->
## Interfaz de las IA y chat adaptativo

Las pantallas de PrimeNodeX, XentinelX y CypherX comparten una estructura de
cuatro zonas: terminal, **Plan Guiado PrimeNodeX**, Deck de chat y panel de
control. Cada pantalla conserva la identidad visual de su IA sin perder
coherencia: la seguridad no tiene por qué ser siempre cuadrada.

- Plan guiado por pasos, con **Automatizar**, **Explicar en chat** y
  **Confirmar hecho** para avanzar sin repetir tareas.
- Deck con identidad según la pantalla activa y, en Génesis, según la IA en
  guardia.
- Atajos de chat sin botones: `/clear`, `/historial`, `/ayuda` y `/cerrar`.
- Acciones en orden fijo, con Historial y Limpiar terminal siempre visibles.

Detalle completo: [Interfaz de las IA](docs/interfaz_ia.md).
<!-- {m}:fin -->
""",
"docs/changelog.md": """<!-- {m}:inicio -->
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
<!-- {m}:fin -->
""",
"docs/devlog.md": """<!-- {m}:inicio -->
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
<!-- {m}:fin -->
""",
"docs/roadmap.md": """<!-- {m}:inicio -->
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
- [ ] Validar e integrar scripts uno por uno en la zona de su IA, con su
  entrada declarada y validación antes del siguiente.
<!-- {m}:fin -->
""",
"docs/asistente_personalidad.md": """<!-- {m}:inicio -->
## Identidad visual en pantalla (2026-12-21)

La personalidad de TrinityOX también se ve. PrimeNodeX firma el plan guiado
en las tres pantallas, porque es quien da el plan de acción; XentinelX y
CypherX detectan y dictaminan desde su zona, y su Deck responde con su
propia voz, color y botón de envío.

- PrimeNodeX: mentor rebelde, verde, `[ EJECUTAR ]`.
- XentinelX: sentinel que lee intención, morada, `[ TRANSMITE ]`.
- CypherX: defensa militar y fría, roja, `[ INYECTAR ]`.

El turno del día cambia el ambiente —etiqueta, saludo y frases de carga—,
nunca la identidad de la IA activa. En Génesis manda la IA en guardia.
<!-- {m}:fin -->
""",
}

INTERFAZ = """# Interfaz de las IA

Actualizado: 2026-12-21.

Las pantallas de PrimeNodeX **[PNX]**, XentinelX **[XNX]** y CypherX
**[CPX]** comparten el mismo esqueleto de cuatro zonas. La estructura no se
mueve; lo que cambia es la personalidad de cada IA.

## Cuatro zonas

1. **Terminal** — salida de la revisión con pulso de CPU/RAM en vivo.
2. **Plan Guiado PrimeNodeX** — carpeta/cuaderno verde en las tres
   pantallas. PrimeNodeX da el plan aunque el hallazgo venga de XentinelX o
   CypherX.
3. **Deck** — chat fijo en su zona, con placa táctica, telemetría y voz de
   la IA activa.
4. **Panel de control** — acciones estilo dock, con pestañas
   Acciones / Revisiones / Root en el color de la IA.

## Plan guiado

- El texto de cada paso se ve completo; el desplazamiento llega hasta el
  último paso entero.
- Botones por paso: **Automatizar** (solo con acción segura registrada),
  **Explicar en chat** y **Confirmar hecho**, que marca el paso y avanza al
  siguiente sin repetirlo.
- Con los pasos completos, PrimeNodeX cierra indicando que todo está en
  orden.
- Con pendientes, PrimeNodeX avisa con precaución: no da el hallazgo por
  hecho ni fuerza a seguir, porque algunos análisis pueden dar falsos
  positivos. El plan se retoma solo si el operador decide
  (**Retomar cuando yo decida**).
- Sin mensajes de desarrollo en pantalla: solo instrucciones claras.

## Panel de control

Orden fijo, aunque un nombre se ajuste al validar su script:

| Orden | PrimeNodeX | XentinelX | CypherX |
|---|---|---|---|
| 1 | Inicializar BIO-CHASSIS | Inicializar NEURAL-NET | Inicializar ECM |
| 2 | Salud de la manada | Intrusiones | Análisis |
| 3 | SMART completo | Auditoría | Malware |

Historial y Limpiar terminal quedan juntos en una línea al pie, siempre
visibles; el desplazamiento mueve solo la lista de scripts. Limpiar
terminal pide confirmación y no toca el registro ni el plan. La pestaña
Root permanece separada y protegida por rol.

## Chat adaptativo

Adaptado de un prototipo propio en Python con animaciones y cambio según la
hora del día.

- La identidad la manda la pantalla activa: PrimeNodeX verde
  `[ EJECUTAR ]`, XentinelX morada `[ TRANSMITE ]`, CypherX roja
  `[ INYECTAR ]`, con placeholder y estado propios.
- El turno del día solo aporta ambiente: etiqueta, saludo y frases de
  carga. No recolorea la identidad ni el historial.
- Burbujas con esquinas cortadas, completas e inmediatas; autoscroll al
  enviar y al responder.
- Mientras la IA responde, la cabecera del Deck anima las barras de carga
  `[ ▰▰▱▱ ]` con la frase de la IA activa; al llegar la respuesta vuelve
  a su estado en línea. Así se sabe que la pantalla no está pasmada.
- En Génesis el chat no vive fijo: abre desde **Preguntar** en la
  notificación de la IA en guardia, en la misma ventana y con el expediente
  de esa IA, para que lo hablado continúe en su pantalla. El panel trae
  botón **✕ Cerrar** visible.

### Atajos de chat

Sin botones extra, para cuidar la estética:

| Atajo | Acción |
|---|---|
| `/clear` o `/limpiar` | Limpia solo la vista; el expediente queda intacto |
| `/historial` | Restaura la conversación desde el expediente |
| `/ayuda` | Lista atajos y comandos delegantes |
| `/cerrar` | Cierra el chat en Génesis; en pantallas IA el Deck permanece |

Ni los atajos ni sus avisos se guardan en el expediente. Los comandos
delegantes de cada IA siguen funcionando como siempre.

## Siguiente paso

Validar e integrar los scripts uno por uno, cada uno en la zona de su IA y
con su entrada declarada, sobre esta estructura ya cerrada.
"""

def raiz():
    p = Path.cwd()
    if not (p / "README.md").exists() and not (p / "docs").is_dir():
        print("[!!] Ejecuta en la raíz del repositorio SCS."); sys.exit(1)
    return p

def insertar(texto, entrada):
    """Inserta tras el primer encabezado # si existe; si no, al final."""
    lineas = texto.splitlines(keepends=True)
    for i, l in enumerate(lineas):
        if l.startswith("# "):
            resto = "".join(lineas[i+1:])
            return "".join(lineas[:i+1]) + "\n" + entrada + resto.lstrip("\n") if resto.strip() else "".join(lineas[:i+1]) + "\n" + entrada
    return texto.rstrip() + "\n\n" + entrada if texto.strip() else entrada

def plan(base):
    cambios = {}
    for rel, plantilla in ENTRADAS.items():
        entrada = plantilla.format(m=MARCA)
        ruta = base / rel
        texto = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
        if f"<!-- {MARCA}:inicio -->" in texto:
            continue
        cambios[rel] = insertar(texto, entrada) if texto else entrada
    ruta = base / "docs/interfaz_ia.md"
    if not ruta.exists() or ruta.read_text(encoding="utf-8") != INTERFAZ:
        cambios["docs/interfaz_ia.md"] = INTERFAZ
    # Índice de docs: enlazar la página nueva si el índice existe.
    idx = base / "docs/README.md"
    if idx.exists():
        t = idx.read_text(encoding="utf-8")
        if "interfaz_ia.md" not in t:
            cambios["docs/README.md"] = t.rstrip() + "\n- [Interfaz de las IA](interfaz_ia.md) — pantallas PNX/XNX/CPX, plan guiado y chat adaptativo.\n"
    return cambios

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--diagnostico", action="store_true")
    ap.add_argument("--revertir", action="store_true")
    a = ap.parse_args()
    base = raiz()
    if a.revertir:
        man = RESPALDO / "manifiesto.json"
        if not man.exists():
            print("[!!] Sin respaldo de esta actualización."); return 1
        datos = json.loads(man.read_text())
        for rel, existia in datos.items():
            destino = base / rel
            if existia:
                destino.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(RESPALDO / rel, destino)
            elif destino.exists():
                destino.unlink()
        print("[OK] Documentación restaurada al estado anterior."); return 0
    cambios = plan(base)
    if a.diagnostico:
        print("Archivos que se actualizarían:" if cambios else "Sin cambios: ya está aplicado.")
        for rel in cambios: print(" -", rel)
        return 0
    if not cambios:
        print("Sin cambios: la actualización 2026-12-21 ya está en la documentación."); return 0
    if RESPALDO.exists(): shutil.rmtree(RESPALDO)
    manifiesto = {}
    for rel in cambios:
        origen = base / rel
        manifiesto[rel] = origen.exists()
        if origen.exists():
            destino = RESPALDO / rel
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origen, destino)
    RESPALDO.mkdir(parents=True, exist_ok=True)
    (RESPALDO / "manifiesto.json").write_text(json.dumps(manifiesto, indent=2))
    for rel, contenido in cambios.items():
        destino = base / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(contenido, encoding="utf-8")
    print("[OK] Documentación actualizada:")
    for rel in cambios: print(" -", rel)
    print("Respaldo en", RESPALDO, "| revertir con --revertir")
    return 0

if __name__ == "__main__":
    sys.exit(main())

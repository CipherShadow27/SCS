#!/usr/bin/env python3
"""Correccion NameError 'accion' en _acuse_confirmar_plan_pnx.

Traceback de Adamska 2026-12-22 20:57 (antes y despues de
disk_pnx, lineas 825 y 892 de ui/screens/pnx.py):

    File "ui/screens/pnx.py", in _accion_plan_pnx
        self._acuse_confirmar_plan_pnx(panel)
    File "ui/screens/pnx.py", in _acuse_confirmar_plan_pnx
        if accion == "smart_full":
    NameError: name 'accion' is not defined

Causa raiz (no es disk_health: ya pasaba antes de aplicarlo,
disk solo desplazo la linea): el complemento
acuse_confirmar_plan_scs inserto el metodo nuevo
_acuse_confirmar_plan_pnx justo despues del "return" de
_accion_plan_pnx, pero la rama que seguia en ese metodo

        # Boton dentro del paso: SMART completo...
        if accion == "smart_full":
            self.ejecutar_salud("smart_full")

quedo DESPUES del cuerpo del metodo nuevo, es decir dentro
de _acuse_confirmar_plan_pnx(self, panel), donde "accion"
no existe. Dos efectos:
1. Cada Confirmar hecho escribia el acuse y luego reventaba
   con NameError en el callback de Tkinter (visible solo en
   la terminal de VS Code, no en la interfaz).
2. Automatizar un paso SMART ("smart_full" desde el panel)
   ya no llegaba a ejecutar_salud desde _accion_plan_pnx:
   el metodo terminaba en el "return"/def sin esa rama.

Correccion acotada, solo ui/screens/pnx.py:
- La rama smart_full vuelve a _accion_plan_pnx, despues del
  bloque paso_hecho/pausa/retomar (que sigue con su return).
- Se retira de la cola de _acuse_confirmar_plan_pnx, que
  termina en su except/pass como fue disenado.
- Verificacion AST antes de escribir: _acuse... no usa el
  nombre "accion" y _accion_plan_pnx si contiene la rama
  smart_full. Si no se cumple, no se escribe nada.

No toca disk_health, boot/higiene/analyze, el panel, el
Deck ni XNX/CPX. Confirmar hecho, pausa/retomar, acuse y
Automatizar SMART quedan como validados, sin excepcion.

Uso en la raiz de SCS (con acuse y disk ya aplicados):
    python3 aplicar_correccion_acuse_pnx_scs.py --diagnostico
    python3 aplicar_correccion_acuse_pnx_scs.py
    python3 aplicar_correccion_acuse_pnx_scs.py --revertir
Todo-o-nada, idempotente, respaldo en
/tmp/scs_correccion_acuse_pnx_respaldo (revertir deja el
estado anterior, con el NameError: es solo red de seguridad).
"""
import ast
import hashlib
import json
import shutil
import sys
from pathlib import Path

RAIZ = Path.cwd()
RESPALDO = Path("/tmp/scs_correccion_acuse_pnx_respaldo")
MARCA = "CORRECCION-ACUSE-PNX-V1"

PNX = RAIZ / "ui" / "screens" / "pnx.py"

# Ancla A: cierre de _accion_plan_pnx y apertura del acuse.
# La rama smart_full se reinserta aqui, en su metodo.
ANCLA_A = '''            if accion == "paso_hecho" and panel is not None:
                self._acuse_confirmar_plan_pnx(panel)
            return

    def _acuse_confirmar_plan_pnx(self, panel):'''

NUEVO_A = '''            if accion == "paso_hecho" and panel is not None:
                self._acuse_confirmar_plan_pnx(panel)
            return
        # CORRECCION-ACUSE-PNX-V1 boton dentro del paso: SMART
        # completo con su doble confirmacion y permiso FIXER de
        # ejecutar_salud. Esta rama vivia en este metodo; al
        # insertar _acuse_confirmar_plan_pnx quedo dentro de el,
        # donde "accion" no existe (NameError al Confirmar) y
        # Automatizar SMART ya no llegaba aqui.
        if accion == "smart_full":
            self.ejecutar_salud("smart_full")

    def _acuse_confirmar_plan_pnx(self, panel):'''

# Ancla B: cola del acuse con la rama smart_full infiltrada.
ANCLA_B = '''        except Exception:
            # El avance ya quedo guardado y la etiqueta lo dice;
            # un fallo al pintar el acuse no rompe Confirmar.
            pass
        # Boton dentro del paso: SMART completo con su doble
        # confirmacion y permiso FIXER de ejecutar_salud.
        if accion == "smart_full":
            self.ejecutar_salud("smart_full")'''

NUEVO_B = '''        except Exception:
            # El avance ya quedo guardado y la etiqueta lo dice;
            # un fallo al pintar el acuse no rompe Confirmar.
            pass
        # CORRECCION-ACUSE-PNX-V1 aqui terminaba infiltrada la
        # rama smart_full de _accion_plan_pnx: "accion" no
        # existe en este metodo y cada Confirmar hecho cerraba
        # con NameError tras escribir el acuse. Ya volvio a su
        # metodo; el acuse termina aqui.'''


def _leer(ruta):
    return ruta.read_text(encoding="utf-8")


def _sha(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def _metodos(texto):
    """{nombre: nodo} de los metodos de clase de pnx.py."""
    arbol = ast.parse(texto, filename=str(PNX))
    metodos = {}
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.ClassDef):
            for hijo in nodo.body:
                if isinstance(hijo, ast.FunctionDef):
                    metodos.setdefault(hijo.name, []).append(hijo)
    return metodos


def _verificar(texto):
    """Problemas de la correccion ya aplicada (vacio = bien)."""
    problemas = []
    try:
        metodos = _metodos(texto)
    except SyntaxError as exc:
        return ["pnx.py no compila: %s" % exc]
    acuses = metodos.get("_acuse_confirmar_plan_pnx", [])
    acciones = metodos.get("_accion_plan_pnx", [])
    if len(acuses) != 1:
        problemas.append(
            "_acuse_confirmar_plan_pnx x%d (esperado x1)"
            % len(acuses))
    if len(acciones) != 1:
        problemas.append(
            "_accion_plan_pnx x%d (esperado x1)" % len(acciones))
    if problemas:
        return problemas
    # El acuse no debe leer el nombre "accion": no es suyo.
    if any(isinstance(n, ast.Name) and n.id == "accion"
           for n in ast.walk(acuses[0])):
        problemas.append(
            "_acuse_confirmar_plan_pnx sigue usando 'accion' "
            "(NameError al Confirmar hecho)")
    # La rama smart_full debe vivir en _accion_plan_pnx.
    rama = any(
        isinstance(n, ast.Compare)
        and isinstance(n.left, ast.Name) and n.left.id == "accion"
        and any(isinstance(c, ast.Constant) and c.value == "smart_full"
                for c in n.comparators)
        for n in ast.walk(acciones[0]))
    if not rama:
        problemas.append(
            "_accion_plan_pnx no contiene la rama smart_full "
            "(Automatizar SMART no llegaria a ejecutar_salud)")
    return problemas


def _estado():
    """(aplicado, problemas) sin escribir nada."""
    if not PNX.exists():
        return False, ["No existe %s (¿raíz de SCS?)" % PNX]
    texto = _leer(PNX)
    if MARCA in texto:
        problemas = _verificar(texto)
        if problemas:
            return False, ["Marca %s presente pero la "
                           "verificacion falla; no se toco nada:"
                           % MARCA] + problemas
        return True, []
    problemas = []
    if "_acuse_confirmar_plan_pnx" not in texto:
        problemas.append(
            "Falta _acuse_confirmar_plan_pnx en pnx.py: aplica "
            "primero acuse_confirmar_plan_scs (y disk_pnx si "
            "vas en ese orden).")
        return False, problemas
    for nombre, ancla in (("cierre de _accion_plan_pnx", ANCLA_A),
                          ("cola del acuse con smart_full", ANCLA_B)):
        n = texto.count(ancla)
        if n != 1:
            problemas.append(
                "pnx.py: ancla %s x%d (esperado x1); el estado "
                "no coincide, no se toco nada." % (nombre, n))
    if not problemas:
        # Antes de corregir, la verificacion debe ver el bug:
        # si no lo ve, el estado no es el esperado.
        previos = _verificar(texto)
        if not previos:
            problemas.append(
                "pnx.py ya parece corregido sin la marca %s; "
                "no se toco nada, revisalo a mano." % MARCA)
    return False, problemas


def diagnostico():
    aplicado, problemas = _estado()
    if aplicado:
        print("[OK] Ya aplicado (%s). Sin cambios." % MARCA)
        return 0
    if problemas:
        print("[!!] No se toco nada:")
        for p in problemas:
            print("  -", p)
        return 1
    print("[OK] Bug localizado: smart_full dentro de "
          "_acuse_confirmar_plan_pnx (NameError 'accion') y "
          "ausente de _accion_plan_pnx. Listo para corregir.")
    return 0


def aplicar():
    aplicado, problemas = _estado()
    if aplicado:
        print("Sin cambios: ya estaba aplicado.")
        return 0
    if problemas:
        print("[!!] No se toco nada:")
        for p in problemas:
            print("  -", p)
        return 1
    original = _leer(PNX)
    nuevo = original.replace(ANCLA_A, NUEVO_A, 1)
    nuevo = nuevo.replace(ANCLA_B, NUEVO_B, 1)
    # Compila y verifica ANTES de escribir: todo-o-nada.
    fallos = _verificar(nuevo)
    if fallos:
        print("[!!] La correccion no verifico; no se toco nada:")
        for f in fallos:
            print("  -", f)
        return 1
    RESPALDO.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PNX, RESPALDO / PNX.name)
    (RESPALDO / "origen.json").write_text(json.dumps({
        "ruta": str(PNX.resolve()),
        "sha256_original": _sha(original),
        "sha256_aplicado": _sha(nuevo),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    PNX.write_text(nuevo, encoding="utf-8")
    print("[OK] Corregido: Confirmar hecho ya no cierra con "
          "NameError y Automatizar SMART vuelve a "
          "_accion_plan_pnx. Valida: Plan Guiado -> Confirmar "
          "hecho (acuse en Deck, terminal de VS Code limpia) "
          "y Automatizar en un paso SMART (una elevacion).")
    return 0


def revertir():
    origen = RESPALDO / "origen.json"
    respaldo = RESPALDO / PNX.name
    if not respaldo.exists() or not origen.exists():
        print("[!!] Sin respaldo en %s; nada que revertir."
              % RESPALDO)
        return 1
    try:
        datos = json.loads(origen.read_text(encoding="utf-8"))
    except Exception:
        datos = {}
    if datos.get("ruta") != str(PNX.resolve()):
        print("[!!] El respaldo es de otra raiz (%s); no se "
              "toco nada." % datos.get("ruta"))
        return 1
    shutil.copy2(respaldo, PNX)
    print("[OK] Revertido al estado anterior (con el "
          "NameError; solo red de seguridad).")
    return 0


if __name__ == "__main__":
    if "--diagnostico" in sys.argv:
        sys.exit(diagnostico())
    if "--revertir" in sys.argv:
        sys.exit(revertir())
    sys.exit(aplicar())

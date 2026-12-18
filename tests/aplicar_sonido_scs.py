#!/usr/bin/env python3
# aplicar_sonido_scs.py — BigShadow Labs / SCS
#
# Corrige el sonido de avisos sin reemplazar archivos completos:
#   1. Extras > General: el toggle lee SCS_SONIDO_IA del .env al
#      abrir y lo guarda al cambiar (solo esa línea, sin tocar
#      las demás, incluida la llave de la nube).
#   2. Tarjeta de IA: al aparecer, llama a core.sonido_ia.sonar()
#      de la IA que avisa. sonido_ia ya respeta SCS_SONIDO_IA
#      (apagado por defecto) y nunca bloquea ni lanza error.
#
# Uso, desde la raíz de SCS (donde está main.py):
#   python3 aplicar_sonido_scs.py
#
# Es idempotente: correrlo dos veces no duplica nada.
# Antes de tocar, copia los dos archivos a /tmp como respaldo.
# Después revisa con:  git diff --stat

import shutil
import sys
from pathlib import Path

RAIZ = Path.cwd()
EXTRAS = RAIZ / "ui" / "screens" / "extras.py"
NOTIF = RAIZ / "ui" / "widgets" / "notificacion_ia.py"
SONIDO = RAIZ / "core" / "sonido_ia.py"

AYUDAS_EXTRAS = '''

def _leer_sonido_env():
    """True solo si SCS_SONIDO_IA=1 en el .env de la raíz de SCS."""
    ruta = _raiz() / ".env"
    try:
        for linea in ruta.read_text(encoding="utf-8", errors="ignore").splitlines():
            linea = linea.strip()
            if linea.startswith("export "):
                linea = linea[7:].strip()
            if "=" in linea:
                clave, valor = linea.split("=", 1)
                if clave.strip() == "SCS_SONIDO_IA":
                    return valor.strip().strip("'\\"") == "1"
    except OSError:
        pass
    return False


def _guardar_sonido_env(activo):
    """Escribe SOLO la línea SCS_SONIDO_IA en el .env, sin tocar
    ninguna otra línea. Si la línea no existe, la agrega al final."""
    ruta = _raiz() / ".env"
    nueva = "SCS_SONIDO_IA=" + ("1" if activo else "0")
    try:
        lineas = ruta.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        lineas = []
    salida, puesta = [], False
    for linea in lineas:
        limpia = linea.strip()
        if limpia.startswith("export "):
            limpia = limpia[7:].strip()
        if "=" in limpia and limpia.split("=", 1)[0].strip() == "SCS_SONIDO_IA":
            if not puesta:
                salida.append(nueva)
                puesta = True
            continue
        salida.append(linea)
    if not puesta:
        salida.append(nueva)
    ruta.write_text("\\n".join(salida) + "\\n", encoding="utf-8")
'''

METODO_EXTRAS = '''
    def _cambiar_sonido(self):
        try:
            _guardar_sonido_env(bool(self.sonido_var.get()))
        except OSError:
            pass
'''

IMPORT_NOTIF = '''
try:
    from core.sonido_ia import sonar as _sonar_ia
except Exception:
    _sonar_ia = None
'''

LLAMADA_NOTIF = '''        if _sonar_ia is not None:
            try:
                _sonar_ia(clave)
            except Exception:
                pass
'''


def _parchar_extras(texto):
    cambios = []
    if "_leer_sonido_env" not in texto:
        ancla = "def _leer_prompt(clave):"
        if ancla not in texto:
            return texto, ["extras.py: no encontré _leer_prompt, no toqué nada"]
        texto = texto.replace(ancla, AYUDAS_EXTRAS.strip() + "\n\n\n" + ancla, 1)
        cambios.append("extras.py: ayudas de lectura/guardado en .env")
    viejo = "self.sonido_var = ctk.BooleanVar(value=False)"
    if viejo in texto:
        texto = texto.replace(
            viejo, "self.sonido_var = ctk.BooleanVar(value=_leer_sonido_env())", 1)
        cambios.append("extras.py: toggle arranca con el valor guardado")
    viejo_switch = 'text="Sonido de avisos", variable=self.sonido_var))'
    if viejo_switch in texto and "_cambiar_sonido" not in texto.split("Sonido de avisos")[1][:120]:
        texto = texto.replace(
            viejo_switch,
            'text="Sonido de avisos", variable=self.sonido_var,\n'
            "            command=self._cambiar_sonido))", 1)
        cambios.append("extras.py: toggle guarda al cambiar")
    if "def _cambiar_sonido" not in texto:
        ancla = "    def _cambiar_tema(self, valor):"
        if ancla in texto:
            texto = texto.replace(ancla, METODO_EXTRAS.strip("\n") + "\n\n" + ancla, 1)
            cambios.append("extras.py: método _cambiar_sonido")
        else:
            cambios.append("extras.py: no encontré _cambiar_tema, método no agregado")
    return texto, cambios


def _parchar_notif(texto):
    cambios = []
    if "_sonar_ia" not in texto:
        ancla = "import customtkinter as ctk"
        if ancla not in texto:
            return texto, ["notificacion_ia.py: no encontré el import de customtkinter"]
        texto = texto.replace(ancla, ancla + "\n" + IMPORT_NOTIF.strip(), 1)
        cambios.append("notificacion_ia.py: import de core.sonido_ia")
    if "_sonar_ia(clave)" not in texto:
        ancla = "        foto = _foto_ia(clave)"
        if ancla not in texto:
            cambios.append("notificacion_ia.py: no encontré dónde suena la tarjeta")
        else:
            texto = texto.replace(ancla, LLAMADA_NOTIF + ancla, 1)
            cambios.append("notificacion_ia.py: la tarjeta suena según su IA")
    return texto, cambios


def main():
    if not (RAIZ / "main.py").is_file():
        print("FIN: ERROR — córrelo desde la raíz de SCS, donde está main.py")
        return 1
    faltan = [str(p.relative_to(RAIZ)) for p in (EXTRAS, NOTIF, SONIDO)
              if not p.is_file()]
    if faltan:
        print("FIN: ERROR — faltan archivos:", ", ".join(faltan))
        return 1
    respaldo = Path("/tmp/scs_sonido_respaldo")
    respaldo.mkdir(exist_ok=True)
    for ruta in (EXTRAS, NOTIF):
        shutil.copy2(ruta, respaldo / ruta.name)
    print(f"Respaldo en {respaldo}/ (extras.py y notificacion_ia.py)")

    total = []
    for ruta, parchar in ((EXTRAS, _parchar_extras), (NOTIF, _parchar_notif)):
        original = ruta.read_text(encoding="utf-8")
        nuevo, cambios = parchar(original)
        if nuevo != original:
            ruta.write_text(nuevo, encoding="utf-8")
        total.extend(cambios)

    if total:
        for cambio in total:
            print("  [OK]", cambio)
    else:
        print("  Sin cambios: ya estaba aplicado.")

    for ia in ("pnx", "xnx", "cpx"):
        wav = RAIZ / "assets" / "sonidos" / f"{ia}.wav"
        print(f"  assets/sonidos/{ia}.wav:", "OK" if wav.is_file() else "FALTA")
    print("Revisa el cambio con: git diff --stat")
    print("FIN: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

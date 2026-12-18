#!/usr/bin/env python3
# aplicar_sonidos_extra_scs.py — BigShadow Labs / SCS
#
# Conecta los sonidos extra SIN reemplazar archivos completos:
#   login_ok / login_error  -> ui/login_frame.py, en verify()
#   alerta_cpx              -> tarjeta tipo "seguridad" (CypherX),
#                              en vez del tono normal de CPX
#   vpn / onion             -> ui/dashboard_frame.py, SOLO cuando el
#                              estado RED cambia (no cada 4 s, y no
#                              en la primera lectura al abrir)
#   fin                     -> Herramientas/auditorías en Extras,
#                              solo si el proceso termina con código 0
# Y registra las 6 claves en core/sonido_ia.py (_ARCHIVOS), porque
# sonar("login_ok") sin registro no suena nunca. Todo respeta el
# toggle SCS_SONIDO_IA del .env (apagado por defecto).
#
# Uso, desde la raíz de SCS (donde está main.py), con los .wav ya
# en assets/sonidos/:
#   python3 aplicar_sonidos_extra_scs.py
#
# Idempotente y todo-o-nada: si falta un anchor, no escribe nada y
# te dice cuál. Antes de tocar, respalda en
# /tmp/scs_sonidos_extra_respaldo/. Después: git diff --stat

import shutil
import sys
from pathlib import Path

RAIZ = Path.cwd()

ARCHIVOS = {
    "sonido": RAIZ / "core" / "sonido_ia.py",
    "login": RAIZ / "ui" / "login_frame.py",
    "notif": RAIZ / "ui" / "widgets" / "notificacion_ia.py",
    "dashboard": RAIZ / "ui" / "dashboard_frame.py",
    "extras": RAIZ / "ui" / "screens" / "extras.py",
}

EXTRA = ("login_ok", "login_error", "alerta_cpx", "vpn", "onion", "fin")

AYUDA = '''
try:
    from core.sonido_ia import sonar as _sonar_evento
except Exception:
    _sonar_evento = None


def _sonido_evento(clave):
    """Sonido de evento, sutil y opcional. Nunca bloquea ni falla."""
    if _sonar_evento is not None:
        try:
            _sonar_evento(clave)
        except Exception:
            pass
'''


def _sonido(texto):
    viejo = '_ARCHIVOS = {"pnx": "pnx.wav", "xnx": "xnx.wav", "cpx": "cpx.wav"}'
    if '"login_ok": "login_ok.wav"' in texto:
        return texto, []
    if viejo not in texto:
        return None, ["core/sonido_ia.py: no encontré la línea _ARCHIVOS"]
    nuevo = (
        '_ARCHIVOS = {\n'
        '    "pnx": "pnx.wav", "xnx": "xnx.wav", "cpx": "cpx.wav",\n'
        '    "login_ok": "login_ok.wav", "login_error": "login_error.wav",\n'
        '    "alerta_cpx": "alerta_cpx.wav", "vpn": "vpn.wav",\n'
        '    "onion": "onion.wav", "fin": "fin.wav",\n'
        '}'
    )
    texto = texto.replace(viejo, nuevo, 1)
    texto = texto.replace(
        'print("Uso: sonido_ia.py --probar pnx|xnx|cpx")',
        'print("Uso: sonido_ia.py --probar pnx|xnx|cpx|login_ok|login_error|alerta_cpx|vpn|onion|fin")',
        1)
    return texto, ["core/sonido_ia.py: registradas las 6 claves extra"]


def _login(texto):
    if '_sonido_evento("login_ok")' in texto:
        return texto, []
    ancla_import = "from core.auth_manager import AuthManager"
    viejo = (
        "        if success:\n"
        "            self.on_success()\n"
        "        else:\n"
    )
    if ancla_import not in texto or viejo not in texto:
        return None, ["ui/login_frame.py: no encontré import de AuthManager o el bloque if success/else de verify()"]
    texto = texto.replace(ancla_import, ancla_import + "\n" + AYUDA.strip(), 1)
    texto = texto.replace(viejo, (
        "        if success:\n"
        '            _sonido_evento("login_ok")\n'
        "            self.on_success()\n"
        "        else:\n"
        '            _sonido_evento("login_error")\n'
    ), 1)
    return texto, ["ui/login_frame.py: login_ok / login_error en verify()"]


def _notif(texto):
    if '"alerta_cpx"' in texto:
        return texto, []
    viejo = "                _sonar_ia(clave)"
    if viejo not in texto:
        return None, ["ui/widgets/notificacion_ia.py: no encontré _sonar_ia(clave); ¿ya aplicaste aplicar_sonido_scs.py?"]
    texto = texto.replace(
        viejo,
        '                _sonar_ia("alerta_cpx" if _tipo == "seguridad" else clave)',
        1)
    return texto, ["ui/widgets/notificacion_ia.py: alerta_cpx solo en tarjeta de seguridad"]


def _dashboard(texto):
    if "_red_clave_previa" in texto:
        return texto, []
    ancla_import = "import customtkinter as ctk"
    viejo = "                clave,color,texto=estado_tor_vpn()\n"
    if ancla_import not in texto or viejo not in texto:
        return None, ["ui/dashboard_frame.py: no encontré import de customtkinter o clave,color,texto=estado_tor_vpn()"]
    texto = texto.replace(ancla_import, ancla_import + "\n" + AYUDA.strip(), 1)
    texto = texto.replace(viejo, viejo + (
        '                _previa=getattr(self,"_red_clave_previa",None)\n'
        '                if _previa is not None and _previa != clave:\n'
        '                    if ("vpn" in clave) != ("vpn" in _previa):\n'
        '                        _sonido_evento("vpn")\n'
        '                    if clave.startswith("tor") and not _previa.startswith("tor"):\n'
        '                        _sonido_evento("onion")\n'
        '                self._red_clave_previa=clave\n'
    ), 1)
    return texto, ["ui/dashboard_frame.py: vpn/onion solo al cambiar el estado RED"]


def _extras(texto):
    if texto.count('_sonido_evento("fin")') >= 2:
        return texto, []
    ancla_import = "import customtkinter as ctk"
    viejo_auditoria = (
        "            proc.wait()\n"
        "            self._proc_herramienta = None\n"
        "            self.after(0, lambda: self._estado_cancelar(False))\n"
    )
    viejo_herramienta = (
        "            self._proc_herramienta = None\n"
        "            self.after(0, lambda: self._estado_cancelar(False))\n"
        "        except Exception as error:\n"
    )
    if (ancla_import not in texto or viejo_auditoria not in texto
            or viejo_herramienta not in texto):
        return None, ["ui/screens/extras.py: no encontré los cierres de _hilo_auditoria/_hilo_herramienta"]
    texto = texto.replace(ancla_import, ancla_import + "\n" + AYUDA.strip(), 1)
    texto = texto.replace(viejo_auditoria, viejo_auditoria + (
        "            if proc.returncode == 0:\n"
        '                _sonido_evento("fin")\n'
    ), 1)
    texto = texto.replace(viejo_herramienta, (
        "            self._proc_herramienta = None\n"
        "            self.after(0, lambda: self._estado_cancelar(False))\n"
        "            if proc.returncode == 0:\n"
        '                _sonido_evento("fin")\n'
        "        except Exception as error:\n"
    ), 1)
    return texto, ["ui/screens/extras.py: fin al terminar bien en Herramientas/auditorías"]


PARCHES = {
    "sonido": _sonido,
    "login": _login,
    "notif": _notif,
    "dashboard": _dashboard,
    "extras": _extras,
}


def main():
    if not (RAIZ / "main.py").is_file():
        print("FIN: ERROR — córrelo desde la raíz de SCS, donde está main.py")
        return 1
    faltan = [str(p.relative_to(RAIZ)) for p in ARCHIVOS.values()
              if not p.is_file()]
    if faltan:
        print("FIN: ERROR — faltan archivos:", ", ".join(faltan))
        return 1

    # Preflight todo-o-nada: transformar y compilar en memoria primero.
    nuevos, cambios, errores = {}, [], []
    for clave, ruta in ARCHIVOS.items():
        original = ruta.read_text(encoding="utf-8")
        nuevo, notas = PARCHES[clave](original)
        if nuevo is None:
            errores.extend(notas)
            continue
        try:
            compile(nuevo, str(ruta), "exec")
        except SyntaxError as error:
            errores.append(f"{ruta.relative_to(RAIZ)}: no compila tras el parche ({error})")
            continue
        if nuevo != original:
            nuevos[ruta] = nuevo
        cambios.extend(notas)

    if errores:
        print("FIN: ERROR — no toqué ningún archivo:")
        for error in errores:
            print("  [!]", error)
        return 1

    if not nuevos:
        print("  Sin cambios: ya estaba aplicado.")
    else:
        respaldo = Path("/tmp/scs_sonidos_extra_respaldo")
        respaldo.mkdir(exist_ok=True)
        for ruta in nuevos:
            shutil.copy2(ruta, respaldo / str(ruta.relative_to(RAIZ)).replace("/", "__"))
        print(f"Respaldo en {respaldo}/")
        for ruta, nuevo in nuevos.items():
            ruta.write_text(nuevo, encoding="utf-8")
        for cambio in cambios:
            print("  [OK]", cambio)

    for clave in EXTRA:
        wav = RAIZ / "assets" / "sonidos" / f"{clave}.wav"
        print(f"  assets/sonidos/{clave}.wav:", "OK" if wav.is_file() else "FALTA")
    print("Revisa el cambio con: git diff --stat")
    print("FIN: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

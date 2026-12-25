# core/sonido_ia.py — Sonido corto por IA (opcional, APAGADO por defecto)
#
# Copiar a core/sonido_ia.py en SCS y los .wav a assets/sonidos/.
# Tu regla sigue intacta: tarjeta no invasiva, sin robar foco. El sonido
# solo suena si tú lo activas con SCS_SONIDO_IA=1 en el .env de SCS
# (o, más adelante, con el toggle en KERNEL > RED_NEURAL).
#
# Usa paplay (PulseAudio, ya lo tienes): cero instalación, cero carga.
# Nunca bloquea la UI y nunca lanza excepción: si falta paplay o el
# archivo, simplemente no suena.
#
# Prueba manual (esta sí suena aunque esté apagado):
#   python3 core/sonido_ia.py --probar pnx
#   python3 core/sonido_ia.py --probar xnx
#   python3 core/sonido_ia.py --probar cpx

import os
import shutil
import subprocess
import sys
from pathlib import Path

_ARCHIVOS = {
    "pnx": "pnx.wav", "xnx": "xnx.wav", "cpx": "cpx.wav",
    "login_ok": "login_ok.wav", "login_error": "login_error.wav",
    "alerta_cpx": "alerta_cpx.wav", "vpn": "vpn.wav",
    "onion": "onion.wav", "fin": "fin.wav", "salir": "salir.wav",
}


def _ruta(ia):
    nombre = _ARCHIVOS.get(ia)
    if not nombre:
        return None
    # core/sonido_ia.py -> raíz SCS -> assets/sonidos/<ia>.wav
    raiz = Path(__file__).resolve().parents[1]
    for base in (raiz, Path.cwd()):
        ruta = base / "assets" / "sonidos" / nombre
        if ruta.is_file():
            return ruta
    return None


def _activado_en_env():
    """Lee SOLO SCS_SONIDO_IA del .env de la raíz de SCS.

    El .env no se carga solo en el entorno del proceso (chat_brain lo
    lee por su cuenta), así que sin esto poner SCS_SONIDO_IA=1 en el
    .env no activaba nada. No se lee ninguna otra línea: la llave de
    la nube no pasa por este módulo.
    """
    raiz = Path(__file__).resolve().parents[1]
    for base in (raiz, Path.cwd()):
        ruta = base / ".env"
        if not ruta.is_file():
            continue
        try:
            for linea in ruta.read_text(encoding="utf-8", errors="ignore").splitlines():
                linea = linea.strip()
                if linea.startswith("export "):
                    linea = linea[7:].strip()
                if "=" in linea:
                    clave, valor = linea.split("=", 1)
                    if clave.strip() == "SCS_SONIDO_IA":
                        return valor.strip().strip("'\"") == "1"
        except OSError:
            return False
        break
    return False


def activado():
    if "SCS_SONIDO_IA" in os.environ:
        return os.environ["SCS_SONIDO_IA"] == "1"
    return _activado_en_env()


def sonar(ia, forzar=False):
    """Reproduce el tono de la IA sin bloquear. Devuelve True si sonó."""
    if not forzar and not activado():
        return False
    ruta = _ruta(ia)
    paplay = shutil.which("paplay")
    if ruta is None or not paplay:
        return False
    try:
        subprocess.Popen(
            [paplay, str(ruta)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        return True
    except OSError:
        return False


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "--probar" and args[1] in _ARCHIVOS:
        ok = sonar(args[1], forzar=True)
        print("FIN: OK" if ok else "FIN: ERROR (falta paplay o el .wav en assets/sonidos/)")
        raise SystemExit(0 if ok else 1)
    print("Uso: sonido_ia.py --probar pnx|xnx|cpx|login_ok|login_error|alerta_cpx|vpn|onion|fin|salir")

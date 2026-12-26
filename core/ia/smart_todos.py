#!/usr/bin/env python3
# PNX-UNIFICADO-V1
"""SMART completo: una sola elevacion pkexec para todos los discos.

La UI lanza: pkexec python3 core/smart_todos.py /dev/sda /dev/sdb ...
Este proceso ya elevado recorre cada disco con smartctl absoluto.
Dispositivos validados por regex; sin shell. Estados separados:
OK / NO INSTALADO / SIN PERMISO / ERROR / ATENCION.
Exit 0 sano, 2 atencion SMART, 3 no instalado/sin permiso.
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
try:
    from core.registro.registro_chequeos import resolver_herramienta
except Exception:
    resolver_herramienta = lambda n: None  # noqa: E731

DEV_OK = re.compile(r"^/dev/(sd[a-z]+|nvme\d+n\d+|mmcblk\d+)$")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    devs = [d for d in argv if DEV_OK.match(d)]
    if not devs:
        print("[..] SIN PERMISO: sin discos fisicos validados.")
        return 3
    smartctl = resolver_herramienta("smartctl")
    if not smartctl:
        print("[..] NO INSTALADO: smartctl ausente en PATH y /usr/sbin; "
              "verifica smartmontools.")
        print("PASO 1: Instalar smartmontools desde el repositorio "
              "oficial de Debian.")
        return 3
    print("[..] SMART: herramienta detectada en %s." % smartctl)
    atencion = False
    for dev in devs:
        try:
            proc = subprocess.run([smartctl, "-H", "-A", dev],
                                  capture_output=True, text=True,
                                  timeout=60, stdin=subprocess.DEVNULL)
        except Exception as exc:
            print("[..] ERROR: SMART %s no termino (%s)."
                  % (dev, type(exc).__name__))
            atencion = True
            continue
        salida = proc.stdout + proc.stderr
        # Bits smartctl: 0 ok; bit3 (8) FAIL salud; bit4/5 errores log.
        if "FAILED" in salida or proc.returncode & 8:
            print("[!!] SMART %s: salud FAILED. Respalda ya y pide plan "
                  "a PrimeNodeX." % dev)
            atencion = True
        elif proc.returncode == 0:
            print("[OK] SMART %s: salud aprobada." % dev)
        elif proc.returncode & 2:
            print("[..] SIN PERMISO: SMART %s no se pudo abrir "
                  "(codigo %d)." % (dev, proc.returncode))
        else:
            print("[..] NO VALIDADO: SMART %s codigo %d; no cuenta "
                  "como sano ni peligro." % (dev, proc.returncode))
        for linea in salida.splitlines():
            if any(k in linea for k in ("Reallocated", "Pending",
                                        "Uncorrectable", "Temperature")):
                print("     %s" % linea.strip())
    print("FIN: ATENCION" if atencion else "FIN: OK")
    return 2 if atencion else 0


if __name__ == "__main__":
    raise SystemExit(main())

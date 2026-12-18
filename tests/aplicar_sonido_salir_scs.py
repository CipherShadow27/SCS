#!/usr/bin/env python3
# aplicar_sonido_salir_scs.py — BigShadow Labs / SCS
#
# Cierra el ciclo de sonidos de esta fase SIN reemplazar archivos:
#   salir -> ui/dashboard_frame.py, al inicio de _salir(), antes de
#            detener el asistente y volver al login / cerrar.
# Y registra la clave "salir" en core/sonido_ia.py (_ARCHIVOS),
# porque sonar("salir") sin registro no suena nunca.
# Respeta el toggle SCS_SONIDO_IA del .env (apagado por defecto):
# con el sonido apagado, Salir se comporta igual que siempre.
#
# Requisito: los sonidos extra ya conectados (login_ok, login_error,
# alerta_cpx, vpn, onion, fin) y salir.wav en assets/sonidos/.
# Si falta ese estado, no toca ningún archivo y te dice qué falta.
#
# Uso, desde la raíz de SCS (donde está main.py):
#   python3 aplicar_sonido_salir_scs.py
#
# Idempotente y todo-o-nada: si falta un anchor, no escribe nada.
# Antes de tocar, respalda en /tmp/scs_sonido_salir_respaldo/.
# Después: git diff --stat

import shutil
import sys
from pathlib import Path

RAIZ = Path.cwd()

ARCHIVOS = {
    "sonido": RAIZ / "core" / "sonido_ia.py",
    "dashboard": RAIZ / "ui" / "dashboard_frame.py",
}


def _sonido(texto):
    if '"salir": "salir.wav"' in texto:
        return texto, []
    viejo = '    "onion": "onion.wav", "fin": "fin.wav",\n}'
    uso_viejo = (
        'print("Uso: sonido_ia.py --probar '
        'pnx|xnx|cpx|login_ok|login_error|alerta_cpx|vpn|onion|fin")'
    )
    if viejo not in texto or uso_viejo not in texto:
        return None, [
            "core/sonido_ia.py: no encontré las claves extra "
            "(onion/fin) o la línea de Uso; ¿ya aplicaste "
            "aplicar_sonidos_extra_scs.py?"
        ]
    texto = texto.replace(
        viejo,
        '    "onion": "onion.wav", "fin": "fin.wav", "salir": "salir.wav",\n}',
        1,
    )
    texto = texto.replace(
        uso_viejo,
        'print("Uso: sonido_ia.py --probar '
        'pnx|xnx|cpx|login_ok|login_error|alerta_cpx|vpn|onion|fin|salir")',
        1,
    )
    return texto, ["core/sonido_ia.py: registrada la clave salir"]


def _dashboard(texto):
    if '_sonido_evento("salir")' in texto:
        return texto, []
    if "def _sonido_evento(clave):" not in texto:
        return None, [
            "ui/dashboard_frame.py: no encontré _sonido_evento; "
            "¿ya aplicaste aplicar_sonidos_extra_scs.py?"
        ]
    viejo = (
        "    def _salir(self):\n"
        "        # Vuelve al login si la app lo permite, "
        "si no cierra la ventana.\n"
    )
    if viejo not in texto:
        return None, [
            "ui/dashboard_frame.py: no encontré el inicio de _salir()"
        ]
    texto = texto.replace(
        viejo,
        viejo + '        _sonido_evento("salir")\n',
        1,
    )
    return texto, [
        "ui/dashboard_frame.py: salir al inicio de _salir(), "
        "antes de volver al login / cerrar"
    ]


PARCHES = {
    "sonido": _sonido,
    "dashboard": _dashboard,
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
            errores.append(
                f"{ruta.relative_to(RAIZ)}: no compila tras el parche ({error})"
            )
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
        respaldo = Path("/tmp/scs_sonido_salir_respaldo")
        respaldo.mkdir(exist_ok=True)
        for ruta in nuevos:
            shutil.copy2(
                ruta,
                respaldo / str(ruta.relative_to(RAIZ)).replace("/", "__"),
            )
        print(f"Respaldo en {respaldo}/")
        for ruta, nuevo in nuevos.items():
            ruta.write_text(nuevo, encoding="utf-8")
        for cambio in cambios:
            print("  [OK]", cambio)

    wav = RAIZ / "assets" / "sonidos" / "salir.wav"
    print("  assets/sonidos/salir.wav:", "OK" if wav.is_file() else "FALTA")
    print("Revisa el cambio con: git diff --stat")
    print("FIN: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""
BIGSHADOW LABS | SCS_App — Ejecución con root vía pkexec
=========================================================
Copia este archivo a:  core/ejecutar_root.py

Para qué sirve
--------------
SCS corre como tu usuario normal. Cuando un script necesita root
(firewall, MAC, servicios), no se puede teclear la contraseña de
sudo en la terminal embebida, porque su stdin está cerrado.

La forma correcta en Debian/XFCE es pkexec: abre la ventana
gráfica de Polkit, tú pones tu contraseña ahí, y el script corre
como root. SCS nunca ve ni guarda tu contraseña.

Regla para todo SCS, de aquí en adelante:
- Lectura (estado, análisis, checks): bash directo, sin root.
- Acción que toca red/firewall/sistema: confirmación en la UI
  primero, luego pkexec + script + modo + --confirmar.
- El script en bash también exige root + --confirmar, así aunque
  alguien lo lance suelto sin confirmar, no hace nada.

Uso desde cualquier pantalla:
    from core.sistema.ejecutar_root import comando_pkexec, pkexec_disponible
    comando = comando_pkexec(ruta_script, "lockdown", "--confirmar")
    # comando = ["pkexec", "bash", "/ruta/script.sh", "lockdown", "--confirmar"]

Códigos de salida de pkexec:
    126 = cancelaste la ventana de contraseña
    127 = no autorizado o pkexec no pudo autenticar
    otro = código que devolvió el script ya como root
"""

import shutil


def pkexec_disponible():
    """True si pkexec existe en el sistema."""
    return shutil.which("pkexec") is not None


def comando_pkexec(ruta_script, *args):
    """Comando listo para subprocess: pkexec bash <script> <args...>

    ROLES-BD-V1: acciones root solo FIXER (scripts.root), aunque
    GHOST tenga laboratorio. pkexec sigue pidiendo la contraseña
    del sistema; SCS nunca la ve."""
    try:
        from core import sesion as _sesion_roles
        permitido = _sesion_roles.tiene_permiso("scripts.root")
    except Exception:
        permitido = False
    if not permitido:
        raise PermissionError("Requiere FIXER: acciones root solo FIXER.")
    return ["pkexec", "bash", str(ruta_script), *args]


def mensaje_codigo_pkexec(codigo):
    """Texto claro para la terminal según el código de pkexec."""
    if codigo == 126:
        return "Cancelaste la ventana de contraseña. No se ejecutó nada."
    if codigo == 127:
        return "No autorizado. pkexec no pudo autenticar, no se ejecutó nada."
    return None

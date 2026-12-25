"""
BIGSHADOW LABS | SCS_App — Scripts reales, Fase 1
==================================================
Registro de los scripts .sh tipo Terminal que corren de verdad
en la terminal embebida de cada módulo, con Inicializar.

Copia este archivo a:  core/scripts_fase1.py
(va en core/, junto a script_executor.py)

Cómo funciona
--------------
- Cada módulo (pnx.py / xnx.py / cpx.py) lee su lista de aquí
  con scripts_para("pnx" | "xnx" | "cpx") y corre los scripts
  en orden, con bash, en un hilo aparte, mostrando la salida
  en vivo en su terminal. Si un script no existe, NO finge
  éxito: marca ERROR y sale la tarjeta de PrimeNodeX.
- Los scripts deben terminar solos: sin pedir nada por teclado
  y sin pedir contraseña de sudo. La terminal embebida solo
  muestra salida, no acepta entrada (stdin está cerrado).
- Rutas relativas a la raíz del repositorio; se resuelven
  desde la ubicación de este archivo, sin rutas absolutas
  de una máquina concreta.

Chequeo antes de instalar en SCS (en Debian, en terminal):
    cd <raíz-del-repo-SCS>
    python3 core/scripts_fase1.py

Te imprime EXISTE / FALTA por cada script, con la ruta buscada.
Si algo sale FALTA, dime la ruta correcta y lo corrijo aquí,
antes de que la pantalla lo marque como error.

Trinity con scripts reales (2026-12-11):
  PRI: scs_pnx_analyze_system.sh (lectura, deja un plan)
  XEN: scs_xnx_check_cpu/ram/intrusions.sh (lectura)
  CYP: scs_cpx_guard.sh, un solo script, status/analyze en
       lectura y acciones con confirmación UI + pkexec
Fuera de Fase 1, a propósito:
  - scs_cpx_lockdown.sh: ¿necesita sudo? Sin confirmar, no entra.
  - send_alert_primenodex.sh: ¿solo imprime o abre ventana?
  - monitor_whats.py y xentinelx-core.py (en tus notas, líneas
    240-242): son `sudo python3`, no .sh de terminal, quedan
    para Fase 2 / definir, no entran en Fase 1.
  - menu_*.sh, banners, glitch, diálogo GUI: no caben en la
    terminal embebida, son Fase 2 (botones dentro de SCS).
  - camhawk / camphish: laboratorio, solo admin, fuera de SCS.
"""

from pathlib import Path

# Bases donde buscar las rutas relativas de la tabla.
BASES = [
    Path(__file__).resolve().parents[1],  # raíz del repo (core/ -> SCS/)
    Path.cwd(),
]

# (nombre, ruta relativa a la raíz del repo, qué hace, dudosa)
_FASE1 = {
    "pnx": [
        # PrimeNodeX no tenía scripts: era el menú de las otras
        # dos. Su script es analizar la tostadora y dejar un plan.
        ("scs_pnx_analyze_system.sh",
         "TrinityOX/pnx/bio_chassis/scs_pnx_analyze_system.sh",
         "Analizar la tostadora: sistema, discos, actualizaciones, servicios y plan (lectura)", False),
    ],
    "xnx": [
        # Homologados 2026-12-11, prefijo scs_ del proyecto.
        ("scs_xnx_check_cpu.sh",
         "TrinityOX/xnx/neural_net/scs_xnx_check_cpu.sh",
         "Checar CPU", False),
        ("scs_xnx_check_ram.sh",
         "TrinityOX/xnx/neural_net/scs_xnx_check_ram.sh",
         "Checar RAM", False),
        ("scs_xnx_check_intrusions.sh",
         "TrinityOX/xnx/neural_net/scs_xnx_check_intrusions.sh",
         "Analiza la red, intrusos", False),
    ],
    "cpx": [
        # CypherX es un solo script (confirmado 2026-12-11); en SCS
        # solo corren sus modos de lectura estado/analisis. Las
        # acciones piden root + --confirmar y quedan fuera hasta
        # decidir botones con pkexec o solo terminal.
        ("scs_cpx_guard.sh",
         "TrinityOX/cpx/scs_cpx_guard.sh",
         "Protocolo BSL: estado de TOR, Privoxy, firewall y red (lectura)", False),
    ],
}

TIMEOUT_SEG = 120  # por script; si tarda más, se detiene y marca error


def resolver(ruta_relativa):
    """Busca la ruta en las bases conocidas. Devuelve Path o None."""
    ruta = Path(ruta_relativa)
    if ruta.is_absolute() and ruta.is_file():
        return ruta
    for base in BASES:
        candidato = base / ruta
        if candidato.is_file():
            return candidato
    return None


def scripts_para(modulo):
    """Lista de scripts de Fase 1 para 'pnx', 'xnx' o 'cpx'.

    Cada uno es un dict: nombre, ruta (la de la tabla),
    ruta_resuelta (Path o None), descripcion, dudosa.
    """
    salida = []
    for nombre, ruta, descripcion, dudosa in _FASE1.get(modulo, []):
        salida.append({
            "nombre": nombre,
            "ruta": ruta,
            "ruta_resuelta": resolver(ruta),
            "descripcion": descripcion,
            "dudosa": dudosa,
        })
    return salida


def revisar():
    """Chequeo para terminal: (modulo, nombre, existe, ruta)."""
    filas = []
    for modulo in ("pnx", "xnx", "cpx"):
        for s in scripts_para(modulo):
            filas.append((modulo, s["nombre"], s["ruta_resuelta"] is not None,
                          str(s["ruta_resuelta"] or s["ruta"]), s["dudosa"]))
    return filas


if __name__ == "__main__":
    print("SCS_App — Scripts reales, Fase 1 — chequeo de rutas\n")
    faltan = 0
    for modulo, nombre, existe, ruta, dudosa in revisar():
        marca = "EXISTE" if existe else "FALTA  "
        aviso = "  (ruta dudosa, se cortaba en la foto)" if dudosa and not existe else ""
        print(f"[{modulo}] {marca} {nombre}{aviso}")
        print(f"         {ruta}")
        if not existe:
            faltan += 1
    print()
    if faltan:
        print(f"{faltan} script(s) no encontrados. Corrige la ruta en "
              "core/scripts_fase1.py y vuelve a correr este chequeo.")
    else:
        print("Todos los scripts de Fase 1 existen. Ya se pueden conectar "
              "en SCS con Inicializar.")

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
- Rutas: las de tus notas (Notes_CypherX, archivo completo recibido
  2026-12-07), relativas a /bsl-sctx. Corregidas 2026-12-07 según
  las líneas 238 y 250 de tus notas:
  check_intrusions_xentinelx.sh (con "sions", no "intrusos") y
  host_cente_cypherx.sh (sin la "r" final, no "host_centre").
  Ya no hay rutas dudosas en Fase 1.

Chequeo antes de instalar en SCS (en Debian, en terminal):
    cd /bsl-sctx/SCS
    python3 core/scripts_fase1.py

Te imprime EXISTE / FALTA por cada script, con la ruta buscada.
Si algo sale FALTA, dime la ruta correcta y lo corrijo aquí,
antes de que la pantalla lo marque como error.

Trinity con scripts reales (2026-12-11):
  PRI: scs_analizar_tostadora_primenodex.sh (lectura, deja un plan)
  XEN: scs_check_cpu / ram / intrusions_xentinelx.sh (lectura)
  CYP: scs_phd_cypherx.sh, un solo script, estado/analisis en
       lectura y acciones con confirmación UI + pkexec
Fuera de Fase 1, a propósito:
  - conx_cypherx.sh: ¿necesita sudo? Sin confirmar, no entra.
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
    Path("/bsl-sctx"),
    Path.cwd(),
    Path(__file__).resolve().parents[1],  # raíz del proyecto (core/ -> SCS/)
    Path(__file__).resolve().parents[2],
]

# (nombre, ruta relativa a /bsl-sctx, qué hace, ruta dudosa)
_FASE1 = {
    "pnx": [
        # PrimeNodeX no tenía scripts: era el menú de las otras
        # dos. Su script es analizar la tostadora y dejar un plan.
        ("scs_analizar_tostadora_primenodex.sh",
         "SCS/TrinityOX/pnx/scs_analizar_tostadora_primenodex.sh",
         "Analizar la tostadora: sistema, discos, actualizaciones, servicios y plan (lectura)", False),
    ],
    "xnx": [
        # Homologados 2026-12-11, prefijo scs_ del proyecto.
        ("scs_check_cpu_xentinelx.sh",
         "SCS/TrinityOX/xnx/scs_check_cpu_xentinelx.sh",
         "Checar CPU", False),
        ("scs_check_ram_xentinelx.sh",
         "SCS/TrinityOX/xnx/scs_check_ram_xentinelx.sh",
         "Checar RAM", False),
        ("scs_check_intrusions_xentinelx.sh",
         "SCS/TrinityOX/xnx/scs_check_intrusions_xentinelx.sh",
         "Analiza la red, intrusos", False),
    ],
    "cpx": [
        # CypherX es un solo script (confirmado 2026-12-11); en SCS
        # solo corren sus modos de lectura estado/analisis. Las
        # acciones piden root + --confirmar y quedan fuera hasta
        # decidir botones con pkexec o solo terminal.
        ("scs_phd_cypherx.sh",
         "SCS/TrinityOX/cpx/scs_phd_cypherx.sh",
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

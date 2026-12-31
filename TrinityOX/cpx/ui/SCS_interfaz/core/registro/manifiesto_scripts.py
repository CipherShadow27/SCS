# OPT-P1-V1 manifiesto unico de scripts SCS (solo lectura).
"""Agrega las fuentes existentes en una sola lista declarada.

Cada entrada: clave, ia, etiqueta, ruta, permiso, entrada,
timeout_s y fuente (de que registro vino). Sin entrada
declarada no hay entrada en catalogo: el siguiente script
se declara en su registro y aparece aqui automaticamente.
duplicados() avisa rutas declaradas en mas de una fuente,
que era el sintoma "no encontrado o duplicado segun la puerta".
"""
from pathlib import Path


def _desde_chequeos():
    salida = []
    try:
        from core.registro.registro_chequeos import CHEQUEOS
    except Exception:
        return salida
    for c in CHEQUEOS:
        salida.append({
            "clave": c[0], "ia": c[1], "etiqueta": c[2],
            "ruta": c[4], "permiso": c[6], "entrada": c[8],
            "timeout_s": c[9], "fuente": "registro_chequeos",
        })
    return salida


def _desde_fase1():
    salida = []
    try:
        from core.registro.scripts_fase1 import scripts_para, TIMEOUT_SEG
    except Exception:
        return salida
    for ia in ("pnx", "xnx", "cpx"):
        for s in scripts_para(ia):
            salida.append({
                "clave": Path(s["nombre"]).stem, "ia": ia,
                "etiqueta": s["descripcion"], "ruta": s["ruta"],
                "permiso": "modules.run", "entrada": "ninguna",
                "timeout_s": TIMEOUT_SEG, "fuente": "scripts_fase1",
            })
    return salida


def _desde_trinity():
    salida = []
    try:
        from core.registro.trinity_scripts import BUNDLES, LAB
    except Exception:
        return salida
    for bundle, (ia_nombre, permiso, scripts) in BUNDLES.items():
        ia = {"XentinelX": "xnx", "CypherX": "cpx"}.get(ia_nombre, bundle)
        for nombre, ruta, codename in scripts:
            salida.append({
                "clave": Path(nombre).stem, "ia": ia,
                "etiqueta": codename, "ruta": ruta,
                "permiso": permiso, "entrada": "ninguna",
                "timeout_s": 180, "fuente": "trinity_scripts",
            })
    for nombre, (codename, permiso) in LAB.items():
        salida.append({
            "clave": Path(nombre).stem, "ia": "lab",
            "etiqueta": codename, "ruta": nombre,
            "permiso": permiso, "entrada": "declarada en UTIL_DECK",
            "timeout_s": 180, "fuente": "trinity_scripts",
        })
    return salida


def manifiesto(ia=None):
    """Lista unica declarada; filtra por ia si se pide."""
    entradas = _desde_chequeos() + _desde_fase1() + _desde_trinity()
    if ia:
        entradas = [e for e in entradas if e["ia"] == ia]
    return entradas


def duplicados():
    """Rutas declaradas en mas de una fuente: {ruta: [fuentes]}."""
    por_ruta = {}
    for e in manifiesto():
        por_ruta.setdefault(e["ruta"], []).append(e["fuente"])
    return {r: f for r, f in por_ruta.items() if len(set(f)) > 1}


if __name__ == "__main__":
    for e in manifiesto():
        print(e["ia"], e["clave"], e["ruta"], e["permiso"], e["fuente"])
    dup = duplicados()
    print("Duplicados entre fuentes:", dup if dup else "ninguno")

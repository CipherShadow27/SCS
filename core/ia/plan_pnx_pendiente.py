# TARJETA-PLAN-PNX-V1
"""Ultimo plan PrimeNodeX guardado: lectura para tarjeta y reanudado.

Solo lectura y sin ejecutar nada: mira los planes guardados en el
expediente del usuario de sesion (data/expedientes/<usuario>/pnx/
*__plan.json, los que escribe core.expediente.Expediente.
guardar_plan) y devuelve el mas reciente valido de la zona PNX.

Reglas, las mismas que ya aplicaba la pantalla PNX al reanudar:
- Solo pasos con ia="pnx"; un plan mezclado de antes (pasos de
  XNX/CPX o sin origen) no se anuncia ni se reanuda.
- El ultimo plan manda: si cerro completo o limpio, no resucita
  un plan viejo que hubiera quedado pendiente.
- Pendiente = hay pasos y el indice guardado no llego al final.
  Completo, limpio, corrupto o ausente = silencio, nunca se
  inventa un aviso ni un OK.
- No crea carpetas ni archivos al leer y no devuelve evidencia
  cruda: el mensaje de la tarjeta solo lleva paso, total y
  titulo del paso actual.
"""
import json
import re
from pathlib import Path


def _seguro(texto):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_",
                  str(texto or "general"))[:80] or "general"


def usuario_sesion():
    """Usuario de la sesion SCS o None (sin sesion no hay aviso)."""
    try:
        from core import sesion as _s
    except Exception:
        return None
    for nombre in ("usuario", "usuario_actual", "username"):
        funcion = getattr(_s, nombre, None)
        if callable(funcion):
            try:
                valor = funcion()
            except Exception:
                valor = None
            if valor:
                return str(valor)
    valor = getattr(_s, "USUARIO", None) or getattr(
        _s, "usuario_actual", None)
    return str(valor) if valor else None


def _carpeta_expedientes(base=None):
    if base is not None:
        return Path(base)
    # core/plan_pnx_pendiente.py -> raiz de SCS.
    return Path(__file__).resolve().parents[1] / "data" / "expedientes"


def _normalizar(guardado):
    """Plan guardado -> dict util, o None si no es de la zona PNX."""
    if not isinstance(guardado, dict):
        return None
    datos = guardado.get("datos")
    if not isinstance(datos, dict):
        return None
    if datos.get("ia_pantalla") not in (None, "pnx"):
        return None
    checklist = datos.get("checklist") or []
    pasos = [dict(p) for p in checklist
             if isinstance(p, dict) and p.get("ia") == "pnx"]
    if checklist and not pasos:
        return None  # mezclado o ajeno: no se anuncia ni reanuda
    for i, paso in enumerate(pasos):
        paso["paso"] = i + 1
    datos = dict(datos)
    datos["checklist"] = pasos
    datos["resumen"] = [r for r in datos.get("resumen", [])
                        if isinstance(r, dict) and r.get("ia") == "pnx"]
    datos["ia_pantalla"] = "pnx"
    try:
        indice = int(guardado.get("paso_actual", 0))
    except Exception:
        indice = 0
    indice = max(0, min(indice, len(pasos)))
    return {
        "datos": datos,
        "pasos": pasos,
        "indice": indice,
        "total": len(pasos),
        "pendientes": len(pasos) - indice,
        "actual": pasos[indice] if indice < len(pasos) else None,
        "pendiente": indice < len(pasos),
        "guardado": guardado.get("guardado"),
    }


def leer_ultimo_plan(usuario=None, base=None):
    """Ultimo plan PNX valido del usuario, o None. Solo lectura."""
    usuario = usuario or usuario_sesion()
    if not usuario:
        return None
    carpeta = _carpeta_expedientes(base) / _seguro(usuario) / "pnx"
    if not carpeta.is_dir():
        return None
    try:
        archivos = sorted(
            carpeta.glob("*__plan.json"),
            key=lambda p: (p.stat().st_mtime, p.name), reverse=True)
    except Exception:
        return None
    for ruta in archivos:
        try:
            guardado = json.loads(ruta.read_text(encoding="utf-8"))
        except Exception:
            continue  # corrupto: no tapa un plan valido anterior
        plan = _normalizar(guardado)
        if plan is not None:
            plan["plan"] = ruta.name[:-len("__plan.json")]
            return plan
    return None


def plan_pendiente(usuario=None, base=None):
    """El ultimo plan solo si le quedan pasos; si no, None."""
    plan = leer_ultimo_plan(usuario=usuario, base=base)
    if plan is not None and plan["pendiente"]:
        return plan
    return None


def mensaje_tarjeta(plan):
    """Aviso corto de PrimeNodeX: paso, total y titulo, sin evidencia."""
    actual = (plan or {}).get("actual") or {}
    titulo = str(actual.get("titulo", "")).strip()[:90]
    mensaje = ("Quedó un plan pendiente: vas en el paso %s de %s"
               % (plan["indice"] + 1, plan["total"]))
    if titulo:
        mensaje += " — " + titulo
    mensaje += (". Retómalo cuando decidas; verifica antes de "
                "tocar nada, puede ser un falso positivo.")
    return mensaje

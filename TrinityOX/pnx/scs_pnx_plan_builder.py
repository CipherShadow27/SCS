#!/usr/bin/env python3
# ============================================================
#  Archivo:     scs_pnx_plan_builder.py
#  Descripción: Consolidador puro de PrimeNodeX. Transforma
#               eventos del bus (PNX/XNX/CPX) en checklist
#               accionable para el panel guiado, sin re-ejecutar.
#  Autor:       CypherWolf / BigShadow Labs
#  Ruta:        TrinityOX/pnx/scs_pnx_plan_builder.py
# ============================================================

import sys
import json
from datetime import datetime


def consolidar(eventos: list) -> dict:
    """
    Recibe la lista de eventos de pnx_bridge.py y arma el diccionario
    exacto que consume PNXGuidedAuditFrame y pnx_bridge.plan_datos().
    """
    eventos = list(eventos or [])
    resumen = []
    checklist = []
    paso_num = 1
    tiene_atencion = False
    tiene_no_validado = False
    penalizacion = 0

    for ev in eventos:
        etiqueta = ev.get("etiqueta", ev.get("clave", "Módulo"))
        estado = ev.get("estado", "ok")
        hallazgos = ev.get("hallazgos") or []
        beneficio = ev.get("beneficio") or "visibilidad del estado real"
        clave = ev.get("clave", "")

        marca = "En orden" if estado == "ok" else (
            "Requiere atención" if estado in ("atencion", "error") else "Sin validar"
        )
        resumen.append({
            "etiqueta": etiqueta,
            "estado": estado,
            "marca": marca,
            "beneficio": beneficio,
            # PLAN-POR-PANTALLA-V3 origen del hallazgo: la
            # pantalla duena se reconoce sin adivinar textos.
            "ia": ev.get("ia"),
            "clave": clave
        })

        if estado in ("atencion", "error"):
            tiene_atencion = True
            penalizacion += 20
            accion_ui = "smart_full" if "smart" in " ".join(hallazgos).lower() else None
            checklist.append({
                "paso": paso_num,
                "titulo": f"Atender hallazgo en {etiqueta}",
                "texto": f"PrimeNodeX detectó un punto que requiere revisión en {etiqueta.lower()}.",
                "evidencia": [h.replace("[!!]", "").strip() for h in hallazgos],
                "accion_ui": accion_ui,
                "pide_resultado": False,
                "ia": ev.get("ia"),
                "clave": clave
            })
            paso_num += 1

        elif estado == "no_validado":
            tiene_no_validado = True
            penalizacion += 5
            es_smart = "smart" in " ".join(hallazgos).lower() or clave == "pnx_discos"
            checklist.append({
                "paso": paso_num,
                "titulo": f"Completar validación: {etiqueta}",
                "texto": "No es un fallo confirmado; falta permiso o lectura directa para cerrar el dictamen.",
                "evidencia": [h.replace("[..]", "").strip() for h in hallazgos],
                "accion_ui": "smart_full" if es_smart else None,
                "pide_resultado": True,
                "ia": ev.get("ia"),
                "clave": clave
            })
            paso_num += 1

    # Si todo estuvo en orden, dejar siempre al menos 1 paso de mantenimiento preventivo
    if not checklist:
        checklist.append({
            "paso": 1,
            "titulo": "Mantener postura y monitoreo activo",
            "texto": "Todos los chequeos evaluados están limpios. PrimeNodeX no detecta tareas urgentes.",
            "evidencia": ["Sin alertas activas ni pendientes críticos en esta sesión."],
            "accion_ui": None,
            "pide_resultado": False,
            "ia": eventos[0].get("ia") if eventos else None,
            "clave": None
        })

    # Calcular índice solo si hubo evidencia validada
    validados = [e for e in eventos if e.get("estado") in ("ok", "atencion")]
    if validados:
        indice = max(0, 100 - penalizacion)
        indice_motivo = "calculado sobre evidencia validada"
    else:
        indice = None
        indice_motivo = "faltan chequeos validados"

    estado_global = "ATENCION" if tiene_atencion else ("NO_VALIDADO" if tiene_no_validado else "OK")

    return {
        "modulo": "PrimeNodeX",
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "estado": estado_global,
        "atencion": tiene_atencion,
        "indice": indice,
        "indice_motivo": indice_motivo,
        "resumen": resumen,
        "checklist": checklist
    }


def lineas_plan(datos: dict) -> list:
    """Convierte el diccionario consolidado en líneas planas para terminal embebida."""
    salida = ["=== PrimeNodeX | Plan de la manada ==="]
    for item in datos.get("checklist", []):
        salida.append(f"PASO {item['paso']}: {item['titulo']} — {item['texto']}")
    salida.append("FIN: OK")
    return salida


if __name__ == "__main__":
    # Permite probarlo desde terminal pasando eventos JSON por stdin o vacío
    try:
        raw = sys.stdin.read().strip()
        evs = json.loads(raw) if raw else []
    except Exception:
        evs = []
    res = consolidar(evs)
    if "--json" in sys.argv:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        for l in lineas_plan(res):
            print(l)

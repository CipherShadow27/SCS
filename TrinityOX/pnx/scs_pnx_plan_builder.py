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

        # DISK-PNX-V1 discos/SMART con evidencia estructurada:
        # un paso por codigo relevante, con precaucion de
        # falso positivo (sectores viejos estables, temperatura
        # por carga, I/O de un medio removible). Automatizar
        # SMART completo solo cuando falta la lectura con root;
        # un hallazgo ya leido no se repite a ciegas.
        if clave == "pnx_discos" and estado in (
                "atencion", "error", "no_validado") and (
                ev.get("evidencia_estructurada")
                or ev.get("resultado_estado")):
            if estado == "no_validado":
                tiene_no_validado = True
                penalizacion += 5
            else:
                tiene_atencion = True
                penalizacion += 20
            _titulos_disk = {
                "disk.smart_health": "Respaldar disco con SMART en fallo",
                "disk.smart_sectors": "Respaldar y vigilar sectores del disco",
                "disk.smart_temperature": "Revisar temperatura del disco",
                "disk.space_pressure": "Liberar espacio en partición",
                "disk.io_errors": "Verificar errores I/O del disco",
            }
            _relevante = [
                e for e in (ev.get("evidencia_estructurada") or [])
                if isinstance(e, dict) and (
                    e.get("severity") in ("medium", "high")
                    or str(e.get("code", "")).endswith(
                        "_unavailable")
                    or str(e.get("code", "")).endswith(
                        "_not_installed"))]
            if not _relevante:
                _relevante = [{"code": "", "summary": "",
                               "detail": ""}]
            for _e in _relevante:
                _codigo = str(_e.get("code") or "")
                _accion = None
                if _codigo.endswith("_not_installed"):
                    _titulo = "Instalar smartmontools"
                    _texto = (
                        "No es un fallo del disco: falta la "
                        "herramienta para leer SMART. Instala "
                        "smartmontools desde el repositorio "
                        "oficial de Debian y repite SMART "
                        "completo; confirma hecho solo tras "
                        "verificar, o deja pendientes y retómalo "
                        "cuando tú decidas.")
                elif estado == "no_validado" or _codigo.endswith(
                        "_unavailable"):
                    _titulo = "Completar validación SMART"
                    _texto = (
                        "No es un fallo confirmado: falta la "
                        "lectura directa de SMART para cerrar el "
                        "dictamen. Automatizar pide la contraseña "
                        "del sistema una sola vez para todos los "
                        "discos (solo FIXER); si no es el momento, "
                        "deja pendientes y retómalo cuando tú "
                        "decidas.")
                    _accion = "smart_full"
                elif _codigo in ("disk.smart_health",
                                 "disk.smart_sectors"):
                    _titulo = _titulos_disk[_codigo]
                    _texto = (
                        "Precaución: verifica el respaldo antes "
                        "de tocar nada; sectores viejos y "
                        "estables no son lo mismo que unos que "
                        "crecen, pero un dictamen SMART en fallo "
                        "no se ignora. Nada se formatea ni se "
                        "borra a ciegas. Confirma hecho solo tras "
                        "verificar el respaldo, o deja pendientes "
                        "y retómalo cuando tú decidas.")
                elif _codigo == "disk.smart_temperature":
                    _titulo = _titulos_disk[_codigo]
                    _texto = (
                        "Precaución: puede ser carga momentánea "
                        "o ventilación, no daño confirmado. "
                        "Verifica la temperatura en reposo antes "
                        "de concluir. Confirma hecho solo tras "
                        "verificar, o deja pendientes y retómalo "
                        "cuando tú decidas.")
                elif _codigo == "disk.space_pressure":
                    _titulo = _titulos_disk[_codigo]
                    _texto = (
                        "Precaución: verifica qué ocupa el "
                        "espacio antes de borrar nada a ciegas; "
                        "temporales y caché primero, datos de la "
                        "manada no. Confirma hecho solo tras "
                        "verificar, o deja pendientes y retómalo "
                        "cuando tú decidas.")
                else:
                    _titulo = _titulos_disk.get(
                        _codigo, "Revisar hallazgo de discos")
                    _texto = (
                        "Precaución: puede ser un falso "
                        "positivo o un medio removible; verifica "
                        "qué dispositivo dio el error antes de "
                        "concluir daño y respalda lo importante. "
                        "Confirma hecho solo tras verificar, o "
                        "deja pendientes y retómalo cuando tú "
                        "decidas.")
                _evidencia = [
                    ("%s — %s" % (_e.get("summary") or "",
                                  _e.get("detail") or "")
                     ).strip(" —")] if (_e.get("summary")
                                        or _e.get("detail")) else \
                    [h.replace("[!!]", "").replace("[..]", "")
                     .strip() for h in hallazgos]
                checklist.append({
                    "paso": paso_num,
                    "titulo": _titulo,
                    "texto": _texto,
                    "evidencia": _evidencia,
                    "accion_ui": _accion,
                    "pide_resultado": True,
                    "ia": ev.get("ia"),
                    "clave": clave,
                    "codigo_evidencia": _codigo or None,
                    "precaucion_falso_positivo": True,
                })
                paso_num += 1
            continue

        # ANALYZE-PNX-V1 resumen del chasis con evidencia
        # estructurada: un paso por codigo relevante, con
        # precaucion de falso positivo (oneshot fallido, RAM
        # momentanea). Sin duplicar APT/discos/SMART: esos
        # pasos ya llegan de higiene/Salud/SMART completo.
        if clave == "pnx_tostadora" and estado in (
                "atencion", "error", "no_validado") and (
                ev.get("evidencia_estructurada")
                or ev.get("resultado_estado")):
            if estado == "no_validado":
                tiene_no_validado = True
                penalizacion += 5
            else:
                tiene_atencion = True
                penalizacion += 20
            _titulos_analyze = {
                "analyze.failed_services":
                    "Revisar servicios fallidos",
                "analyze.ram_pressure":
                    "Revisar presión de RAM",
            }
            _relevante = [
                e for e in (ev.get("evidencia_estructurada") or [])
                if isinstance(e, dict) and (
                    e.get("severity") in ("medium", "high")
                    or str(e.get("code", "")).endswith(
                        "_unavailable"))]
            if not _relevante:
                _relevante = [{"code": "", "summary": "",
                               "detail": ""}]
            for _e in _relevante:
                _codigo = str(_e.get("code") or "")
                if estado == "no_validado" or _codigo.endswith(
                        "_unavailable"):
                    _titulo = "Completar validación del chasis"
                    _texto = (
                        "No es un fallo confirmado: faltan "
                        "datos para cerrar el resumen del "
                        "equipo. Repite Inicializar BIO-CHASSIS "
                        "cuando el sistema responda y confirma "
                        "hecho solo tras verificarlo; si no es "
                        "el momento, deja pendientes y retómalo "
                        "cuando tú decidas.")
                elif _codigo == "analyze.ram_pressure":
                    _titulo = _titulos_analyze[_codigo]
                    _texto = (
                        "Precaución: puede ser presión "
                        "momentánea de un proceso pesado, no "
                        "una falla. Revisa qué consume la RAM "
                        "antes de cerrar o matar nada a "
                        "ciegas. Confirma hecho solo tras "
                        "verificar, o deja pendientes y "
                        "retómalo cuando tú decidas.")
                else:
                    _titulo = _titulos_analyze.get(
                        _codigo, "Revisar hallazgo del chasis")
                    _texto = (
                        "Precaución: puede ser un falso "
                        "positivo; un servicio marcado fallido "
                        "(por ejemplo uno de una sola corrida) "
                        "se verifica antes de tocar nada. "
                        "Revisa su estado y su función, no lo "
                        "reinicies ni lo desactives a ciegas. "
                        "Confirma hecho solo tras verificar, o "
                        "deja pendientes y retómalo cuando tú "
                        "decidas.")
                _evidencia = [
                    ("%s — %s" % (_e.get("summary") or "",
                                  _e.get("detail") or "")
                     ).strip(" —")] if (_e.get("summary")
                                        or _e.get("detail")) else \
                    [h.replace("[!!]", "").replace("[..]", "")
                     .strip() for h in hallazgos]
                checklist.append({
                    "paso": paso_num,
                    "titulo": _titulo,
                    "texto": _texto,
                    "evidencia": _evidencia,
                    "accion_ui": None,
                    "pide_resultado": True,
                    "ia": ev.get("ia"),
                    "clave": clave,
                    "codigo_evidencia": _codigo or None,
                    "precaucion_falso_positivo": True,
                })
                paso_num += 1
            continue

        # HYGIENE-PNX-V1 higiene con evidencia estructurada: un
        # paso por codigo relevante, con precaucion de falso
        # positivo (la cache de APT puede ir atrasada). Las
        # recomendaciones opcionales de severidad baja no se
        # convierten en paso: no se persigue al operador.
        if clave == "pnx_higiene" and estado in (
                "atencion", "error", "no_validado"):
            if estado == "no_validado":
                tiene_no_validado = True
                penalizacion += 5
            else:
                tiene_atencion = True
                penalizacion += 20
            _titulos_higiene = {
                "hygiene.security_updates":
                    "Aplicar parches de seguridad",
                "hygiene.updates_available":
                    "Actualizar paquetes pendientes",
            }
            _relevante = [
                e for e in (ev.get("evidencia_estructurada") or [])
                if isinstance(e, dict) and (
                    e.get("severity") in ("medium", "high")
                    or str(e.get("code", "")).endswith(
                        "_unavailable"))]
            if not _relevante:
                _relevante = [{"code": "", "summary": "",
                               "detail": ""}]
            for _e in _relevante:
                _codigo = str(_e.get("code") or "")
                if estado == "no_validado" or _codigo.endswith(
                        "_unavailable"):
                    _titulo = "Completar validación de higiene"
                    _texto = (
                        "No es un fallo confirmado: APT no "
                        "devolvió datos para cerrar el dictamen. "
                        "Repite Salud de la manada cuando el "
                        "sistema de paquetes responda y confirma "
                        "hecho solo tras verificarlo; si no es el "
                        "momento, deja pendientes y retómalo "
                        "cuando tú decidas.")
                elif _codigo == "hygiene.security_updates":
                    _titulo = _titulos_higiene[_codigo]
                    _texto = (
                        "Precaución: el conteo sale de la caché "
                        "local de APT y puede ir atrasado; "
                        "verifica la lista antes de actualizar. "
                        "Haz respaldo o snapshot previo y aplica "
                        "los parches con confirmación manual: "
                        "SCS no automatiza actualizaciones con "
                        "root. Confirma hecho solo tras "
                        "verificar, o deja pendientes y retómalo "
                        "cuando tú decidas.")
                else:
                    _titulo = _titulos_higiene.get(
                        _codigo, "Revisar hallazgo de higiene")
                    _texto = (
                        "Precaución: el conteo sale de la caché "
                        "local de APT y puede ir atrasado. "
                        "Actualiza en un momento libre, con "
                        "respaldo previo y confirmación manual; "
                        "nada se actualiza a ciegas desde SCS. "
                        "Confirma hecho solo tras verificar, o "
                        "deja pendientes y retómalo cuando tú "
                        "decidas.")
                _evidencia = [
                    ("%s — %s" % (_e.get("summary") or "",
                                  _e.get("detail") or "")
                     ).strip(" —")] if (_e.get("summary")
                                        or _e.get("detail")) else \
                    [h.replace("[!!]", "").replace("[..]", "")
                     .strip() for h in hallazgos]
                checklist.append({
                    "paso": paso_num,
                    "titulo": _titulo,
                    "texto": _texto,
                    "evidencia": _evidencia,
                    "accion_ui": None,
                    "pide_resultado": True,
                    "ia": ev.get("ia"),
                    "clave": clave,
                    "codigo_evidencia": _codigo or None,
                    "precaucion_falso_positivo": True,
                })
                paso_num += 1
            continue

        # BOOT-DOCTOR-PLAN-V1 arranque con evidencia estructurada:
        # un paso por codigo, con precaucion de falso positivo.
        # Nada se automatiza ni se borra desde aqui.
        if clave == "pnx_arranque" and estado in (
                "atencion", "error", "no_validado"):
            if estado == "no_validado":
                tiene_no_validado = True
                penalizacion += 5
            else:
                tiene_atencion = True
                penalizacion += 20
            _titulos_boot = {
                "boot.slow_service":
                    "Revisar servicio lento de arranque",
                "boot.partition_pressure":
                    "Revisar espacio de /boot",
            }
            _relevante = [
                e for e in (ev.get("evidencia_estructurada") or [])
                if isinstance(e, dict) and (
                    e.get("severity") in ("medium", "high")
                    or str(e.get("code", "")).endswith(
                        "_unavailable"))]
            if not _relevante:
                _relevante = [{"code": "", "summary": "",
                               "detail": ""}]
            for _e in _relevante:
                _codigo = str(_e.get("code") or "")
                if estado == "no_validado" or _codigo.endswith(
                        "_unavailable"):
                    _titulo = "Completar validación de arranque"
                    _texto = (
                        "No es un fallo confirmado: faltan datos "
                        "para cerrar el dictamen de arranque. "
                        "Repite Salud de la manada cuando el "
                        "equipo haya arrancado normal y confirma "
                        "hecho solo tras verificarlo; si no es el "
                        "momento, deja pendientes y retómalo "
                        "cuando tú decidas.")
                elif _codigo == "boot.partition_pressure":
                    _titulo = _titulos_boot[_codigo]
                    _texto = (
                        "Precaución: puede ser un falso positivo "
                        "si /boot guarda kernels que aún "
                        "necesitas. Verifica el espacio y qué "
                        "kernels hay antes de liberar nada; no "
                        "borres kernels a ciegas ni automatices "
                        "la limpieza. Confirma hecho solo tras "
                        "verificar, o deja pendientes y retómalo "
                        "cuando tú decidas.")
                else:
                    _titulo = _titulos_boot.get(
                        _codigo, "Revisar hallazgo de arranque")
                    _texto = (
                        "Precaución: puede ser un falso positivo; "
                        "un servicio lento puede ser necesario "
                        "para tu equipo. Verifica qué hace el "
                        "servicio indicado antes de tocar nada y "
                        "no lo desactives sin confirmar su "
                        "función. Confirma hecho solo tras "
                        "verificar, o deja pendientes y retómalo "
                        "cuando tú decidas.")
                _evidencia = [
                    ("%s — %s" % (_e.get("summary") or "",
                                  _e.get("detail") or "")
                     ).strip(" —")] if (_e.get("summary")
                                        or _e.get("detail")) else \
                    [h.replace("[!!]", "").replace("[..]", "")
                     .strip() for h in hallazgos]
                checklist.append({
                    "paso": paso_num,
                    "titulo": _titulo,
                    "texto": _texto,
                    "evidencia": _evidencia,
                    "accion_ui": None,
                    "pide_resultado": True,
                    "ia": ev.get("ia"),
                    "clave": clave,
                    "codigo_evidencia": _codigo or None,
                    "precaucion_falso_positivo": True,
                })
                paso_num += 1
            continue

        if estado in ("atencion", "error"):
            tiene_atencion = True
            penalizacion += 20
            accion_ui = "smart_full" if "smart" in " ".join(hallazgos).lower() else None
            checklist.append({
                "paso": paso_num,
                "titulo": f"Atender hallazgo en {etiqueta}",
                # BOOT-DOCTOR-PLAN-V2 servicio fallido de
                # analyze (p. ej. clamav-freshclam-once):
                # precaucion, puede ser oneshot/falso positivo.
                "texto": (
                    "Precaución: puede ser un falso positivo; "
                    "un servicio marcado fallido (por ejemplo "
                    "uno de una sola corrida) se verifica "
                    "antes de tocar nada. Revisa su estado y "
                    "su función, no lo reinicies ni lo "
                    "desactives a ciegas. Confirma hecho solo "
                    "tras verificar, o deja pendientes y "
                    "retómalo cuando tú decidas."
                    if clave == "pnx_tostadora" else
                    f"PrimeNodeX detectó un punto que requiere revisión en {etiqueta.lower()}."),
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

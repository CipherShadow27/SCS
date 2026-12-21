#!/usr/bin/env python3
# PNX-PLAN-VISIBLE-V1 Codename: PLANWEAVER
"""PrimeNodeX consolida evidencia en pasos especificos y accionables.

consolidar(evidencias) es pura: no re-ejecuta sensores. Cada paso lleva
titulo, evidencia concreta (servicios y demoras, discos sin permiso),
que hacer y, si aplica, accion_ui para el panel guiado (smart_full).
Indice solo validado: con NO VALIDADO o evidencia insuficiente no hay
numero, nunca un 0/100 inventado.
CLI: --solo-plan consolida el bus; sin args corre salud PNX secuencial.
"""
import json, re, sys
from datetime import datetime, timedelta
from pathlib import Path
BASE = Path(__file__).resolve().parent; ROOT = BASE.parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
SALUD_PNX = ("pnx_discos", "pnx_arranque", "pnx_higiene")
ORDEN = {"atencion": 0, "error": 1, "no_validado": 2, "ok": 3}
NOMBRES = {"pnx": "PrimeNodeX", "xnx": "XentinelX", "cpx": "CypherX"}
CONSEJO_SERVICIO = {
    "clamav-freshclam-once.service":
        "actualiza firmas de ClamAV; si falla, se corrige freshclam, "
        "no se desactiva el antivirus",
    "fwupd.service":
        "revisa firmware; puede esperar a despues del login sin riesgo",
    "me.proton.vpn.split_tunneling.service":
        "split tunneling de Proton VPN; si no lo usas, revisamos su "
        "error antes de tocar nada",
}

def _vigencia(clave):
    try:
        from core.registro_chequeos import POR_CLAVE
        c = POR_CLAVE.get(clave); return int(c[10]) if c else 60
    except Exception: return 60

def _ts(ev):
    try: return datetime.fromisoformat(str(ev.get("timestamp", "")))
    except Exception: return None

def _limpio(h):
    return re.sub(r"^\[[^\]]+\]\s*", "", str(h)).strip()

def _paso_arranque(ev):
    hall = [_limpio(h) for h in ev.get("hallazgos") or []]
    servicios = []
    for h in hall:
        for nombre, demora in re.findall(
                r"([A-Za-z0-9_.@-]+\.service)\s*\(([^)]+)\)", h):
            if nombre not in [s[0] for s in servicios]:
                servicios.append((nombre, demora))
    if servicios:
        evidencia = ["%s demora %s. %s." % (
            n, d, CONSEJO_SERVICIO.get(
                n, "revisamos por que tarda antes de tocarlo"))
            for n, d in servicios]
        texto = ("Tu arranque tarda por %d servicio(s): %s. No los "
                 "desactives a ciegas: dime cual quieres revisar "
                 "primero y te guio; pegame el resultado y seguimos."
                 % (len(servicios), ", ".join(n for n, _ in servicios)))
        return {"titulo": "Arranque lento: servicios con demora",
                "texto": texto, "evidencia": evidencia,
                "accion_ui": None, "pide_resultado": True}
    return {"titulo": "Arranque con atencion",
            "texto": "PrimeNodeX reviso el arranque y encontro: %s. "
                     "Pegame el resultado de revisarlo y seguimos."
                     % ("; ".join(hall[:2]) or "hallazgo sin detalle"),
            "evidencia": hall[:3], "accion_ui": None,
            "pide_resultado": True}

def _paso_discos(ev):
    hall = [_limpio(h) for h in ev.get("hallazgos") or []]
    discos = []
    for h in hall:
        for d in re.findall(r"/dev/[a-z0-9]+", h):
            if d not in discos: discos.append(d)
    if any("SMART" in h for h in hall):
        return {"titulo": "SMART sin validar en %s"
                % (", ".join(discos) or "tus discos"),
                "texto": "Sin permiso no puedo leer atributos SMART de "
                         "%s, asi que no afirmo que esten sanos ni "
                         "danados. Pulsa SMART completo en este paso: "
                         "una sola contrasena FIXER lee todos los "
                         "discos y cierro el NO VALIDADO."
                         % (", ".join(discos) or "tus discos"),
                "evidencia": hall[:4], "accion_ui": "smart_full",
                "accion_texto": "SMART completo (una clave)",
                "pide_resultado": False}
    return {"titulo": "Discos con atencion",
            "texto": "PrimeNodeX reviso discos: %s. Pegame el "
                     "resultado y seguimos."
                     % ("; ".join(hall[:2]) or "hallazgo sin detalle"),
            "evidencia": hall[:3], "accion_ui": None,
            "pide_resultado": True}

def _paso_generico(ev):
    hall = [_limpio(h) for h in ev.get("hallazgos") or []]
    ia = NOMBRES.get(ev.get("ia"), ev.get("ia", "la manada"))
    if ev.get("estado") == "no_validado":
        texto = ("%s no pudo validar %s: %s. No cuenta como sano ni "
                 "peligro. Cierra ese hueco y pegame el resultado."
                 % (ia, str(ev.get("etiqueta", "")).lower(),
                    "; ".join(hall[:2]) or "falta herramienta o dato"))
    else:
        texto = ("%s reviso %s y encontro: %s. Revisa el hallazgo, "
                 "no borres a ciegas y pegame el resultado."
                 % (ia, str(ev.get("etiqueta", "")).lower(),
                    "; ".join(hall[:2]) or "atencion sin detalle"))
    return {"titulo": "%s: %s" % (ev.get("etiqueta", "Chequeo"),
            "sin validar" if ev.get("estado") == "no_validado"
            else "atencion"),
            "texto": texto, "evidencia": hall[:3],
            "accion_ui": None, "pide_resultado": True}

def consolidar(evidencias, ahora=None):
    ahora = ahora or datetime.now(); ultimos = {}
    for ev in evidencias or []:
        if not isinstance(ev, dict): continue
        clave = ev.get("clave") or ev.get("script") or ev.get("etiqueta")
        if not clave: continue
        previo = ultimos.get(clave)
        if previo is None or str(ev.get("timestamp", "")) >= str(
                previo.get("timestamp", "")):
            ultimos[clave] = dict(ev)
    vigentes, vencidos = [], []
    for clave, ev in ultimos.items():
        ts = _ts(ev); limite = _vigencia(clave)
        if ts is not None and limite > 0 and ahora - ts > timedelta(
                minutes=limite): vencidos.append(ev)
        else: vigentes.append(ev)
    vigentes.sort(key=lambda e: (ORDEN.get(e.get("estado"), 4),
                                 str(e.get("timestamp", ""))))
    pasos = []
    for ev in vigentes:
        if ev.get("estado") == "ok": continue
        if ev.get("clave") == "pnx_arranque": p = _paso_arranque(ev)
        elif ev.get("clave") == "pnx_discos": p = _paso_discos(ev)
        else: p = _paso_generico(ev)
        p.update({"clave": ev.get("clave"), "estado": ev.get("estado"),
                  "beneficio": ev.get("beneficio", "")})
        pasos.append(p)
    for ev in vencidos:
        pasos.append({"titulo": "Evidencia vencida: %s"
                      % ev.get("etiqueta", "chequeo"),
                      "texto": "Corre ese chequeo con su IA duena para "
                               "renovar el dictamen; no lo re-ejecuto "
                               "escondido.",
                      "evidencia": [], "accion_ui": None,
                      "pide_resultado": True, "clave": ev.get("clave"),
                      "estado": "no_validado", "beneficio": ""})
    if not vigentes and not vencidos:
        pasos = [{"titulo": "Aun sin evidencia",
                  "texto": "Pulsa Salud de la manada y te armo el plan "
                           "paso a paso, aqui en el panel.",
                  "evidencia": [], "accion_ui": None,
                  "pide_resultado": False, "clave": None,
                  "estado": "no_validado", "beneficio": ""}]
    elif not pasos:
        pasos = [{"titulo": "Manada en orden",
                  "texto": "Sin accion urgente. Mantener "
                           "actualizaciones, copias y contrasenas "
                           "unicas; yo sigo a tu lado.",
                  "evidencia": [], "accion_ui": None,
                  "pide_resultado": False, "clave": None,
                  "estado": "ok", "beneficio": ""}]
    atencion = any(e.get("estado") in ("atencion", "error")
                   for e in vigentes)
    no_val = [e for e in vigentes if e.get("estado") == "no_validado"]
    estado = ("ATENCION" if atencion else
              "NO_VALIDADO" if no_val or vencidos or not vigentes
              else "OK")
    # Indice solo validado: >=3 chequeos vigentes y ninguno sin validar.
    indice = None; motivo = ""
    if len(vigentes) >= 3 and not no_val and not vencidos:
        ok = sum(1 for e in vigentes if e.get("estado") == "ok")
        indice = round(100 * ok / len(vigentes))
    elif no_val:
        motivo = "falta validar %s" % ", ".join(
            str(e.get("etiqueta", "")).lower() for e in no_val)
    elif vigentes:
        motivo = "evidencia insuficiente para un indice honesto"
    else:
        motivo = "aun no hay evidencia"
    checklist = []
    for i, p in enumerate(pasos):
        item = dict(p); item["paso"] = i + 1; checklist.append(item)
    resumen = []
    for ev in vigentes:
        marca = {"ok": "En orden", "atencion": "Atencion",
                 "error": "Error", "no_validado": "Sin validar"}.get(
                     ev.get("estado"), "Sin validar")
        resumen.append({"clave": ev.get("clave"),
                        "etiqueta": ev.get("etiqueta"),
                        "estado": ev.get("estado"), "marca": marca,
                        "beneficio": ev.get("beneficio", ""),
                        "hallazgos": [_limpio(h) for h in
                                      (ev.get("hallazgos") or [])[:4]]})
    return {"modulo": "PrimeNodeX", "codename": "PLANWEAVER",
            "timestamp": ahora.isoformat(timespec="seconds"),
            "estado": estado, "atencion": atencion,
            "indice": indice, "indice_motivo": motivo,
            "evidencias": vigentes, "vencidos": vencidos,
            "resumen": resumen, "plan": [p["texto"] for p in pasos],
            "checklist": checklist}

def lineas_plan(datos):
    out = ["=== PrimeNodeX | Plan de la manada ==="]
    for r in datos["resumen"]:
        out.append("[%s] %s. Ganaste: %s." % (
            r["marca"], r["etiqueta"], r["beneficio"]))
        for h in r["hallazgos"]: out.append("     - " + h)
    if datos["indice"] is None:
        out.append("Sin indice: %s." % datos["indice_motivo"])
    out.append("--- CHECKLIST PRIMENODEX ---")
    for item in datos["checklist"]:
        out.append("PASO %d: %s" % (item["paso"], item["texto"]))
    out.append("FIN: ATENCION" if datos["atencion"] else "FIN: OK")
    return out

def _evidencia_bus():
    try:
        from core import pnx_bridge as bus; return bus.ultimos()
    except Exception: return []

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--solo-plan" not in argv:
        try:
            from core import pnx_bridge as bus
            for clave in SALUD_PNX:
                bus.run_one(clave, root=ROOT, emitir_plan=False)
        except Exception as exc:
            print("[..] NO VALIDADO: bus PNX no disponible (%s)"
                  % type(exc).__name__)
    datos = consolidar(_evidencia_bus())
    if "--json" in argv:
        print(json.dumps(datos, ensure_ascii=False, indent=2,
                         default=str))
    else:
        for linea in lineas_plan(datos): print(linea)
    return 2 if datos["atencion"] else 0

if __name__ == "__main__":
    raise SystemExit(main())

# IA-COLECTIVA-V1
"""Sensores -> Bus de Evidencia -> Arquitecto (PrimeNodeX).

XentinelX/CypherX recolectan; PrimeNodeX traduce a plan humano.
Evidencia estructurada y redactada: nunca salida cruda a Groq/nube,
nunca IP publica completa, rutas personales ni secretos.
Un trabajo a la vez (Core2Quad): cola con candado, secuencial.
"""
import ipaddress, json, os, re, subprocess, sys, threading, time
from datetime import date, datetime
from pathlib import Path

_LOCK = threading.Lock()
_ULTIMOS = []
MAX_EVENTOS = 20

# clave, ia, etiqueta clara, descripcion corta, ruta, codename, permiso, beneficio
CATALOGO = [
 ("pnx_tostadora","pnx","Tostadora","Estado general del equipo","TrinityOX/pnx/scs_pnx_analyze_system.sh","TOASTER","modules.run","saber si la tostadora aguanta el dia sin sorpresas"),
 ("pnx_salud","pnx","Salud de la manada","Plan completo de salud","TrinityOX/pnx/scs_pnx_plan_builder.py","PLANWEAVER","modules.run","un plan ordenado en vez de datos sueltos"),
 ("pnx_discos","pnx","Discos","Espacio y salud SMART sin root","TrinityOX/pnx/scs_pnx_disk_health.sh","PACKHEALTH","modules.run","evitar perder datos por disco lleno o danado"),
 ("pnx_arranque","pnx","Arranque","Boot, kernels y servicios","TrinityOX/pnx/scs_pnx_boot_doctor.sh","BOOTWATCH","modules.run","arranques limpios y menos fallos al encender"),
 ("pnx_higiene","pnx","Higiene","Parches y habitos seguros","TrinityOX/pnx/scs_pnx_cyber_hygiene.sh","PACKHYGIENE","modules.run","cerrar huecos conocidos con parches al dia"),
 ("xnx_cpu","xnx","CPU","Uso de procesador","TrinityOX/xnx/scs_xnx_check_cpu.sh","SENTINEL","modules.run","detectar procesos que saturan la tostadora"),
 ("xnx_ram","xnx","RAM","Memoria en uso","TrinityOX/xnx/scs_xnx_check_ram.sh","SENTINEL","modules.run","evitar lentitud por memoria agotada"),
 ("xnx_intrusiones","xnx","Intrusiones","Dispositivos y conexiones raras","TrinityOX/xnx/scs_xnx_check_intrusions.sh","SENTINEL SWEEP","modules.run","ver quien mas esta en tu red"),
 ("xnx_exposicion","xnx","Exposicion","Tu huella externa IP/Tor/DNS","TrinityOX/xnx/scs_xnx_check_exposure.sh","SURFACE","modules.run","saber que ve internet de ti"),
 ("xnx_dns","xnx","Fuga DNS","Si tu VPN filtra consultas","TrinityOX/xnx/scs_xnx_dns_leak.sh","DNSWATCH","modules.run","que tu tunel VPN no filtre tu ubicacion"),
 ("xnx_usb","xnx","USB y llaves","Dispositivos y claves SSH","TrinityOX/xnx/scs_xnx_hygiene_audit.sh","USBWARD","modules.run","detectar USB o llaves no reconocidas"),
 ("lab_comando","xnx","Auditar comando","Laboratorio: revisa sin ejecutar","TrinityOX/lab/scs_xnx_command_auditor.sh","COMMANDWARD","lab.execute","aprender que hace un comando antes de correrlo"),
 ("lab_engano","xnx","Analizar mensaje","Laboratorio: mensaje sospechoso","TrinityOX/lab/scs_xnx_social_engineering.sh","MINDWARD","lab.execute","no caer en enganos de urgencia"),
 ("lab_enlace","xnx","Auditar enlace","Laboratorio: URL sospechosa","TrinityOX/lab/scs_xnx_audit_url.sh","LINKWARD","lab.execute","revisar un enlace sin abrirlo a ciegas"),
 ("lab_payload","xnx","Inspeccionar archivo","Laboratorio: HTML/EML autorizado","TrinityOX/lab/scs_xnx_inspect_payload.sh","PAYLOADWARD","lab.execute","ver el truco sin ejecutar el payload"),
 ("lab_osint","xnx","Superficie OSINT","Laboratorio: solo propio/autorizado","TrinityOX/lab/scs_xnx_osint_surface.sh","SURFACE LAB","lab.execute","conocer tu exposicion publica"),
 ("cpx_estado","cpx","Estado defensa","Dictamen general CypherX","TrinityOX/cpx/scs_cpx_guard.sh","PHD","modules.run","certeza de defensa sin tocar root"),
 ("cpx_privilegios","cpx","Privilegios","Usuarios root y SUID","TrinityOX/cpx/scs_cpx_audit_privileges.sh","KEYHOLDER","modules.run","que nadie tenga llaves de mas"),
 ("cpx_beacon","cpx","Balizas C2","Conexiones tipo RAT/C2","TrinityOX/cpx/scs_cpx_beacon_watch.sh","BEACONWATCH","modules.run","detectar quien llama a casa sin permiso"),
 ("cpx_hardening","cpx","Endurecimiento","Score de configuracion segura","TrinityOX/cpx/scs_cpx_hardening_audit.sh","AEGIS","modules.run","subir el escudo paso a paso"),
 ("cpx_persistencia","cpx","Persistencia","Cron y autostart ocultos","TrinityOX/cpx/scs_cpx_persistence_watch.sh","ROOTWATCH","modules.run","que nada sobreviva al reinicio sin permiso"),
 ("cpx_alcance","cpx","Alcance etico","Limites de uso responsable","TrinityOX/cpx/scs_cpx_scope_guard.sh","SCOPEWARD","modules.run","operar solo en lo propio o autorizado"),
 ("cpx_malware","cpx","Malware","ClamAV y rootkits lectura","TrinityOX/cpx/scs_cpx_malware_scan.sh","PURGEWATCH","modules.run","certeza anti-malware con plan posterior"),
]
POR_CLAVE = {c[0]: c for c in CATALOGO}
NOMBRES = {"pnx": "PrimeNodeX", "xnx": "XentinelX", "cpx": "CypherX"}

def catalogo(ia=None):
    return [c for c in CATALOGO if ia is None or c[1] == ia]

def redact(text):
    text = str(text or "")
    def _v4(m):
        ip = m.group(0)
        try:
            o = ipaddress.ip_address(ip)
            if o.is_private or o.is_loopback or o.is_link_local:
                return ip
        except Exception:
            return ip
        p = ip.split(".")
        return "%s.•••.•••.%s" % (p[0], p[-1])
    text = re.sub(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", _v4, text)
    def _v6(m):
        ip = m.group(0)
        try:
            o = ipaddress.ip_address(ip)
            if o.is_private or o.is_loopback or o.is_link_local:
                return ip
        except Exception:
            return ip
        return ip.split(":")[0] + ":•••:•••"
    text = re.sub(r"\b(?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{1,4}\b", _v6, text)
    text = re.sub(r"(?i)(token|password|passwd|secret|api[_-]?key|clave)\s*[:=]\s*\S+",
                  r"\1=[redactado]", text)
    text = re.sub(r"(?<![\w])/(?:home|Users|tmp|var|etc|opt|usr|bsl[^\s/]*)/[^\s)]*",
                  "[ruta]", text)
    return "".join(c for c in text if ord(c) <= 0xFFFF and ord(c) != 0xFE0F)

def classify(lines, code):
    joined = "\n".join(lines)
    if code == 2 or "[!!]" in joined and "NO VALIDADO" not in joined:
        return "atencion"
    if code not in (0, 2):
        return "error"
    if "NO VALIDADO" in joined:
        return "no_validado"
    if "[!!]" in joined:
        return "atencion"
    return "ok"

def evento(clave, estado, hallazgos, codigo=0, duracion_ms=0, usuario="", rol=""):
    c = POR_CLAVE.get(clave, (clave, "pnx", clave, "", "", clave.upper(), "", ""))
    ev = {"ia": c[1], "script": Path(c[4]).name if c[4] else clave,
          "codename": c[5], "etiqueta": c[2], "estado": estado,
          "hallazgos": [redact(h)[:180] for h in hallazgos[:5]],
          "beneficio": c[7], "codigo": codigo,
          "usuario": redact(usuario), "rol": rol,
          "duracion_ms": int(duracion_ms),
          "timestamp": datetime.now().isoformat(timespec="seconds"),
          "evidencia": "registro scripts/seguridad"}
    _ULTIMOS.append(ev)
    del _ULTIMOS[:-MAX_EVENTOS]
    return ev

def ultimos():
    return list(_ULTIMOS)

def plan_pnx(eventos=None):
    """Checklist humano PNX: que se reviso, que ganaste, que sigue."""
    eventos = list(eventos if eventos is not None else _ULTIMOS)
    if not eventos:
        return ["PrimeNodeX contigo. Aun no hay analisis en esta sesion.",
                "Pulsa Salud de la manada o pide /salud y te armo el plan."]
    out = ["=== PrimeNodeX | Plan de la manada ==="]
    for ev in eventos[-6:]:
        ia = NOMBRES.get(ev["ia"], ev["ia"])
        if ev["estado"] == "ok":
            out.append("[OK] %s reviso %s. Ganaste: %s." % (ia, ev["etiqueta"].lower(), ev["beneficio"]))
        elif ev["estado"] == "no_validado":
            out.append("[..] %s no pudo validar %s. No cuenta como sano ni peligro." % (ia, ev["etiqueta"].lower()))
        elif ev["estado"] == "error":
            out.append("[!!] %s no termino %s. No finjo dictamen." % (ia, ev["etiqueta"].lower()))
        else:
            out.append("[!!] %s encontro atencion en %s. Respira: revisar, no es intrusion confirmada." % (ia, ev["etiqueta"].lower()))
        for h in ev["hallazgos"][:2]:
            out.append("     - " + redact(h))
    att = [e for e in eventos if e["estado"] in ("atencion", "error")]
    nv = [e for e in eventos if e["estado"] == "no_validado"]
    out.append("--- CHECKLIST PRIMENODEX ---")
    n = 1
    if att:
        out.append("%d. Atiende primero: %s (%s)." % (n, att[0]["etiqueta"], att[0]["codename"])); n += 1
        out.append("%d. Si no reconoces proceso, USB, cuenta o persistencia, no borres a ciegas: guarda evidencia y pide dictamen a CypherX." % n); n += 1
        out.append("%d. Repite el analisis tras el ajuste y confirma que bajo la atencion." % n); n += 1
    if nv:
        out.append("%d. Instala solo la herramienta faltante indicada, desde repositorio oficial, y repite para cerrar NO VALIDADO." % n); n += 1
    if not att and not nv:
        out.append("Sin accion urgente. Mantener actualizaciones, copias y contrasenas unicas.")
    out.append("FIN: ATENCION" if att else "FIN: OK")
    return out

def briefing(eventos=None):
    """3 lineas para Genesis; silencio de tarjeta si todo limpio."""
    eventos = list(eventos if eventos is not None else _ULTIMOS)
    att = [e for e in eventos if e["estado"] in ("atencion", "error")]
    nv = [e for e in eventos if e["estado"] == "no_validado"]
    if att:
        return ["PrimeNodeX contigo. %s marco atencion en %s." % (NOMBRES[att[0]["ia"]], att[0]["etiqueta"].lower()),
                "Ganaste deteccion temprana sin tocar root.",
                "Pide mi plan y lo resolvemos paso a paso."]
    if nv:
        return ["PrimeNodeX contigo. Queda NO VALIDADO: %s." % nv[0]["etiqueta"].lower(),
                "No es peligro confirmado; falta una herramienta o dato.",
                "Mi checklist te dice como cerrarlo."]
    return ["PrimeNodeX contigo. La manada esta en orden.",
            "XentinelX y CypherX en guardia; yo a tu lado.",
            "Pide /salud o Salud de la manada cuando quieras."]

def root_of(start=None):
    here = Path(start or __file__).resolve()
    for base in [here, here.parent, *here.parents, Path.cwd()]:
        if (base / "main.py").is_file():
            return base
    return Path.cwd()

def _guardar_evento(ev, root):
    try:
        d = Path(root) / "logs"; d.mkdir(parents=True, exist_ok=True)
        p = d / "colectivo_eventos.jsonl"
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        os.chmod(p, 0o600)
    except Exception:
        pass

def run_one(clave, root=None, emit=None, timeout=180, runner=subprocess.run,
            usuario="", rol=""):
    emit = emit or (lambda line: None)
    c = POR_CLAVE.get(clave)
    if not c:
        ev = evento(clave, "error", ["[!!] NO VALIDADO: script no catalogado"], 3)
        return ev
    base = root_of(root); path = base / c[4]
    if not _LOCK.acquire(blocking=False):
        emit("[..] Ya hay un analisis en curso; espero turno para no saturar la tostadora.")
        return evento(clave, "no_validado", ["[..] NO VALIDADO: otro analisis en curso"], 3)
    try:
        t0 = time.monotonic()
        emit("> %s | %s - %s" % (c[5], c[2], c[3]))
        try:
            from core import registro_eventos as reg
            reg.script(path.name, "inicio", ia=c[1])
        except Exception:
            reg = None
        if not path.is_file():
            lines = ["[..] NO VALIDADO: %s no encontrado en su ruta catalogada." % path.name]
            code = 3
        else:
            cmd = [sys.executable, str(path)] if path.suffix == ".py" else ["bash", str(path)]
            if clave == "cpx_estado":
                cmd.append("status")
            env = dict(os.environ, SCS_APP="1", SCS_ALLOW_IPINFO="0", SCS_BASELINE_WRITE="0")
            try:
                proc = runner(cmd, capture_output=True, text=True, timeout=timeout,
                              stdin=subprocess.DEVNULL, env=env)
                lines = (proc.stdout + "\n" + proc.stderr).splitlines(); code = proc.returncode
            except subprocess.TimeoutExpired:
                lines = ["[!!] Tiempo agotado; chequeo detenido."]; code = 124
            except Exception as exc:
                lines = ["[..] NO VALIDADO: %s" % type(exc).__name__]; code = 3
        clean = [redact(x) for x in lines if x.strip()]
        for line in clean:
            emit(line)
        estado = classify(clean, code)
        hallazgos = [x for x in clean if "[!!]" in x or "NO VALIDADO" in x][:5]
        ev = evento(clave, estado, hallazgos, code,
                    (time.monotonic() - t0) * 1000, usuario, rol)
        _guardar_evento(ev, base)
        if reg:
            try:
                reg.script(path.name, "atencion" if estado == "atencion" else
                           "fin" if estado in ("ok", "no_validado") else "error", ia=c[1])
            except Exception:
                pass
        for line in plan_pnx([ev]):
            emit(line)
        return ev
    finally:
        _LOCK.release()

def _prefs_path(root):
    return Path(root) / "config" / "kernel_prefs.json"

def leer_prefs(root=None):
    try:
        return json.loads(_prefs_path(root_of(root)).read_text(encoding="utf-8"))
    except Exception:
        return {}

def fondo_diario_si_toca(root=None, emit=None, hoy=None):
    """Opt-in: una revision ligera al dia, secuencial, silencio si sano."""
    base = root_of(root); prefs = leer_prefs(base)
    if not prefs.get("revision_diaria_opt_in"):
        return {"estado": "omitido", "motivo": "opt-in desactivado", "eventos": []}
    hoy = hoy or date.today().isoformat()
    if prefs.get("ultima_revision_diaria") == hoy:
        return {"estado": "omitido", "motivo": "ya hecha hoy", "eventos": []}
    eventos = [run_one(k, root=base, emit=emit) for k in
               ("cpx_persistencia", "cpx_privilegios", "xnx_dns")]
    prefs["ultima_revision_diaria"] = hoy
    try:
        p = _prefs_path(base); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(prefs, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass
    estado = ("atencion" if any(e["estado"] in ("atencion", "error") for e in eventos)
              else "ok")
    return {"estado": estado, "eventos": eventos, "briefing": briefing(eventos)}

SENALES = [("urgencia", ("urgente", "hoy", "inmediato", "bloqueada", "suspendida", "ultimo aviso")),
           ("credenciales", ("contrasena", "contraseña", "clave", "codigo", "pin", "nip")),
           ("enlace", ("http://", "https://", "bit.ly", "entra aqui", "haz clic", "clic aqui")),
           ("premio", ("ganaste", "premio", "gratis", "reclama")),
           ("dinero", ("transferencia", "deposito", "pago", "tarjeta", "banco"))]

def analizar_engano(texto):
    bajo = str(texto or "").lower()
    senales = [n for n, palabras in SENALES if any(p in bajo for p in palabras)]
    nivel = "alto" if len(senales) >= 3 else "medio" if senales else "bajo"
    return {"nivel": nivel, "senales": senales}

def guardar_engano_redactado(texto, analisis, root=None):
    """Decision usuario: guarda contenido redactado local, nunca crudo."""
    base = root_of(root)
    try:
        d = base / "logs"; d.mkdir(parents=True, exist_ok=True)
        p = d / "engano_redactado.jsonl"
        reg = {"timestamp": datetime.now().isoformat(timespec="seconds"),
               "nivel": analisis["nivel"], "senales": analisis["senales"],
               "contenido_redactado": redact(texto)[:1000]}
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(reg, ensure_ascii=False) + "\n")
        os.chmod(p, 0o600)
        return True
    except Exception:
        return False

AYUDA = {
 "pnx": "Comandos: /salud /plan /discos /ayuda. /engaño lo delega a XentinelX, /malware a CypherX. Root nunca por chat.",
 "xnx": "Comandos: /engaño <mensaje> /red /tor /ayuda. /salud y /plan los delega a PrimeNodeX.",
 "cpx": "Comandos: /estado /malware /persistencia /ayuda. Root nunca por chat: boton FIXER con doble confirmacion.",
}

def responder_comando(ia, mensaje, puede_ejecutar=True, root=None):
    """Devuelve dict local o None si no es comando colectivo. Sin nube."""
    texto = str(mensaje or "").strip()
    if not texto.startswith("/"):
        return None
    partes = texto.split(None, 1)
    cmd = partes[0].lower().lstrip("/")
    arg = partes[1] if len(partes) > 1 else ""
    cmd = {"engano": "engaño", "help": "ayuda"}.get(cmd, cmd)
    if cmd == "ayuda":
        return {"respuesta": AYUDA.get(ia, AYUDA["pnx"]), "delega": ia}
    if cmd == "engaño":
        if not arg:
            return {"respuesta": "Pega el mensaje sospechoso despues de /engaño. No abras enlaces ni des claves.", "delega": "xnx"}
        a = analizar_engano(arg)
        guardar_engano_redactado(arg, a, root=root)
        sen = ", ".join(a["senales"]) or "sin senales claras"
        base = ("XentinelX lee intencion: riesgo %s (%s). No entres al enlace, "
                "no des contrasena ni codigo; verifica en la app oficial y "
                "bloquea/reporta el remitente. Quedo guardado redactado en local."
                % (a["nivel"], sen))
        if ia == "cpx":
            base = "Dictamen: engaño probable, riesgo %s. Te paso con XentinelX. %s" % (a["nivel"], base)
        elif ia == "pnx":
            base = "Respira. Senales: %s. Te paso con XentinelX, que lee intencion. %s" % (sen, base)
        return {"respuesta": base, "delega": "xnx", "analisis": a}
    if cmd in ("salud", "plan", "discos"):
        if cmd == "salud" and not puede_ejecutar:
            return {"respuesta": "PrimeNodeX: tu rol observa; la salud la ejecuta RUNNER+. Mi plan sigue visible con /plan.", "delega": "pnx"}
        return {"respuesta": "\n".join(briefing() + plan_pnx()), "delega": "pnx",
                "accion": "pnx_salud" if cmd == "salud" else None}
    if cmd in ("estado", "malware", "persistencia"):
        return {"respuesta": "CypherX dictamina defensa. Ejecuta %s desde su catalogo visible; root solo FIXER con doble confirmacion, nunca por chat. PrimeNodeX te da el plan despues." % cmd,
                "delega": "cpx", "accion": "cpx_" + cmd}
    if cmd in ("red", "tor"):
        return {"respuesta": "XentinelX revisa superficie, DNS y Tor desde su catalogo. CypherX dictamina si hay riesgo; PrimeNodeX traduce el plan.",
                "delega": "xnx", "accion": "xnx_" + cmd}
    if cmd in ("root", "contener", "lockdown"):
        return {"respuesta": "Root nunca por chat. CypherX propone y FIXER confirma en su pantalla con pkexec.", "delega": "cpx"}
    return None

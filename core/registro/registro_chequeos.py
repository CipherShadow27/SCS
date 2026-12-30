# PNX-UNIFICADO-V1
"""Registro unico de chequeos SCS.

Cada chequeo declara dueno IA, ruta, entrada, permiso, timeout,
vigencia y dependencias. Autoprueba al arrancar: una ruta ausente se
declara antes de pulsar botones, nunca como sorpresa en terminal.
Dependencias se resuelven en PATH + /usr/sbin + /sbin + /usr/bin + /bin
(smartctl, chkrootkit y ufw viven en /usr/sbin en Debian, fuera del
PATH de usuario: eso era el falso "falta xx").
Estados separados: OK / NO INSTALADO / SIN PERMISO / ERROR.
"""
import os
import shutil
import sys
from pathlib import Path

DIRS_HERRAMIENTAS = ("/usr/sbin", "/sbin", "/usr/bin", "/bin")

# clave, ia, etiqueta, descripcion, ruta, codename, permiso, beneficio,
# entrada, timeout_s, vigencia_min, dependencias
CHEQUEOS = [
    ("pnx_tostadora", "pnx", "Tostadora", "Estado general del equipo",
     "TrinityOX/pnx/bio_chassis/scs_pnx_analyze_system.sh", "TOASTER", "modules.run",
     "saber si la tostadora aguanta el dia sin sorpresas",
     "ninguna", 120, 60, ("bash", "df", "systemctl")),
    ("pnx_salud", "pnx", "Salud de la manada", "Plan completo de salud",
     "TrinityOX/pnx/pack_watch/scs_pnx_plan_builder.py", "PLANWEAVER", "modules.run",
     "un plan ordenado en vez de datos sueltos",
     "ninguna", 180, 60, ("python3",)),
    ("pnx_discos", "pnx", "Discos", "Espacio y salud SMART sin root",
     "TrinityOX/pnx/bio_chassis/scs_pnx_disk_health.sh", "PACKHEALTH", "modules.run",
     "evitar perder datos por disco lleno o danado",
     "ninguna", 60, 60, ("bash", "lsblk", "df")),
    ("pnx_arranque", "pnx", "Arranque", "Boot, kernels y servicios",
     "TrinityOX/pnx/bio_chassis/scs_pnx_boot_doctor.sh", "BOOTWATCH", "modules.run",
     "arranques limpios y menos fallos al encender",
     "ninguna", 60, 240, ("bash", "uname", "df")),
    ("pnx_higiene", "pnx", "Higiene", "Parches y habitos seguros",
     "TrinityOX/pnx/bio_chassis/scs_pnx_cyber_hygiene.sh", "PACKHYGIENE", "modules.run",
     "cerrar huecos conocidos con parches al dia",
     "ninguna", 60, 240, ("bash", "grep", "find")),
    ("pnx_smart", "pnx", "SMART completo", "Atributos SMART, una clave",
     "core/ia/smart_todos.py", "PACKHEALTH", "scripts.root",
     "certeza SMART de todos los discos con una sola elevacion",
     "confirmacion FIXER", 180, 1440, ("pkexec", "smartctl")),
    ("xnx_cpu", "xnx", "CPU", "Uso de procesador",
     "TrinityOX/xnx/neural_net/scs_xnx_check_cpu.sh", "SENTINEL", "modules.run",
     "detectar procesos que saturan la tostadora",
     "ninguna", 60, 15, ("bash", "ps")),
    ("xnx_ram", "xnx", "RAM", "Memoria en uso",
     "TrinityOX/xnx/neural_net/scs_xnx_check_ram.sh", "SENTINEL", "modules.run",
     "evitar lentitud por memoria agotada",
     "ninguna", 60, 15, ("bash", "free")),
    ("xnx_intrusiones", "xnx", "Intrusiones", "Dispositivos y conexiones raras",
     "TrinityOX/xnx/neural_net/scs_xnx_check_intrusions.sh", "SENTINEL SWEEP",
     "modules.run", "ver quien mas esta en tu red",
     "ninguna", 120, 60, ("bash", "ip", "ss")),
    ("xnx_exposicion", "xnx", "Exposicion", "Tu huella externa IP/Tor/DNS",
     "TrinityOX/xnx/neural_net/scs_xnx_check_exposure.sh", "SURFACE", "modules.run",
     "saber que ve internet de ti",
     "ninguna", 120, 60, ("bash", "ip", "ss")),
    ("xnx_dns", "xnx", "Fuga DNS", "Si tu VPN filtra consultas",
     "TrinityOX/xnx/neural_net/scs_xnx_dns_leak.sh", "DNSWATCH", "modules.run",
     "que tu tunel VPN no filtre tu ubicacion",
     "ninguna", 120, 60, ("bash", "ip")),
    ("xnx_usb", "xnx", "USB y llaves", "Dispositivos y claves SSH",
     "TrinityOX/xnx/neural_net/scs_xnx_hygiene_audit.sh", "USBWARD", "modules.run",
     "detectar USB o llaves no reconocidas",
     "ninguna", 60, 240, ("bash", "lsblk")),
    ("lab_comando", "xnx", "Auditar comando", "Laboratorio: revisa sin ejecutar",
     "TrinityOX/lab/scs_xnx_command_auditor.sh", "COMMANDWARD",
     "lab.execute", "aprender que hace un comando antes de correrlo",
     "comando en chat", 60, 0, ("bash",)),
    ("lab_engano", "xnx", "Analizar mensaje", "Laboratorio: mensaje sospechoso",
     "TrinityOX/lab/scs_xnx_social_engineering.sh", "MINDWARD",
     "lab.execute", "no caer en enganos de urgencia",
     "mensaje en chat", 60, 0, ("bash",)),
    ("lab_enlace", "xnx", "Auditar enlace", "Laboratorio: URL sospechosa",
     "TrinityOX/lab/scs_xnx_audit_url.sh", "LINKWARD", "lab.execute",
     "revisar un enlace sin abrirlo a ciegas",
     "enlace en chat", 60, 0, ("bash",)),
    ("lab_payload", "xnx", "Inspeccionar archivo", "Laboratorio: HTML/EML autorizado",
     "TrinityOX/lab/scs_xnx_inspect_payload.sh", "PAYLOADWARD",
     "lab.execute", "ver el truco sin ejecutar el payload",
     "archivo autorizado", 60, 0, ("bash",)),
    ("lab_osint", "xnx", "Superficie OSINT", "Laboratorio: solo propio/autorizado",
     "TrinityOX/lab/scs_xnx_osint_surface.sh", "SURFACE LAB",
     "lab.execute", "conocer tu exposicion publica",
     "objetivo autorizado", 120, 0, ("bash",)),
    ("cpx_estado", "cpx", "Estado defensa", "Dictamen general CypherX",
     "TrinityOX/cpx/scs_cpx_guard.sh", "PHD", "modules.run",
     "certeza de defensa sin tocar root",
     "ninguna", 120, 60, ("bash", "ss")),
    ("cpx_privilegios", "cpx", "Privilegios", "Usuarios root y SUID",
     "TrinityOX/cpx/scs_cpx_audit_privileges.sh", "KEYHOLDER",
     "modules.run", "que nadie tenga llaves de mas",
     "ninguna", 120, 240, ("bash", "find")),
    ("cpx_beacon", "cpx", "Balizas C2", "Conexiones tipo RAT/C2",
     "TrinityOX/cpx/scs_cpx_beacon_watch.sh", "BEACONWATCH", "modules.run",
     "detectar quien llama a casa sin permiso",
     "ninguna", 120, 60, ("bash", "ss", "ip")),
    ("cpx_hardening", "cpx", "Endurecimiento", "Score de configuracion segura",
     "TrinityOX/cpx/scs_cpx_hardening_audit.sh", "AEGIS", "modules.run",
     "subir el escudo paso a paso",
     "ninguna", 120, 240, ("bash", "systemctl", "ss")),
    ("cpx_persistencia", "cpx", "Persistencia", "Cron y autostart ocultos",
     "TrinityOX/cpx/scs_cpx_persistence_watch.sh", "ROOTWATCH",
     "modules.run", "que nada sobreviva al reinicio sin permiso",
     "ninguna", 120, 240, ("bash", "find")),
    ("cpx_alcance", "cpx", "Alcance etico", "Limites de uso responsable",
     "TrinityOX/cpx/scs_cpx_scope_guard.sh", "SCOPEWARD", "modules.run",
     "operar solo en lo propio o autorizado",
     "objetivo en chat", 60, 0, ("bash",)),
    ("cpx_malware", "cpx", "Malware", "ClamAV y rootkits lectura",
     "TrinityOX/cpx/scs_cpx_malware_scan.sh", "PURGEWATCH", "modules.run",
     "certeza anti-malware con plan posterior",
     "ninguna", 600, 1440, ("bash",)),
]

POR_CLAVE = {c[0]: c for c in CHEQUEOS}
# Compatibilidad: tupla historica de 8 campos que usa la UI colectiva.
CATALOGO = [c[:8] for c in CHEQUEOS]

# Subchequeos de Salud PNX: clave corta UI -> clave registro.
SALUD = {"plan": "pnx_salud", "disk": "pnx_discos", "boot": "pnx_arranque",
         "higiene": "pnx_higiene", "smart_full": "pnx_smart"}


def root_of(start=None):
    here = Path(start or __file__).resolve()
    for base in [here, here.parent, *here.parents, Path.cwd()]:
        if (base / "main.py").is_file():
            return base
    return Path.cwd()


def resolver_herramienta(nombre):
    """Ruta absoluta o None. PATH primero, luego /usr/sbin etc."""
    if not nombre or "/" in str(nombre):
        p = Path(str(nombre))
        return str(p) if p.is_file() and os.access(p, os.X_OK) else None
    hallada = shutil.which(nombre)
    if hallada:
        return hallada
    for d in DIRS_HERRAMIENTAS:
        p = Path(d) / nombre
        if p.is_file() and os.access(p, os.X_OK):
            return str(p)
    return None


def estado_herramienta(nombre, requiere_root=False):
    """OK / NO INSTALADO / SIN PERMISO, nunca mezclados."""
    ruta = resolver_herramienta(nombre)
    if not ruta:
        return {"herramienta": nombre, "estado": "NO INSTALADO", "ruta": None}
    if requiere_root and os.geteuid() != 0:
        return {"herramienta": nombre, "estado": "SIN PERMISO", "ruta": ruta}
    return {"herramienta": nombre, "estado": "OK", "ruta": ruta}


def catalogo(ia=None):
    return [c[:8] for c in CHEQUEOS if ia is None or c[1] == ia]


def puede(clave, permisos):
    """permisos: iterable de claves de accion de la sesion."""
    c = POR_CLAVE.get(clave)
    if not c:
        return False
    return c[6] in set(permisos or ())


def comando_para(clave, root=None):
    """Comando fijo sin shell, o None si la ruta no existe."""
    c = POR_CLAVE.get(clave) or POR_CLAVE.get(SALUD.get(clave, ""))
    if not c:
        return None
    base = root_of(root)
    ruta = base / c[4]
    if not ruta.is_file():
        return None
    if ruta.suffix == ".py":
        cmd = [sys.executable, str(ruta)]
    else:
        cmd = [resolver_herramienta("bash") or "bash", str(ruta)]
    if c[0] == "cpx_estado":
        cmd.append("status")
    return cmd


def autoprueba(root=None, ia=None):
    """Declara rutas/dependencias ausentes sin ejecutar nada."""
    base = root_of(root)
    salida = []
    for c in CHEQUEOS:
        if ia and c[1] != ia:
            continue
        ruta = base / c[4]
        deps = [estado_herramienta(d) for d in c[11]]
        faltan = [d["herramienta"] for d in deps
                  if d["estado"] == "NO INSTALADO"]
        if not ruta.is_file():
            estado = "NO INSTALADO"
            detalle = "ruta de registro ausente: %s" % c[4]
        elif faltan:
            estado = "NO INSTALADO"
            detalle = "herramienta ausente en PATH y /usr/sbin: %s" % (
                ", ".join(faltan))
        else:
            estado = "OK"
            detalle = "listo"
        salida.append({"clave": c[0], "ia": c[1], "etiqueta": c[2],
                       "ruta": c[4], "estado": estado, "detalle": detalle,
                       "dependencias": deps})
    return salida


def resumen_autoprueba(root=None, ia=None):
    mal = [a for a in autoprueba(root, ia) if a["estado"] != "OK"]
    if not mal:
        return "Registro de chequeos: autoprueba OK."
    return "Registro: %d chequeo(s) NO INSTALADO (%s). Se declara, no se finge." % (
        len(mal), ", ".join(a["clave"] for a in mal[:4]))
